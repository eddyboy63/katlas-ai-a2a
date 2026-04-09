"""
Unified Governance Models for KATLAS Demonstrators

These models support both Assisted Travel and Assisted Patient workflows
using the same underlying governance pattern: Custody, Authority, Receipts.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum
from datetime import datetime


class WorkflowDomain(str, Enum):
    """Domain identifier for governance workflows."""
    ASSISTED_TRAVEL = "assisted_travel"
    ASSISTED_PATIENT = "assisted_patient"
    CPS_BRIEF_ALLOCATION = "cps_brief_allocation"


class ActorRole(str, Enum):
    """Roles that can participate in governed workflows."""
    # Travel roles
    PASSENGER = "passenger"
    STATION_STAFF = "station_staff"
    TRAIN_OPERATOR = "train_operator"
    ASSISTANCE_COORDINATOR = "assistance_coordinator"
    
    # Patient roles
    PATIENT = "patient"
    GP = "general_practitioner"
    SPECIALIST = "specialist"
    CARE_COORDINATOR = "care_coordinator"
    NURSE = "nurse"
    
    # CPS / Legal roles
    CPS_CASE_OFFICER = "cps_case_officer"
    CPS_REVIEWING_MANAGER = "cps_reviewing_manager"
    CPS_CREDENTIALS_REVIEWER = "cps_credentials_reviewer"
    PANEL_VALIDATION_OFFICER = "panel_validation_officer"
    ALLOCATION_OFFICER = "allocation_officer"
    QUALIFIED_ADVOCATE = "qualified_advocate"
    
    # Common roles
    SYSTEM = "system"
    REVIEWER = "reviewer"


class GovernanceGateType(str, Enum):
    """Types of governance gates in workflows."""
    # Common gates
    IDENTITY_VERIFICATION = "identity_verification"
    AUTHORITY_CHECK = "authority_check"
    CONSENT_CHECK = "consent_check"
    DISCLOSURE_GATE = "disclosure_gate"
    HANDOFF_CONFIRMATION = "handoff_confirmation"
    EXCEPTION_ESCALATION = "exception_escalation"
    
    # Travel-specific
    JOURNEY_VALIDATION = "journey_validation"
    ASSISTANCE_REQUEST = "assistance_request"
    STATION_READINESS = "station_readiness"
    OPERATOR_CONFIRMATION = "operator_confirmation"
    
    # Patient-specific
    REFERRAL_ENTRY = "referral_entry"
    PATHWAY_ASSIGNMENT = "pathway_assignment"
    CLINICAL_REVIEW = "clinical_review"
    APPOINTMENT_READINESS = "appointment_readiness"
    DISCHARGE_HANDOFF = "discharge_handoff"
    
    # CPS-specific
    CREDENTIAL_SUBMISSION = "credential_submission"
    ELIGIBILITY_VERIFICATION = "eligibility_verification"
    SCOPE_APPROVAL = "scope_approval"
    BRIEF_PREPARATION = "brief_preparation"
    BRIEF_SHARING = "brief_sharing"
    ALLOCATION_UPDATE = "allocation_update"
    CONFLICT_REVIEW = "conflict_review"


class CustodyRecord(BaseModel):
    """Records who holds custody of specific data."""
    data_type: str
    custodian_role: ActorRole
    custodian_id: str
    purpose: str
    retained_locally: bool = True
    disclosure_reason: Optional[str] = None
    disclosed_to: Optional[str] = None


class AuthorityGrant(BaseModel):
    """Records authority to perform specific actions."""
    action: str
    granted_to_role: ActorRole
    granted_by: str
    purpose_constraint: str
    scope_constraint: str
    expires_at: Optional[str] = None
    revoked: bool = False


class GovernedHandoff(BaseModel):
    """Records a governed handoff between actors."""
    handoff_id: str
    from_actor: str
    from_role: ActorRole
    to_actor: str
    to_role: ActorRole
    purpose: str
    minimum_disclosure: List[str]
    excluded_from_disclosure: List[str]
    acknowledgment_required: bool
    acknowledged: bool = False
    acknowledged_at: Optional[str] = None
    receipt_hash: Optional[str] = None


class GovernanceStep(BaseModel):
    """A single step in the governance workflow."""
    step_id: str
    step_number: int
    gate_type: GovernanceGateType
    timestamp: str
    actor_role: ActorRole
    actor_id: str
    
    # What was checked
    authority_checked: str
    scope_verified: str
    
    # What was disclosed
    information_requested: List[str]
    information_disclosed: List[str]
    information_withheld: List[str]
    disclosure_reason: str
    
    # Outcome
    gate_passed: bool
    outcome: str
    exception_raised: bool = False
    exception_reason: Optional[str] = None
    
    # Receipt
    receipt_generated: bool
    receipt_hash: Optional[str] = None


class WorkflowState(BaseModel):
    """Current state of a governed workflow."""
    workflow_id: str
    domain: WorkflowDomain
    created_at: str
    updated_at: str
    
    # User identity (minimal)
    user_role: ActorRole
    user_reference: str  # Non-identifying reference
    
    # Current state
    current_step: str
    status: str
    next_expected_action: str
    
    # Governance trail
    custody_records: List[CustodyRecord]
    authority_grants: List[AuthorityGrant]
    governance_steps: List[GovernanceStep]
    handoffs: List[GovernedHandoff]
    
    # Summary for user
    user_visible_summary: str
    shared_with_summary: str


class UserMessage(BaseModel):
    """A message in the user chat interface."""
    message_id: str
    timestamp: str
    sender: str
    sender_role: ActorRole
    content: str
    is_user: bool
    is_system: bool = False
    governance_note: Optional[str] = None


class DocumentRecord(BaseModel):
    """Record of a document in the workflow."""
    document_id: str
    document_type: str
    title: str
    uploaded_by: ActorRole
    uploaded_at: str
    custody_holder: ActorRole
    shared_with: List[ActorRole]
    purpose: str
    summary: Optional[str] = None


# Travel-specific models

class SharingStatus(str, Enum):
    """Status of a data sharing request."""
    PENDING = "pending"
    SHARED = "shared"
    WITHHELD = "withheld"
    EXPIRED = "expired"


class JourneyProvenanceLevel(str, Enum):
    """Data provenance levels in journey wallet."""
    PASSENGER_PROVIDED = "passenger_provided"     # Passenger's own request, preferences
    OPERATOR_ISSUED = "operator_issued"           # Ticket, confirmation from operator
    STATION_CONFIRMED = "station_confirmed"       # Staff readiness, platform assignment
    CARER_LINKED = "carer_linked"                 # Trusted contact authorisation


class JourneyCredential(BaseModel):
    """A credential held in the passenger's journey wallet."""
    credential_id: str
    credential_type: str
    title: str
    issued_by: str
    issued_by_role: ActorRole
    issued_at: str
    provenance_level: JourneyProvenanceLevel
    custody_note: str  # "held in your wallet", "issued to your wallet", "source-linked"
    summary: str
    sharing_status: SharingStatus = SharingStatus.WITHHELD
    shared_with: List[str] = []


