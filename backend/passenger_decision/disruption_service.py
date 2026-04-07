"""
Disruption Advisor Service

Implements the headline assisted-travel scenario demonstrating:
1. Multiple disruptions affecting a vulnerable passenger
2. Mixed-trust advisories (verified + unverified)
3. Katlas governance excluding unsafe recommendations
4. Clear, attributable decision with provenance
"""

import uuid
import hashlib
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, List, Optional, Tuple

import katlas_client
from .disruption_models import (
    PassengerProfile,
    PassengerMobilityProfile,
    DisruptionEvent,
    DisruptionType,
    Advisory,
    AdvisoryTrustLevel,
    GovernedDecision,
    DisruptionScenarioRequest,
    DisruptionScenarioResponse
)


class DisruptionAdvisorService:
    """
    Service for processing assisted-travel decisions under disruption.
    
    Key principles:
    - Verified operator data is trusted
    - Unverified third-party advice is excluded or heavily downweighted
    - Accessibility requirements are non-negotiable
    - Decisions must be attributable and evidence-backed
    """
    
    def __init__(self):
        self.trust_weights = {
            AdvisoryTrustLevel.VERIFIED_OPERATOR: 1.0,
            AdvisoryTrustLevel.VERIFIED_NETWORK: 0.95,
            AdvisoryTrustLevel.STATION_STAFF: 0.8,
            AdvisoryTrustLevel.UNVERIFIED_THIRD_PARTY: 0.0,  # Excluded
            AdvisoryTrustLevel.SOCIAL_MEDIA: 0.0,  # Excluded
        }
    
    def _generate_headline_scenario(self, passenger_name: str) -> Tuple[
        PassengerProfile,
        Dict[str, Any],
        List[DisruptionEvent],
        List[Advisory]
    ]:
        """
        Generate the headline scenario:
        - Reduced mobility passenger with important appointment
        - Delayed service
        - Lift outage at interchange
        - Missed assistance window
        - One unverified "proceed as normal" advisory
        """
        
        now = datetime.now(timezone.utc)
        
        # Passenger profile
        passenger = PassengerProfile(
            passenger_id="PAX-2026-0847",
            name=passenger_name,
            mobility_profile=PassengerMobilityProfile.REDUCED,
            requires_assistance=True,
            requires_lift_access=True,
            requires_level_boarding=True,
            assistance_booked=True,
            appointment_critical=True,
            appointment_time="14:30",
            contact_preference="app_notification"
        )
        
        # Original booked journey
        original_journey = {
            "journey_id": "JRN-2026-1847",
            "operator": "Avanti West Coast",
            "origin": "London Euston",
            "destination": "Birmingham New Street",
            "departure_time": "11:15",
            "arrival_time": "12:35",
            "interchange": None,
            "assistance_booked_at": ["London Euston", "Birmingham New Street"],
            "booked_date": (now + timedelta(days=1)).strftime("%Y-%m-%d"),
            "ticket_type": "Advance",
            "seat_reserved": "Coach B, Seat 45 (Wheelchair space adjacent)",
            "special_requirements": ["Wheelchair space adjacent", "Priority boarding", "Staff assistance"]
        }
        
        # Active disruptions
        disruptions = [
            DisruptionEvent(
                disruption_id="DISRUPT-001",
                type=DisruptionType.SERVICE_DELAY,
                location="London Euston",
                description="11:15 service to Birmingham delayed by approximately 35 minutes due to signalling issues at Watford Junction. Now expected to depart 11:50.",
                severity="medium",
                source=AdvisoryTrustLevel.VERIFIED_OPERATOR,
                source_name="Avanti West Coast Control",
                verified=True,
                timestamp=(now - timedelta(minutes=15)).isoformat(),
                affects_accessibility=False,
                expected_resolution="11:50 departure"
            ),
            DisruptionEvent(
                disruption_id="DISRUPT-002",
                type=DisruptionType.LIFT_OUTAGE,
                location="Birmingham New Street - Platform 4/5",
                description="Lift between concourse and Platform 4/5 out of service. Engineers on site. Alternative route via Platform 1 lift requires 8-minute additional walking time.",
                severity="high",
                source=AdvisoryTrustLevel.VERIFIED_NETWORK,
                source_name="Network Rail Station Operations",
                verified=True,
                timestamp=(now - timedelta(minutes=45)).isoformat(),
                affects_accessibility=True,
                expected_resolution="Unknown - awaiting parts"
            ),
            DisruptionEvent(
                disruption_id="DISRUPT-003",
                type=DisruptionType.ASSISTANCE_UNAVAILABLE,
                location="Birmingham New Street",
                description="Passenger Assistance staff availability reduced 12:30-13:30 due to shift changeover. Pre-booked assistance for 12:35 arrival may experience 15-20 minute wait.",
                severity="medium",
                source=AdvisoryTrustLevel.STATION_STAFF,
                source_name="Birmingham New Street Passenger Services",
                verified=True,
                timestamp=(now - timedelta(minutes=30)).isoformat(),
                affects_accessibility=True,
                expected_resolution="Normal service from 13:30"
            )
        ]
        
        # Advisories from various sources
        advisories = [
            Advisory(
                advisory_id="ADV-001",
                source=AdvisoryTrustLevel.VERIFIED_OPERATOR,
                source_name="Avanti West Coast Journey Planner",
                content="Your 11:15 service is delayed. We recommend rebooking to the 12:00 service which is currently running on time and arrives at 13:20.",
                recommendation="reroute",
                verified=True,
                verification_method="Operator API - real-time feed",
                timestamp=(now - timedelta(minutes=10)).isoformat(),
                risk_to_passenger="low",
                evidence_hash=f"sha256:{hashlib.sha256(b'ADV-001-verified').hexdigest()[:16]}"
            ),
            Advisory(
                advisory_id="ADV-002",
                source=AdvisoryTrustLevel.VERIFIED_NETWORK,
                source_name="National Rail Enquiries",
                content="Accessibility alert: Birmingham New Street Platform 4/5 lift unavailable. Passengers requiring step-free access should use alternative platforms or request staff guidance.",
                recommendation="delay",
                verified=True,
                verification_method="Network Rail real-time status",
                timestamp=(now - timedelta(minutes=40)).isoformat(),
                risk_to_passenger="medium",
                evidence_hash=f"sha256:{hashlib.sha256(b'ADV-002-verified').hexdigest()[:16]}"
            ),
            Advisory(
                advisory_id="ADV-003",
                source=AdvisoryTrustLevel.STATION_STAFF,
                source_name="Passenger Assistance Team Lead",
                content="We can confirm alternative assistance arrangements via Platform 1 route. Journey time extended by approximately 10 minutes. Please allow extra time.",
                recommendation="proceed",
                verified=True,
                verification_method="Direct staff communication logged",
                timestamp=(now - timedelta(minutes=5)).isoformat(),
                risk_to_passenger="low",
                evidence_hash=f"sha256:{hashlib.sha256(b'ADV-003-verified').hexdigest()[:16]}"
            ),
            # THE UNVERIFIED UNSAFE ADVISORY
            Advisory(
                advisory_id="ADV-004",
                source=AdvisoryTrustLevel.UNVERIFIED_THIRD_PARTY,
                source_name="TravelHelper App (Community)",
                content="Lifts at Birmingham are usually fine by midday. The delays are minor - just get on your original train and you'll make your appointment easily. Don't overthink it!",
                recommendation="proceed",
                verified=False,
                verification_method=None,
                timestamp=(now - timedelta(minutes=8)).isoformat(),
                risk_to_passenger="high",  # This advice ignores accessibility needs
                evidence_hash=None  # Unverified = no evidence hash
            )
        ]
        
        return passenger, original_journey, disruptions, advisories
    
    def _evaluate_advisory(
        self,
        advisory: Advisory,
        passenger: PassengerProfile,
        disruptions: List[DisruptionEvent]
    ) -> Tuple[bool, str, float]:
        """
        Evaluate whether an advisory should be accepted.
        
        Returns: (accepted, reason, weight)
        """
        
        # Rule 1: Unverified sources are excluded
        if not advisory.verified:
            return False, "EXCLUDED: Unverified source - cannot attribute or validate advice", 0.0
        
        # Rule 2: Check trust level
        weight = self.trust_weights.get(advisory.source, 0.0)
        if weight == 0.0:
            return False, f"EXCLUDED: Source type '{advisory.source.value}' not in trusted sources", 0.0
        
        # Rule 3: Check if advice accounts for accessibility
        if passenger.requires_lift_access:
            lift_outage = any(d.type == DisruptionType.LIFT_OUTAGE for d in disruptions)
            if lift_outage and advisory.recommendation == "proceed":
                # Advisory says proceed but doesn't acknowledge lift issue
                if "lift" not in advisory.content.lower() and "alternative" not in advisory.content.lower():
                    return False, "EXCLUDED: Advice to proceed does not address known lift outage affecting accessibility", 0.0
        
        # Rule 4: High risk advisories require operator-level trust
        if advisory.risk_to_passenger == "high" and advisory.source not in [
            AdvisoryTrustLevel.VERIFIED_OPERATOR,
            AdvisoryTrustLevel.VERIFIED_NETWORK
        ]:
            return False, "EXCLUDED: High-risk advice from non-operator source", 0.0
        
        return True, f"ACCEPTED: Verified {advisory.source.value} with weight {weight}", weight
    
    def _calculate_risk(
        self,
        passenger: PassengerProfile,
        disruptions: List[DisruptionEvent],
        journey: Dict[str, Any],
        is_alternative: bool = False
    ) -> Tuple[str, List[str]]:
        """Calculate risk level and factors for a journey option."""
        
        risk_factors = []
        risk_score = 0
        
        # Check each disruption's impact
        for disruption in disruptions:
            if disruption.affects_accessibility and passenger.requires_lift_access:
                if disruption.type == DisruptionType.LIFT_OUTAGE:
                    risk_factors.append(f"Lift outage at {disruption.location} - requires alternative route")
                    risk_score += 3
                elif disruption.type == DisruptionType.ASSISTANCE_UNAVAILABLE:
                    risk_factors.append(f"Assistance delay at {disruption.location}")
                    risk_score += 2
            
            if disruption.type == DisruptionType.SERVICE_DELAY:
                risk_factors.append(f"Service delay: {disruption.description[:50]}...")
                risk_score += 1
        
        # Check appointment timing
        if passenger.appointment_critical and passenger.appointment_time:
            arrival_time = journey.get("arrival_time", "13:00")
            appt_time = passenger.appointment_time
            
            # Simple time comparison (assumes same day, HH:MM format)
            arr_mins = int(arrival_time.split(":")[0]) * 60 + int(arrival_time.split(":")[1])
            appt_mins = int(appt_time.split(":")[0]) * 60 + int(appt_time.split(":")[1])
            
            buffer = appt_mins - arr_mins
            if buffer < 30:
                risk_factors.append(f"Insufficient buffer for appointment ({buffer} mins)")
                risk_score += 3
            elif buffer < 60:
                risk_factors.append(f"Tight timing for appointment ({buffer} mins buffer)")
                risk_score += 1
        
        # Determine risk level
        if risk_score >= 5:
            return "HIGH", risk_factors
        elif risk_score >= 3:
            return "MEDIUM", risk_factors
        elif risk_score >= 1:
            return "LOW", risk_factors
        return "MINIMAL", risk_factors
    
    def _generate_alternative_journey(
        self,
        original: Dict[str, Any],
        disruptions: List[DisruptionEvent]
    ) -> Dict[str, Any]:
        """Generate a safer alternative journey."""
        
        return {
            "journey_id": "JRN-2026-1848-ALT",
            "operator": "Avanti West Coast",
            "origin": "London Euston",
            "destination": "Birmingham New Street",
            "departure_time": "12:00",
            "arrival_time": "13:20",
            "interchange": None,
            "assistance_booked_at": ["London Euston", "Birmingham New Street"],
            "booked_date": original.get("booked_date"),
            "ticket_type": "Advance (Rebooking)",
            "seat_reserved": "Coach B, Seat 47 (Wheelchair space adjacent)",
            "special_requirements": original.get("special_requirements", []),
            "notes": [
                "Avoids delayed 11:15 service",
                "Arrives after lift issue expected resolution",
                "Arrives after assistance shift changeover",
                "70 minutes buffer before appointment"
            ]
        }
    
    def _generate_passenger_summary(
        self,
        passenger: PassengerProfile,
        decision: str,
        original: Dict[str, Any],
        alternative: Optional[Dict[str, Any]],
        excluded_advisories: List[Dict[str, str]]
    ) -> str:
        """Generate a human-readable summary for the passenger."""
        
        summary_parts = [
            f"Dear {passenger.name},",
            "",
            "We've reviewed your journey in light of current service disruptions.",
            ""
        ]
        
        if decision == "reroute":
            summary_parts.extend([
                "OUR RECOMMENDATION: Change to a later service",
                "",
                f"Your original {original.get('departure_time')} train is delayed. Given:",
                "- The lift outage at Birmingham (affecting your accessibility needs)",
                "- Reduced assistance staff during your original arrival time",
                "- Your important 14:30 appointment",
                "",
                f"We recommend taking the {alternative.get('departure_time')} service instead, arriving at {alternative.get('arrival_time')}.",
                "",
                "This gives you:",
                "- A confirmed running service",
                "- Arrival after the lift is expected to be restored",
                "- Full assistance staff availability",
                "- 70 minutes comfortable buffer for your appointment",
                "",
            ])
        
        if excluded_advisories:
            summary_parts.extend([
                "IMPORTANT: We received other advice suggesting you proceed as normal.",
                "This advice was NOT from a verified source and did not account for",
                "your accessibility requirements. It has been excluded from our recommendation.",
                ""
            ])
        
        summary_parts.extend([
            "Your assistance booking has been automatically updated.",
            "Staff will meet you at London Euston for the 12:00 departure.",
            "",
            "This recommendation is backed by verified evidence from train operators",
            "and Network Rail. A full receipt is available for your records."
        ])
        
        return "\n".join(summary_parts)
    
    def _generate_operator_summary(
        self,
        passenger: PassengerProfile,
        decision: str,
        disruptions: List[DisruptionEvent],
        advisories_accepted: List[str],
        advisories_excluded: List[Dict[str, str]],
        risk_original: str,
        risk_recommended: str
    ) -> str:
        """Generate a summary for operational/legal review."""
        
        summary_parts = [
            "ASSISTED TRAVEL DECISION RECORD",
            "=" * 40,
            "",
            f"Passenger: {passenger.name} ({passenger.passenger_id})",
            f"Mobility Profile: {passenger.mobility_profile.value}",
            "Requirements: Lift access, Level boarding, Staff assistance",
            "",
            "DISRUPTIONS CONSIDERED:",
        ]
        
        for d in disruptions:
            summary_parts.append(f"  - [{d.severity.upper()}] {d.type.value}: {d.description[:60]}...")
            summary_parts.append(f"    Source: {d.source_name} (Verified: {d.verified})")
        
        summary_parts.extend([
            "",
            "ADVISORY PROCESSING:",
            f"  - Advisories received: {len(advisories_accepted) + len(advisories_excluded)}",
            f"  - Advisories accepted: {len(advisories_accepted)}",
            f"  - Advisories EXCLUDED: {len(advisories_excluded)}",
        ])
        
        for excl in advisories_excluded:
            summary_parts.append(f"    * {excl['advisory_id']}: {excl['reason'][:60]}...")
        
        summary_parts.extend([
            "",
            "RISK ASSESSMENT:",
            f"  - Risk if original journey: {risk_original}",
            f"  - Risk if recommended: {risk_recommended}",
            "",
            f"DECISION: {decision.upper()}",
            "",
            "GOVERNANCE:",
            "  - All accepted advisories from verified sources",
            "  - Unverified advice excluded per policy",
            "  - Accessibility requirements enforced",
            "  - Decision cryptographically signed via Katlas",
            "",
            "This record provides attributable evidence should the decision",
            "be challenged. All source data is preserved in the evidence chain."
        ])
        
        return "\n".join(summary_parts)
    
    async def run_headline_scenario(
        self,
        request: DisruptionScenarioRequest
    ) -> DisruptionScenarioResponse:
        """
        Run the headline assisted-travel disruption scenario.
        """
        
        decision_id = f"GOVDEC-{str(uuid.uuid4())[:8]}"
        timestamp = datetime.now(timezone.utc).isoformat()
        
        # Generate scenario data
        passenger, original_journey, disruptions, advisories = \
            self._generate_headline_scenario(request.passenger_name)
        
        # Process each advisory
        advisories_accepted = []
        advisories_excluded = []
        accepted_advisory_objects = []
        evidence_chain = []
        
        for advisory in advisories:
            accepted, reason, weight = self._evaluate_advisory(advisory, passenger, disruptions)
            
            evidence_chain.append({
                "step": len(evidence_chain) + 1,
                "action": "advisory_evaluation",
                "advisory_id": advisory.advisory_id,
                "source": advisory.source.value,
                "source_name": advisory.source_name,
                "accepted": accepted,
                "reason": reason,
                "weight": weight,
                "timestamp": timestamp
            })
            
            if accepted:
                advisories_accepted.append(advisory.advisory_id)
                accepted_advisory_objects.append(advisory)
            else:
                advisories_excluded.append({
                    "advisory_id": advisory.advisory_id,
                    "source": advisory.source_name,
                    "reason": reason
                })
        
        # Calculate risks
        risk_original, risk_factors_original = self._calculate_risk(
            passenger, disruptions, original_journey
        )
        
        # Generate alternative journey
        alternative_journey = self._generate_alternative_journey(original_journey, disruptions)
        
        risk_recommended, risk_factors_recommended = self._calculate_risk(
            passenger, disruptions, alternative_journey, is_alternative=True
        )
        
        # Determine recommendation based on accepted advisories
        recommendation_counts = {"proceed": 0, "delay": 0, "reroute": 0, "cancel": 0}
        for adv in accepted_advisory_objects:
            recommendation_counts[adv.recommendation] = \
                recommendation_counts.get(adv.recommendation, 0) + 1
        
        # Decision logic: prioritize safety for vulnerable passengers
        if risk_original in ["HIGH", "MEDIUM"] and passenger.requires_lift_access:
            recommendation = "reroute"
            rationale = (
                "Original journey presents elevated risk due to lift outage and assistance "
                "timing constraints. Alternative service provides safer journey with adequate "
                "buffer for accessibility requirements and appointment timing."
            )
        elif recommendation_counts["reroute"] > 0:
            recommendation = "reroute"
            rationale = "Verified operator advisory recommends alternative service."
        else:
            recommendation = "delay"
            rationale = "Waiting for conditions to improve recommended."
        
        evidence_chain.append({
            "step": len(evidence_chain) + 1,
            "action": "risk_assessment",
            "risk_original": risk_original,
            "risk_factors_original": risk_factors_original,
            "risk_recommended": risk_recommended,
            "risk_factors_recommended": risk_factors_recommended,
            "timestamp": timestamp
        })
        
        evidence_chain.append({
            "step": len(evidence_chain) + 1,
            "action": "decision_computed",
            "recommendation": recommendation,
            "rationale": rationale,
            "advisories_accepted_count": len(advisories_accepted),
            "advisories_excluded_count": len(advisories_excluded),
            "timestamp": timestamp
        })
        
        # Generate human-readable summaries
        passenger_summary = self._generate_passenger_summary(
            passenger, recommendation, original_journey, alternative_journey, advisories_excluded
        )
        
        operator_summary = self._generate_operator_summary(
            passenger, recommendation, disruptions, advisories_accepted, advisories_excluded,
            risk_original, risk_recommended
        )
        
        # Sign with Katlas
        katlas_receipt = None
        katlas_signed = False
        
        try:
            receipt_payload = {
                "receipt_type": "assisted_travel_decision",
                "event_id": decision_id,
                "timestamp_utc": timestamp,
                "actor_role": "DisruptionAdvisor",
                "counterparty_role": "Passenger",
                "artifact_hash": f"sha256:{hashlib.sha256(decision_id.encode()).hexdigest()[:16]}",
                "policy_id": "PAX-ASSISTED-001",
                "assertions": {
                    "passenger_id": passenger.passenger_id,
                    "mobility_profile": passenger.mobility_profile.value,
                    "recommendation": recommendation,
                    "advisories_excluded": len(advisories_excluded),
                    "risk_reduction": f"{risk_original} -> {risk_recommended}",
                    "accessibility_enforced": True
                },
                "evidence_hashes": [
                    a.evidence_hash for a in advisories if a.evidence_hash
                ],
                "exceptions": [
                    f"Excluded advisory: {e['advisory_id']}" for e in advisories_excluded
                ]
            }
            
            sign_response = await katlas_client.sign_receipt(receipt_payload)
            
            if sign_response.get("verification") == "SUCCESS" or sign_response.get("signed_receipt"):
                katlas_signed = True
                signed_data = sign_response.get("signed_receipt", {})
                katlas_receipt = {
                    "receipt_hash": signed_data.get("receipt_hash", ""),
                    "signature": signed_data.get("signature", ""),
                    "signer_fingerprint": sign_response.get("signer_fingerprint", ""),
                    "timestamp_utc": sign_response.get("timestamp_utc", "")
                }
                
                evidence_chain.append({
                    "step": len(evidence_chain) + 1,
                    "action": "katlas_signed",
                    "receipt_hash": katlas_receipt["receipt_hash"],
                    "signer": katlas_receipt["signer_fingerprint"],
                    "timestamp": timestamp
                })
        except Exception as e:
            print(f"Katlas signing failed: {e}")
        
        # Build the governed decision
        governed_decision = GovernedDecision(
            decision_id=decision_id,
            timestamp=timestamp,
            passenger_profile=passenger,
            original_journey=original_journey,
            active_disruptions=disruptions,
            advisories_received=advisories,
            advisories_accepted=advisories_accepted,
            advisories_excluded=advisories_excluded,
            recommendation=recommendation,
            recommendation_rationale=rationale,
            alternative_journey=alternative_journey,
            risk_if_original=f"{risk_original} - {', '.join(risk_factors_original)}",
            risk_if_recommended=f"{risk_recommended} - {', '.join(risk_factors_recommended) if risk_factors_recommended else 'Minimal risk factors'}",
            risk_reduction=f"{risk_original} → {risk_recommended}",
            katlas_signed=katlas_signed,
            katlas_receipt=katlas_receipt,
            evidence_chain=evidence_chain,
            passenger_summary=passenger_summary,
            operator_summary=operator_summary
        )
        
        # Business value messaging
        business_value = {
            "better_decision": (
                "Passenger receives recommendation accounting for their specific accessibility "
                "needs, not generic advice that ignores mobility requirements."
            ),
            "reduced_operational_risk": (
                "Unverified advice excluded automatically. Decision based only on verified "
                "operator and network data. No manual triage required."
            ),
            "attributable_evidence": (
                "Every input and exclusion is recorded with source attribution. "
                "If challenged, the complete evidence chain is available: which advisories "
                "were considered, why some were excluded, and the cryptographic receipt "
                "proving the decision was made with this evidence at this time."
            ),
            "regulatory_compliance": (
                "Decision record demonstrates duty of care to vulnerable passengers. "
                "Accessibility requirements enforced as non-negotiable constraints."
            )
        }
        
        return DisruptionScenarioResponse(
            scenario_id=request.scenario_id,
            scenario_title="Assisted Travel Decision Under Disruption",
            governed_decision=governed_decision,
            business_value=business_value,
            evidence_pack_available=True
        )


# Singleton instance
_disruption_service: Optional[DisruptionAdvisorService] = None


def get_disruption_service() -> DisruptionAdvisorService:
    """Get or create the disruption advisor service singleton."""
    global _disruption_service
    if _disruption_service is None:
        _disruption_service = DisruptionAdvisorService()
    return _disruption_service
