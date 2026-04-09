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
    CarePathway, Appointment, ReferralRecord, PatientDemoState,
    ProvenanceLevel, SharingStatus, WalletCredential, DataRequest, ReceiptPackEntry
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
    
    WALLET-CENTRIC MODEL: The patient's digital wallet is the center of
    custody and authority. Data flows through the patient, not directly
    between institutions. The patient controls bounded disclosure.
    """
    
    def __init__(self, engine: GovernanceEngine):
        self.engine = engine
        self.demo_states: Dict[str, PatientDemoState] = {}
    
    def create_demo_scenario(self) -> PatientDemoState:
        """
        Create a wallet-centric patient demo scenario.
        
        Story: Patient receives a referral credential in their wallet.
        Specialist requests access. Patient authorizes bounded disclosure
        (shares ECG, withholds full history). Appointment confirmed.
        """
        
        workflow_id = f"PTH-{uuid.uuid4().hex[:8].upper()}"
        timestamp = datetime.now(timezone.utc).isoformat()
        
        # Create care pathway
        pathway = CarePathway(
            pathway_id=f"CW-{uuid.uuid4().hex[:6].upper()}",
            pathway_type="Cardiology Referral",
            primary_condition="Palpitations requiring specialist review",
            referring_clinician="Dr. Sarah Mitchell (GP)",
            referred_at=timestamp,
            current_stage="Specialist Access Authorised",
            expected_milestones=[
                "Referral Issued to Wallet",
                "Patient Authorises Access",
                "Triage Review",
                "Additional Data Requested",
                "Patient Shares ECG",
                "Appointment Confirmed"
            ],
            completed_milestones=[
                "Referral Issued to Wallet",
                "Patient Authorises Access",
                "Triage Review",
                "Additional Data Requested",
                "Patient Shares ECG",
                "Appointment Confirmed"
            ]
        )
        
        # Patient's wallet credentials - what they hold and control
        wallet_credentials = [
            WalletCredential(
                credential_id=f"CRED-{uuid.uuid4().hex[:6]}",
                credential_type="Referral",
                title="Cardiology Referral",
                issued_by="Dr. Sarah Mitchell",
                issued_by_role=ActorRole.GP,
                issued_at=timestamp,
                provenance_level=ProvenanceLevel.CLINICIAN_ISSUED,
                summary="Referral for cardiac assessment - palpitations",
                sharing_status=SharingStatus.SHARED,
                shared_with=["Cardiology Triage"],
                can_share=True
            ),
            WalletCredential(
                credential_id=f"CRED-{uuid.uuid4().hex[:6]}",
                credential_type="Diagnostic",
                title="ECG Report (12-lead)",
                issued_by="Diagnostic Services",
                issued_by_role=ActorRole.SYSTEM,
                issued_at=timestamp,
                provenance_level=ProvenanceLevel.DIAGNOSTIC_SOURCE,
                summary="12-lead ECG showing irregular rhythm pattern",
                sharing_status=SharingStatus.SHARED,
                shared_with=["Dr. James Chen (Cardiology)"],
                can_share=True
            ),
            WalletCredential(
                credential_id=f"CRED-{uuid.uuid4().hex[:6]}",
                credential_type="Patient Record",
                title="Full Medical History",
                issued_by="NHS Summary Care",
                issued_by_role=ActorRole.SYSTEM,
                issued_at=timestamp,
                provenance_level=ProvenanceLevel.CLINICIAN_ISSUED,
                summary="Complete medical history since 2015",
                sharing_status=SharingStatus.WITHHELD,
                shared_with=[],
                can_share=True
            ),
            WalletCredential(
                credential_id=f"CRED-{uuid.uuid4().hex[:6]}",
                credential_type="Patient Upload",
                title="Symptom Diary",
                issued_by="You",
                issued_by_role=ActorRole.PATIENT,
                issued_at=timestamp,
                provenance_level=ProvenanceLevel.PATIENT_PROVIDED,
                summary="Self-recorded palpitation episodes (2 weeks)",
                sharing_status=SharingStatus.SHARED,
                shared_with=["Dr. James Chen (Cardiology)"],
                can_share=True
            )
        ]
        
        # Pending/completed data requests
        pending_requests = [
            DataRequest(
                request_id=f"REQ-{uuid.uuid4().hex[:6]}",
                requested_by="Dr. James Chen",
                requested_by_role=ActorRole.SPECIALIST,
                requested_at=timestamp,
                data_requested=["ECG Report", "Symptom Diary"],
                purpose="Initial cardiac assessment",
                urgency="Routine",
                status=SharingStatus.SHARED,
                patient_response="Shared ECG and symptom diary for cardiac assessment",
                responded_at=timestamp
            ),
            DataRequest(
                request_id=f"REQ-{uuid.uuid4().hex[:6]}",
                requested_by="Dr. James Chen",
                requested_by_role=ActorRole.SPECIALIST,
                requested_at=timestamp,
                data_requested=["Full Medical History"],
                purpose="Complete clinical picture",
                urgency="Optional",
                status=SharingStatus.WITHHELD,
                patient_response="Withheld - not required for cardiac assessment",
                responded_at=timestamp
            )
        ]
        
        # Receipt pack - human-readable audit trail
        receipt_pack = [
            ReceiptPackEntry(
                action="Referral Credential Issued",
                actor="Dr. Sarah Mitchell",
                actor_role=ActorRole.GP,
                timestamp=timestamp,
                data_involved=["Cardiology Referral"],
                purpose="Issue referral credential to patient wallet",
                outcome="Credential added to patient's wallet",
                receipt_hash=self.engine._generate_receipt_hash({
                    "action": "credential_issued",
                    "type": "referral",
                    "timestamp": timestamp
                })
            ),
            ReceiptPackEntry(
                action="Access Authorised",
                actor="Patient",
                actor_role=ActorRole.PATIENT,
                timestamp=timestamp,
                data_involved=["Referral", "Basic Demographics"],
                purpose="Authorise cardiology triage access",
                outcome="Bounded access granted to triage team",
                receipt_hash=self.engine._generate_receipt_hash({
                    "action": "access_authorised",
                    "scope": "triage",
                    "timestamp": timestamp
                })
            ),
            ReceiptPackEntry(
                action="Triage Review",
                actor="Cardiology Triage",
                actor_role=ActorRole.CARE_COORDINATOR,
                timestamp=timestamp,
                data_involved=["Referral Summary"],
                purpose="Initial assessment and prioritisation",
                outcome="Additional diagnostic data requested",
                receipt_hash=self.engine._generate_receipt_hash({
                    "action": "triage_review",
                    "outcome": "data_requested",
                    "timestamp": timestamp
                })
            ),
            ReceiptPackEntry(
                action="ECG Shared",
                actor="Patient",
                actor_role=ActorRole.PATIENT,
                timestamp=timestamp,
                data_involved=["ECG Report (12-lead)", "Symptom Diary"],
                purpose="Specialist cardiac assessment",
                outcome="Diagnostic data shared with Dr. Chen",
                receipt_hash=self.engine._generate_receipt_hash({
                    "action": "data_shared",
                    "items": ["ecg", "symptom_diary"],
                    "timestamp": timestamp
                })
            ),
            ReceiptPackEntry(
                action="Full History Withheld",
                actor="Patient",
                actor_role=ActorRole.PATIENT,
                timestamp=timestamp,
                data_involved=["Full Medical History"],
                purpose="Patient exercised right to bounded disclosure",
                outcome="Request declined - not required for assessment",
                receipt_hash=self.engine._generate_receipt_hash({
                    "action": "data_withheld",
                    "reason": "not_required",
                    "timestamp": timestamp
                })
            ),
            ReceiptPackEntry(
                action="Appointment Confirmed",
                actor="Cardiology Admin",
                actor_role=ActorRole.CARE_COORDINATOR,
                timestamp=timestamp,
                data_involved=["Appointment Confirmation"],
                purpose="Schedule specialist consultation",
                outcome="Appointment confirmed for 15 April",
                receipt_hash=self.engine._generate_receipt_hash({
                    "action": "appointment_confirmed",
                    "date": "2026-04-15",
                    "timestamp": timestamp
                })
            )
        ]
        
        # Custody records - wallet-centric view
        custody_records = [
            CustodyRecord(
                data_type="Referral Credential",
                custodian_role=ActorRole.PATIENT,
                custodian_id="patient_wallet",
                purpose="Personal healthcare credential",
                retained_locally=True,
                disclosure_reason="Shared for cardiology triage",
                disclosed_to="Cardiology Triage"
            ),
            CustodyRecord(
                data_type="ECG Diagnostic Report",
                custodian_role=ActorRole.PATIENT,
                custodian_id="patient_wallet",
                purpose="Diagnostic evidence",
                retained_locally=True,
                disclosure_reason="Shared for specialist assessment",
                disclosed_to="Dr. James Chen"
            ),
            CustodyRecord(
                data_type="Full Medical History",
                custodian_role=ActorRole.PATIENT,
                custodian_id="patient_wallet",
                purpose="Complete health record",
                retained_locally=True,
                disclosure_reason=None,
                disclosed_to=None
            ),
            CustodyRecord(
                data_type="Symptom Diary",
                custodian_role=ActorRole.PATIENT,
                custodian_id="patient_wallet",
                purpose="Patient-provided context",
                retained_locally=True,
                disclosure_reason="Shared to support assessment",
                disclosed_to="Dr. James Chen"
            )
        ]
        
        # Authority grants
        authority_grants = [
            AuthorityGrant(
                action="Hold and manage health credentials",
                granted_to_role=ActorRole.PATIENT,
                granted_by="System",
                purpose_constraint="Personal health management",
                scope_constraint="Own credentials only"
            ),
            AuthorityGrant(
                action="Share credentials selectively",
                granted_to_role=ActorRole.PATIENT,
                granted_by="System",
                purpose_constraint="Bounded disclosure for care",
                scope_constraint="Patient-controlled sharing"
            ),
            AuthorityGrant(
                action="View shared credentials",
                granted_to_role=ActorRole.SPECIALIST,
                granted_by="Patient",
                purpose_constraint="Clinical assessment only",
                scope_constraint="ECG, Referral, Symptom Diary"
            )
        ]
        
        # Governance steps - wallet-centric flow
        steps = []
        
        # Step 1: Referral Credential Issued to Wallet
        steps.append(self.engine.create_governance_step(
            workflow_id=workflow_id,
            gate_type=GovernanceGateType.REFERRAL_ENTRY,
            actor_role=ActorRole.GP,
            actor_id="dr_mitchell",
            authority_checked="GP may issue referral credential to patient wallet",
            scope_verified="Credential issued to registered patient",
            information_requested=[],
            information_disclosed=["Referral credential added to wallet"],
            information_withheld=["GP's internal notes", "Practice admin details"],
            disclosure_reason="Credential issued directly to patient custody",
            gate_passed=True,
            outcome="Referral credential now held in patient wallet"
        ))
        
        # Step 2: Patient Authorises Triage Access
        steps.append(self.engine.create_governance_step(
            workflow_id=workflow_id,
            gate_type=GovernanceGateType.CONSENT_CHECK,
            actor_role=ActorRole.PATIENT,
            actor_id="patient",
            authority_checked="Patient may grant bounded access from wallet",
            scope_verified="Access limited to referral and demographics",
            information_requested=["Authorisation for triage access"],
            information_disclosed=["Referral summary", "Contact details"],
            information_withheld=["Full history", "Unrelated conditions"],
            disclosure_reason="Patient authorised bounded disclosure for triage",
            gate_passed=True,
            outcome="Triage team granted access to referral only"
        ))
        
        # Step 3: Triage Review
        steps.append(self.engine.create_governance_step(
            workflow_id=workflow_id,
            gate_type=GovernanceGateType.CLINICAL_REVIEW,
            actor_role=ActorRole.CARE_COORDINATOR,
            actor_id="cardiology_triage",
            authority_checked="Triage may review shared referral",
            scope_verified="Access limited to patient-shared data",
            information_requested=["Referral summary"],
            information_disclosed=["Triage priority assigned"],
            information_withheld=["Internal triage criteria"],
            disclosure_reason="Review within authorised scope",
            gate_passed=True,
            outcome="Additional diagnostic data requested"
        ))
        
        # Step 4: Specialist Requests ECG
        steps.append(self.engine.create_governance_step(
            workflow_id=workflow_id,
            gate_type=GovernanceGateType.DISCLOSURE_GATE,
            actor_role=ActorRole.SPECIALIST,
            actor_id="dr_chen",
            authority_checked="Specialist may request data from patient wallet",
            scope_verified="Request for clinically relevant data",
            information_requested=["ECG Report", "Symptom history", "Full medical history"],
            information_disclosed=[],
            information_withheld=[],
            disclosure_reason="Request sent to patient wallet for authorisation",
            gate_passed=True,
            outcome="Data request awaiting patient response"
        ))
        
        # Step 5: Patient Shares ECG, Withholds History
        steps.append(self.engine.create_governance_step(
            workflow_id=workflow_id,
            gate_type=GovernanceGateType.DISCLOSURE_GATE,
            actor_role=ActorRole.PATIENT,
            actor_id="patient",
            authority_checked="Patient may share or withhold wallet contents",
            scope_verified="Patient exercising custody rights",
            information_requested=["Patient sharing decision"],
            information_disclosed=["ECG Report", "Symptom Diary"],
            information_withheld=["Full Medical History"],
            disclosure_reason="Patient shared diagnostic data, withheld full history",
            gate_passed=True,
            outcome="Bounded disclosure: ECG shared, full history withheld"
        ))
        
        # Step 6: Appointment Confirmed
        steps.append(self.engine.create_governance_step(
            workflow_id=workflow_id,
            gate_type=GovernanceGateType.APPOINTMENT_READINESS,
            actor_role=ActorRole.CARE_COORDINATOR,
            actor_id="cardiology_admin",
            authority_checked="Admin may confirm appointment with shared data",
            scope_verified="Sufficient data for consultation",
            information_requested=["Appointment confirmation"],
            information_disclosed=["Appointment details issued to wallet"],
            information_withheld=["Clinic scheduling details"],
            disclosure_reason="Appointment credential issued",
            gate_passed=True,
            outcome="Appointment confirmed and added to patient wallet"
        ))
        
        # Handoffs
        handoffs = [
            self.engine.create_handoff(
                from_actor="Patient Wallet",
                from_role=ActorRole.PATIENT,
                to_actor="Dr. James Chen",
                to_role=ActorRole.SPECIALIST,
                purpose="Specialist cardiac assessment",
                minimum_disclosure=["ECG Report", "Referral Summary", "Symptom Diary"],
                excluded_from_disclosure=["Full Medical History", "Unrelated conditions", "Personal notes"],
                acknowledgment_required=True
            )
        ]
        handoffs[0] = self.engine.acknowledge_handoff(handoffs[0])
        
        # Workflow state
        workflow = WorkflowState(
            workflow_id=workflow_id,
            domain=WorkflowDomain.ASSISTED_PATIENT,
            created_at=timestamp,
            updated_at=timestamp,
            user_role=ActorRole.PATIENT,
            user_reference="Patient",
            current_step="Appointment Confirmed",
            status="Consultation scheduled",
            next_expected_action="Attend cardiology appointment on 15 April",
            custody_records=custody_records,
            authority_grants=authority_grants,
            governance_steps=steps,
            handoffs=handoffs,
            user_visible_summary="Your appointment with Dr. Chen is confirmed. You shared your ECG and symptom diary. Your full medical history remains private in your wallet.",
            shared_with_summary="Dr. Chen can see: Referral, ECG, Symptom Diary. Withheld: Full medical history (your choice)."
        )
        
        # Messages - wallet-centric conversation
        messages = [
            UserMessage(
                message_id=f"MSG-{uuid.uuid4().hex[:6]}",
                timestamp=timestamp,
                sender="System",
                sender_role=ActorRole.SYSTEM,
                content="New credential received: Cardiology Referral from Dr. Mitchell has been added to your wallet.",
                is_user=False,
                is_system=True,
                governance_note="Credential issued to your wallet - you control access"
            ),
            UserMessage(
                message_id=f"MSG-{uuid.uuid4().hex[:6]}",
                timestamp=timestamp,
                sender="You",
                sender_role=ActorRole.PATIENT,
                content="I'll authorise triage access to my referral.",
                is_user=True,
                governance_note="You may grant or deny access requests"
            ),
            UserMessage(
                message_id=f"MSG-{uuid.uuid4().hex[:6]}",
                timestamp=timestamp,
                sender="Cardiology Triage",
                sender_role=ActorRole.CARE_COORDINATOR,
                content="Thank you. We've reviewed your referral. Dr. Chen would like to see your ECG results before your appointment. Can you share this from your wallet?",
                is_user=False,
                governance_note="Request for additional data - your choice to share"
            ),
            UserMessage(
                message_id=f"MSG-{uuid.uuid4().hex[:6]}",
                timestamp=timestamp,
                sender="You",
                sender_role=ActorRole.PATIENT,
                content="I'll share the ECG and my symptom diary, but I'd prefer not to share my full medical history.",
                is_user=True,
                governance_note="Bounded disclosure - you choose what to share"
            ),
            UserMessage(
                message_id=f"MSG-{uuid.uuid4().hex[:6]}",
                timestamp=timestamp,
                sender="System",
                sender_role=ActorRole.SYSTEM,
                content="Sharing confirmed: ECG Report and Symptom Diary shared with Dr. Chen. Full Medical History remains private. Receipt generated.",
                is_user=False,
                is_system=True,
                governance_note="Receipt recorded: shared 2 items, withheld 1"
            ),
            UserMessage(
                message_id=f"MSG-{uuid.uuid4().hex[:6]}",
                timestamp=timestamp,
                sender="Dr. Chen's Office",
                sender_role=ActorRole.SPECIALIST,
                content="Your appointment is confirmed for 15 April at 09:30. The confirmation has been added to your wallet.",
                is_user=False,
                governance_note="Appointment credential issued to wallet"
            )
        ]
        
        # Documents - shown as wallet items
        documents = [
            DocumentRecord(
                document_id=f"DOC-{uuid.uuid4().hex[:6]}",
                document_type="Referral",
                title="Cardiology Referral",
                uploaded_by=ActorRole.GP,
                uploaded_at=timestamp,
                custody_holder=ActorRole.PATIENT,
                shared_with=[ActorRole.CARE_COORDINATOR, ActorRole.SPECIALIST],
                purpose="Credential in wallet",
                summary="Referral for cardiac assessment"
            ),
            DocumentRecord(
                document_id=f"DOC-{uuid.uuid4().hex[:6]}",
                document_type="Diagnostic",
                title="ECG Report",
                uploaded_by=ActorRole.SYSTEM,
                uploaded_at=timestamp,
                custody_holder=ActorRole.PATIENT,
                shared_with=[ActorRole.SPECIALIST],
                purpose="Shared with specialist",
                summary="12-lead ECG - irregular rhythm"
            ),
            DocumentRecord(
                document_id=f"DOC-{uuid.uuid4().hex[:6]}",
                document_type="Patient Record",
                title="Full Medical History",
                uploaded_by=ActorRole.SYSTEM,
                uploaded_at=timestamp,
                custody_holder=ActorRole.PATIENT,
                shared_with=[],
                purpose="Private - not shared",
                summary="Complete history - WITHHELD"
            )
        ]
        
        # Appointments
        appointments = [
            Appointment(
                appointment_id=f"APT-{uuid.uuid4().hex[:6]}",
                appointment_type="Cardiology Consultation",
                with_role=ActorRole.SPECIALIST,
                scheduled_for="2026-04-15T09:30:00Z",
                location="Cardiology Outpatients, Room 4",
                status="Confirmed",
                purpose="Initial cardiac assessment",
                preparation_notes="Bring list of current medications"
            )
        ]
        
        # Referrals
        referrals = [
            ReferralRecord(
                referral_id=f"REF-{uuid.uuid4().hex[:6]}",
                from_clinician="Dr. Sarah Mitchell",
                from_role=ActorRole.GP,
                to_clinician="Dr. James Chen",
                to_role=ActorRole.SPECIALIST,
                reason="Assessment of palpitations",
                urgency="Routine (2-4 weeks)",
                sent_at=timestamp,
                acknowledged_at=timestamp,
                minimum_disclosure=["Referral summary", "ECG results"]
            )
        ]
        
        state = PatientDemoState(
            workflow=workflow,
            pathway=pathway,
            wallet_credentials=wallet_credentials,
            pending_requests=pending_requests,
            receipt_pack=receipt_pack,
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