class ActorAccessGrant(BaseModel):
    """Records what a specific actor can and cannot see."""
    actor_name: str
    actor_role: ActorRole
    data_accessible: List[str] = Field(default_factory=list, serialization_alias="can_see")
    data_excluded: List[str] = Field(default_factory=list, serialization_alias="cannot_see")
    purpose: str
    granted_by: str  # "You" or specific authority
    
    # Ensure status field exists for frontend compatibility
    status: str = "active"


class DisruptionNotice(BaseModel):
    """Operational disruption requiring re-authorisation."""
    notice_id: str
    disruption_type: str
    description: str
    original_value: str
    revised_value: str
    issued_by: str
    issued_by_role: ActorRole
    issued_at: str
    requires_reauthorisation: bool = True


class JourneyReceiptEntry(BaseModel):
    """Entry in the journey receipt pack - human-readable."""
    action: str
    actor: str
    actor_role: ActorRole
    timestamp: str
    journey_episode_ref: str  # Human-readable episode reference
    data_involved: List[str]
    data_withheld: List[str]
    purpose: str
    outcome: str
    receipt_id: str  # Human-readable receipt ID


class JourneyDetails(BaseModel):
    """Journey details for travel workflow."""
    journey_id: str
    origin: str
    destination: str
    departure_time: str
    arrival_time: str
    revised_arrival_time: Optional[str] = None
    original_platform: str
    revised_platform: Optional[str] = None
    service_type: str
    ticket_reference: str
    assistance_required: List[str]
    accessibility_needs: List[str]


