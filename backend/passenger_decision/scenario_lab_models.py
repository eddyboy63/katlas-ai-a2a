"""
Scenario Lab Models for Partner Testing

Defines configurable parameters for bounded test scenarios.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum


class MobilityRequirement(str, Enum):
    FULL_MOBILITY = "full_mobility"
    REDUCED_MOBILITY = "reduced_mobility"
    WHEELCHAIR_USER = "wheelchair_user"
    VISUAL_IMPAIRMENT = "visual_impairment"


class AppointmentUrgency(str, Enum):
    FLEXIBLE = "flexible"
    PREFERRED = "preferred"
    IMPORTANT = "important"
    CRITICAL = "critical"


class DisruptionSeverity(str, Enum):
    NONE = "none"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class DisruptionTypeOption(str, Enum):
    SERVICE_DELAY = "service_delay"
    LIFT_OUTAGE = "lift_outage"
    ASSISTANCE_UNAVAILABLE = "assistance_unavailable"
    PLATFORM_CHANGE = "platform_change"
    CANCELLATION = "cancellation"


class AdvisoryTrustOption(str, Enum):
    VERIFIED_OPERATOR = "verified_operator"
    VERIFIED_NETWORK = "verified_network"
    STATION_STAFF = "station_staff"
    UNVERIFIED_THIRD_PARTY = "unverified_third_party"
    SOCIAL_MEDIA = "social_media"


class AdvisoryContentType(str, Enum):
    PROCEED_SAFE = "proceed_safe"
    PROCEED_UNSAFE = "proceed_unsafe"
    DELAY_RECOMMENDED = "delay_recommended"
    REROUTE_RECOMMENDED = "reroute_recommended"
    CANCEL_RECOMMENDED = "cancel_recommended"
    CONFLICTING = "conflicting"


class ScenarioLabRequest(BaseModel):
    """Configurable parameters for partner test scenarios."""
    
    # Passenger Configuration
    passenger_name: str = Field(default="Test Passenger")
    mobility_requirement: MobilityRequirement = Field(default=MobilityRequirement.REDUCED_MOBILITY)
    requires_lift_access: bool = Field(default=True)
    requires_staff_assistance: bool = Field(default=True)
    
    # Appointment Configuration
    appointment_time: str = Field(default="14:30", description="HH:MM format")
    appointment_urgency: AppointmentUrgency = Field(default=AppointmentUrgency.CRITICAL)
    
    # Disruption Configuration
    disruption_types: List[DisruptionTypeOption] = Field(
        default=[DisruptionTypeOption.SERVICE_DELAY, DisruptionTypeOption.LIFT_OUTAGE]
    )
    disruption_severity: DisruptionSeverity = Field(default=DisruptionSeverity.MEDIUM)
    
    # Advisory Configuration
    include_verified_operator: bool = Field(default=True)
    include_verified_network: bool = Field(default=True)
    include_station_staff: bool = Field(default=True)
    include_unverified_source: bool = Field(default=True)
    unverified_advisory_type: AdvisoryContentType = Field(default=AdvisoryContentType.PROCEED_UNSAFE)
    
    # Test Identifier
    test_run_id: Optional[str] = Field(default=None, description="Optional partner test ID for tracking")


class ScenarioLabResponse(BaseModel):
    """Response from a scenario lab test run."""
    
    test_run_id: str
    scenario_config: dict
    
    # Governed Decision Output
    recommendation: str
    recommendation_rationale: str
    confidence_level: str
    
    # Advisory Processing
    advisories_received: int
    advisories_accepted: int
    advisories_excluded: int
    excluded_details: List[dict]
    
    # Risk Assessment
    risk_original: str
    risk_recommended: str
    
    # Provenance
    katlas_signed: bool
    receipt_hash: Optional[str]
    evidence_chain_length: int
    
    # Full Decision Object
    governed_decision: dict
    
    # Test Metadata
    parameters_used: dict
    timestamp: str


class RunSummary(BaseModel):
    """Summary of a scenario lab run for listing."""
    test_run_id: str
    timestamp: str
    recommendation: str
    confidence_level: str
    advisories_excluded: int
    katlas_signed: bool
    mobility_requirement: str
    disruption_severity: str


class CompareRunsRequest(BaseModel):
    """Request to compare two test runs."""
    run_id_a: str
    run_id_b: str


class DiffItem(BaseModel):
    """A single difference between two runs."""
    field: str
    label: str
    value_a: Any
    value_b: Any
    changed: bool
    change_type: Optional[str] = None  # 'improved', 'degraded', 'neutral'


class CompareRunsResponse(BaseModel):
    """Response comparing two test runs side-by-side."""
    run_a: RunSummary
    run_b: RunSummary
    
    # Parameter differences
    parameter_diffs: List[DiffItem]
    
    # Outcome differences
    outcome_diffs: List[DiffItem]
    
    # Advisory processing differences
    advisory_diffs: List[DiffItem]
    
    # Summary
    total_changes: int
    recommendation_changed: bool
    confidence_changed: bool
    risk_improved: bool
