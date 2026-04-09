"""
Unified Governance Service for KATLAS Demonstrators

Provides the shared governance substrate that powers both
Assisted Travel and Assisted Patient workflows.
"""

import uuid
import hashlib
from datetime import datetime, timezone
from typing import List, Optional, Dict, Any

from .models import (
    WorkflowDomain, ActorRole, GovernanceGateType,
    CustodyRecord, AuthorityGrant, GovernedHandoff, GovernanceStep,
    WorkflowState, UserMessage, DocumentRecord,
    JourneyDetails, AssistanceRequest, TravelDemoState,
    CarePathway, Appointment, ReferralRecord, PatientDemoState
)


class GovernanceEngine:
    """
    The core governance engine that applies the same CAR model
    (Custody, Authority, Receipts) across different workflow domains.
    """
    
    def __init__(self):
        self.active_workflows: Dict[str, WorkflowState] = {}
    
    def _generate_receipt_hash(self, data: Dict[str, Any]) -> str:
        """Generate a receipt hash for governance evidence."""
        content = str(sorted(data.items()))
        return f"receipt:{hashlib.sha256(content.encode()).hexdigest()[:24]}"
    
    def _timestamp(self) -> str:
        """Get current timestamp."""
        return datetime.now(timezone.utc).isoformat()
    
    def create_governance_step(
        self,
        workflow_id: str,
        gate_type: GovernanceGateType,
        actor_role: ActorRole,
        actor_id: str,
        authority_checked: str,
        scope_verified: str,
        information_requested: List[str],
        information_disclosed: List[str],
        information_withheld: List[str],
        disclosure_reason: str,
        gate_passed: bool,
        outcome: str,
        exception_raised: bool = False,
        exception_reason: Optional[str] = None
    ) -> GovernanceStep:
        """Create a governance step with receipt."""
        
        step_id = f"STEP-{uuid.uuid4().hex[:8].upper()}"
        timestamp = self._timestamp()
        
        # Generate receipt
        receipt_data = {
            "step_id": step_id,
            "workflow_id": workflow_id,
            "gate_type": gate_type.value,
            "actor_role": actor_role.value,
            "timestamp": timestamp,
            "authority_checked": authority_checked,
            "gate_passed": gate_passed,
            "outcome": outcome
        }
        receipt_hash = self._generate_receipt_hash(receipt_data)
        
        workflow = self.active_workflows.get(workflow_id)
        step_number = len(workflow.governance_steps) + 1 if workflow else 1
        
        return GovernanceStep(
            step_id=step_id,
            step_number=step_number,
            gate_type=gate_type,
            timestamp=timestamp,
            actor_role=actor_role,
            actor_id=actor_id,
            authority_checked=authority_checked,
            scope_verified=scope_verified,
            information_requested=information_requested,
            information_disclosed=information_disclosed,
            information_withheld=information_withheld,
            disclosure_reason=disclosure_reason,
            gate_passed=gate_passed,
            outcome=outcome,
            exception_raised=exception_raised,
            exception_reason=exception_reason,
            receipt_generated=True,
            receipt_hash=receipt_hash
        )
    
    def create_handoff(
        self,
        from_actor: str,
        from_role: ActorRole,
        to_actor: str,
        to_role: ActorRole,
        purpose: str,
        minimum_disclosure: List[str],
        excluded_from_disclosure: List[str],
        acknowledgment_required: bool = True
    ) -> GovernedHandoff:
        """Create a governed handoff between actors."""
        
        handoff_id = f"HO-{uuid.uuid4().hex[:8].upper()}"
        
        receipt_data = {
            "handoff_id": handoff_id,
            "from_role": from_role.value,
            "to_role": to_role.value,
            "purpose": purpose,
            "disclosure_count": len(minimum_disclosure),
            "timestamp": self._timestamp()
        }
        receipt_hash = self._generate_receipt_hash(receipt_data)
        
        return GovernedHandoff(
            handoff_id=handoff_id,
            from_actor=from_actor,
            from_role=from_role,
            to_actor=to_actor,
            to_role=to_role,
            purpose=purpose,
            minimum_disclosure=minimum_disclosure,
            excluded_from_disclosure=excluded_from_disclosure,
            acknowledgment_required=acknowledgment_required,
            acknowledged=not acknowledgment_required,
            receipt_hash=receipt_hash
        )
    
    def acknowledge_handoff(self, handoff: GovernedHandoff) -> GovernedHandoff:
        """Acknowledge a handoff."""
        handoff.acknowledged = True
        handoff.acknowledged_at = self._timestamp()
        return handoff


