"""
Advanced KATLAS Models — Role Wallet Assessments under CAR

Extends the base resilience models with role-wallet-level operational
outputs, management report options, and an extended evidence pack.
"""

from pydantic import BaseModel
from typing import List, Optional
from .models import ResilienceRole, ScenarioSeverity, GateOutcome


class WalletTrigger(BaseModel):
    trigger_id: str
    target_role: ResilienceRole
    target_actor: str
    trigger_source: str
    trigger_type: str
    mandate: str
    scope_constraint: str
    authority_basis: str
    data_provided: List[str]
    data_withheld: List[str]
    timestamp: str
    receipt_hash: str


class LocalAssessment(BaseModel):
    assessment_id: str
    role: ResilienceRole
    actor: str
    role_label: str
    trigger_ref: str
    local_check: str
    algorithm_summary: str
    findings: List[str]
    recommended_action: str
    resource_implication: str
    staffing_detail: str
    budget_implication: str
    estimated_cost: float
    risk_if_not_actioned: str
    receipt_hash: str
    signed: bool = True
    timestamp: str


class WalletHandoff(BaseModel):
    handoff_id: str
    from_role: ResilienceRole
    from_actor: str
    to_role: ResilienceRole
    to_actor: str
    purpose: str
    output_shared: List[str]
    output_withheld: List[str]
    disclosure_reason: str
    receipt_hash: str
    timestamp: str


class ManagementOption(BaseModel):
    option_id: str
    option_label: str
    option_letter: str
    description: str
    direct_cost: float
    direct_cost_label: str
    staffing_implication: str
    capacity_requirement: str
    projected_benefit: str
    avoided_risk: str
    approval_role_required: ResilienceRole
    approval_actor: str
    recommended: bool = False


class ManagementReport(BaseModel):
    report_id: str
    scenario_name: str
    generated_from: str
    options: List[ManagementOption]
    total_roles_contributing: int
    total_signed_outputs: int
    consolidated_cost_range: str
    recommendation_summary: str
    receipt_hash: str
    timestamp: str


class AdvancedEvidenceEntry(BaseModel):
    entry_id: str
    stage: str
    timestamp: str
    actor: str
    actor_role: ResilienceRole
    action: str
    detail: str
    data_involved: List[str]
    data_withheld: List[str]
    authority_basis: str
    receipt_hash: str


class AdvancedEvidencePack(BaseModel):
    pack_id: str
    scenario_name: str
    mode: str
    generated_at: str
    entries: List[AdvancedEvidenceEntry]
    total_triggers: int
    total_assessments: int
    total_handoffs: int
    management_options: int
    roles_involved: List[str]
    summary: str


class AdvancedDemoState(BaseModel):
    scenario_name: str
    scenario_severity: str
    stressor_summary: List[str]
    triggers: List[WalletTrigger]
    assessments: List[LocalAssessment]
    handoffs: List[WalletHandoff]
    management_report: ManagementReport
    evidence_pack: AdvancedEvidencePack
