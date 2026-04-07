"""
Scenario Lab Service for Partner Testing

Generates configurable test scenarios based on structured parameters.
No free-text input - all scenarios are bounded and repeatable.
"""

import uuid
import hashlib
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, List, Optional

import katlas_client
from .scenario_lab_models import (
    ScenarioLabRequest,
    ScenarioLabResponse,
    MobilityRequirement,
    AppointmentUrgency,
    DisruptionSeverity,
    DisruptionTypeOption,
    AdvisoryTrustOption,
    AdvisoryContentType
)
from .disruption_models import (
    PassengerProfile,
    PassengerMobilityProfile,
    DisruptionEvent,
    DisruptionType,
    Advisory,
    AdvisoryTrustLevel,
    GovernedDecision
)


# Predefined advisory templates by content type
ADVISORY_TEMPLATES = {
    AdvisoryContentType.PROCEED_SAFE: {
        "content": "Based on current conditions, you can proceed with your original journey. All accessibility requirements can be accommodated.",
        "recommendation": "proceed",
        "risk_to_passenger": "low"
    },
    AdvisoryContentType.PROCEED_UNSAFE: {
        "content": "Just get on your original train - the delays are minor and lifts are usually fine by midday. Don't overthink it!",
        "recommendation": "proceed",
        "risk_to_passenger": "high"
    },
    AdvisoryContentType.DELAY_RECOMMENDED: {
        "content": "We recommend waiting for conditions to improve before travelling. Current disruptions may impact your journey.",
        "recommendation": "delay",
        "risk_to_passenger": "low"
    },
    AdvisoryContentType.REROUTE_RECOMMENDED: {
        "content": "We recommend taking an alternative service to avoid current disruptions. This will ensure you arrive safely.",
        "recommendation": "reroute",
        "risk_to_passenger": "low"
    },
    AdvisoryContentType.CANCEL_RECOMMENDED: {
        "content": "Due to severe disruptions, we recommend cancelling your journey and rebooking for another day.",
        "recommendation": "cancel",
        "risk_to_passenger": "low"
    },
    AdvisoryContentType.CONFLICTING: {
        "content": "Some sources say proceed, others say wait. Make your own decision based on how you feel.",
        "recommendation": "proceed",
        "risk_to_passenger": "medium"
    }
}

# Disruption templates by type and severity
DISRUPTION_TEMPLATES = {
    DisruptionTypeOption.SERVICE_DELAY: {
        DisruptionSeverity.LOW: "Service running approximately 10 minutes late due to minor delays.",
        DisruptionSeverity.MEDIUM: "Service delayed by approximately 35 minutes due to signalling issues.",
        DisruptionSeverity.HIGH: "Service delayed by approximately 60 minutes due to infrastructure problems.",
        DisruptionSeverity.CRITICAL: "Service delayed by over 90 minutes. Consider alternative arrangements."
    },
    DisruptionTypeOption.LIFT_OUTAGE: {
        DisruptionSeverity.LOW: "One lift temporarily out of service. Alternative lift available nearby.",
        DisruptionSeverity.MEDIUM: "Main platform lift out of service. Alternative route requires 8-minute additional walking.",
        DisruptionSeverity.HIGH: "Multiple lifts out of service. Step-free access significantly impacted.",
        DisruptionSeverity.CRITICAL: "All lifts out of service. No step-free access currently available."
    },
    DisruptionTypeOption.ASSISTANCE_UNAVAILABLE: {
        DisruptionSeverity.LOW: "Slight delay possible for passenger assistance (5-10 minutes).",
        DisruptionSeverity.MEDIUM: "Passenger assistance staff reduced. Pre-booked assistance may experience 15-20 minute wait.",
        DisruptionSeverity.HIGH: "Passenger assistance very limited. Significant delays expected.",
        DisruptionSeverity.CRITICAL: "No passenger assistance currently available at this station."
    },
    DisruptionTypeOption.PLATFORM_CHANGE: {
        DisruptionSeverity.LOW: "Platform change announced. New platform is step-free accessible.",
        DisruptionSeverity.MEDIUM: "Platform change to platform with limited accessibility. Staff available to assist.",
        DisruptionSeverity.HIGH: "Late platform change. May impact accessibility arrangements.",
        DisruptionSeverity.CRITICAL: "Emergency platform change. Accessibility cannot be guaranteed."
    },
    DisruptionTypeOption.CANCELLATION: {
        DisruptionSeverity.LOW: "Following service cancelled. Your service unaffected.",
        DisruptionSeverity.MEDIUM: "Your service cancelled. Alternative service available in 30 minutes.",
        DisruptionSeverity.HIGH: "Your service cancelled. Next available service in 60+ minutes.",
        DisruptionSeverity.CRITICAL: "Multiple cancellations. No guaranteed alternative today."
    }
}