class TravelDemoService:
    """
    Service for the Assisted Travel Advisor demonstrator.
    Uses the shared governance engine with travel-specific workflow gates.
    """
    
    def __init__(self, engine: GovernanceEngine):
        self.engine = engine
        self.demo_states: Dict[str, TravelDemoState] = {}
    
    def create_demo_scenario(self) -> TravelDemoState:
        """Create a complete travel demo scenario."""
        
        workflow_id = f"TRV-{uuid.uuid4().hex[:8].upper()}"
        timestamp = datetime.now(timezone.utc).isoformat()
        
        # Create journey
        journey = JourneyDetails(
            journey_id=f"JRN-{uuid.uuid4().hex[:6].upper()}",
            origin="London Euston",
            destination="Birmingham New Street",
            departure_time="2026-04-08T10:15:00Z",
            arrival_time="2026-04-08T11:30:00Z",
            service_type="Avanti West Coast",
            ticket_reference="AWC-7842931",
            assistance_required=["Wheelchair assistance", "Help with luggage", "Meet and assist"],
            accessibility_needs=["Wheelchair user", "Requires level boarding", "Priority seating"]
        )
        
        # Create initial custody records
        custody_records = [
            CustodyRecord(
                data_type="Personal identification",
                custodian_role=ActorRole.PASSENGER,
                custodian_id="passenger",
                purpose="Journey verification",
                retained_locally=True
            ),
            CustodyRecord(
                data_type="Accessibility requirements",
                custodian_role=ActorRole.PASSENGER,
                custodian_id="passenger",
                purpose="Assistance coordination",
                retained_locally=True,
                disclosure_reason="Minimum necessary for assistance",
                disclosed_to="Assistance Coordinator"
            ),
            CustodyRecord(
                data_type="Ticket details",
                custodian_role=ActorRole.TRAIN_OPERATOR,
                custodian_id="avanti",
                purpose="Journey validation",
                retained_locally=True
            )
        ]
        
        # Create authority grants
        authority_grants = [
            AuthorityGrant(
                action="Request assistance",
                granted_to_role=ActorRole.PASSENGER,
                granted_by="System",
                purpose_constraint="Personal journey assistance",
                scope_constraint="Own journey only"
            ),
            AuthorityGrant(
                action="View accessibility requirements",
                granted_to_role=ActorRole.STATION_STAFF,
                granted_by="Assistance Coordinator",
                purpose_constraint="Provide physical assistance",
                scope_constraint="Station area only"
            ),
            AuthorityGrant(
                action="Confirm readiness",
                granted_to_role=ActorRole.ASSISTANCE_COORDINATOR,
                granted_by="Operator",
                purpose_constraint="Coordination",
                scope_constraint="Assigned journey"
            )
        ]
        
        # Create governance steps showing the workflow
        steps = []
        
        # Step 1: Assistance Request
        steps.append(self.engine.create_governance_step(
            workflow_id=workflow_id,
            gate_type=GovernanceGateType.ASSISTANCE_REQUEST,
            actor_role=ActorRole.PASSENGER,
            actor_id="passenger",
            authority_checked="Passenger may request assistance for own journey",
            scope_verified="Request within booked journey scope",
            information_requested=["Accessibility needs", "Journey details"],
            information_disclosed=["Wheelchair requirement", "Station pair", "Time window"],
            information_withheld=["Full name", "Contact details", "Medical history"],
            disclosure_reason="Minimum necessary for assistance coordination",
            gate_passed=True,
            outcome="Assistance request registered"
        ))
        
        # Step 2: Journey Validation
        steps.append(self.engine.create_governance_step(
            workflow_id=workflow_id,
            gate_type=GovernanceGateType.JOURNEY_VALIDATION,
            actor_role=ActorRole.TRAIN_OPERATOR,
            actor_id="avanti",
            authority_checked="Operator may validate ticket for booked service",
            scope_verified="Ticket valid for requested journey",
            information_requested=["Ticket reference"],
            information_disclosed=["Booking confirmed", "Service details"],
            information_withheld=["Payment details", "Booking history"],
            disclosure_reason="Confirm valid booking for assistance allocation",
            gate_passed=True,
            outcome="Journey validated, assistance confirmed"
        ))
        
        # Step 3: Station Readiness
        steps.append(self.engine.create_governance_step(
            workflow_id=workflow_id,
            gate_type=GovernanceGateType.STATION_READINESS,
            actor_role=ActorRole.STATION_STAFF,
            actor_id="euston_staff",
            authority_checked="Station staff may access assistance requirements for assigned tasks",
            scope_verified="Staff assigned to departure platform",
            information_requested=["Mobility aid type", "Platform number", "Departure time"],
            information_disclosed=["Wheelchair user", "Platform 8", "10:15 departure"],
            information_withheld=["Passenger name", "Destination purpose", "Full booking"],
            disclosure_reason="Enable physical assistance at platform",
            gate_passed=True,
            outcome="Station staff confirmed ready"
        ))
        
        # Create handoff
        handoffs = [
            self.engine.create_handoff(
                from_actor="Assistance Coordinator",
                from_role=ActorRole.ASSISTANCE_COORDINATOR,
                to_actor="Platform Staff",
                to_role=ActorRole.STATION_STAFF,
                purpose="Platform assistance for wheelchair boarding",
                minimum_disclosure=["Wheelchair user", "Platform 8", "10:15 service", "Ramp required"],
                excluded_from_disclosure=["Passenger name", "Contact details", "Medical conditions", "Journey purpose"],
                acknowledgment_required=True
            )
        ]
        handoffs[0] = self.engine.acknowledge_handoff(handoffs[0])
        
        # Create workflow state
        workflow = WorkflowState(
            workflow_id=workflow_id,
            domain=WorkflowDomain.ASSISTED_TRAVEL,
            created_at=timestamp,
            updated_at=timestamp,
            user_role=ActorRole.PASSENGER,
            user_reference="Passenger",
            current_step="Awaiting departure",
            status="Assistance confirmed",
            next_expected_action="Staff will meet you at the assistance point 20 minutes before departure",
            custody_records=custody_records,
            authority_grants=authority_grants,
            governance_steps=steps,
            handoffs=handoffs,
            user_visible_summary="Your wheelchair assistance is confirmed for the 10:15 to Birmingham. Staff will meet you at the assistance point.",
            shared_with_summary="Your accessibility needs have been shared with station staff (mobility aid type only). Personal details remain with you."
        )
        
        # Create messages
        messages = [
            UserMessage(
                message_id=f"MSG-{uuid.uuid4().hex[:6]}",
                timestamp=timestamp,
                sender="You",
                sender_role=ActorRole.PASSENGER,
                content="I need wheelchair assistance for my journey to Birmingham on the 10:15 service.",
                is_user=True,
                governance_note="Request registered within your journey scope"
            ),
            UserMessage(
                message_id=f"MSG-{uuid.uuid4().hex[:6]}",
                timestamp=timestamp,
                sender="Assistance Coordinator",
                sender_role=ActorRole.ASSISTANCE_COORDINATOR,
                content="I've received your request. Your booking is confirmed and I'm arranging platform assistance now. Only your mobility requirements have been shared with station staff.",
                is_user=False,
                governance_note="Authority verified: Coordinator may access minimum necessary accessibility info"
            ),
            UserMessage(
                message_id=f"MSG-{uuid.uuid4().hex[:6]}",
                timestamp=timestamp,
                sender="System",
                sender_role=ActorRole.SYSTEM,
                content="Assistance confirmed. Staff at Euston have acknowledged your support needs for Platform 8.",
                is_user=False,
                is_system=True,
                governance_note="Handoff complete: Station staff confirmed, receipt generated"
            )
        ]
        
        # Create documents
        documents = [
            DocumentRecord(
                document_id=f"DOC-{uuid.uuid4().hex[:6]}",
                document_type="Ticket",
                title="E-Ticket AWC-7842931",
                uploaded_by=ActorRole.PASSENGER,
                uploaded_at=timestamp,
                custody_holder=ActorRole.PASSENGER,
                shared_with=[ActorRole.TRAIN_OPERATOR],
                purpose="Journey validation",
                summary="Valid for Euston to Birmingham, 10:15 service"
            ),
            DocumentRecord(
                document_id=f"DOC-{uuid.uuid4().hex[:6]}",
                document_type="Accessibility Card",
                title="Blue Badge / Rail Card",
                uploaded_by=ActorRole.PASSENGER,
                uploaded_at=timestamp,
                custody_holder=ActorRole.PASSENGER,
                shared_with=[],
                purpose="Not shared - retained by passenger",
                summary="Personal identification retained locally"
            )
        ]
        
        # Create assistance requests
        assistance_requests = [
            AssistanceRequest(
                request_id=f"AST-{uuid.uuid4().hex[:6]}",
                request_type="Wheelchair assistance",
                description="Ramp boarding and platform assistance",
                station="London Euston",
                requested_at=timestamp,
                status="Confirmed",
                assigned_to="Platform 8 Team",
                confirmed_at=timestamp
            ),
            AssistanceRequest(
                request_id=f"AST-{uuid.uuid4().hex[:6]}",
                request_type="Arrival assistance",
                description="Meet at Birmingham New Street",
                station="Birmingham New Street",
                requested_at=timestamp,
                status="Pending confirmation",
                assigned_to=None,
                confirmed_at=None
            )
        ]
        
        state = TravelDemoState(
            workflow=workflow,
            journey=journey,
            assistance_requests=assistance_requests,
            messages=messages,
            documents=documents
        )
        
        self.demo_states[workflow_id] = state
        return state