class AssistanceRequest(BaseModel):
    """Assistance request for travel workflow."""
    request_id: str
    request_type: str
    description: str
    station: str
    requested_at: str
    status: str
    assigned_to: Optional[str] = None
    confirmed_at: Optional[str] = None


# Essential Baggage models (Travel workflow branch)

class BaggageItemCriticality(str, Enum):
    """Criticality level for essential baggage items."""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class BaggageItemStatus(str, Enum):
    """Custody status for essential baggage items."""
    IN_PASSENGER_CUSTODY = "in_passenger_custody"
    ORIGIN_SUPPORT_CUSTODY = "origin_support_custody"
    HANDLER_CUSTODY = "handler_custody"
    DESTINATION_READY = "destination_ready"
    REUNITED = "reunited"
    DELAYED = "delayed"


class EssentialBaggageItem(BaseModel):
    """An essential baggage item requiring governed handoff."""
    item_id: str
    item_type: str
    title: str
    criticality: BaggageItemCriticality
    handling_requirements: List[str]
    authorised_handling_scope: str
    current_custodian: str
    current_custodian_role: ActorRole
    custody_location: str
    status: BaggageItemStatus
    route_path: str  # "standard" or "rerouted"
    next_handoff: Optional[str] = None
    passenger_notes: Optional[str] = None


class BaggageCustodyRecord(BaseModel):
    """Record of custody transfer for baggage item."""
    record_id: str
    item_id: str
    item_title: str
    custodian: str
    custodian_role: ActorRole
    custody_location: str
    timestamp: str
    status: BaggageItemStatus
    action: str


class BaggageReceiptEntry(BaseModel):
    """Receipt entry for baggage workflow."""
    action: str
    actor: str
    actor_role: ActorRole
    timestamp: str
    baggage_episode_ref: str
    items_involved: List[str]
    data_withheld: List[str]
    purpose: str
    outcome: str
    receipt_id: str


class BaggageActorAccess(BaseModel):
    """Records what each actor can see for baggage."""
    actor_name: str
    actor_role: ActorRole
    items_visible: List[str] = Field(default_factory=list)
    details_visible: List[str] = Field(default_factory=list, serialization_alias="can_see")
    details_excluded: List[str] = Field(default_factory=list, serialization_alias="cannot_see")
    purpose: str
    authority_basis: str


class BaggageDelayNotice(BaseModel):
    """Notice of baggage delay or exception."""
    notice_id: str
    affected_items: List[str]
    delay_type: str
    description: str
    original_eta: str
    revised_eta: str
    issued_by: str
    issued_by_role: ActorRole
    reroute_reason: Optional[str] = None


# Patient-specific models

class ProvenanceLevel(str, Enum):
    """Data provenance levels in patient wallet."""
    PATIENT_PROVIDED = "patient_provided"         # Self-reported symptoms, diary
    CLINICIAN_ISSUED = "clinician_issued"         # GP referral, prescriptions
    DIAGNOSTIC_SOURCE = "diagnostic_source"       # ECG, lab results
    SPECIALIST_REVIEWED = "specialist_reviewed"   # Post-consultation notes


class WalletCredential(BaseModel):
    """A credential held in the patient's wallet."""
    credential_id: str
    credential_type: str
    title: str
    issued_by: str
    issued_by_role: ActorRole
    issued_at: str
    provenance_level: ProvenanceLevel
    summary: str
    sharing_status: SharingStatus = SharingStatus.WITHHELD
    shared_with: List[str] = []
    can_share: bool = True


