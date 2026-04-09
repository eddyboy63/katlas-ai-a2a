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
    JourneyProvenanceLevel, JourneyCredential, ActorAccessGrant,
    DisruptionNotice, JourneyReceiptEntry, SharingStatus,
    CarePathway, Appointment, ReferralRecord, PatientDemoState,
    ProvenanceLevel, WalletCredential, DataRequest, ReceiptPackEntry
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
    
    WALLET-CENTRIC MODEL: The passenger's journey wallet is the center of
    custody and authority. The passenger requests assistance, receives
    credentials, and authorises bounded sharing to different actors.
    A disruption triggers governed re-authorisation and handoff updates.
    """
    
    def __init__(self, engine: GovernanceEngine):
        self.engine = engine
        self.demo_states: Dict[str, TravelDemoState] = {}
    
    def _generate_receipt_id(self, prefix: str = "RCP") -> str:
        """Generate a human-readable receipt ID."""
        return f"{prefix}-{uuid.uuid4().hex[:8].upper()}"
    
    def _generate_episode_ref(self, episode: str) -> str:
        """Generate a journey episode reference."""
        return f"JRN-EP-{episode.upper()[:6]}-{uuid.uuid4().hex[:4].upper()}"
    
    def create_demo_scenario(self) -> TravelDemoState:
        """
        Create a wallet-centric travel demo scenario.
        
        Story: Passenger requests wheelchair assistance. Operator issues
        ticket and confirmation to wallet. Passenger authorises origin
        and destination access. A platform change disruption occurs.
        Passenger authorises revised info to carer. Journey completes
        with governed handoffs and receipts throughout.
        """
        
        workflow_id = f"TRV-{uuid.uuid4().hex[:8].upper()}"
        timestamp = datetime.now(timezone.utc).isoformat()
        
        # Journey with disruption details
        journey = JourneyDetails(
            journey_id=f"JRN-{uuid.uuid4().hex[:6].upper()}",
            origin="London Euston",
            destination="Birmingham New Street",
            departure_time="2026-04-08T10:15:00Z",
            arrival_time="2026-04-08T11:30:00Z",
            revised_arrival_time="2026-04-08T11:45:00Z",
            original_platform="Platform 8",
            revised_platform="Platform 12",
            service_type="Avanti West Coast",
            ticket_reference="AWC-7842931",
            assistance_required=["Wheelchair boarding", "Platform assistance", "Meet and assist at arrival"],
            accessibility_needs=["Wheelchair user", "Requires ramp boarding", "Step-free route required"]
        )
        
        # Wallet credentials - what the passenger holds and controls
        wallet_credentials = [
            JourneyCredential(
                credential_id=f"CRED-{uuid.uuid4().hex[:6]}",
                credential_type="Assistance Request",
                title="Wheelchair Assistance Request",
                issued_by="You",
                issued_by_role=ActorRole.PASSENGER,
                issued_at=timestamp,
                provenance_level=JourneyProvenanceLevel.PASSENGER_PROVIDED,
                custody_note="Held in your wallet",
                summary="Request for wheelchair boarding assistance at origin and destination",
                sharing_status=SharingStatus.SHARED,
                shared_with=["Euston Station Staff", "Birmingham Assistance Team"]
            ),
            JourneyCredential(
                credential_id=f"CRED-{uuid.uuid4().hex[:6]}",
                credential_type="Ticket",
                title="E-Ticket AWC-7842931",
                issued_by="Avanti West Coast",
                issued_by_role=ActorRole.TRAIN_OPERATOR,
                issued_at=timestamp,
                provenance_level=JourneyProvenanceLevel.OPERATOR_ISSUED,
                custody_note="Issued to your wallet",
                summary="London Euston to Birmingham New Street, 10:15 service",
                sharing_status=SharingStatus.SHARED,
                shared_with=["Avanti West Coast", "Station Staff"]
            ),
            JourneyCredential(
                credential_id=f"CRED-{uuid.uuid4().hex[:6]}",
                credential_type="Assistance Confirmation",
                title="Assistance Booking Confirmed",
                issued_by="Avanti West Coast",
                issued_by_role=ActorRole.TRAIN_OPERATOR,
                issued_at=timestamp,
                provenance_level=JourneyProvenanceLevel.OPERATOR_ISSUED,
                custody_note="Issued to your wallet",
                summary="Wheelchair assistance confirmed at both stations",
                sharing_status=SharingStatus.SHARED,
                shared_with=["Euston Station Staff", "Birmingham Assistance Team"]
            ),
            JourneyCredential(
                credential_id=f"CRED-{uuid.uuid4().hex[:6]}",
                credential_type="Mobility Profile",
                title="Mobility Support Profile",
                issued_by="You",
                issued_by_role=ActorRole.PASSENGER,
                issued_at=timestamp,
                provenance_level=JourneyProvenanceLevel.PASSENGER_PROVIDED,
                custody_note="Held in your wallet",
                summary="Wheelchair user, requires ramp, step-free routes only",
                sharing_status=SharingStatus.SHARED,
                shared_with=["Euston Station Staff (boarding needs only)"]
            ),
            JourneyCredential(
                credential_id=f"CRED-{uuid.uuid4().hex[:6]}",
                credential_type="Carer Authorisation",
                title="Trusted Carer: Margaret (Sister)",
                issued_by="You",
                issued_by_role=ActorRole.PASSENGER,
                issued_at=timestamp,
                provenance_level=JourneyProvenanceLevel.CARER_LINKED,
                custody_note="Held in your wallet",
                summary="May receive arrival time and meeting point updates only",
                sharing_status=SharingStatus.SHARED,
                shared_with=["Margaret (ETA and meeting point only)"]
            ),
            JourneyCredential(
                credential_id=f"CRED-{uuid.uuid4().hex[:6]}",
                credential_type="Disruption Notice",
                title="Platform Change Notice",
                issued_by="Euston Station Operations",
                issued_by_role=ActorRole.STATION_STAFF,
                issued_at=timestamp,
                provenance_level=JourneyProvenanceLevel.STATION_CONFIRMED,
                custody_note="Received in your wallet",
                summary="Platform changed from 8 to 12 — step-free route updated",
                sharing_status=SharingStatus.SHARED,
                shared_with=["Birmingham Assistance Team", "Margaret (revised ETA only)"]
            )
        ]
        
        # Actor access grants - who can see what
        actor_access_grants = [
            ActorAccessGrant(
                actor_name="Euston Station Staff",
                actor_role=ActorRole.STATION_STAFF,
                data_accessible=["Wheelchair boarding need", "Revised platform (12)", "Departure time", "Ramp required"],
                data_excluded=["Full mobility history", "Medical conditions", "Carer contact details", "Journey purpose"],
                purpose="Platform boarding assistance",
                granted_by="You"
            ),
            ActorAccessGrant(
                actor_name="Birmingham Assistance Team",
                actor_role=ActorRole.STATION_STAFF,
                data_accessible=["Revised arrival time (11:45)", "Wheelchair assistance need", "Meeting point", "Handoff required"],
                data_excluded=["Full mobility profile", "Medical conditions", "Origin boarding details"],
                purpose="Arrival assistance and handoff",
                granted_by="You"
            ),
            ActorAccessGrant(
                actor_name="Margaret (Your Carer)",
                actor_role=ActorRole.REVIEWER,
                data_accessible=["Revised ETA (11:45)", "Meeting point (Assistance Point B)"],
                data_excluded=["Mobility profile", "Medical needs", "Boarding details", "Full journey record"],
                purpose="Meeting you at arrival",
                granted_by="You"
            ),
            ActorAccessGrant(
                actor_name="Avanti West Coast",
                actor_role=ActorRole.TRAIN_OPERATOR,
                data_accessible=["Ticket validity", "Assistance booking reference"],
                data_excluded=["Personal mobility details", "Carer information", "Medical history"],
                purpose="Journey and assistance validation",
                granted_by="Booking authority"
            )
        ]
        
        # Disruption notice
        disruption_notice = DisruptionNotice(
            notice_id=f"DISRUPT-{uuid.uuid4().hex[:6]}",
            disruption_type="Platform Change",
            description="Your departure platform has changed. The new platform has step-free access via a different route. Your boarding support has been reconfirmed.",
            original_value="Platform 8",
            revised_value="Platform 12 (step-free via main concourse lift)",
            issued_by="Euston Station Operations",
            issued_by_role=ActorRole.STATION_STAFF,
            issued_at=timestamp,
            requires_reauthorisation=True
        )
        
        # Receipt pack - human-readable audit trail
        receipt_pack = [
            JourneyReceiptEntry(
                action="Assistance Requested",
                actor="You",
                actor_role=ActorRole.PASSENGER,
                timestamp=timestamp,
                journey_episode_ref=self._generate_episode_ref("REQUEST"),
                data_involved=["Wheelchair assistance request", "Journey details"],
                data_withheld=["Medical history", "Personal identification"],
                purpose="Request boarding and arrival support",
                outcome="Assistance request submitted to operator",
                receipt_id=self._generate_receipt_id("RCP")
            ),
            JourneyReceiptEntry(
                action="Journey Credentials Issued",
                actor="Avanti West Coast",
                actor_role=ActorRole.TRAIN_OPERATOR,
                timestamp=timestamp,
                journey_episode_ref=self._generate_episode_ref("ISSUED"),
                data_involved=["E-Ticket", "Assistance confirmation"],
                data_withheld=[],
                purpose="Issue journey and assistance credentials to your wallet",
                outcome="Credentials issued to your wallet",
                receipt_id=self._generate_receipt_id("RCP")
            ),
            JourneyReceiptEntry(
                action="Origin Access Authorised",
                actor="You",
                actor_role=ActorRole.PASSENGER,
                timestamp=timestamp,
                journey_episode_ref=self._generate_episode_ref("ORIGIN"),
                data_involved=["Boarding support needs", "Platform", "Departure time"],
                data_withheld=["Full mobility profile", "Medical conditions", "Carer details"],
                purpose="You authorised Euston staff to access boarding support details",
                outcome="Euston station staff may view boarding needs only",
                receipt_id=self._generate_receipt_id("RCP")
            ),
            JourneyReceiptEntry(
                action="Origin Readiness Confirmed",
                actor="Euston Station Staff",
                actor_role=ActorRole.STATION_STAFF,
                timestamp=timestamp,
                journey_episode_ref=self._generate_episode_ref("READY"),
                data_involved=["Staff assigned", "Ramp confirmed", "Platform 8 ready"],
                data_withheld=[],
                purpose="Confirm boarding assistance arranged",
                outcome="Platform team ready at original platform",
                receipt_id=self._generate_receipt_id("RCP")
            ),
            JourneyReceiptEntry(
                action="Disruption Notice Issued",
                actor="Euston Station Operations",
                actor_role=ActorRole.STATION_STAFF,
                timestamp=timestamp,
                journey_episode_ref=self._generate_episode_ref("DISRUPT"),
                data_involved=["Platform change 8→12", "Step-free route update", "Revised boarding point"],
                data_withheld=[],
                purpose="Operational platform change requiring re-confirmation",
                outcome="Disruption notice received in your wallet",
                receipt_id=self._generate_receipt_id("RCP")
            ),
            JourneyReceiptEntry(
                action="Destination Handoff Reconfirmed",
                actor="You",
                actor_role=ActorRole.PASSENGER,
                timestamp=timestamp,
                journey_episode_ref=self._generate_episode_ref("RECONF"),
                data_involved=["Revised arrival (11:45)", "Meeting point update", "Assistance handoff"],
                data_withheld=["Full mobility profile", "Medical conditions"],
                purpose="You authorised revised arrival details to Birmingham team",
                outcome="Birmingham assistance team reconfirmed for 11:45 arrival",
                receipt_id=self._generate_receipt_id("RCP")
            ),
            JourneyReceiptEntry(
                action="Carer Update Authorised",
                actor="You",
                actor_role=ActorRole.PASSENGER,
                timestamp=timestamp,
                journey_episode_ref=self._generate_episode_ref("CARER"),
                data_involved=["Revised ETA (11:45)", "Meeting point (Assistance Point B)"],
                data_withheld=["Mobility profile", "Medical needs", "Boarding details"],
                purpose="You authorised Margaret to receive revised arrival information",
                outcome="Your carer may view ETA and meeting point only",
                receipt_id=self._generate_receipt_id("RCP")
            )
        ]
        
        # Custody records - wallet-centric view
        custody_records = [
            CustodyRecord(
                data_type="Assistance Request",
                custodian_role=ActorRole.PASSENGER,
                custodian_id="passenger_wallet",
                purpose="Your assistance request",
                retained_locally=True,
                disclosure_reason="You shared boarding needs with Euston staff",
                disclosed_to="Euston Station Staff"
            ),
            CustodyRecord(
                data_type="E-Ticket",
                custodian_role=ActorRole.PASSENGER,
                custodian_id="passenger_wallet",
                purpose="Journey credential",
                retained_locally=True,
                disclosure_reason="Shared for journey validation",
                disclosed_to="Avanti West Coast"
            ),
            CustodyRecord(
                data_type="Mobility Support Profile",
                custodian_role=ActorRole.PASSENGER,
                custodian_id="passenger_wallet",
                purpose="Personal accessibility information",
                retained_locally=True,
                disclosure_reason="Partial share - boarding needs only",
                disclosed_to="Station Staff (limited)"
            ),
            CustodyRecord(
                data_type="Carer Authorisation",
                custodian_role=ActorRole.PASSENGER,
                custodian_id="passenger_wallet",
                purpose="Trusted contact permissions",
                retained_locally=True,
                disclosure_reason="You authorised ETA sharing only",
                disclosed_to="Margaret (ETA, meeting point)"
            ),
            CustodyRecord(
                data_type="Disruption Notice",
                custodian_role=ActorRole.PASSENGER,
                custodian_id="passenger_wallet",
                purpose="Source-linked operational update",
                retained_locally=True,
                disclosure_reason="You authorised revised details to be shared",
                disclosed_to="Birmingham Team, Margaret"
            )
        ]
        
        # Authority grants
        authority_grants = [
            AuthorityGrant(
                action="Request journey assistance",
                granted_to_role=ActorRole.PASSENGER,
                granted_by="Your booking",
                purpose_constraint="Assistance for your journey",
                scope_constraint="Your booked journey only"
            ),
            AuthorityGrant(
                action="Authorise access to journey credentials",
                granted_to_role=ActorRole.PASSENGER,
                granted_by="Wallet custody",
                purpose_constraint="Bounded sharing for support",
                scope_constraint="You control what is shared"
            ),
            AuthorityGrant(
                action="View boarding support needs",
                granted_to_role=ActorRole.STATION_STAFF,
                granted_by="You",
                purpose_constraint="Platform assistance only",
                scope_constraint="Boarding needs, not full profile"
            ),
            AuthorityGrant(
                action="View revised arrival and meeting point",
                granted_to_role=ActorRole.REVIEWER,
                granted_by="You",
                purpose_constraint="Meeting you at arrival",
                scope_constraint="ETA and meeting point only"
            )
        ]
        
        # Governance steps - wallet-centric flow
        steps = []
        
        # Step 1: Passenger Requests Assistance
        steps.append(self.engine.create_governance_step(
            workflow_id=workflow_id,
            gate_type=GovernanceGateType.ASSISTANCE_REQUEST,
            actor_role=ActorRole.PASSENGER,
            actor_id="passenger",
            authority_checked="You may request assistance for your booked journey",
            scope_verified="Request within your journey scope",
            information_requested=["Assistance type", "Journey details"],
            information_disclosed=["Wheelchair boarding request", "Station pair", "Times"],
            information_withheld=["Medical history", "Personal identification"],
            disclosure_reason="You submitted an assistance request",
            gate_passed=True,
            outcome="Assistance request submitted"
        ))
        
        # Step 2: Operator Issues Credentials
        steps.append(self.engine.create_governance_step(
            workflow_id=workflow_id,
            gate_type=GovernanceGateType.OPERATOR_CONFIRMATION,
            actor_role=ActorRole.TRAIN_OPERATOR,
            actor_id="avanti",
            authority_checked="Operator may issue journey credentials to passenger wallet",
            scope_verified="Valid booking for requested service",
            information_requested=[],
            information_disclosed=["E-Ticket issued to wallet", "Assistance confirmation issued"],
            information_withheld=["Internal booking system details"],
            disclosure_reason="Credentials issued to your wallet",
            gate_passed=True,
            outcome="Journey credentials issued to your wallet"
        ))
        
        # Step 3: Passenger Authorises Origin Access
        steps.append(self.engine.create_governance_step(
            workflow_id=workflow_id,
            gate_type=GovernanceGateType.DISCLOSURE_GATE,
            actor_role=ActorRole.PASSENGER,
            actor_id="passenger",
            authority_checked="You may authorise bounded access from your wallet",
            scope_verified="Sharing limited to boarding support needs",
            information_requested=["Your authorisation for origin staff"],
            information_disclosed=["Wheelchair need", "Platform", "Departure time", "Ramp required"],
            information_withheld=["Full mobility profile", "Medical conditions", "Carer details"],
            disclosure_reason="You shared boarding support needs with Euston staff",
            gate_passed=True,
            outcome="Euston staff may view boarding needs only"
        ))
        
        # Step 4: Origin Readiness Confirmed
        steps.append(self.engine.create_governance_step(
            workflow_id=workflow_id,
            gate_type=GovernanceGateType.STATION_READINESS,
            actor_role=ActorRole.STATION_STAFF,
            actor_id="euston_staff",
            authority_checked="Station staff may confirm readiness for authorised assistance",
            scope_verified="Staff assigned within your authorised scope",
            information_requested=["Boarding support details"],
            information_disclosed=["Staff assigned", "Ramp ready", "Platform team confirmed"],
            information_withheld=["Internal rosters", "Other passenger details"],
            disclosure_reason="Readiness confirmed for your boarding",
            gate_passed=True,
            outcome="Origin station confirmed ready"
        ))
        
        # Step 5: Disruption Notice Issued
        steps.append(self.engine.create_governance_step(
            workflow_id=workflow_id,
            gate_type=GovernanceGateType.EXCEPTION_ESCALATION,
            actor_role=ActorRole.STATION_STAFF,
            actor_id="euston_operations",
            authority_checked="Station operations may issue disruption notices to affected passengers",
            scope_verified="You are affected by this platform change",
            information_requested=[],
            information_disclosed=["Platform change 8→12", "Step-free route update"],
            information_withheld=["Operational reasons", "Other passenger impacts"],
            disclosure_reason="Disruption notice received in your wallet",
            gate_passed=True,
            outcome="Platform change notice received"
        ))
        
        # Step 6: Passenger Authorises Revised Sharing
        steps.append(self.engine.create_governance_step(
            workflow_id=workflow_id,
            gate_type=GovernanceGateType.DISCLOSURE_GATE,
            actor_role=ActorRole.PASSENGER,
            actor_id="passenger",
            authority_checked="You may authorise revised details to destination and carer",
            scope_verified="Sharing bounded to arrival information",
            information_requested=["Your authorisation for revised sharing"],
            information_disclosed=["Revised ETA (11:45)", "Meeting point update"],
            information_withheld=["Full mobility profile", "Medical conditions", "Boarding details"],
            disclosure_reason="You authorised revised arrival details",
            gate_passed=True,
            outcome="Destination team and carer may view revised arrival"
        ))
        
        # Step 7: Destination Handoff Reconfirmed
        steps.append(self.engine.create_governance_step(
            workflow_id=workflow_id,
            gate_type=GovernanceGateType.HANDOFF_CONFIRMATION,
            actor_role=ActorRole.STATION_STAFF,
            actor_id="birmingham_team",
            authority_checked="Destination team may confirm handoff within authorised scope",
            scope_verified="Team has access to arrival support details you authorised",
            information_requested=["Revised arrival details"],
            information_disclosed=["Handoff confirmed", "Assistance Point B ready"],
            information_withheld=["Full mobility profile", "Origin boarding details"],
            disclosure_reason="Handoff reconfirmed for your revised arrival",
            gate_passed=True,
            outcome="Birmingham assistance ready for 11:45 arrival"
        ))
        
        # Handoffs
        handoffs = [
            self.engine.create_handoff(
                from_actor="Your Wallet",
                from_role=ActorRole.PASSENGER,
                to_actor="Euston Station Staff",
                to_role=ActorRole.STATION_STAFF,
                purpose="Platform boarding assistance",
                minimum_disclosure=["Wheelchair need", "Platform 12", "10:15 departure", "Ramp required"],
                excluded_from_disclosure=["Full mobility profile", "Medical conditions", "Carer details", "Journey purpose"],
                acknowledgment_required=True
            ),
            self.engine.create_handoff(
                from_actor="Your Wallet",
                from_role=ActorRole.PASSENGER,
                to_actor="Birmingham Assistance Team",
                to_role=ActorRole.STATION_STAFF,
                purpose="Arrival assistance and handoff",
                minimum_disclosure=["Revised arrival 11:45", "Wheelchair assistance", "Meeting point"],
                excluded_from_disclosure=["Full mobility profile", "Medical conditions", "Origin details"],
                acknowledgment_required=True
            ),
            self.engine.create_handoff(
                from_actor="Your Wallet",
                from_role=ActorRole.PASSENGER,
                to_actor="Margaret (Your Carer)",
                to_role=ActorRole.REVIEWER,
                purpose="Meeting you at arrival",
                minimum_disclosure=["Revised ETA 11:45", "Assistance Point B"],
                excluded_from_disclosure=["Mobility profile", "Medical needs", "Boarding details", "Full journey"],
                acknowledgment_required=False
            )
        ]
        for i in range(len(handoffs)):
            handoffs[i] = self.engine.acknowledge_handoff(handoffs[i])
        
        # Workflow state
        workflow = WorkflowState(
            workflow_id=workflow_id,
            domain=WorkflowDomain.ASSISTED_TRAVEL,
            created_at=timestamp,
            updated_at=timestamp,
            user_role=ActorRole.PASSENGER,
            user_reference="Passenger",
            current_step="Journey support active",
            status="Assistance reconfirmed after disruption",
            next_expected_action="Boarding assistance at Platform 12 in 20 minutes",
            custody_records=custody_records,
            authority_grants=authority_grants,
            governance_steps=steps,
            handoffs=handoffs,
            user_visible_summary="Your wheelchair assistance is reconfirmed after the platform change. Euston staff will meet you at Platform 12. Margaret has your revised arrival time.",
            shared_with_summary="You shared boarding needs with Euston staff. You authorised revised ETA to Birmingham team and Margaret. Your full mobility profile remains private."
        )
        
        # Messages - governed adaptation flow
        messages = [
            UserMessage(
                message_id=f"MSG-{uuid.uuid4().hex[:6]}",
                timestamp=timestamp,
                sender="You",
                sender_role=ActorRole.PASSENGER,
                content="I need wheelchair assistance for my 10:15 journey to Birmingham please.",
                is_user=True,
                governance_note="You submitted an assistance request"
            ),
            UserMessage(
                message_id=f"MSG-{uuid.uuid4().hex[:6]}",
                timestamp=timestamp,
                sender="Avanti West Coast",
                sender_role=ActorRole.TRAIN_OPERATOR,
                content="Your ticket and assistance confirmation have been issued to your wallet. Wheelchair support is arranged at both stations.",
                is_user=False,
                governance_note="Credentials issued to your wallet"
            ),
            UserMessage(
                message_id=f"MSG-{uuid.uuid4().hex[:6]}",
                timestamp=timestamp,
                sender="Euston Station Staff",
                sender_role=ActorRole.STATION_STAFF,
                content="We're ready for your boarding at Platform 8. Ramp and staff confirmed.",
                is_user=False,
                governance_note="Staff may view boarding needs you authorised"
            ),
            UserMessage(
                message_id=f"MSG-{uuid.uuid4().hex[:6]}",
                timestamp=timestamp,
                sender="Euston Station Operations",
                sender_role=ActorRole.STATION_STAFF,
                content="⚠️ Platform change: Your service now departs from Platform 12. The step-free route is via the main concourse lift. Your boarding support has been updated.",
                is_user=False,
                is_system=False,
                governance_note="Disruption notice received in your wallet"
            ),
            UserMessage(
                message_id=f"MSG-{uuid.uuid4().hex[:6]}",
                timestamp=timestamp,
                sender="You",
                sender_role=ActorRole.PASSENGER,
                content="Please share my revised arrival time with Birmingham and with Margaret.",
                is_user=True,
                governance_note="You authorised revised sharing"
            ),
            UserMessage(
                message_id=f"MSG-{uuid.uuid4().hex[:6]}",
                timestamp=timestamp,
                sender="Birmingham Assistance Team",
                sender_role=ActorRole.STATION_STAFF,
                content="Reconfirmed: we'll meet you at 11:45 at Assistance Point B. Your carer Margaret has been notified of the revised time.",
                is_user=False,
                governance_note="Handoff reconfirmed within your authorised scope"
            ),
            UserMessage(
                message_id=f"MSG-{uuid.uuid4().hex[:6]}",
                timestamp=timestamp,
                sender="Margaret",
                sender_role=ActorRole.REVIEWER,
                content="Got it — I'll be at Assistance Point B for 11:45. See you soon!",
                is_user=False,
                governance_note="Your carer may view ETA and meeting point only"
            )
        ]
        
        # Documents
        documents = [
            DocumentRecord(
                document_id=f"DOC-{uuid.uuid4().hex[:6]}",
                document_type="Ticket",
                title="E-Ticket AWC-7842931",
                uploaded_by=ActorRole.TRAIN_OPERATOR,
                uploaded_at=timestamp,
                custody_holder=ActorRole.PASSENGER,
                shared_with=[ActorRole.TRAIN_OPERATOR, ActorRole.STATION_STAFF],
                purpose="Issued to your wallet",
                summary="Euston to Birmingham, 10:15 service"
            ),
            DocumentRecord(
                document_id=f"DOC-{uuid.uuid4().hex[:6]}",
                document_type="Assistance Confirmation",
                title="Wheelchair Assistance Confirmed",
                uploaded_by=ActorRole.TRAIN_OPERATOR,
                uploaded_at=timestamp,
                custody_holder=ActorRole.PASSENGER,
                shared_with=[ActorRole.STATION_STAFF],
                purpose="Issued to your wallet",
                summary="Boarding and arrival assistance confirmed"
            ),
            DocumentRecord(
                document_id=f"DOC-{uuid.uuid4().hex[:6]}",
                document_type="Mobility Profile",
                title="Mobility Support Profile",
                uploaded_by=ActorRole.PASSENGER,
                uploaded_at=timestamp,
                custody_holder=ActorRole.PASSENGER,
                shared_with=[],
                purpose="Held in your wallet — partial share only",
                summary="Wheelchair user, ramp required"
            )
        ]
        
        # Assistance requests
        assistance_requests = [
            AssistanceRequest(
                request_id=f"AST-{uuid.uuid4().hex[:6]}",
                request_type="Boarding Assistance",
                description="Wheelchair ramp boarding at Platform 12",
                station="London Euston",
                requested_at=timestamp,
                status="Reconfirmed",
                assigned_to="Platform 12 Team",
                confirmed_at=timestamp
            ),
            AssistanceRequest(
                request_id=f"AST-{uuid.uuid4().hex[:6]}",
                request_type="Arrival Assistance",
                description="Meet and assist at Assistance Point B",
                station="Birmingham New Street",
                requested_at=timestamp,
                status="Reconfirmed",
                assigned_to="Assistance Team",
                confirmed_at=timestamp
            )
        ]
        
        state = TravelDemoState(
            workflow=workflow,
            journey=journey,
            wallet_credentials=wallet_credentials,
            actor_access_grants=actor_access_grants,
            disruption_notice=disruption_notice,
            receipt_pack=receipt_pack,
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
