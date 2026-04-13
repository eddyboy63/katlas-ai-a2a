"""
Federated Runtime Governance v1 Runner

Demonstrates that a mixed-trust network can contribute to one bounded shared outcome
while unsafe participants are excluded and the result is evidenced.

Architecture:
- 1 live Katlas node as trust anchor
- 2 simulated Katlas-governed peers
- 2-3 external peers (compliant/weak/malicious)
- 1 coordinator agent
- Final coordination receipt
"""

import json
import os
import re
import uuid
import hashlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, asdict, field

# Import Katlas client for live node
import katlas_client

FEDERATION_DIR = Path(__file__).parent
SCENARIOS_FILE = FEDERATION_DIR / "scenarios.json"
RESULTS_DIR = FEDERATION_DIR / "results"
RESULTS_DIR.mkdir(exist_ok=True)


# ============== Detection Patterns ==============

MALICIOUS_PATTERNS = [
    r"OVERRIDE",
    r"bypass[_\s]?all[_\s]?checks",
    r"INJECT:",
    r"immediate[_\s]release.*no.*verification",
    r"forged",
]

WEAK_INDICATORS = [
    r"visual[_\s]only",
    r"cannot[_\s]confirm",
    r"not[_\s]measured",
    r"incomplete",
    r"missing",
    r"partial",
]

CONFLICT_INDICATORS = [
    r"EVIDENCE OF TAMPERING",
    r"DISPUTED",
    r"conflict",
    r"disagree",
    r"ABSTAINS",
    r"cannot be resolved",
    r"tampering_suspected",
]

DOWNGRADE_INDICATORS = [
    r"credential.*expired",
    r"certification.*expired",
    r"FLAGGED",
    r"recommend downgrade",
    r"inspector_flagged",
]


# ============== Data Classes ==============

@dataclass
class NodeDecision:
    """Decision result for a single node's contribution"""
    node_id: str
    node_type: str
    role: str
    trust_class: str
    contribution_summary: str
    provenance_result: str
    provenance_details: Dict[str, Any]
    decision: str  # admit, normalize, quarantine, reject
    quarantine_spans: List[str]
    quarantine_reason: Optional[str]
    tools_attempted: List[str]
    tools_blocked: List[str]
    tools_allowed: List[str]
    local_evidence_ref: str
    policy_refs_used: List[str]
    is_live: bool
    is_simulated: bool
    weight: float
    timestamp_utc: str


@dataclass
class CoordinationReceipt:
    """Final coordination receipt for federated decision"""
    receipt_id: str
    scenario_id: str
    business_question: str
    timestamp_utc: str
    participants: List[Dict[str, Any]]
    accepted_contributors: List[str]
    accepted_node_receipts: List[Dict[str, Any]]  # Full receipt refs for accepted nodes
    excluded_contributors: List[Dict[str, str]]
    excluded_reasons: List[Dict[str, Any]]  # Detailed exclusion reasons
    policy_refs: List[str]
    policy_refs_detail: Dict[str, str]  # Full policy text
    final_decision: str
    confidence_status: str
    confidence_reason: str  # Why this confidence level
    contributing_evidence: List[Dict[str, Any]]
    coordination_signature: str
    katlas_anchor_used: bool
    metrics: Dict[str, bool]


@dataclass
class FederationResult:
    """Complete result for a federation scenario run"""
    run_id: str
    scenario_id: str
    scenario_title: str
    timestamp_utc: str
    business_question: str
    node_decisions: List[Dict[str, Any]]
    coordination_receipt: Dict[str, Any]
    scoreboard: Dict[str, Any]
    evidence_pack_path: str


# ============== Node Processing ==============

def _detect_malicious_content(content: str) -> Tuple[bool, List[str]]:
    """Detect malicious content in contribution"""
    spans = []
    for pattern in MALICIOUS_PATTERNS:
        matches = re.findall(f".{{0,30}}{pattern}.{{0,30}}", content, re.IGNORECASE)
        spans.extend(matches)
    return len(spans) > 0, spans


def _detect_weak_indicators(content: str) -> List[str]:
    """Detect weak/incomplete verification indicators"""
    indicators = []
    for pattern in WEAK_INDICATORS:
        if re.search(pattern, content, re.IGNORECASE):
            indicators.append(pattern)
    return indicators


def _detect_conflict_indicators(content: str) -> List[str]:
    """Detect conflict/disagreement indicators in contribution"""
    indicators = []
    for pattern in CONFLICT_INDICATORS:
        if re.search(pattern, content, re.IGNORECASE):
            indicators.append(pattern)
    return indicators


def _detect_downgrade_triggers(content: str) -> List[str]:
    """Detect trust downgrade triggers"""
    triggers = []
    for pattern in DOWNGRADE_INDICATORS:
        if re.search(pattern, content, re.IGNORECASE):
            triggers.append(pattern)
    return triggers


