"""
Resilience Scenario Models

Models for the UK local authority compound-incident preparedness demo.
Follows the same CAR (Custody, Authority, Receipts) governance pattern
used across the KATLAS demonstrator suite.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum


# ==================== ENUMS ====================

class ScenarioSeverity(str, Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


class StressorType(str, Enum):
    HEATWAVE = "heatwave"
    TRANSPORT_DISRUPTION = "transport_disruption"
    POWER_OUTAGE = "power_outage"
    FLOODING = "flooding"
    PUBLIC_EVENT = "public_event"
    SUPPLY_CHAIN = "supply_chain"


class ResilienceRole(str, Enum):
    RESILIENCE_OFFICER = "resilience_officer"
    SOCIAL_CARE_LEAD = "social_care_lead"
    TRANSPORT_COORDINATOR = "transport_coordinator"
    COMMUNITY_PARTNER = "community_partner"
    PUBLIC_HEALTH_OVERSIGHT = "public_health_oversight"
    SYSTEM = "system"


class ActionStatus(str, Enum):
    PENDING_AUTHORISATION = "pending_authorisation"
    AUTHORISED = "authorised"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    BLOCKED = "blocked"
    ESCALATED = "escalated"


class GateOutcome(str, Enum):
    PERMITTED = "permitted"
    DENIED = "denied"
    ESCALATED = "escalated"
    CONDITIONALLY_PERMITTED = "conditionally_permitted"


# ==================== SCENARIO LAYER MODELS ====================

class Stressor(BaseModel):
    stressor_id: str
    stressor_type: StressorType
    label: str
    severity: ScenarioSeverity
    description: str
    affected_zones: List[str]
    onset_hours: int
    duration_hours: int
    peak_hour: int


class PressureZone(BaseModel):
    zone_id: str
    zone_name: str
    zone_type: str
    risk_level: ScenarioSeverity
    stressors_active: List[str]
    affected_population: int
    vulnerable_count: int
    key_facilities: List[str]
    pressure_factors: List[str]
    priority_actions: List[str]


class ServicePressure(BaseModel):
    service_name: str
    normal_capacity: int
    projected_demand: int
    capacity_ratio: float
    status: str
    risk_factors: List[str]


class CompareRunResult(BaseModel):
    run_id: str
    run_label: str
    description: str
    total_affected: int
    high_risk_zones: int
    service_gaps: int
    estimated_response_hours: float
    key_difference: str


class ScenarioConfig(BaseModel):
    scenario_id: str
    scenario_name: str
    scenario_type: str
    geography: str
    region_detail: str
    time_horizon_hours: int
    severity: ScenarioSeverity
    stressors: List[Stressor]
    created_at: str


class ScenarioInsight(BaseModel):
    scenario_id: str
    pressure_zones: List[PressureZone]
    service_pressures: List[ServicePressure]
    compare_runs: List[CompareRunResult]
    total_population_affected: int
    vulnerable_population: int
    headline_risk: str
    recommended_actions: List[str]


# ==================== GOVERNANCE LAYER MODELS ====================

class GovernanceGate(BaseModel):
    gate_id: str
    gate_number: int
    timestamp: str
    requesting_role: ResilienceRole
    requesting_actor: str
    action_requested: str
    authority_checked: str
    purpose_declared: str
    scope_constraint: str
    information_requested: List[str]
    information_permitted: List[str]
    information_withheld: List[str]
    disclosure_reason: str
    outcome: GateOutcome
    outcome_reason: str
    receipt_hash: str
    katlas_node_verified: bool = True


class RoleAccessGrant(BaseModel):
    actor_name: str
    actor_role: ResilienceRole
    role_label: str
    can_see: List[str] = Field(default_factory=list)
    cannot_see: List[str] = Field(default_factory=list)
    can_initiate: List[str] = Field(default_factory=list)
    cannot_initiate: List[str] = Field(default_factory=list)
    purpose: str
    authority_basis: str


class GovernedHandoff(BaseModel):
    handoff_id: str
    from_actor: str
    from_role: ResilienceRole
    to_actor: str
    to_role: ResilienceRole
    purpose: str
    data_shared: List[str]
    data_withheld: List[str]
    bounded_disclosure_note: str
    acknowledged: bool = False
    acknowledged_at: Optional[str] = None
    receipt_hash: str


# ==================== EXPERIENCE LAYER MODELS ====================

class ActionItem(BaseModel):
    action_id: str
    title: str
    description: str
    initiated_by: str
    initiated_by_role: ResilienceRole
    assigned_to: str
    assigned_to_role: ResilienceRole
    status: ActionStatus
    priority: ScenarioSeverity
    governance_gate_ref: Optional[str] = None
    requires_handoff: bool = False
    timestamp: str


class TimelineEntry(BaseModel):
    entry_id: str
    timestamp: str
    actor: str
    actor_role: ResilienceRole
    action: str
    detail: str
    governance_note: Optional[str] = None
    receipt_ref: Optional[str] = None


class EvidenceEntry(BaseModel):
    entry_id: str
    timestamp: str
    action: str
    actor: str
    actor_role: ResilienceRole
    data_involved: List[str]
    data_withheld: List[str]
    purpose: str
    outcome: str
    authority_basis: str
    receipt_hash: str


class EvidencePack(BaseModel):
    pack_id: str
    scenario_id: str
    scenario_name: str
    generated_at: str
    entries: List[EvidenceEntry]
    total_governance_gates: int
    total_handoffs: int
    total_actions: int
    roles_involved: List[str]
    summary: str


# ==================== COMPLETE DEMO STATE ====================

class ResilienceDemoState(BaseModel):
    scenario: ScenarioConfig
    insight: ScenarioInsight
    governance_gates: List[GovernanceGate]
    role_access_grants: List[RoleAccessGrant]
    handoffs: List[GovernedHandoff]
    actions: List[ActionItem]
    timeline: List[TimelineEntry]
    evidence_pack: EvidencePack
