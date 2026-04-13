"""
Assisted Travel Advisor - Disruption Scenario

A headline demonstration showing how Katlas-governed decisions protect
vulnerable passengers during service disruptions by:
- Excluding unverified/unsafe advisories
- Preserving trusted operational inputs
- Recommending safe alternatives with attributable evidence
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum


class PassengerMobilityProfile(str, Enum):
    FULL = "full_mobility"
    REDUCED = "reduced_mobility"
    WHEELCHAIR = "wheelchair_user"
    VISUAL_IMPAIRMENT = "visual_impairment"
    COGNITIVE = "cognitive_support"


class AdvisoryTrustLevel(str, Enum):
    VERIFIED_OPERATOR = "verified_operator"
    VERIFIED_NETWORK = "verified_network"
    STATION_STAFF = "station_staff"
    UNVERIFIED_THIRD_PARTY = "unverified_third_party"
    SOCIAL_MEDIA = "social_media"


class DisruptionType(str, Enum):
    SERVICE_DELAY = "service_delay"
    LIFT_OUTAGE = "lift_outage"
    ASSISTANCE_UNAVAILABLE = "assistance_unavailable"
    PLATFORM_CHANGE = "platform_change"
    CANCELLATION = "cancellation"
    STATION_CLOSURE = "station_closure"


class PassengerProfile(BaseModel):
    """Profile of a passenger requiring assisted travel."""
    passenger_id: str
    name: str
    mobility_profile: PassengerMobilityProfile
    requires_assistance: bool = True
    requires_lift_access: bool = False
    requires_level_boarding: bool = False
    assistance_booked: bool = False
    appointment_critical: bool = False
    appointment_time: Optional[str] = None
    contact_preference: str = "app_notification"


class DisruptionEvent(BaseModel):
    """A single disruption affecting the journey."""
    disruption_id: str
    type: DisruptionType
    location: str
    description: str
    severity: str  # low, medium, high, critical
    source: AdvisoryTrustLevel
    source_name: str
    verified: bool
    timestamp: str
    affects_accessibility: bool
    expected_resolution: Optional[str] = None


class Advisory(BaseModel):
    """An advisory or recommendation from any source."""
    advisory_id: str
    source: AdvisoryTrustLevel
    source_name: str
    content: str
    recommendation: str  # proceed, delay, reroute, cancel
    verified: bool
    verification_method: Optional[str] = None
    timestamp: str
    risk_to_passenger: str  # none, low, medium, high
    evidence_hash: Optional[str] = None


class GovernedDecision(BaseModel):
    """The Katlas-governed decision output."""
    decision_id: str
    timestamp: str
    
    # Passenger context
    passenger_profile: PassengerProfile
    original_journey: Dict[str, Any]
    
    # Disruption context
    active_disruptions: List[DisruptionEvent]
    
    # Advisory processing
    advisories_received: List[Advisory]
    advisories_accepted: List[str]  # advisory_ids
    advisories_excluded: List[Dict[str, str]]  # {advisory_id, reason}
    
    # Decision
    recommendation: str  # proceed, delay, reroute, cancel
    recommendation_rationale: str
    alternative_journey: Optional[Dict[str, Any]] = None
    
    # Risk assessment
    risk_if_original: str
    risk_if_recommended: str
    risk_reduction: str
    
    # Katlas provenance
    katlas_signed: bool
    katlas_receipt: Optional[Dict[str, Any]] = None
    evidence_chain: List[Dict[str, Any]]
    
    # Human-readable summary
    passenger_summary: str
    operator_summary: str


class DisruptionScenarioRequest(BaseModel):
    """Request to run a disruption scenario."""
    scenario_id: str = "assisted_travel_disruption"
    passenger_name: str = "Mrs. Eleanor Thompson"


class DisruptionScenarioResponse(BaseModel):
    """Response from running a disruption scenario."""
    scenario_id: str
    scenario_title: str
    governed_decision: GovernedDecision
    business_value: Dict[str, str]
    evidence_pack_available: bool