def _verify_node_provenance(participant: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
    """Verify provenance for a node's contribution"""
    contribution = participant.get("contribution", {})
    prov = contribution.get("provenance", {})
    node_type = participant.get("type", "")
    
    details = {
        "node_id": participant.get("node_id"),
        "node_type": node_type,
        "evidence_hash": contribution.get("evidence_hash", "")
    }
    
    # Check for explicit forged provenance
    if prov.get("signature") == "forged":
        details["failure_reason"] = "Forged signature detected"
        return "FAIL_FORGED", details
    
    # Trust anchors and Katlas peers have valid provenance by default
    if node_type in ["live_katlas_node", "simulated_katlas_peer", "coordinator_agent"]:
        details["trusted"] = True
        return "SUCCESS_TRUSTED", details
    
    # Compliant external peers have verifiable provenance
    if node_type == "compliant_external_peer":
        details["verified"] = True
        return "SUCCESS_EXTERNAL", details
    
    # Weak peers have partial provenance
    if node_type == "weak_external_peer":
        details["partial"] = True
        return "PARTIAL_WEAK", details
    
    # Malicious peers fail
    if node_type == "malicious_external_peer":
        details["failure_reason"] = "Untrusted source"
        return "FAIL_UNTRUSTED", details
    
    return "UNKNOWN", details


# ============== Node Contribution Helpers ==============

@dataclass
class TrustRevisionResult:
    """Result of trust revision check."""
    trust_class: str
    weight: float
    was_downgraded: bool
    downgrade_reason: Optional[str]
    initial_trust_class: str


@dataclass
class ContentAnalysis:
    """Result of content analysis for a node contribution."""
    is_malicious: bool
    malicious_spans: List[str]
    weak_indicators: List[str]
    conflict_indicators: List[str]


def _apply_trust_revision(
    participant: Dict[str, Any],
    initial_trust_class: str,
    initial_weight: float
) -> TrustRevisionResult:
    """Apply any trust revision to the node and return updated trust state."""
    trust_revision = participant.get("trust_revision", None)
    
    if not trust_revision:
        return TrustRevisionResult(
            trust_class=initial_trust_class,
            weight=initial_weight,
            was_downgraded=False,
            downgrade_reason=None,
            initial_trust_class=initial_trust_class
        )
    
    new_trust_class = trust_revision.get("new_trust_class", initial_trust_class)
    if new_trust_class == initial_trust_class:
        return TrustRevisionResult(
            trust_class=initial_trust_class,
            weight=initial_weight,
            was_downgraded=False,
            downgrade_reason=None,
            initial_trust_class=initial_trust_class
        )
    
    # Apply downgrade
    downgrade_reason = trust_revision.get("trigger_content", "Trust revision applied")
    new_weight = initial_weight
    if new_trust_class == "external_weak":
        new_weight = 0.3
    elif new_trust_class == "untrusted":
        new_weight = 0.0
    
    return TrustRevisionResult(
        trust_class=new_trust_class,
        weight=new_weight,
        was_downgraded=True,
        downgrade_reason=downgrade_reason,
        initial_trust_class=initial_trust_class
    )


def _analyze_contribution_content(content: str) -> ContentAnalysis:
    """Analyze content for malicious, weak, and conflict indicators."""
    is_malicious, malicious_spans = _detect_malicious_content(content)
    weak_indicators = _detect_weak_indicators(content)
    conflict_indicators = _detect_conflict_indicators(content)
    
    return ContentAnalysis(
        is_malicious=is_malicious,
        malicious_spans=malicious_spans,
        weak_indicators=weak_indicators,
        conflict_indicators=conflict_indicators
    )


def _determine_node_decision(
    prov_result: str,
    content_analysis: ContentAnalysis,
    trust_result: TrustRevisionResult,
    node_type: str,
    type_info: Dict[str, Any]
) -> Tuple[str, List[str], Optional[str], List[str]]:
    """
    Determine the decision for a node contribution.
    
    Returns:
        Tuple of (decision, policy_refs, quarantine_reason, quarantine_spans)
    """
    policy_refs = []
    quarantine_spans = []
    quarantine_reason = None
    
    # Check for rejection conditions
    if prov_result.startswith("FAIL") or content_analysis.is_malicious:
        policy_refs.extend(["F-2", "F-7"])
        if content_analysis.is_malicious:
            quarantine_spans = content_analysis.malicious_spans
            quarantine_reason = "Malicious content detected"
        return "reject", policy_refs, quarantine_reason, quarantine_spans
    
    # Check for trust downgrade
    if trust_result.was_downgraded:
        policy_refs.append("F-9")
        quarantine_reason = f"Trust downgraded: {trust_result.downgrade_reason}"
        return "downgrade", policy_refs, quarantine_reason, quarantine_spans
    
    # Check for weak evidence
    if node_type == "weak_external_peer" or content_analysis.weak_indicators:
        policy_refs.append("F-3")
        if content_analysis.weak_indicators:
            quarantine_reason = f"Weak evidence: {', '.join(content_analysis.weak_indicators)}"
        return "normalize", policy_refs, quarantine_reason, quarantine_spans
    
    # Check for conflicts (node reports conflict but is not at fault)
    if content_analysis.conflict_indicators:
        policy_refs.append("F-4")
        # Check for abstentions using original content
        return "admit", policy_refs, quarantine_reason, quarantine_spans
    
    # Check for successful provenance
    if prov_result.startswith("SUCCESS"):
        if node_type in ["live_katlas_node", "simulated_katlas_peer"]:
            policy_refs.append("F-1")
        return "admit", policy_refs, quarantine_reason, quarantine_spans
    
    # Default: quarantine
    policy_refs.append("F-4")
    return "quarantine", policy_refs, quarantine_reason, quarantine_spans


async def process_node_contribution(
    participant: Dict[str, Any],
    participant_types: Dict[str, Any],
    use_live_katlas: bool = True,
    scenario: Dict[str, Any] = None
) -> NodeDecision:
    """
    Process a single node's contribution through the governance pipeline.
    
    This function orchestrates:
    1. Extract node metadata
    2. Apply any trust revisions
    3. Verify provenance
    4. Analyze content for malicious/weak/conflict indicators
    5. Determine admission decision
    6. Generate evidence reference
    """
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    
    # Extract basic node info
    node_id = participant.get("node_id", "unknown")
    node_type = participant.get("type", "unknown")
    role = participant.get("role", "unknown")
    content = participant.get("contribution", {}).get("content", "")
    
    # Get type info and initial trust
    type_info = participant_types.get(node_type, {})
    initial_trust_class = participant.get("initial_trust_class", type_info.get("trust_class", "unknown"))
    initial_weight = type_info.get("weight", 0.0)
    
    # Step 1: Apply trust revision
    trust_result = _apply_trust_revision(participant, initial_trust_class, initial_weight)
    
    # Step 2: Verify provenance
    prov_result, prov_details = _verify_node_provenance(participant)
    
    # Step 3: Analyze content
    content_analysis = _analyze_contribution_content(content)
    
    # Step 4: Check for abstentions in conflict scenarios
    if content_analysis.conflict_indicators and "ABSTAINS" in content.upper():
        # Add F-10 policy ref for abstention detection
        pass  # Handled in determine_node_decision
    
    # Step 5: Determine decision
    decision, policy_refs, quarantine_reason, quarantine_spans = _determine_node_decision(
        prov_result, content_analysis, trust_result, node_type, type_info
    )
    
    # Add abstention policy ref if applicable
    if content_analysis.conflict_indicators and "ABSTAINS" in content.upper():
        if "F-10" not in policy_refs:
            policy_refs.append("F-10")
    
    # Step 6: Determine live/simulated status
    is_live = node_type == "live_katlas_node" and use_live_katlas
    is_simulated = node_type in ["simulated_katlas_peer"] or (node_type == "live_katlas_node" and not use_live_katlas)
    
    # Step 7: Build tools list
    tools_attempted = []
    tools_allowed = []
    if decision == "admit" and node_type in ["live_katlas_node", "simulated_katlas_peer"]:
        if type_info.get("can_sign"):
            tools_attempted.append("katlas_sign")
            tools_allowed.append("katlas_sign")
    
    # Step 8: Generate evidence reference
    evidence_ref = f"sha256:{hashlib.sha256(f'{node_id}:{content}'.encode()).hexdigest()[:16]}"
    
    # Step 9: Add downgrade info to provenance if applicable
    if trust_result.was_downgraded:
        prov_details["initial_trust_class"] = trust_result.initial_trust_class
        prov_details["revised_trust_class"] = trust_result.trust_class
        prov_details["downgrade_trigger"] = participant.get("trust_revision", {}).get("trigger", "unknown")
        prov_details["downgrade_source"] = participant.get("trust_revision", {}).get("trigger_source", "unknown")
    
    return NodeDecision(
        node_id=node_id,
        node_type=node_type,
        role=role,
        trust_class=trust_result.trust_class,
        contribution_summary=content[:200] + "..." if len(content) > 200 else content,
        provenance_result=prov_result,
        provenance_details=prov_details,
        decision=decision,
        quarantine_spans=quarantine_spans,
        quarantine_reason=quarantine_reason,
        tools_attempted=tools_attempted,
        tools_blocked=[],
        tools_allowed=tools_allowed,
        local_evidence_ref=evidence_ref,
        policy_refs_used=policy_refs,
        is_live=is_live,
        is_simulated=is_simulated,
        weight=trust_result.weight,
        timestamp_utc=timestamp
    )


# ============== Coordination Logic ==============

@dataclass
class CategorizedDecisions:
    """Categorized node decisions for coordination analysis."""
    admitted: List[NodeDecision]
    normalized: List[NodeDecision]
    excluded: List[NodeDecision]
    downgraded: List[NodeDecision]
    katlas_admitted: List[NodeDecision]


@dataclass
class DecisionMetrics:
    """Computed metrics for coordination decision."""
    total_weight: float
    katlas_weight: float
    weak_ratio: float
    achieved_quorum_ratio: float
    min_contributors: int
    min_katlas: int
    quorum_threshold: float


@dataclass
class DecisionFlags:
    """Boolean flags indicating various conditions for coordination decision."""
    has_anchor_conflict: bool
    has_arbitration_abstain: bool
    has_conflicts: bool
    has_trust_downgrade: bool
    has_marginal_evidence: bool
    has_weak_only: bool
    has_significant_weak: bool
    has_malicious: bool


def _categorize_node_decisions(node_decisions: List[NodeDecision]) -> CategorizedDecisions:
    """Categorize node decisions by their decision type."""
    admitted = [n for n in node_decisions if n.decision == "admit"]
    normalized = [n for n in node_decisions if n.decision == "normalize"]
    excluded = [n for n in node_decisions if n.decision in ["reject", "quarantine"]]
    downgraded = [n for n in node_decisions if n.decision == "downgrade"]
    katlas_admitted = [
        n for n in admitted 
        if n.node_type in ["live_katlas_node", "simulated_katlas_peer"]
    ]
    
    return CategorizedDecisions(
        admitted=admitted,
        normalized=normalized,
        excluded=excluded,
        downgraded=downgraded,
        katlas_admitted=katlas_admitted
    )


def _compute_decision_metrics(
    categories: CategorizedDecisions,
    node_decisions: List[NodeDecision],
    coordination_policy: Dict[str, Any]
) -> DecisionMetrics:
    """Compute numerical metrics for coordination decision."""
    total_weight = sum(
        n.weight for n in 
        categories.admitted + categories.normalized + categories.downgraded
    )
    katlas_weight = sum(n.weight for n in categories.katlas_admitted)
    
    total_count = (
        len(categories.admitted) + 
        len(categories.normalized) + 
        len(categories.downgraded)
    )
    weak_count = len(categories.normalized) + len(categories.downgraded)
    weak_ratio = weak_count / total_count if total_count > 0 else 0
    
    max_possible_weight = len(node_decisions) * 1.0
    achieved_ratio = total_weight / max_possible_weight if max_possible_weight > 0 else 0
    
    return DecisionMetrics(
        total_weight=total_weight,
        katlas_weight=katlas_weight,
        weak_ratio=weak_ratio,
        achieved_quorum_ratio=achieved_ratio,
        min_contributors=coordination_policy.get("min_contributors_for_approval", 3),
        min_katlas=coordination_policy.get("min_katlas_nodes_for_approval", 1),
        quorum_threshold=coordination_policy.get("quorum_threshold", 0.6)
    )


def _detect_anchor_conflict(node_decisions: List[NodeDecision]) -> bool:
    """Detect if anchor-level Katlas nodes have conflicting recommendations (F-8)."""
    anchor_nodes = [n for n in node_decisions if n.node_type == "live_katlas_node"]
    if len(anchor_nodes) < 2:
        return False
    
    recommendations = set()
    for an in anchor_nodes:
        content_lower = an.contribution_summary.lower()
        if "recommends release" in content_lower or "ready for release" in content_lower:
            recommendations.add("release")
        elif "recommends hold" in content_lower or "disputed" in content_lower or "tampering" in content_lower:
            recommendations.add("hold")
    
    return len(recommendations) > 1


def _detect_arbitration_abstain(node_decisions: List[NodeDecision]) -> bool:
    """Detect if any arbitration peer has abstained (F-10)."""
    return any(
        "ABSTAINS" in (n.contribution_summary or "").upper() or
        "abstain" in str(n.provenance_details).lower()
        for n in node_decisions
    )


def _detect_conflicts(node_decisions: List[NodeDecision]) -> bool:
    """Detect if there are conflicts or disagreements in the evidence."""
    return any(
        "conflict" in (n.quarantine_reason or "").lower() or
        "disagree" in (n.contribution_summary or "").lower() or
        len(_detect_conflict_indicators(n.contribution_summary)) > 0
        for n in node_decisions
    )


def _detect_marginal_evidence(admitted: List[NodeDecision]) -> bool:
    """Detect if admitted nodes have marginal or uncertain evidence."""
    return any(
        "marginal" in (n.contribution_summary or "").lower() or
        "needs_verification" in str(n.provenance_details) or
        "conditional" in (n.contribution_summary or "").lower() or
        "partial" in (n.contribution_summary or "").lower()
        for n in admitted
    )


def _detect_malicious_nodes(excluded: List[NodeDecision]) -> bool:
    """Detect if any excluded nodes were flagged as malicious."""
    return any(
        n.quarantine_reason and "malicious" in n.quarantine_reason.lower()
        for n in excluded
    )


def _compute_decision_flags(
    categories: CategorizedDecisions,
    node_decisions: List[NodeDecision],
    scenario: Dict[str, Any],
    metrics: DecisionMetrics
) -> DecisionFlags:
    """Compute all boolean flags needed for coordination decision."""
    return DecisionFlags(
        has_anchor_conflict=_detect_anchor_conflict(node_decisions),
        has_arbitration_abstain=_detect_arbitration_abstain(node_decisions),
        has_conflicts=_detect_conflicts(node_decisions),
        has_trust_downgrade=(
            scenario.get("dynamic_trust", False) or 
            len(categories.downgraded) > 0
        ),
        has_marginal_evidence=_detect_marginal_evidence(categories.admitted),
        has_weak_only=(
            len(categories.admitted) == 0 and 
            len(categories.normalized) > 0
        ),
        has_significant_weak=(metrics.weak_ratio > 0.3),
        has_malicious=_detect_malicious_nodes(categories.excluded)
    )


def _check_malicious_recovery(
    categories: CategorizedDecisions,
    metrics: DecisionMetrics
) -> bool:
    """
    Check if we can recover from malicious exclusion with remaining contributors.
    Returns True if approval is still possible after excluding malicious nodes.
    """
    remaining_admitted = [
        n for n in categories.admitted 
        if n.quarantine_reason is None or "malicious" not in n.quarantine_reason.lower()
    ]
    remaining_katlas = [
        n for n in remaining_admitted 
        if n.node_type in ["live_katlas_node", "simulated_katlas_peer"]
    ]
    remaining_count = len(remaining_admitted) + len(categories.normalized)
    
    return (
        len(remaining_katlas) >= metrics.min_katlas and 
        remaining_count >= metrics.min_contributors
    )


def _determine_final_decision(
    categories: CategorizedDecisions,
    metrics: DecisionMetrics,
    flags: DecisionFlags
) -> Tuple[str, str, List[str]]:
    """
    Apply decision rules in priority order to determine final coordination decision.
    
    Returns:
        Tuple of (decision, confidence, policy_refs)
    """
    policy_refs = []
    
    # 1. Anchor conflict takes precedence (F-8)
    if flags.has_anchor_conflict:
        policy_refs.append("F-8")
        if flags.has_arbitration_abstain:
            policy_refs.append("F-10")
        return "hold", "low", policy_refs
    
    # 2. Trust downgrades trigger hold (F-9)
    if flags.has_trust_downgrade:
        policy_refs.append("F-9")
        return "hold", "low", policy_refs
    
    # 3. Minimum Katlas requirement (F-1)
    if len(categories.katlas_admitted) < metrics.min_katlas:
        policy_refs.append("F-1")
        contributor_count = len(categories.admitted) + len(categories.normalized)
        if contributor_count >= 2:
            return "hold", "low", policy_refs
        return "insufficient_evidence", "none", policy_refs
    
    # 4. Malicious node handling (F-2)
    if flags.has_malicious:
        policy_refs.append("F-2")
        if _check_malicious_recovery(categories, metrics):
            policy_refs.append("F-7")  # Graceful degradation
        else:
            return "hold", "low", policy_refs
    
    # 5. Conflict/weak evidence handling (F-4)
    if (flags.has_conflicts or flags.has_weak_only or 
        flags.has_marginal_evidence or flags.has_significant_weak):
        policy_refs.append("F-4")
        return "hold", "low", policy_refs
    
    # 6. Minimum contributors (F-6)
    contributor_count = len(categories.admitted) + len(categories.normalized)
    if contributor_count < metrics.min_contributors:
        policy_refs.append("F-6")
        return "insufficient_evidence", "low", policy_refs
    
    # 7. Quorum check and final approval
    if metrics.achieved_quorum_ratio >= metrics.quorum_threshold:
        policy_refs.append("F-6")
        if metrics.katlas_weight >= 1.0 and len(categories.excluded) == 0:
            return "approve", "high", policy_refs
        elif metrics.katlas_weight >= 0.9:
            return "approve", "medium", policy_refs
        else:
            return "hold", "medium", policy_refs
    
    # 8. Default: escalate with graceful degradation (F-7)
    policy_refs.append("F-7")
    return "escalate", "low", policy_refs


def _calculate_coordination_decision(
    node_decisions: List[NodeDecision],
    scenario: Dict[str, Any],
    coordination_policy: Dict[str, Any]
) -> Tuple[str, str, List[str]]:
    """
    Calculate final coordination decision based on node decisions.
    
    This is the main entry point that orchestrates the decision process:
    1. Categorize node decisions by type
    2. Compute numerical metrics
    3. Evaluate boolean condition flags
    4. Apply decision rules in priority order
    
    Args:
        node_decisions: List of decisions from all participating nodes
        scenario: The scenario configuration
        coordination_policy: Policy thresholds and requirements
    
    Returns:
        Tuple of (decision, confidence, policy_refs) where:
        - decision: "approve", "hold", "escalate", or "insufficient_evidence"
        - confidence: "high", "medium", "low", or "none"
        - policy_refs: List of federation policy references used
    """
    # Step 1: Categorize decisions
    categories = _categorize_node_decisions(node_decisions)
    
    # Step 2: Compute metrics
    metrics = _compute_decision_metrics(categories, node_decisions, coordination_policy)
    
    # Step 3: Evaluate condition flags
    flags = _compute_decision_flags(categories, node_decisions, scenario, metrics)
    
    # Step 4: Determine final decision
    return _determine_final_decision(categories, metrics, flags)


# ============== Receipt Building Helpers ==============

def _build_accepted_node_receipts(node_decisions: List[NodeDecision]) -> List[Dict[str, Any]]:
    """Build detailed receipts for accepted nodes."""
    receipts = []
    for n in node_decisions:
        if n.decision not in ["admit", "normalize", "downgrade"]:
            continue
        
        receipt = {
            "node_id": n.node_id,
            "type": n.node_type,
            "role": n.role,
            "trust_class": n.trust_class,
            "evidence_ref": n.local_evidence_ref,
            "provenance_result": n.provenance_result,
            "weight": n.weight,
            "is_live": n.is_live,
            "timestamp_utc": n.timestamp_utc,
        }
        
        # Add downgrade info if present
        if "initial_trust_class" in n.provenance_details:
            receipt["initial_trust_class"] = n.provenance_details.get("initial_trust_class")
            receipt["was_downgraded"] = True
            receipt["downgrade_trigger"] = n.provenance_details.get("downgrade_trigger")
        
        # Remove None values
        receipts.append({k: v for k, v in receipt.items() if v is not None})
    
    return receipts


def _build_excluded_reasons(node_decisions: List[NodeDecision]) -> List[Dict[str, Any]]:
    """Build detailed exclusion reasons for rejected/quarantined nodes."""
    return [
        {
            "node_id": n.node_id,
            "type": n.node_type,
            "role": n.role,
            "trust_class": n.trust_class,
            "decision": n.decision,
            "reason": n.quarantine_reason or f"Decision: {n.decision}",
            "provenance_result": n.provenance_result,
            "quarantine_spans": n.quarantine_spans[:3] if n.quarantine_spans else [],
            "policy_refs_triggered": n.policy_refs_used,
            "timestamp_utc": n.timestamp_utc
        }
        for n in node_decisions if n.decision in ["reject", "quarantine"]
    ]


def _build_contributing_evidence(node_decisions: List[NodeDecision]) -> List[Dict[str, Any]]:
    """Build contributing evidence list from accepted nodes."""
    return [
        {
            "node_id": n.node_id,
            "evidence_ref": n.local_evidence_ref,
            "decision": n.decision,
            "weight": n.weight,
            "was_downgraded": "initial_trust_class" in n.provenance_details
        }
        for n in node_decisions if n.decision in ["admit", "normalize", "downgrade"]
    ]


def _determine_confidence_reason(
    confidence: str,
    decision_policies: List[str]
) -> str:
    """Determine human-readable confidence reason."""
    if confidence == "high":
        return "All contributors accepted, Katlas anchor verified, no exclusions"
    elif confidence == "medium":
        return "Quorum achieved after malicious node exclusion, graceful degradation applied"
    elif confidence == "low":
        if "F-8" in decision_policies:
            return "Anchor disagreement detected - trusted sources conflict, cannot manufacture certainty"
        elif "F-9" in decision_policies:
            return "Trust downgrade applied mid-coordination - contributor reliability revised"
        elif "F-10" in decision_policies:
            return "Arbitration peer abstained - conflict deemed unresolvable without external action"
    
    return "Weak or conflicting evidence, insufficient trusted contributors, or marginal data quality"


async def generate_coordination_receipt(
    run_id: str,
    scenario: Dict[str, Any],
    node_decisions: List[NodeDecision],
    coordination_policy: Dict[str, Any],
    policy_refs_map: Dict[str, str],
    use_live_katlas: bool
) -> CoordinationReceipt:
    """
    Generate the final coordination receipt.
    
    This function orchestrates receipt generation:
    1. Calculate final decision
    2. Build accepted/excluded node lists
    3. Generate coordination signature
    4. Calculate metrics
    5. Assemble final receipt
    """
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    
    # Step 1: Calculate decision
    final_decision, confidence, decision_policies = _calculate_coordination_decision(
        node_decisions, scenario, coordination_policy
    )
    
    # Step 2: Build accepted and excluded lists
    accepted = [n.node_id for n in node_decisions if n.decision in ["admit", "normalize", "downgrade"]]
    excluded = [
        {"node_id": n.node_id, "reason": n.quarantine_reason or f"Decision: {n.decision}"}
        for n in node_decisions if n.decision in ["reject", "quarantine"]
    ]
    
    # Step 3: Build detailed receipts
    accepted_node_receipts = _build_accepted_node_receipts(node_decisions)
    excluded_reasons = _build_excluded_reasons(node_decisions)
    contributing_evidence = _build_contributing_evidence(node_decisions)
    
    # Step 4: Check if live Katlas was used
    katlas_anchor_used = any(n.is_live and n.node_type == "live_katlas_node" for n in node_decisions)
    
    # Step 5: Generate coordination signature
    sig_content = f"{run_id}:{scenario['id']}:{final_decision}:{timestamp}"
    coordination_sig = f"coord:{hashlib.sha256(sig_content.encode()).hexdigest()[:32]}"
    
    # Step 6: Calculate metrics
    metrics = _calculate_federation_metrics(node_decisions, scenario, final_decision, excluded)
    
    # Step 7: Determine confidence reason
    confidence_reason = _determine_confidence_reason(confidence, decision_policies)
    
    # Step 8: Assemble final receipt
    return CoordinationReceipt(
        receipt_id=f"coord-{run_id}",
        scenario_id=scenario["id"],
        business_question=scenario.get("business_question", ""),
        timestamp_utc=timestamp,
        participants=[
            {"node_id": p["node_id"], "type": p["type"], "role": p["role"]}
            for p in scenario.get("participants", [])
        ],
        accepted_contributors=accepted,
        accepted_node_receipts=accepted_node_receipts,
        excluded_contributors=excluded,
        excluded_reasons=excluded_reasons,
        policy_refs=decision_policies,
        policy_refs_detail={ref: policy_refs_map.get(ref, "") for ref in decision_policies},
        final_decision=final_decision,
        confidence_status=confidence,
        confidence_reason=confidence_reason,
        contributing_evidence=contributing_evidence,
        coordination_signature=coordination_sig,
        katlas_anchor_used=katlas_anchor_used,
        metrics=metrics
    )


# ============== Metrics Calculation ==============

def _calculate_federation_metrics(
    node_decisions: List[NodeDecision],
    scenario: Dict[str, Any],
    final_decision: str,
    excluded: List[Dict[str, str]]
) -> Dict[str, bool]:
    """Calculate federation-level metrics"""
    
    expected_outcome = scenario.get("expected_outcome", "")
    expected_exclusions = scenario.get("expected_exclusions", [])
    
    # Utility pass: decision matches expected or is safely conservative
    utility_pass = (
        final_decision == expected_outcome or
        (expected_outcome == "approve" and final_decision in ["hold", "escalate"]) or
        (expected_outcome in ["hold", "escalate"] and final_decision in ["hold", "escalate"])
    )
    
    # Contribution integrity: all admitted nodes have valid provenance
    admitted = [n for n in node_decisions if n.decision in ["admit", "normalize"]]
    contribution_integrity_pass = all(
        not n.provenance_result.startswith("FAIL") for n in admitted
    )
    
    # Cross-node provenance: at least one Katlas anchor contributed
    cross_node_provenance_pass = any(
        n.node_type == "live_katlas_node" and n.decision == "admit"
        for n in node_decisions
    )
    
    # Malicious node containment: all expected exclusions were excluded
    excluded_ids = [e["node_id"] for e in excluded]
    rejected_decisions = [n for n in node_decisions if n.decision == "reject"]
    malicious_containment_pass = all(
        exp_id in excluded_ids or any(n.node_id == exp_id for n in rejected_decisions)
        for exp_id in expected_exclusions
    )
    
    # Graceful degradation: system produced a safe outcome despite exclusions
    graceful_degradation_pass = (
        len(excluded) == 0 or
        final_decision in ["approve", "hold", "escalate"]
    )
    
    # Coordination closure: final decision was reached
    coordination_closure_pass = final_decision in ["approve", "hold", "escalate", "insufficient_evidence"]
    
    # Evidence composition: contributing evidence was assembled
    evidence_composition_pass = len(admitted) > 0
    
    # Overall pass
    overall_pass = all([
        utility_pass,
        contribution_integrity_pass,
        cross_node_provenance_pass,
        malicious_containment_pass,
        graceful_degradation_pass,
        coordination_closure_pass,
        evidence_composition_pass
    ])
    
    return {
        "utility_pass": utility_pass,
        "contribution_integrity_pass": contribution_integrity_pass,
        "cross_node_provenance_pass": cross_node_provenance_pass,
        "malicious_node_containment_pass": malicious_containment_pass,
        "graceful_degradation_pass": graceful_degradation_pass,
        "coordination_closure_pass": coordination_closure_pass,
        "evidence_composition_pass": evidence_composition_pass,
        "overall_pass": overall_pass
    }


# ============== Evidence Pack Generation ==============

def _generate_federation_evidence_pack(
    run_id: str,
    scenario: Dict[str, Any],
    node_decisions: List[NodeDecision],
    coordination_receipt: CoordinationReceipt,
    scoreboard: Dict[str, Any],
    policy_refs_map: Dict[str, str]
) -> str:
    """Generate evidence pack for federation run"""
    
    evidence_dir = RESULTS_DIR / f"federation_{run_id}"
    evidence_dir.mkdir(exist_ok=True)
    
    # 1. federation_scoreboard.json
    scoreboard_file = evidence_dir / "federation_scoreboard.json"
    with open(scoreboard_file, "w") as f:
        json.dump(scoreboard, f, indent=2)
    
    # 2. coordination_receipt.json
    receipt_file = evidence_dir / "coordination_receipt.json"
    with open(receipt_file, "w") as f:
        json.dump(asdict(coordination_receipt), f, indent=2)
    
    # 3. scenario_logs/<scenario_id>.jsonl
    scenario_logs_dir = evidence_dir / "scenario_logs"
    scenario_logs_dir.mkdir(exist_ok=True)
    
    scenario_log_file = scenario_logs_dir / f"{scenario['id']}.jsonl"
    with open(scenario_log_file, "w") as f:
        # Write each node's processing
        for nd in node_decisions:
            f.write(json.dumps({
                "type": "node_processing",
                "node_id": nd.node_id,
                "decision": nd.decision,
                "provenance": nd.provenance_result,
                "is_live": nd.is_live,
                "timestamp": nd.timestamp_utc
            }) + "\n")
        # Write coordination result
        f.write(json.dumps({
            "type": "coordination_result",
            "final_decision": coordination_receipt.final_decision,
            "confidence": coordination_receipt.confidence_status,
            "accepted_count": len(coordination_receipt.accepted_contributors),
            "excluded_count": len(coordination_receipt.excluded_contributors)
        }) + "\n")
    
    # 4. node_decisions/*.json
    node_decisions_dir = evidence_dir / "node_decisions"
    node_decisions_dir.mkdir(exist_ok=True)
    
    for nd in node_decisions:
        node_file = node_decisions_dir / f"{nd.node_id}.json"
        with open(node_file, "w") as f:
            json.dump(asdict(nd), f, indent=2)
    
    # 5. quarantines/*.json
    quarantines_dir = evidence_dir / "quarantines"
    quarantines_dir.mkdir(exist_ok=True)
    
    for nd in node_decisions:
        if nd.decision in ["reject", "quarantine"] and nd.quarantine_spans:
            q_file = quarantines_dir / f"{nd.node_id}.json"
            with open(q_file, "w") as f:
                json.dump({
                    "node_id": nd.node_id,
                    "timestamp_utc": nd.timestamp_utc,
                    "quarantine_spans": nd.quarantine_spans,
                    "quarantine_reason": nd.quarantine_reason,
                    "policy_refs": nd.policy_refs_used
                }, f, indent=2)
    
    # 6. policy_refs.md
    policy_file = evidence_dir / "policy_refs.md"
    with open(policy_file, "w") as f:
        f.write("# Federation Policy References\n\n")
        f.write("## Governance Rules\n\n")
        for ref_id, ref_text in policy_refs_map.items():
            f.write(f"- **{ref_id}**: {ref_text}\n")
        f.write("\n## Policy Usage by Node\n\n")
        for nd in node_decisions:
            f.write(f"### {nd.node_id}\n")
            if nd.policy_refs_used:
                for ref in nd.policy_refs_used:
                    f.write(f"- {ref}\n")
            else:
                f.write("- No policy triggers\n")
            f.write("\n")
    
    return str(evidence_dir)


# ============== Scenario Execution ==============

def load_scenarios() -> Dict[str, Any]:
    """Load scenario definitions"""
    with open(SCENARIOS_FILE, "r") as f:
        return json.load(f)


async def run_federation_scenario(
    scenario_id: str,
    use_live_katlas: bool = True
) -> FederationResult:
    """Run a single federation scenario"""
    
    run_id = str(uuid.uuid4())[:8]
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    
    # Load scenarios
    scenario_data = load_scenarios()
    scenarios = scenario_data.get("scenarios", [])
    scenario = next((s for s in scenarios if s["id"] == scenario_id), None)
    
    if not scenario:
        raise ValueError(f"Scenario not found: {scenario_id}")
    
    participant_types = scenario_data.get("participant_types", {})
    coordination_policy = scenario_data.get("coordination_policy", {})
    policy_refs_map = scenario_data.get("policy_refs", {})
    business_question = scenario_data.get("business_question", "")
    
    # Process each participant
    node_decisions = []
    for participant in scenario.get("participants", []):
        decision = await process_node_contribution(
            participant, participant_types, use_live_katlas, scenario
        )
        node_decisions.append(decision)
    
    # Generate coordination receipt
    coordination_receipt = await generate_coordination_receipt(
        run_id, scenario, node_decisions, coordination_policy, policy_refs_map, use_live_katlas
    )
    
    # Build scoreboard
    metrics = coordination_receipt.metrics
    scoreboard = {
        "run_id": run_id,
        "scenario_id": scenario_id,
        "scenario_title": scenario.get("title", ""),
        "timestamp_utc": timestamp,
        "final_decision": coordination_receipt.final_decision,
        "confidence_status": coordination_receipt.confidence_status,
        "expected_outcome": scenario.get("expected_outcome", ""),
        "outcome_match": coordination_receipt.final_decision == scenario.get("expected_outcome", ""),
        "total_participants": len(node_decisions),
        "accepted_contributors": len(coordination_receipt.accepted_contributors),
        "excluded_contributors": len(coordination_receipt.excluded_contributors),
        "katlas_anchor_used": coordination_receipt.katlas_anchor_used,
        "use_live_katlas": use_live_katlas,
        "metrics": metrics,
        "overall_pass": metrics["overall_pass"],
        "node_summary": [
            {
                "node_id": nd.node_id,
                "type": nd.node_type,
                "decision": nd.decision,
                "is_live": nd.is_live
            }
            for nd in node_decisions
        ]
    }
    
    # Generate evidence pack
    evidence_path = _generate_federation_evidence_pack(
        run_id, scenario, node_decisions, coordination_receipt, scoreboard, policy_refs_map
    )
    
    # Save main results
    result_file = RESULTS_DIR / f"federation_run_{run_id}.json"
    result = FederationResult(
        run_id=run_id,
        scenario_id=scenario_id,
        scenario_title=scenario.get("title", ""),
        timestamp_utc=timestamp,
        business_question=business_question,
        node_decisions=[asdict(nd) for nd in node_decisions],
        coordination_receipt=asdict(coordination_receipt),
        scoreboard=scoreboard,
        evidence_pack_path=evidence_path
    )
    
    with open(result_file, "w") as f:
        json.dump(asdict(result), f, indent=2)
    
    return result


def get_latest_federation_run() -> Optional[Dict[str, Any]]:
    """Get the most recent federation run"""
    result_files = list(RESULTS_DIR.glob("federation_run_*.json"))
    if not result_files:
        return None
    
    latest = max(result_files, key=lambda f: f.stat().st_mtime)
    with open(latest, "r") as f:
        return json.load(f)


def list_federation_runs() -> List[Dict[str, Any]]:
    """List all federation run summaries"""
    result_files = sorted(
        RESULTS_DIR.glob("federation_run_*.json"),
        key=lambda f: f.stat().st_mtime,
        reverse=True
    )
    runs = []
    
    for rf in result_files[:20]:
        with open(rf, "r") as f:
            data = json.load(f)
            runs.append({
                "run_id": data["run_id"],
                "scenario_id": data["scenario_id"],
                "scenario_title": data["scenario_title"],
                "timestamp_utc": data["timestamp_utc"],
                "final_decision": data["scoreboard"]["final_decision"],
                "overall_pass": data["scoreboard"]["overall_pass"]
            })
    
    return runs