class DataRequest(BaseModel):
    """A request for data from the patient's wallet."""
    request_id: str
    requested_by: str
    requested_by_role: ActorRole
    requested_at: str
    data_requested: List[str]
    purpose: str
    urgency: str
    status: SharingStatus = SharingStatus.PENDING
    patient_response: Optional[str] = None
    responded_at: Optional[str] = None


class ReceiptPackEntry(BaseModel):
    """Entry in the human-readable receipt pack."""
    action: str
    actor: str
    actor_role: ActorRole
    timestamp: str
    data_involved: List[str]
    purpose: str
    outcome: str
    receipt_hash: str


class CarePathway(BaseModel):
    """Care pathway for patient workflow."""
    pathway_id: str
    pathway_type: str
    primary_condition: str
    referring_clinician: str
    referred_at: str
    current_stage: str
    expected_milestones: List[str]
    completed_milestones: List[str]


class Appointment(BaseModel):
    """Appointment record for patient workflow."""
    appointment_id: str
    appointment_type: str
    with_role: ActorRole
    scheduled_for: str
    location: str
    status: str
    purpose: str
    preparation_notes: Optional[str] = None


class ReferralRecord(BaseModel):
    """Referral record for patient workflow."""
    referral_id: str
    from_clinician: str
    from_role: ActorRole
    to_clinician: str
    to_role: ActorRole
    reason: str
    urgency: str
    sent_at: str
    acknowledged_at: Optional[str] = None
    minimum_disclosure: List[str]


# Response models for API

class TravelDemoState(BaseModel):
    """Complete state for travel demo - wallet-centric."""
    workflow: WorkflowState
    journey: JourneyDetails
    wallet_credentials: List[JourneyCredential]
    actor_access_grants: List[ActorAccessGrant]
    disruption_notice: Optional[DisruptionNotice] = None
    receipt_pack: List[JourneyReceiptEntry]
    assistance_requests: List[AssistanceRequest]
    messages: List[UserMessage]
    documents: List[DocumentRecord]
    # Essential Baggage branch
    baggage_items: List[EssentialBaggageItem] = []
    baggage_custody_chain: List[BaggageCustodyRecord] = []
    baggage_receipts: List[BaggageReceiptEntry] = []
    baggage_actor_access: List[BaggageActorAccess] = []
    baggage_delay_notice: Optional[BaggageDelayNotice] = None
    baggage_messages: List[UserMessage] = []


class PatientDemoState(BaseModel):
    """Complete state for patient demo - wallet-centric."""
    workflow: WorkflowState
    pathway: CarePathway
    wallet_credentials: List[WalletCredential]
    pending_requests: List[DataRequest]
    receipt_pack: List[ReceiptPackEntry]
    appointments: List[Appointment]
    referrals: List[ReferralRecord]
    messages: List[UserMessage]
    documents: List[DocumentRecord]



# CPS Brief & Allocation models

class BundleType(str, Enum):
    """Types of document bundles in CPS workflow."""
    ADVOCATE_CREDENTIALS = "advocate_credentials"
    BRIEF = "brief"
    CASE_INSTRUCTION = "case_instruction"
    ALLOCATION_UPDATE = "allocation_update"
    RECEIPTS = "receipts"


class CustodyLocation(str, Enum):
    """Custody location for CPS bundles."""
    HELD_BY_CPS = "held_by_cps"
    HELD_BY_ADVOCATE = "held_by_advocate"
    SHARED_SCOPED_ACCESS = "shared_under_scoped_access"
    CPS_INTERNAL_REVIEW = "restricted_to_cps_internal_review"


class ValidationStatus(str, Enum):
    """Status of advocate validation."""
    PENDING_REVIEW = "pending_review"
    ELIGIBILITY_VERIFIED = "eligibility_verified"
    SCOPE_APPROVED = "scope_approved"
    SCOPE_RESTRICTED = "scope_restricted"
    VALIDATION_EXPIRED = "validation_expired"


