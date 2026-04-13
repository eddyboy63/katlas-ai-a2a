"""
Governed Change Management Models

Models for demonstrating KATLAS governance over operational artefact changes
such as API definitions, JSON schemas, prompts, and policy files.
"""

from datetime import datetime, timezone
from typing import List, Optional
from enum import Enum
from pydantic import BaseModel, Field


class ArtefactType(str, Enum):
    """Types of governed operational artefacts."""
    PROMPT_TEMPLATE = "prompt_template"
    JSON_SCHEMA = "json_schema"
    API_DEFINITION = "api_definition"
    POLICY_FILE = "policy_file"
    ROUTING_RULE = "routing_rule"
    CONNECTOR_CONFIG = "connector_config"


class ChangeOutcome(str, Enum):
    """Possible outcomes for a governed change."""
    APPROVED = "approved"
    DENIED = "denied"
    QUARANTINED = "quarantined"
    ESCALATED = "escalated"


class RiskLevel(str, Enum):
    """Risk assessment levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class PolicyViolation(BaseModel):
    """A policy violation detected in a proposed change."""
    policy_id: str
    policy_name: str
    severity: RiskLevel
    description: str
    affected_line: Optional[int] = None
    remediation_hint: Optional[str] = None


class PolicyCheck(BaseModel):
    """Result of a policy check against a proposed change."""
    policy_id: str
    policy_name: str
    status: str  # "passed", "failed", "warning"
    description: str
    details: Optional[str] = None


class ChangeProposer(BaseModel):
    """Who proposed the change and their authority."""
    name: str
    role: str
    team: str
    authority_level: str  # "developer", "lead", "architect", "admin"
    verified: bool = True


class ReviewStep(BaseModel):
    """A step in the review path."""
    step_number: int
    action: str
    actor: str
    actor_role: str
    timestamp: str
    outcome: str
    notes: Optional[str] = None


class ArtefactChange(BaseModel):
    """A proposed change to an operational artefact."""
    change_id: str
    artefact_type: ArtefactType
    artefact_name: str
    artefact_path: str
    description: str
    before_content: str
    after_content: str
    diff_summary: str
    proposed_at: str
    proposer: ChangeProposer
    justification: str
    downstream_impact: List[str] = Field(default_factory=list)


class GovernedChangeReview(BaseModel):
    """The governance review of a proposed change."""
    review_id: str
    change: ArtefactChange
    risk_assessment: RiskLevel
    risk_rationale: str
    policy_checks: List[PolicyCheck]
    violations: List[PolicyViolation]
    review_path: List[ReviewStep]
    outcome: ChangeOutcome
    outcome_rationale: str
    authority_basis: str
    evidence_retained: List[str]
    receipt_hash: Optional[str] = None


class ChangeReceipt(BaseModel):
    """Compact receipt for a governed change decision."""
    receipt_id: str
    change_id: str
    artefact_name: str
    proposer: str
    proposer_role: str
    proposed_at: str
    policy_applied: str
    outcome: ChangeOutcome
    outcome_reason: str
    reviewed_by: str
    decided_at: str
    evidence_hash: str
    receipt_hash: str


class ChangeManagementDemoState(BaseModel):
    """State for the change management demonstrator."""
    headline_scenario: GovernedChangeReview
    secondary_scenario: GovernedChangeReview
    headline_receipt: ChangeReceipt
    secondary_receipt: ChangeReceipt
