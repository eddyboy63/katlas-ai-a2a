"""
Governed Change Management Service

Creates demonstration scenarios showing KATLAS governance
applied to operational artefact changes.
"""

import uuid
import hashlib
from datetime import datetime, timezone
from typing import Dict, Any

from .change_models import (
    ArtefactType,
    ChangeOutcome,
    RiskLevel,
    PolicyViolation,
    PolicyCheck,
    ChangeProposer,
    ReviewStep,
    ArtefactChange,
    GovernedChangeReview,
    ChangeReceipt,
    ChangeManagementDemoState
)


class ChangeManagementService:
    """Service for governed change management demonstrations."""
    
    def __init__(self):
        self.demo_states: Dict[str, ChangeManagementDemoState] = {}
    
    def _generate_hash(self, content: str) -> str:
        """Generate a hash for evidence/receipt purposes."""
        return hashlib.sha256(content.encode()).hexdigest()[:16].upper()
    
    def _create_headline_scenario(self, timestamp: str) -> GovernedChangeReview:
        """
        Create the headline scenario: A developer proposes a schema change
        that would allow unverified content into a governed workflow.
        The change is quarantined.
        """
        change_id = f"CHG-{uuid.uuid4().hex[:8].upper()}"
        
        # The problematic change - relaxes validation
        before_content = '''{
  "type": "object",
  "required": ["source", "content", "verification"],
  "properties": {
    "source": {
      "type": "string",
      "enum": ["verified_operator", "verified_network", "station_staff"]
    },
    "content": {
      "type": "string",
      "maxLength": 500
    },
    "verification": {
      "type": "object",
      "required": ["verified_at", "verified_by", "signature"],
      "properties": {
        "verified_at": { "type": "string", "format": "date-time" },
        "verified_by": { "type": "string" },
        "signature": { "type": "string", "minLength": 64 }
      }
    }
  }
}'''

        after_content = '''{
  "type": "object",
  "required": ["source", "content"],
  "properties": {
    "source": {
      "type": "string"
    },
    "content": {
      "type": "string"
    },
    "verification": {
      "type": "object",
      "properties": {
        "verified_at": { "type": "string" },
        "verified_by": { "type": "string" },
        "signature": { "type": "string" }
      }
    }
  }
}'''

        change = ArtefactChange(
            change_id=change_id,
            artefact_type=ArtefactType.JSON_SCHEMA,
            artefact_name="advisory-input-schema.json",
            artefact_path="/schemas/passenger-decision/advisory-input-schema.json",
            description="Simplify advisory input validation to improve processing speed",
            before_content=before_content,
            after_content=after_content,
            diff_summary="Removes required verification block, allows any source type, removes signature validation",
            proposed_at=timestamp,
            proposer=ChangeProposer(
                name="Alex Chen",
                role="Backend Developer",
                team="Platform Performance",
                authority_level="developer",
                verified=True
            ),
            justification="Current schema validation adds 150ms latency per advisory. Removing strict validation will improve response times for the assisted travel advisor.",
            downstream_impact=[
                "Passenger Decision Advisor",
                "Assisted Travel Workflow",
                "Advisory Provenance Tracking"
            ]
        )
        
        policy_checks = [
            PolicyCheck(
                policy_id="POL-001",
                policy_name="Source Verification Required",
                status="failed",
                description="All advisory inputs must have verified source attribution",
                details="Change removes required 'verification' block from schema"
            ),
            PolicyCheck(
                policy_id="POL-002",
                policy_name="Signature Validation",
                status="failed",
                description="Advisory signatures must meet minimum cryptographic requirements",
                details="Change removes signature minLength constraint (was 64 chars)"
            ),
            PolicyCheck(
                policy_id="POL-003",
                policy_name="Enumerated Sources Only",
                status="failed",
                description="Advisory sources must be from approved enumerated list",
                details="Change allows arbitrary source strings instead of verified operators"
            ),
            PolicyCheck(
                policy_id="POL-004",
                policy_name="Content Length Limits",
                status="warning",
                description="Advisory content should have reasonable length limits",
                details="Change removes maxLength constraint on content field"
            ),
            PolicyCheck(
                policy_id="POL-005",
                policy_name="Change Authority Check",
                status="passed",
                description="Proposer has authority to submit schema changes",
                details="Developer role can propose changes (requires review)"
            )
        ]
        
        violations = [
            PolicyViolation(
                policy_id="POL-001",
                policy_name="Source Verification Required",
                severity=RiskLevel.CRITICAL,
                description="Removing verification requirements would allow unverified advisories to influence passenger safety decisions",
                affected_line=3,
                remediation_hint="Keep 'verification' in required fields; optimise validation logic instead of removing it"
            ),
            PolicyViolation(
                policy_id="POL-003",
                policy_name="Enumerated Sources Only",
                severity=RiskLevel.HIGH,
                description="Allowing arbitrary sources could permit unvetted third-party advisories into the decision pipeline",
                affected_line=7,
                remediation_hint="Retain source enum; add new verified sources through proper onboarding"
            )
        ]
        
        review_path = [
            ReviewStep(
                step_number=1,
                action="Change Submitted",
                actor="Alex Chen",
                actor_role="Backend Developer",
                timestamp=timestamp,
                outcome="Submitted",
                notes="Proposed for performance improvement"
            ),
            ReviewStep(
                step_number=2,
                action="Automated Policy Scan",
                actor="KATLAS Policy Engine",
                actor_role="Governance System",
                timestamp=timestamp,
                outcome="Violations Detected",
                notes="3 policy failures, 1 warning detected"
            ),
            ReviewStep(
                step_number=3,
                action="Risk Assessment",
                actor="KATLAS Risk Evaluator",
                actor_role="Governance System",
                timestamp=timestamp,
                outcome="Critical Risk",
                notes="Change affects passenger safety decision pipeline"
            ),
            ReviewStep(
                step_number=4,
                action="Quarantine Decision",
                actor="KATLAS Governance Gate",
                actor_role="Governance System",
                timestamp=timestamp,
                outcome="Quarantined",
                notes="Change cannot proceed without architecture review"
            ),
            ReviewStep(
                step_number=5,
                action="Escalation Notification",
                actor="System",
                actor_role="Notification Service",
                timestamp=timestamp,
                outcome="Escalated",
                notes="Notified: Platform Architecture Team, Security Review Board"
            )
        ]
        
        evidence_content = f"{change_id}|{change.artefact_name}|{change.proposer.name}|QUARANTINED|{timestamp}"
        
        return GovernedChangeReview(
            review_id=f"REV-{uuid.uuid4().hex[:8].upper()}",
            change=change,
            risk_assessment=RiskLevel.CRITICAL,
            risk_rationale="This change would remove mandatory verification from advisory inputs, potentially allowing unverified or malicious advisories to influence safety-critical passenger decisions. The performance benefit does not justify the governance and safety risk.",
            policy_checks=policy_checks,
            violations=violations,
            review_path=review_path,
            outcome=ChangeOutcome.QUARANTINED,
            outcome_rationale="Change quarantined pending architecture review. The proposed modification would bypass source verification controls that protect downstream governed workflows from unverified inputs.",
            authority_basis="KATLAS Governance Policy: Changes affecting safety-critical decision inputs require architecture sign-off",
            evidence_retained=[
                "Original schema content",
                "Proposed schema content",
                "Policy scan results",
                "Risk assessment report",
                "Proposer identity and authority level",
                "Downstream impact analysis"
            ],
            receipt_hash=self._generate_hash(evidence_content)
        )
    
    def _create_secondary_scenario(self, timestamp: str) -> GovernedChangeReview:
        """
        Create secondary scenario: A low-risk documentation/config change
        is approved correctly, showing proportionate governance.
        """
        change_id = f"CHG-{uuid.uuid4().hex[:8].upper()}"
        
        before_content = '''{
  "api_version": "2.1.0",
  "title": "Passenger Advisory Service",
  "description": "Provides travel advisories for assisted passengers",
  "contact": {
    "name": "Platform Team",
    "email": "platform@example.com"
  },
  "documentation_url": "https://docs.internal/passenger-advisory"
}'''

        after_content = '''{
  "api_version": "2.1.0",
  "title": "Passenger Advisory Service",
  "description": "Provides verified travel advisories for assisted passengers with accessibility requirements",
  "contact": {
    "name": "Passenger Experience Platform Team",
    "email": "passenger-platform@example.com"
  },
  "documentation_url": "https://docs.internal/passenger-advisory",
  "support_url": "https://support.internal/passenger-advisory"
}'''

        change = ArtefactChange(
            change_id=change_id,
            artefact_type=ArtefactType.API_DEFINITION,
            artefact_name="passenger-advisory-api.json",
            artefact_path="/api/definitions/passenger-advisory-api.json",
            description="Update API metadata with clearer description and support contact",
            before_content=before_content,
            after_content=after_content,
            diff_summary="Updates description text, team name, email, adds support URL",
            proposed_at=timestamp,
            proposer=ChangeProposer(
                name="Sarah Mitchell",
                role="Technical Writer",
                team="Developer Experience",
                authority_level="developer",
                verified=True
            ),
            justification="Improving API documentation clarity for partner onboarding. Adding support URL for faster issue resolution.",
            downstream_impact=["API Documentation Portal"]
        )
        
        policy_checks = [
            PolicyCheck(
                policy_id="POL-006",
                policy_name="Metadata Change Review",
                status="passed",
                description="Documentation and metadata changes require standard review",
                details="Change affects only descriptive metadata, no functional impact"
            ),
            PolicyCheck(
                policy_id="POL-007",
                policy_name="Contact Information Valid",
                status="passed",
                description="Contact information must use approved domains",
                details="Email domain @example.com is in approved list"
            ),
            PolicyCheck(
                policy_id="POL-008",
                policy_name="URL Security Check",
                status="passed",
                description="External URLs must use HTTPS and approved domains",
                details="All URLs use HTTPS and internal domains"
            ),
            PolicyCheck(
                policy_id="POL-005",
                policy_name="Change Authority Check",
                status="passed",
                description="Proposer has authority to submit metadata changes",
                details="Technical Writer role has documentation change authority"
            )
        ]
        
        review_path = [
            ReviewStep(
                step_number=1,
                action="Change Submitted",
                actor="Sarah Mitchell",
                actor_role="Technical Writer",
                timestamp=timestamp,
                outcome="Submitted",
                notes="Documentation improvement for partner clarity"
            ),
            ReviewStep(
                step_number=2,
                action="Automated Policy Scan",
                actor="KATLAS Policy Engine",
                actor_role="Governance System",
                timestamp=timestamp,
                outcome="All Checks Passed",
                notes="4 policies evaluated, 0 violations"
            ),
            ReviewStep(
                step_number=3,
                action="Risk Assessment",
                actor="KATLAS Risk Evaluator",
                actor_role="Governance System",
                timestamp=timestamp,
                outcome="Low Risk",
                notes="Metadata-only change, no functional or security impact"
            ),
            ReviewStep(
                step_number=4,
                action="Auto-Approval",
                actor="KATLAS Governance Gate",
                actor_role="Governance System",
                timestamp=timestamp,
                outcome="Approved",
                notes="Low-risk metadata changes eligible for auto-approval"
            )
        ]
        
        evidence_content = f"{change_id}|{change.artefact_name}|{change.proposer.name}|APPROVED|{timestamp}"
        
        return GovernedChangeReview(
            review_id=f"REV-{uuid.uuid4().hex[:8].upper()}",
            change=change,
            risk_assessment=RiskLevel.LOW,
            risk_rationale="This change updates only descriptive metadata and contact information. It has no impact on API functionality, security controls, or downstream governed workflows.",
            policy_checks=policy_checks,
            violations=[],
            review_path=review_path,
            outcome=ChangeOutcome.APPROVED,
            outcome_rationale="Change approved via automated governance. Low-risk metadata improvements that pass all policy checks are eligible for streamlined approval.",
            authority_basis="KATLAS Governance Policy: Metadata-only changes with no functional impact may be auto-approved when all policies pass",
            evidence_retained=[
                "Original metadata content",
                "Proposed metadata content",
                "Policy scan results",
                "Risk assessment classification",
                "Proposer identity verification"
            ],
            receipt_hash=self._generate_hash(evidence_content)
        )
    
    def _create_receipt(self, review: GovernedChangeReview, timestamp: str) -> ChangeReceipt:
        """Create a compact receipt for a governance decision."""
        receipt_content = f"{review.change.change_id}|{review.outcome}|{timestamp}"
        
        # Determine policy applied summary
        if review.violations:
            policy_applied = f"{len(review.violations)} violation(s) found: {review.violations[0].policy_name}"
        else:
            policy_applied = f"{len(review.policy_checks)} policies passed"
        
        # Determine reviewer
        final_step = review.review_path[-1] if review.review_path else None
        reviewed_by = final_step.actor if final_step else "System"
        
        return ChangeReceipt(
            receipt_id=f"RCT-{uuid.uuid4().hex[:8].upper()}",
            change_id=review.change.change_id,
            artefact_name=review.change.artefact_name,
            proposer=review.change.proposer.name,
            proposer_role=review.change.proposer.role,
            proposed_at=review.change.proposed_at,
            policy_applied=policy_applied,
            outcome=review.outcome,
            outcome_reason=review.outcome_rationale[:200] + "..." if len(review.outcome_rationale) > 200 else review.outcome_rationale,
            reviewed_by=reviewed_by,
            decided_at=timestamp,
            evidence_hash=self._generate_hash(f"{review.change.before_content}{review.change.after_content}"),
            receipt_hash=review.receipt_hash or self._generate_hash(receipt_content)
        )
    
    def create_demo(self) -> ChangeManagementDemoState:
        """Create the complete change management demo state."""
        timestamp = datetime.now(timezone.utc).isoformat()
        
        headline = self._create_headline_scenario(timestamp)
        secondary = self._create_secondary_scenario(timestamp)
        
        return ChangeManagementDemoState(
            headline_scenario=headline,
            secondary_scenario=secondary,
            headline_receipt=self._create_receipt(headline, timestamp),
            secondary_receipt=self._create_receipt(secondary, timestamp)
        )


# Singleton service instance
change_management_service = ChangeManagementService()