class CaseBundle(BaseModel):
    """A scoped document bundle in CPS workflow."""
    bundle_id: str
    bundle_type: BundleType
    title: str
    issuer: str
    issuer_role: ActorRole
    custody_location: CustodyLocation
    custody_holder: str
    authority_scope: str
    current_access: List[str]
    excluded_materials: List[str]
    purpose: str
    case_reference: str
    issued_at: str


class AdvocateProfile(BaseModel):
    """Advocate profile for validation."""
    advocate_id: str
    name: str
    role: str
    bar_registration: str
    chambers: str
    practice_areas: List[str]
    validation_status: ValidationStatus
    scope_restrictions: List[str]
    last_validated: str
    validated_by: str
    validated_by_role: ActorRole


class CPSActorAccessGrant(BaseModel):
    """Records what a specific actor can and cannot see in CPS workflow."""
    actor_name: str
    actor_role: ActorRole
    bundles_accessible: List[str] = Field(default_factory=list)
    bundles_excluded: List[str] = Field(default_factory=list)
    purpose: str
    authority_basis: str


class AllocationRecord(BaseModel):
    """Court allocation record."""
    allocation_id: str
    case_reference: str
    court_session: str
    assigned_advocate: str
    assigned_at: str
    assigned_by: str
    assigned_by_role: ActorRole
    status: str
    conflict_flags: List[str]
    notes: Optional[str] = None


class CPSReceiptEntry(BaseModel):
    """Receipt entry for CPS workflow - human-readable."""
    action: str
    actor: str
    actor_role: ActorRole
    timestamp: str
    case_reference: str
    case_episode_ref: str
    data_involved: List[str]
    data_withheld: List[str]
    purpose: str
    outcome: str
    receipt_id: str


class CPSDemoState(BaseModel):
    """Complete state for CPS Brief & Allocation demo."""
    case_reference: str
    case_title: str
    advocate_profile: AdvocateProfile
    bundles: List[CaseBundle]
    actor_access_grants: List[CPSActorAccessGrant]
    allocation_record: AllocationRecord
    receipt_pack: List[CPSReceiptEntry]
    messages: List[UserMessage]
    workflow: WorkflowState



# ==================== SHARE EVIDENCE PACK MODELS ====================

class ShareAudienceType(str, Enum):
    """Audience types for shared evidence packs with bounded disclosure."""
    PASSENGER = "passenger"  # Full visibility of own baggage
    INSURER_SUPPORT = "insurer_support"  # Claim-relevant info only
    OPERATIONS = "operations"  # Handling/logistics info only


class BaggageShareLink(BaseModel):
    """A time-limited share link for baggage evidence."""
    share_id: str
    created_at: str
    expires_at: str
    audience_type: ShareAudienceType
    is_expired: bool = False
    access_count: int = 0
    max_accesses: int = 10


class SharedBaggageItem(BaseModel):
    """Baggage item view for sharing - bounded by audience."""
    item_id: str
    title: str
    item_type: str
    status: str
    status_label: str
    was_rerouted: bool = False
    # Only included for passenger/insurer
    criticality: Optional[str] = None
    # Only included for operations
    handling_requirements: Optional[List[str]] = None


class SharedCustodyRecord(BaseModel):
    """Custody record for sharing - simplified."""
    step: int
    location: str
    custodian: str
    action: str
    timestamp: Optional[str] = None


class SharedEvidenceSummary(BaseModel):
    """Summary of evidence for sharing."""
    total_items: int
    items_delivered: int
    items_rerouted: int
    custody_transfers: int
    journey_reference: str
    evidence_generated: str


class SharedBaggageEvidencePack(BaseModel):
    """Audience-specific baggage evidence pack for sharing."""
    share_id: Optional[str] = None
    audience_type: ShareAudienceType
    audience_label: str
    generated_at: str
    expires_at: Optional[str] = None
    
    # Summary (always included)
    summary: SharedEvidenceSummary
    
    # Items (bounded by audience)
    items: List[SharedBaggageItem]
    
    # Custody chain (simplified)
    custody_chain: List[SharedCustodyRecord]
    
    # Disclosure notice
    disclosure_notice: str
    
    # What this audience can/cannot see
    visibility_note: str