class PatientDemoService:
    """
    Service for the Assisted Patient Advisor demonstrator.
    Uses the shared governance engine with patient-specific workflow gates.
    """
    
    def __init__(self, engine: GovernanceEngine):
        self.engine = engine
        self.demo_states: Dict[str, PatientDemoState] = {}
    
    def create_demo_scenario(self) -> PatientDemoState:
        """Create a complete patient demo scenario."""
        
        workflow_id = f"PTH-{uuid.uuid4().hex[:8].upper()}"
        timestamp = datetime.now(timezone.utc).isoformat()
        
        # Create care pathway
        pathway = CarePathway(
            pathway_id=f"CW-{uuid.uuid4().hex[:6].upper()}",
            pathway_type="Cardiology Referral Pathway",
            primary_condition="Suspected cardiac arrhythmia",
            referring_clinician="Dr. Sarah Mitchell (GP)",
            referred_at=timestamp,
            current_stage="Specialist Review",
            expected_milestones=["GP Referral", "Initial Review", "Diagnostic Tests", "Specialist Consultation", "Treatment Plan"],
            completed_milestones=["GP Referral", "Initial Review"]
        )
        
        # Create custody records
        custody_records = [
            CustodyRecord(
                data_type="Full medical history",
                custodian_role=ActorRole.PATIENT,
                custodian_id="patient",
                purpose="Personal health record",
                retained_locally=True
            ),
            CustodyRecord(
                data_type="Referral summary",
                custodian_role=ActorRole.GP,
                custodian_id="gp_practice",
                purpose="Care coordination",
                retained_locally=True,
                disclosure_reason="Minimum necessary for specialist review",
                disclosed_to="Cardiology Team"
            ),
            CustodyRecord(
                data_type="ECG Results",
                custodian_role=ActorRole.SPECIALIST,
                custodian_id="cardiology",
                purpose="Diagnostic assessment",
                retained_locally=True
            )
        ]
        
        # Create authority grants
        authority_grants = [
            AuthorityGrant(
                action="View own health records",
                granted_to_role=ActorRole.PATIENT,
                granted_by="System",
                purpose_constraint="Personal health management",
                scope_constraint="Own records only"
            ),
            AuthorityGrant(
                action="Access referral details",
                granted_to_role=ActorRole.SPECIALIST,
                granted_by="GP with patient consent",
                purpose_constraint="Clinical assessment",
                scope_constraint="Relevant clinical information only"
            ),
            AuthorityGrant(
                action="Update care pathway",
                granted_to_role=ActorRole.CARE_COORDINATOR,
                granted_by="Clinical Lead",
                purpose_constraint="Pathway coordination",
                scope_constraint="Assigned patients"
            )
        ]
        
        # Create governance steps
        steps = []
        
        # Step 1: Referral Entry
        steps.append(self.engine.create_governance_step(
            workflow_id=workflow_id,
            gate_type=GovernanceGateType.REFERRAL_ENTRY,
            actor_role=ActorRole.GP,
            actor_id="gp_practice",
            authority_checked="GP may refer patient to specialist with consent",
            scope_verified="Referral within NHS pathway scope",
            information_requested=["Presenting symptoms", "Relevant history", "Current medications"],
            information_disclosed=["Cardiac symptoms summary", "Relevant cardiac history", "Current prescriptions"],
            information_withheld=["Full medical history", "Unrelated conditions", "Family details"],
            disclosure_reason="Minimum necessary for specialist triage",
            gate_passed=True,
            outcome="Referral accepted into cardiology pathway"
        ))
        
        # Step 2: Consent Check
        steps.append(self.engine.create_governance_step(
            workflow_id=workflow_id,
            gate_type=GovernanceGateType.CONSENT_CHECK,
            actor_role=ActorRole.PATIENT,
            actor_id="patient",
            authority_checked="Patient consent for referral pathway",
            scope_verified="Consent covers cardiology assessment",
            information_requested=["Consent confirmation"],
            information_disclosed=["Consent granted for cardiac pathway"],
            information_withheld=["Consent preferences for other areas"],
            disclosure_reason="Record consent for governance",
            gate_passed=True,
            outcome="Patient consent confirmed"
        ))
        
        # Step 3: Clinical Review
        steps.append(self.engine.create_governance_step(
            workflow_id=workflow_id,
            gate_type=GovernanceGateType.CLINICAL_REVIEW,
            actor_role=ActorRole.SPECIALIST,
            actor_id="cardiology",
            authority_checked="Cardiologist may review referred patient within scope",
            scope_verified="Patient assigned to this clinician",
            information_requested=["Referral summary", "ECG results", "Symptom history"],
            information_disclosed=["Referral summary", "ECG interpretation", "Presenting symptoms"],
            information_withheld=["Unrelated medical history", "Social details", "Employment information"],
            disclosure_reason="Clinical assessment of referred condition",
            gate_passed=True,
            outcome="Initial review complete, further tests recommended"
        ))
        
        # Create handoffs
        handoffs = [
            self.engine.create_handoff(
                from_actor="GP Practice",
                from_role=ActorRole.GP,
                to_actor="Cardiology Team",
                to_role=ActorRole.SPECIALIST,
                purpose="Specialist cardiac assessment",
                minimum_disclosure=["Referral reason", "Relevant symptoms", "Current cardiac medications"],
                excluded_from_disclosure=["Full medical history", "Mental health records", "Family history", "Social circumstances"],
                acknowledgment_required=True
            )
        ]
        handoffs[0] = self.engine.acknowledge_handoff(handoffs[0])
        
        # Create workflow state
        workflow = WorkflowState(
            workflow_id=workflow_id,
            domain=WorkflowDomain.ASSISTED_PATIENT,
            created_at=timestamp,
            updated_at=timestamp,
            user_role=ActorRole.PATIENT,
            user_reference="Patient",
            current_step="Awaiting specialist appointment",
            status="Under review",
            next_expected_action="Cardiology appointment scheduled for next week",
            custody_records=custody_records,
            authority_grants=authority_grants,
            governance_steps=steps,
            handoffs=handoffs,
            user_visible_summary="Your referral has been reviewed. Dr. Chen in Cardiology has your symptoms and ECG results. An appointment is being scheduled.",
            shared_with_summary="Only your cardiac symptoms and test results have been shared with the cardiology team. Your full medical history remains with your GP."
        )
        
        # Create messages
        messages = [
            UserMessage(
                message_id=f"MSG-{uuid.uuid4().hex[:6]}",
                timestamp=timestamp,
                sender="You",
                sender_role=ActorRole.PATIENT,
                content="I'd like to check the status of my cardiology referral and what information has been shared.",
                is_user=True,
                governance_note="You may view your own pathway status"
            ),
            UserMessage(
                message_id=f"MSG-{uuid.uuid4().hex[:6]}",
                timestamp=timestamp,
                sender="Care Coordinator",
                sender_role=ActorRole.CARE_COORDINATOR,
                content="Your referral is with Dr. Chen's team. They've reviewed your symptoms and ECG. Only the information relevant to your heart symptoms has been shared - not your full history.",
                is_user=False,
                governance_note="Authority verified: Coordinator may share pathway status with patient"
            ),
            UserMessage(
                message_id=f"MSG-{uuid.uuid4().hex[:6]}",
                timestamp=timestamp,
                sender="System",
                sender_role=ActorRole.SYSTEM,
                content="Appointment request submitted. You'll receive confirmation within 2 working days.",
                is_user=False,
                is_system=True,
                governance_note="Handoff recorded: Request forwarded with minimum necessary details"
            )
        ]
        
        # Create documents
        documents = [
            DocumentRecord(
                document_id=f"DOC-{uuid.uuid4().hex[:6]}",
                document_type="Referral Letter",
                title="GP Referral to Cardiology",
                uploaded_by=ActorRole.GP,
                uploaded_at=timestamp,
                custody_holder=ActorRole.GP,
                shared_with=[ActorRole.SPECIALIST, ActorRole.PATIENT],
                purpose="Specialist assessment",
                summary="Referral for suspected arrhythmia following ECG findings"
            ),
            DocumentRecord(
                document_id=f"DOC-{uuid.uuid4().hex[:6]}",
                document_type="Test Results",
                title="ECG Report",
                uploaded_by=ActorRole.GP,
                uploaded_at=timestamp,
                custody_holder=ActorRole.GP,
                shared_with=[ActorRole.SPECIALIST],
                purpose="Diagnostic evidence",
                summary="12-lead ECG showing irregular rhythm"
            ),
            DocumentRecord(
                document_id=f"DOC-{uuid.uuid4().hex[:6]}",
                document_type="Patient Upload",
                title="Symptom Diary",
                uploaded_by=ActorRole.PATIENT,
                uploaded_at=timestamp,
                custody_holder=ActorRole.PATIENT,
                shared_with=[ActorRole.SPECIALIST],
                purpose="Patient-supplied context",
                summary="Record of palpitations and related symptoms"
            )
        ]
        
        # Create appointments
        appointments = [
            Appointment(
                appointment_id=f"APT-{uuid.uuid4().hex[:6]}",
                appointment_type="Initial Consultation",
                with_role=ActorRole.SPECIALIST,
                scheduled_for="2026-04-15T09:30:00Z",
                location="Cardiology Outpatients, Room 4",
                status="Confirmed",
                purpose="Initial cardiac assessment",
                preparation_notes="Please bring a list of current medications"
            ),
            Appointment(
                appointment_id=f"APT-{uuid.uuid4().hex[:6]}",
                appointment_type="Holter Monitor Fitting",
                with_role=ActorRole.NURSE,
                scheduled_for="2026-04-15T10:30:00Z",
                location="Cardiac Diagnostics",
                status="Pending",
                purpose="24-hour heart rhythm monitoring",
                preparation_notes="Wear comfortable clothing with front-opening top"
            )
        ]
        
        # Create referrals
        referrals = [
            ReferralRecord(
                referral_id=f"REF-{uuid.uuid4().hex[:6]}",
                from_clinician="Dr. Sarah Mitchell",
                from_role=ActorRole.GP,
                to_clinician="Dr. James Chen",
                to_role=ActorRole.SPECIALIST,
                reason="Assessment of suspected cardiac arrhythmia",
                urgency="Soon (within 2 weeks)",
                sent_at=timestamp,
                acknowledged_at=timestamp,
                minimum_disclosure=["Presenting symptoms", "ECG findings", "Current medications"]
            )
        ]
        
        state = PatientDemoState(
            workflow=workflow,
            pathway=pathway,
            appointments=appointments,
            referrals=referrals,
            messages=messages,
            documents=documents
        )
        
        self.demo_states[workflow_id] = state
        return state


# Singleton instances
_governance_engine: Optional[GovernanceEngine] = None
_travel_service: Optional[TravelDemoService] = None
_patient_service: Optional[PatientDemoService] = None


def get_governance_engine() -> GovernanceEngine:
    global _governance_engine
    if _governance_engine is None:
        _governance_engine = GovernanceEngine()
    return _governance_engine


def get_travel_service() -> TravelDemoService:
    global _travel_service
    if _travel_service is None:
        _travel_service = TravelDemoService(get_governance_engine())
    return _travel_service


def get_patient_service() -> PatientDemoService:
    global _patient_service
    if _patient_service is None:
        _patient_service = PatientDemoService(get_governance_engine())
    return _patient_service