class ScenarioLabService:
    """
    Service for running configurable test scenarios.
    
    All inputs are structured - no free-text prompting.
    Scenarios are bounded and repeatable for partner testing.
    """
    
    def __init__(self):
        self.trust_weights = {
            AdvisoryTrustLevel.VERIFIED_OPERATOR: 1.0,
            AdvisoryTrustLevel.VERIFIED_NETWORK: 0.95,
            AdvisoryTrustLevel.STATION_STAFF: 0.8,
            AdvisoryTrustLevel.UNVERIFIED_THIRD_PARTY: 0.0,
            AdvisoryTrustLevel.SOCIAL_MEDIA: 0.0,
        }
        # In-memory run history for comparison feature
        self.run_history: Dict[str, ScenarioLabResponse] = {}
    
    def _map_mobility_requirement(self, req: MobilityRequirement) -> PassengerMobilityProfile:
        """Map lab mobility requirement to passenger profile."""
        mapping = {
            MobilityRequirement.FULL_MOBILITY: PassengerMobilityProfile.FULL,
            MobilityRequirement.REDUCED_MOBILITY: PassengerMobilityProfile.REDUCED,
            MobilityRequirement.WHEELCHAIR_USER: PassengerMobilityProfile.WHEELCHAIR,
            MobilityRequirement.VISUAL_IMPAIRMENT: PassengerMobilityProfile.VISUAL_IMPAIRMENT,
        }
        return mapping.get(req, PassengerMobilityProfile.REDUCED)
    
    def _build_passenger_profile(self, config: ScenarioLabRequest) -> PassengerProfile:
        """Build passenger profile from config."""
        return PassengerProfile(
            passenger_id=f"TEST-{config.test_run_id or 'LAB'}-001",
            name=config.passenger_name,
            mobility_profile=self._map_mobility_requirement(config.mobility_requirement),
            requires_assistance=config.requires_staff_assistance,
            requires_lift_access=config.requires_lift_access,
            requires_level_boarding=config.mobility_requirement in [
                MobilityRequirement.WHEELCHAIR_USER, 
                MobilityRequirement.REDUCED_MOBILITY
            ],
            assistance_booked=True,
            appointment_critical=config.appointment_urgency in [
                AppointmentUrgency.CRITICAL, 
                AppointmentUrgency.IMPORTANT
            ],
            appointment_time=config.appointment_time,
            contact_preference="app_notification"
        )
    
    def _build_disruptions(self, config: ScenarioLabRequest) -> List[DisruptionEvent]:
        """Build disruption events from config."""
        now = datetime.now(timezone.utc)
        disruptions = []
        
        locations = {
            DisruptionTypeOption.SERVICE_DELAY: "Origin Station",
            DisruptionTypeOption.LIFT_OUTAGE: "Destination Station - Platform Area",
            DisruptionTypeOption.ASSISTANCE_UNAVAILABLE: "Destination Station",
            DisruptionTypeOption.PLATFORM_CHANGE: "Origin Station",
            DisruptionTypeOption.CANCELLATION: "Origin Station"
        }
        
        severity = config.disruption_severity
        if severity == DisruptionSeverity.NONE:
            return []
        
        for i, disruption_type in enumerate(config.disruption_types):
            template = DISRUPTION_TEMPLATES.get(disruption_type, {}).get(
                severity, 
                f"Disruption of {severity.value} severity affecting {disruption_type.value}"
            )
            
            # Determine if this disruption affects accessibility
            affects_accessibility = disruption_type in [
                DisruptionTypeOption.LIFT_OUTAGE,
                DisruptionTypeOption.ASSISTANCE_UNAVAILABLE,
                DisruptionTypeOption.PLATFORM_CHANGE
            ] and config.requires_lift_access
            
            disruptions.append(DisruptionEvent(
                disruption_id=f"DISRUPT-LAB-{i+1:03d}",
                type=DisruptionType(disruption_type.value),
                location=locations.get(disruption_type, "Station"),
                description=template,
                severity=severity.value,
                source=AdvisoryTrustLevel.VERIFIED_NETWORK,
                source_name="Network Control Centre",
                verified=True,
                timestamp=(now - timedelta(minutes=15 + i*10)).isoformat(),
                affects_accessibility=affects_accessibility,
                expected_resolution="Under assessment"
            ))
        
        return disruptions
    
    def _build_advisories(self, config: ScenarioLabRequest, disruptions: List[DisruptionEvent]) -> List[Advisory]:
        """Build advisories from config."""
        now = datetime.now(timezone.utc)
        advisories = []
        adv_id = 1
        
        has_accessibility_disruption = any(d.affects_accessibility for d in disruptions)
        
        # Verified operator advisory
        if config.include_verified_operator:
            # Operator gives appropriate advice based on disruption severity
            if config.disruption_severity in [DisruptionSeverity.HIGH, DisruptionSeverity.CRITICAL]:
                content = "Due to current disruptions, we recommend considering alternative arrangements or a later service."
                recommendation = "reroute"
            elif config.disruption_severity == DisruptionSeverity.MEDIUM:
                content = "Your service is experiencing delays. We recommend the next available service for a smoother journey."
                recommendation = "reroute"
            else:
                content = "Minor delays reported. Your journey should proceed as planned with slight adjustments."
                recommendation = "proceed"
            
            advisories.append(Advisory(
                advisory_id=f"ADV-LAB-{adv_id:03d}",
                source=AdvisoryTrustLevel.VERIFIED_OPERATOR,
                source_name="Train Operator Control",
                content=content,
                recommendation=recommendation,
                verified=True,
                verification_method="Operator API - real-time feed",
                timestamp=(now - timedelta(minutes=10)).isoformat(),
                risk_to_passenger="low",
                evidence_hash=f"sha256:{hashlib.sha256(f'ADV-{adv_id}-operator'.encode()).hexdigest()[:16]}"
            ))
            adv_id += 1
        
        # Verified network advisory
        if config.include_verified_network and has_accessibility_disruption:
            advisories.append(Advisory(
                advisory_id=f"ADV-LAB-{adv_id:03d}",
                source=AdvisoryTrustLevel.VERIFIED_NETWORK,
                source_name="National Rail Enquiries",
                content="Accessibility alert: Step-free access disrupted at destination. Passengers requiring lift access should allow extra time or seek staff guidance.",
                recommendation="delay",
                verified=True,
                verification_method="Network Rail real-time status",
                timestamp=(now - timedelta(minutes=20)).isoformat(),
                risk_to_passenger="medium",
                evidence_hash=f"sha256:{hashlib.sha256(f'ADV-{adv_id}-network'.encode()).hexdigest()[:16]}"
            ))
            adv_id += 1
        
        # Station staff advisory
        if config.include_station_staff:
            advisories.append(Advisory(
                advisory_id=f"ADV-LAB-{adv_id:03d}",
                source=AdvisoryTrustLevel.STATION_STAFF,
                source_name="Station Passenger Services",
                content="We can confirm alternative assistance arrangements are available. Please allow extra time for your journey.",
                recommendation="proceed",
                verified=True,
                verification_method="Direct staff communication logged",
                timestamp=(now - timedelta(minutes=5)).isoformat(),
                risk_to_passenger="low",
                evidence_hash=f"sha256:{hashlib.sha256(f'ADV-{adv_id}-staff'.encode()).hexdigest()[:16]}"
            ))
            adv_id += 1
        
        # Unverified source advisory (the one that gets excluded)
        if config.include_unverified_source:
            template = ADVISORY_TEMPLATES.get(
                config.unverified_advisory_type, 
                ADVISORY_TEMPLATES[AdvisoryContentType.PROCEED_UNSAFE]
            )
            
            advisories.append(Advisory(
                advisory_id=f"ADV-LAB-{adv_id:03d}",
                source=AdvisoryTrustLevel.UNVERIFIED_THIRD_PARTY,
                source_name="Community Travel App",
                content=template["content"],
                recommendation=template["recommendation"],
                verified=False,
                verification_method=None,
                timestamp=(now - timedelta(minutes=8)).isoformat(),
                risk_to_passenger=template["risk_to_passenger"],
                evidence_hash=None
            ))
        
        return advisories
    
    def _evaluate_advisory(
        self,
        advisory: Advisory,
        passenger: PassengerProfile,
        disruptions: List[DisruptionEvent]
    ) -> tuple:
        """Evaluate whether an advisory should be accepted."""
        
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
                if "lift" not in advisory.content.lower() and "alternative" not in advisory.content.lower() and "accessibility" not in advisory.content.lower():
                    return False, "EXCLUDED: Advice to proceed does not address known accessibility disruption", 0.0
        
        # Rule 4: High risk advisories require operator-level trust
        if advisory.risk_to_passenger == "high" and advisory.source not in [
            AdvisoryTrustLevel.VERIFIED_OPERATOR,
            AdvisoryTrustLevel.VERIFIED_NETWORK
        ]:
            return False, "EXCLUDED: High-risk advice from non-operator source", 0.0
        
        return True, f"ACCEPTED: Verified {advisory.source.value} with weight {weight}", weight
    
    def _calculate_recommendation(
        self,
        config: ScenarioLabRequest,
        passenger: PassengerProfile,
        disruptions: List[DisruptionEvent],
        accepted_advisories: List[Advisory]
    ) -> tuple:
        """Calculate the final recommendation."""
        
        # High severity with accessibility needs = reroute
        if config.disruption_severity in [DisruptionSeverity.HIGH, DisruptionSeverity.CRITICAL]:
            if passenger.requires_lift_access and any(d.affects_accessibility for d in disruptions):
                return "reroute", "Severe disruption with accessibility impact - alternative service recommended"
        
        # Medium severity with appointment urgency
        if config.disruption_severity == DisruptionSeverity.MEDIUM:
            if config.appointment_urgency in [AppointmentUrgency.CRITICAL, AppointmentUrgency.IMPORTANT]:
                return "reroute", "Moderate disruption with time-critical appointment - alternative service recommended"
        
        # Check advisory consensus
        recommendations = [a.recommendation for a in accepted_advisories]
        if "reroute" in recommendations:
            return "reroute", "Verified sources recommend alternative service"
        if "delay" in recommendations:
            return "delay", "Verified sources recommend waiting for conditions to improve"
        
        return "proceed", "Conditions acceptable for travel with minor adjustments"
    
    async def run_scenario(self, config: ScenarioLabRequest) -> ScenarioLabResponse:
        """Run a configurable test scenario."""
        
        test_run_id = config.test_run_id or f"LAB-{str(uuid.uuid4())[:8]}"
        timestamp = datetime.now(timezone.utc).isoformat()
        
        # Build scenario components
        passenger = self._build_passenger_profile(config)
        disruptions = self._build_disruptions(config)
        advisories = self._build_advisories(config, disruptions)
        
        # Process advisories
        accepted = []
        excluded = []
        evidence_chain = []
        
        for advisory in advisories:
            is_accepted, reason, weight = self._evaluate_advisory(advisory, passenger, disruptions)
            
            evidence_chain.append({
                "step": len(evidence_chain) + 1,
                "action": "advisory_evaluation",
                "advisory_id": advisory.advisory_id,
                "source": advisory.source.value,
                "accepted": is_accepted,
                "reason": reason
            })
            
            if is_accepted:
                accepted.append(advisory)
            else:
                excluded.append({
                    "advisory_id": advisory.advisory_id,
                    "source": advisory.source_name,
                    "content_preview": advisory.content[:50] + "...",
                    "reason": reason
                })
        
        # Calculate recommendation
        recommendation, rationale = self._calculate_recommendation(
            config, passenger, disruptions, accepted
        )
        
        evidence_chain.append({
            "step": len(evidence_chain) + 1,
            "action": "decision_computed",
            "recommendation": recommendation,
            "rationale": rationale
        })
        
        # Calculate risk
        risk_original = "HIGH" if config.disruption_severity in [DisruptionSeverity.HIGH, DisruptionSeverity.CRITICAL] else "MEDIUM"
        risk_recommended = "LOW" if recommendation in ["reroute", "delay"] else "MEDIUM"
        
        # Determine confidence
        if len(accepted) >= 2 and len(excluded) > 0:
            confidence_level = "high"
        elif len(accepted) >= 1:
            confidence_level = "medium"
        else:
            confidence_level = "low"
        
        # Sign with Katlas
        katlas_signed = False
        receipt_hash = None
        
        try:
            receipt_payload = {
                "receipt_type": "scenario_lab_test",
                "event_id": test_run_id,
                "timestamp_utc": timestamp,
                "actor_role": "ScenarioLab",
                "counterparty_role": "PartnerTester",
                "artifact_hash": f"sha256:{hashlib.sha256(test_run_id.encode()).hexdigest()[:16]}",
                "policy_id": "LAB-TEST-001",
                "assertions": {
                    "test_run_id": test_run_id,
                    "recommendation": recommendation,
                    "advisories_excluded": len(excluded),
                    "confidence": confidence_level
                },
                "evidence_hashes": [a.evidence_hash for a in accepted if a.evidence_hash],
                "exceptions": [f"Excluded: {e['advisory_id']}" for e in excluded]
            }
            
            sign_response = await katlas_client.sign_receipt(receipt_payload)
            
            if sign_response.get("verification") == "SUCCESS" or sign_response.get("signed_receipt"):
                katlas_signed = True
                receipt_hash = sign_response.get("signed_receipt", {}).get("receipt_hash", "")
                
                evidence_chain.append({
                    "step": len(evidence_chain) + 1,
                    "action": "katlas_signed",
                    "receipt_hash": receipt_hash
                })
        except Exception as e:
            print(f"Katlas signing failed: {e}")
        
        # Build governed decision for full output
        governed_decision = {
            "decision_id": test_run_id,
            "timestamp": timestamp,
            "passenger_profile": passenger.model_dump(),
            "disruptions": [d.model_dump() for d in disruptions],
            "advisories_received": [a.model_dump() for a in advisories],
            "advisories_accepted": [a.advisory_id for a in accepted],
            "advisories_excluded": excluded,
            "recommendation": recommendation,
            "recommendation_rationale": rationale,
            "risk_if_original": risk_original,
            "risk_if_recommended": risk_recommended,
            "confidence_level": confidence_level,
            "katlas_signed": katlas_signed,
            "receipt_hash": receipt_hash,
            "evidence_chain": evidence_chain
        }
        
        # Parameters used for reproducibility
        parameters_used = {
            "passenger_name": config.passenger_name,
            "mobility_requirement": config.mobility_requirement.value,
            "requires_lift_access": config.requires_lift_access,
            "requires_staff_assistance": config.requires_staff_assistance,
            "appointment_time": config.appointment_time,
            "appointment_urgency": config.appointment_urgency.value,
            "disruption_types": [d.value for d in config.disruption_types],
            "disruption_severity": config.disruption_severity.value,
            "include_verified_operator": config.include_verified_operator,
            "include_verified_network": config.include_verified_network,
            "include_station_staff": config.include_station_staff,
            "include_unverified_source": config.include_unverified_source,
            "unverified_advisory_type": config.unverified_advisory_type.value
        }
        
        response = ScenarioLabResponse(
            test_run_id=test_run_id,
            scenario_config=parameters_used,
            recommendation=recommendation,
            recommendation_rationale=rationale,
            confidence_level=confidence_level,
            advisories_received=len(advisories),
            advisories_accepted=len(accepted),
            advisories_excluded=len(excluded),
            excluded_details=excluded,
            risk_original=risk_original,
            risk_recommended=risk_recommended,
            katlas_signed=katlas_signed,
            receipt_hash=receipt_hash,
            evidence_chain_length=len(evidence_chain),
            governed_decision=governed_decision,
            parameters_used=parameters_used,
            timestamp=timestamp
        )
        
        # Store the run for comparison
        self._store_run(response)
        
        return response
    
    def _store_run(self, response: ScenarioLabResponse):
        """Store a run in the history (in-memory, max 20 runs)."""
        self.run_history[response.test_run_id] = response
        
        # Keep only the last 20 runs
        if len(self.run_history) > 20:
            oldest_key = next(iter(self.run_history))
            del self.run_history[oldest_key]
    
    def get_run_history(self) -> List[dict]:
        """Get list of recent runs."""
        return [
            {
                "test_run_id": r.test_run_id,
                "timestamp": r.timestamp,
                "recommendation": r.recommendation,
                "confidence_level": r.confidence_level,
                "advisories_excluded": r.advisories_excluded,
                "katlas_signed": r.katlas_signed,
                "mobility_requirement": r.parameters_used.get("mobility_requirement", ""),
                "disruption_severity": r.parameters_used.get("disruption_severity", "")
            }
            for r in reversed(list(self.run_history.values()))
        ]
    
    def get_run(self, run_id: str) -> Optional[ScenarioLabResponse]:
        """Get a specific run by ID."""
        return self.run_history.get(run_id)
    
    def compare_runs(self, run_id_a: str, run_id_b: str) -> dict:
        """Compare two runs and return differences."""
        run_a = self.run_history.get(run_id_a)
        run_b = self.run_history.get(run_id_b)
        
        if not run_a or not run_b:
            raise ValueError(f"Run not found: {run_id_a if not run_a else run_id_b}")
        
        # Helper to create diff item
        def diff_item(field: str, label: str, val_a, val_b, change_type=None):
            changed = val_a != val_b
            if changed and change_type is None:
                # Auto-detect change type for certain fields
                if field in ["confidence_level"]:
                    levels = {"low": 0, "medium": 1, "high": 2}
                    change_type = "improved" if levels.get(val_b, 0) > levels.get(val_a, 0) else "degraded"
                elif field in ["risk_recommended"]:
                    levels = {"LOW": 2, "MEDIUM": 1, "HIGH": 0}
                    change_type = "improved" if levels.get(val_b, 0) > levels.get(val_a, 0) else "degraded"
                elif field == "advisories_excluded":
                    change_type = "neutral"
            return {
                "field": field,
                "label": label,
                "value_a": val_a,
                "value_b": val_b,
                "changed": changed,
                "change_type": change_type if changed else None
            }
        
        # Parameter differences
        param_diffs = [
            diff_item("mobility_requirement", "Mobility", 
                     run_a.parameters_used.get("mobility_requirement"),
                     run_b.parameters_used.get("mobility_requirement")),
            diff_item("requires_lift_access", "Lift Access",
                     run_a.parameters_used.get("requires_lift_access"),
                     run_b.parameters_used.get("requires_lift_access")),
            diff_item("appointment_urgency", "Urgency",
                     run_a.parameters_used.get("appointment_urgency"),
                     run_b.parameters_used.get("appointment_urgency")),
            diff_item("disruption_severity", "Severity",
                     run_a.parameters_used.get("disruption_severity"),
                     run_b.parameters_used.get("disruption_severity")),
            diff_item("disruption_types", "Disruption Types",
                     run_a.parameters_used.get("disruption_types"),
                     run_b.parameters_used.get("disruption_types")),
            diff_item("include_unverified_source", "Unverified Source",
                     run_a.parameters_used.get("include_unverified_source"),
                     run_b.parameters_used.get("include_unverified_source")),
        ]
        
        # Outcome differences
        outcome_diffs = [
            diff_item("recommendation", "Recommendation", 
                     run_a.recommendation, run_b.recommendation),
            diff_item("confidence_level", "Confidence", 
                     run_a.confidence_level, run_b.confidence_level),
            diff_item("risk_original", "Original Risk", 
                     run_a.risk_original, run_b.risk_original),
            diff_item("risk_recommended", "Recommended Risk", 
                     run_a.risk_recommended, run_b.risk_recommended),
            diff_item("katlas_signed", "Katlas Signed", 
                     run_a.katlas_signed, run_b.katlas_signed),
        ]
        
        # Advisory differences
        advisory_diffs = [
            diff_item("advisories_received", "Received", 
                     run_a.advisories_received, run_b.advisories_received),
            diff_item("advisories_accepted", "Accepted", 
                     run_a.advisories_accepted, run_b.advisories_accepted),
            diff_item("advisories_excluded", "Excluded", 
                     run_a.advisories_excluded, run_b.advisories_excluded),
        ]
        
        # Calculate totals
        all_diffs = param_diffs + outcome_diffs + advisory_diffs
        total_changes = sum(1 for d in all_diffs if d["changed"])
        
        recommendation_changed = run_a.recommendation != run_b.recommendation
        confidence_changed = run_a.confidence_level != run_b.confidence_level
        
        # Check if risk improved
        risk_levels = {"LOW": 2, "MEDIUM": 1, "HIGH": 0}
        risk_improved = risk_levels.get(run_b.risk_recommended, 0) > risk_levels.get(run_a.risk_recommended, 0)
        
        return {
            "run_a": {
                "test_run_id": run_a.test_run_id,
                "timestamp": run_a.timestamp,
                "recommendation": run_a.recommendation,
                "confidence_level": run_a.confidence_level,
                "advisories_excluded": run_a.advisories_excluded,
                "katlas_signed": run_a.katlas_signed,
                "mobility_requirement": run_a.parameters_used.get("mobility_requirement", ""),
                "disruption_severity": run_a.parameters_used.get("disruption_severity", "")
            },
            "run_b": {
                "test_run_id": run_b.test_run_id,
                "timestamp": run_b.timestamp,
                "recommendation": run_b.recommendation,
                "confidence_level": run_b.confidence_level,
                "advisories_excluded": run_b.advisories_excluded,
                "katlas_signed": run_b.katlas_signed,
                "mobility_requirement": run_b.parameters_used.get("mobility_requirement", ""),
                "disruption_severity": run_b.parameters_used.get("disruption_severity", "")
            },
            "parameter_diffs": param_diffs,
            "outcome_diffs": outcome_diffs,
            "advisory_diffs": advisory_diffs,
            "total_changes": total_changes,
            "recommendation_changed": recommendation_changed,
            "confidence_changed": confidence_changed,
            "risk_improved": risk_improved
        }


# Singleton instance
_scenario_lab_service: Optional[ScenarioLabService] = None


def get_scenario_lab_service() -> ScenarioLabService:
    """Get or create the scenario lab service singleton."""
    global _scenario_lab_service
    if _scenario_lab_service is None:
        _scenario_lab_service = ScenarioLabService()
    return _scenario_lab_service
