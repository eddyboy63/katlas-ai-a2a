"""
Resilience Scenario Service

Generates demo data for the UK local authority compound-incident
preparedness scenario.  Receipt signing is routed through katlas_client
so that the governance layer is real — identical code path to a live
KATLAS node; mock mode returns deterministic mock receipts.
"""

import uuid
import hashlib
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional

import katlas_client  # preserved KATLAS node adapter

from .models import (
    ScenarioSeverity, StressorType, ResilienceRole, ActionStatus,
    GateOutcome, Stressor, PressureZone, ServicePressure,
    CompareRunResult, ScenarioConfig, ScenarioInsight,
    GovernanceGate, RoleAccessGrant, GovernedHandoff,
    ActionItem, TimelineEntry, EvidenceEntry, EvidencePack,
    ResilienceDemoState,
)


def _hash(content: str) -> str:
    return f"receipt:{hashlib.sha256(content.encode()).hexdigest()[:24]}"


async def _katlas_sign(payload: dict) -> str:
    """Sign a governance payload through the KATLAS node and return the receipt hash.
    Falls back to local hash if the node is unreachable."""
    try:
        result = await katlas_client.sign_receipt(payload)
        signed = result.get("signed_receipt", {})
        return signed.get("receipt_hash", _hash(str(payload)))
    except Exception:
        return _hash(str(payload))


def _ts() -> str:
    return datetime.now(timezone.utc).isoformat()


def _uid(prefix: str = "") -> str:
    short = uuid.uuid4().hex[:8].upper()
    return f"{prefix}-{short}" if prefix else short


# ==================== SCENARIO LAYER ====================

def _build_scenario() -> ScenarioConfig:
    return ScenarioConfig(
        scenario_id=_uid("SCN"),
        scenario_name="Operation Summer Shield",
        scenario_type="Compound Incident Preparedness",
        geography="Midlands Metropolitan Borough",
        region_detail="Coventry & Warwickshire combined authority area",
        time_horizon_hours=48,
        severity=ScenarioSeverity.HIGH,
        stressors=[
            Stressor(
                stressor_id=_uid("STR"),
                stressor_type=StressorType.HEATWAVE,
                label="Amber Heatwave Warning",
                severity=ScenarioSeverity.HIGH,
                description="Met Office amber warning: temperatures exceeding 35C for 36+ hours. "
                            "Elevated risk to elderly, those with respiratory conditions, and rough sleepers.",
                affected_zones=["Central Borough", "Riverside Care Cluster", "Eastern Suburbs"],
                onset_hours=0,
                duration_hours=48,
                peak_hour=14,
            ),
            Stressor(
                stressor_id=_uid("STR"),
                stressor_type=StressorType.TRANSPORT_DISRUPTION,
                label="Rail & Bus Strike Action",
                severity=ScenarioSeverity.MODERATE,
                description="48-hour combined rail and bus strike. No scheduled rail services. "
                            "Bus routes reduced to 30% capacity. Festival shuttle services cancelled.",
                affected_zones=["Central Borough", "Northern District", "Festival Site"],
                onset_hours=0,
                duration_hours=48,
                peak_hour=8,
            ),
            Stressor(
                stressor_id=_uid("STR"),
                stressor_type=StressorType.POWER_OUTAGE,
                label="Localised Grid Failure",
                severity=ScenarioSeverity.CRITICAL,
                description="Substation failure affecting Riverside Care Cluster. "
                            "Three care homes and a supported living complex without mains power. "
                            "Backup generators have 12-hour fuel capacity.",
                affected_zones=["Riverside Care Cluster"],
                onset_hours=6,
                duration_hours=18,
                peak_hour=12,
            ),
            Stressor(
                stressor_id=_uid("STR"),
                stressor_type=StressorType.PUBLIC_EVENT,
                label="Summer Music Festival (25,000 capacity)",
                severity=ScenarioSeverity.MODERATE,
                description="Major outdoor festival in Central Park. 25,000 expected attendees. "
                            "Limited shade infrastructure. Medical tent capacity for 50 concurrent cases.",
                affected_zones=["Festival Site", "Central Borough"],
                onset_hours=0,
                duration_hours=36,
                peak_hour=16,
            ),
        ],
        created_at=_ts(),
    )


def _build_insight(scenario: ScenarioConfig) -> ScenarioInsight:
    return ScenarioInsight(
        scenario_id=scenario.scenario_id,
        pressure_zones=[
            PressureZone(
                zone_id=_uid("ZN"),
                zone_name="Riverside Care Cluster",
                zone_type="Residential Care",
                risk_level=ScenarioSeverity.CRITICAL,
                stressors_active=["Heatwave", "Power Outage"],
                affected_population=340,
                vulnerable_count=285,
                key_facilities=["Meadowbank Care Home", "Riverside Lodge", "Willow Court", "Supported Living Complex"],
                pressure_factors=[
                    "Power outage disables cooling systems in care homes",
                    "Medication refrigeration at risk after 4 hours",
                    "285 residents classified high-vulnerability",
                    "Generator fuel lasts 12 hours only",
                ],
                priority_actions=[
                    "Emergency welfare checks on all 285 vulnerable residents",
                    "Deploy mobile cooling units to three care homes",
                    "Arrange medication cold-chain transfer",
                    "Coordinate generator refuelling schedule",
                ],
            ),
            PressureZone(
                zone_id=_uid("ZN"),
                zone_name="Festival Site & Central Borough",
                zone_type="Public Event",
                risk_level=ScenarioSeverity.HIGH,
                stressors_active=["Heatwave", "Transport Disruption", "Public Event"],
                affected_population=25000,
                vulnerable_count=1200,
                key_facilities=["Central Park Festival Ground", "Borough High Street", "Central Bus Station"],
                pressure_factors=[
                    "25,000 attendees with limited shade and water access",
                    "Transport strike removes shuttle services",
                    "Medical tent capacity 50 concurrent — model projects 120+ heat cases",
                    "Elderly and mobility-impaired attendees unable to leave easily",
                ],
                priority_actions=[
                    "Deploy additional water stations at festival perimeter",
                    "Activate volunteer cool-down shelters in Central Borough",
                    "Arrange accessible transport for mobility-impaired attendees",
                    "Pre-position ambulance capacity beyond normal festival cover",
                ],
            ),
            PressureZone(
                zone_id=_uid("ZN"),
                zone_name="Northern District",
                zone_type="Community Residential",
                risk_level=ScenarioSeverity.MODERATE,
                stressors_active=["Heatwave", "Transport Disruption"],
                affected_population=8500,
                vulnerable_count=620,
                key_facilities=["Northern Community Centre", "District GP Surgery", "Sheltered Housing Block A-C"],
                pressure_factors=[
                    "620 residents on vulnerable persons register",
                    "No public transport for GP or pharmacy access",
                    "Community centre cooling capacity insufficient",
                ],
                priority_actions=[
                    "Telephone welfare checks on registered vulnerable persons",
                    "Deploy community transport for medical appointments",
                    "Open Northern Community Centre as rest centre",
                ],
            ),
        ],
        service_pressures=[
            ServicePressure(
                service_name="Adult Social Care",
                normal_capacity=45,
                projected_demand=285,
                capacity_ratio=6.3,
                status="Severely Over-capacity",
                risk_factors=["Care home power outage", "Heatwave welfare checks", "Medication cold-chain risk"],
            ),
            ServicePressure(
                service_name="Community Transport",
                normal_capacity=120,
                projected_demand=340,
                capacity_ratio=2.8,
                status="Over-capacity",
                risk_factors=["Strike removes 70% public transport", "Festival egress demand", "Medical appointment transport"],
            ),
            ServicePressure(
                service_name="Emergency Medical",
                normal_capacity=50,
                projected_demand=170,
                capacity_ratio=3.4,
                status="Over-capacity",
                risk_factors=["Projected heat-related cases", "Festival medical demand spike", "Care home evacuations possible"],
            ),
            ServicePressure(
                service_name="Voluntary Sector Capacity",
                normal_capacity=80,
                projected_demand=200,
                capacity_ratio=2.5,
                status="Stretched",
                risk_factors=["Water station staffing", "Cool-down shelter coverage", "Befriending check-ins"],
            ),
        ],
        compare_runs=[
            CompareRunResult(
                run_id=_uid("RUN"),
                run_label="Baseline (no intervention)",
                description="Model projects outcomes if no coordinated response is initiated",
                total_affected=33840,
                high_risk_zones=3,
                service_gaps=4,
                estimated_response_hours=72,
                key_difference="Uncoordinated response leads to 72-hour resolution and 3 critical gaps",
            ),
            CompareRunResult(
                run_id=_uid("RUN"),
                run_label="Coordinated response (this plan)",
                description="Model projects outcomes with governed multi-actor response",
                total_affected=33840,
                high_risk_zones=1,
                service_gaps=1,
                estimated_response_hours=36,
                key_difference="Governed coordination reduces critical zones to 1 and halves response time",
            ),
            CompareRunResult(
                run_id=_uid("RUN"),
                run_label="Maximum mobilisation",
                description="Model projects outcomes with full mutual-aid activation",
                total_affected=33840,
                high_risk_zones=0,
                service_gaps=0,
                estimated_response_hours=24,
                key_difference="Full mutual-aid achieves 24hr resolution but requires regional activation authority",
            ),
        ],
        total_population_affected=33840,
        vulnerable_population=2105,
        headline_risk="Critical: Riverside Care Cluster faces compound heat + power failure. "
                      "285 vulnerable residents at risk. Generator fuel expires in 12 hours.",
        recommended_actions=[
            "Immediate welfare checks on Riverside Care Cluster (285 residents)",
            "Deploy mobile cooling and medication cold-chain transfer",
            "Activate community transport for Northern District medical access",
            "Deploy water stations and volunteer shelters for festival zone",
            "Coordinate generator refuelling with energy supplier",
        ],
    )


# ==================== GOVERNANCE LAYER ====================

def _build_governance_gates(ts: str) -> list:
    gates = []

    # Gate 1: Resilience Officer requests welfare data
    gates.append(GovernanceGate(
        gate_id=_uid("GATE"),
        gate_number=1,
        timestamp=ts,
        requesting_role=ResilienceRole.RESILIENCE_OFFICER,
        requesting_actor="Sarah Chen, Resilience Officer",
        action_requested="Access vulnerable persons register for Riverside Care Cluster",
        authority_checked="Emergency Planning Act 2004, Category 1 Responder duty",
        purpose_declared="Prioritise welfare checks for residents affected by compound heat and power failure",
        scope_constraint="Riverside Care Cluster zone only — not borough-wide register",
        information_requested=["Vulnerable persons register", "Care home resident lists", "Medication dependency records"],
        information_permitted=["Resident count by facility", "Vulnerability categories", "Priority contact flags"],
        information_withheld=["Individual names and addresses", "Medical diagnosis details", "Next-of-kin records"],
        disclosure_reason="Zone-level aggregate data sufficient for welfare check prioritisation",
        outcome=GateOutcome.PERMITTED,
        outcome_reason="Requesting role has Category 1 Responder authority. "
                       "Scope limited to affected zone. Minimum necessary data disclosed.",
        receipt_hash=_hash(f"gate-1-welfare-data-{ts}"),
        katlas_node_verified=True,
    ))

    # Gate 2: Social Care Lead initiates welfare checks
    gates.append(GovernanceGate(
        gate_id=_uid("GATE"),
        gate_number=2,
        timestamp=ts,
        requesting_role=ResilienceRole.SOCIAL_CARE_LEAD,
        requesting_actor="James Wright, Adult Social Care Lead",
        action_requested="Initiate priority welfare checks across Riverside care facilities",
        authority_checked="Care Act 2014, Section 42 safeguarding duty",
        purpose_declared="Ensure safety of 285 vulnerable residents during compound incident",
        scope_constraint="Welfare checks only — no data sharing with non-care actors",
        information_requested=["Individual resident welfare status", "Medication schedules", "Next-of-kin contacts"],
        information_permitted=["Individual welfare check authority", "Medication risk flags per facility", "Escalation contacts"],
        information_withheld=["Resident financial records", "Historical care assessments", "Unrelated medical history"],
        disclosure_reason="Care Act duty requires individual welfare verification during safeguarding concern",
        outcome=GateOutcome.PERMITTED,
        outcome_reason="Social Care Lead holds statutory safeguarding authority under Care Act 2014. "
                       "Scope appropriately limited to welfare and medication safety.",
        receipt_hash=_hash(f"gate-2-welfare-checks-{ts}"),
        katlas_node_verified=True,
    ))

    # Gate 3: Transport Coordinator requests affected zone data
    gates.append(GovernanceGate(
        gate_id=_uid("GATE"),
        gate_number=3,
        timestamp=ts,
        requesting_role=ResilienceRole.TRANSPORT_COORDINATOR,
        requesting_actor="Priya Kapoor, Community Transport Coordinator",
        action_requested="Access affected zone locations for accessible transport deployment",
        authority_checked="Civil Contingencies Act, multi-agency coordination protocol",
        purpose_declared="Deploy accessible vehicles to care facilities and festival site",
        scope_constraint="Zone-level locations only — no individual resident data",
        information_requested=["Care facility addresses", "Resident mobility requirements", "Individual transport needs"],
        information_permitted=["Facility locations and zone map", "Aggregate mobility requirement count", "Vehicle access requirements per site"],
        information_withheld=["Individual resident identities", "Medical conditions", "Care assessment details"],
        disclosure_reason="Transport coordination requires facility locations and aggregate capacity data, not individual records",
        outcome=GateOutcome.CONDITIONALLY_PERMITTED,
        outcome_reason="Transport Coordinator may access zone-level facility data. "
                       "Individual resident data DENIED — falls outside transport coordination purpose. "
                       "Condition: vehicle deployment logs must be returned as evidence.",
        receipt_hash=_hash(f"gate-3-transport-zones-{ts}"),
        katlas_node_verified=True,
    ))

    # Gate 4: Community Partner requests deployment zones
    gates.append(GovernanceGate(
        gate_id=_uid("GATE"),
        gate_number=4,
        timestamp=ts,
        requesting_role=ResilienceRole.COMMUNITY_PARTNER,
        requesting_actor="David Osei, British Red Cross Coordinator",
        action_requested="Access water station and rest centre deployment locations",
        authority_checked="Voluntary sector mutual-aid agreement, Local Resilience Forum protocol",
        purpose_declared="Deploy volunteer water stations and cool-down shelters at festival and community sites",
        scope_constraint="Public site locations only — no care facility or residential data",
        information_requested=["All affected zone details", "Vulnerable population locations", "Care facility access"],
        information_permitted=["Festival site layout", "Community centre locations", "Public water point positions"],
        information_withheld=["Care facility details", "Vulnerable persons data", "Individual welfare records", "Transport operational data"],
        disclosure_reason="Community partner deployment requires public site information only. "
                         "Care facility and individual data restricted to statutory actors.",
        outcome=GateOutcome.CONDITIONALLY_PERMITTED,
        outcome_reason="Community Partner authorised for public site deployment data. "
                       "Care facility and vulnerable population data DENIED — requires statutory authority. "
                       "Condition: volunteer deployment numbers must be reported back.",
        receipt_hash=_hash(f"gate-4-community-deploy-{ts}"),
        katlas_node_verified=True,
    ))

    # Gate 5: Public Health requests aggregate oversight
    gates.append(GovernanceGate(
        gate_id=_uid("GATE"),
        gate_number=5,
        timestamp=ts,
        requesting_role=ResilienceRole.PUBLIC_HEALTH_OVERSIGHT,
        requesting_actor="Dr Helen Brooks, Director of Public Health",
        action_requested="Access aggregate incident data for situational awareness reporting",
        authority_checked="Health and Social Care Act 2012, public health protection duty",
        purpose_declared="Situational awareness and reporting to regional health protection team",
        scope_constraint="Aggregate data only — no individual records, no operational control",
        information_requested=["All zone-level data", "Individual welfare outcomes", "Operational decisions"],
        information_permitted=["Zone-level aggregate statistics", "Service pressure metrics", "Response timeline summary"],
        information_withheld=["Individual welfare records", "Operational decision rationale", "Resource allocation specifics"],
        disclosure_reason="Public health oversight requires aggregate situational data for reporting. "
                         "Operational detail and individual records outside oversight scope.",
        outcome=GateOutcome.PERMITTED,
        outcome_reason="Director of Public Health has statutory oversight authority. "
                       "Access limited to aggregate view — read-only, no action initiation.",
        receipt_hash=_hash(f"gate-5-ph-oversight-{ts}"),
        katlas_node_verified=True,
    ))

    return gates


def _build_role_access() -> list:
    return [
        RoleAccessGrant(
            actor_name="Sarah Chen",
            actor_role=ResilienceRole.RESILIENCE_OFFICER,
            role_label="Local Authority Resilience Officer",
            can_see=[
                "Full scenario dashboard", "All pressure zones",
                "Service pressure metrics", "Compare-run outputs",
                "Aggregate vulnerable population data", "Response timeline",
            ],
            cannot_see=[
                "Individual resident records", "Medical diagnosis details",
                "Care assessment histories", "Next-of-kin personal data",
            ],
            can_initiate=[
                "Activate coordinated response", "Request welfare data from Social Care",
                "Request transport deployment", "Request community sector support",
                "Escalate to regional level",
            ],
            cannot_initiate=[
                "Individual welfare interventions", "Medical decisions",
                "Care plan modifications",
            ],
            purpose="Strategic coordination of multi-agency compound incident response",
            authority_basis="Emergency Planning Act 2004, Category 1 Responder",
        ),
        RoleAccessGrant(
            actor_name="James Wright",
            actor_role=ResilienceRole.SOCIAL_CARE_LEAD,
            role_label="Adult Social Care / Welfare Lead",
            can_see=[
                "Vulnerable persons register (affected zones)",
                "Individual welfare check status", "Medication risk flags",
                "Care facility operational status", "Escalation contacts",
            ],
            cannot_see=[
                "Transport operational data", "Festival logistics",
                "Community partner deployment details", "Financial resource allocation",
            ],
            can_initiate=[
                "Individual welfare checks", "Medication cold-chain transfer",
                "Care facility evacuation recommendation", "Safeguarding referrals",
            ],
            cannot_initiate=[
                "Transport deployment", "Festival operations decisions",
                "Community volunteer coordination",
            ],
            purpose="Statutory safeguarding of vulnerable adults during compound incident",
            authority_basis="Care Act 2014, Section 42 safeguarding duty",
        ),
        RoleAccessGrant(
            actor_name="Priya Kapoor",
            actor_role=ResilienceRole.TRANSPORT_COORDINATOR,
            role_label="Community Transport / Logistics Coordinator",
            can_see=[
                "Zone-level facility locations", "Aggregate mobility requirement counts",
                "Vehicle access requirements per site", "Route disruption data",
                "Festival egress requirements",
            ],
            cannot_see=[
                "Individual resident identities", "Medical conditions",
                "Welfare check outcomes", "Care assessment details",
                "Vulnerable persons register",
            ],
            can_initiate=[
                "Accessible vehicle deployment", "Route planning",
                "Festival evacuation transport", "Medical appointment transport runs",
            ],
            cannot_initiate=[
                "Welfare checks", "Medical interventions",
                "Care facility decisions", "Data sharing with third parties",
            ],
            purpose="Coordinate accessible transport during compound transport disruption",
            authority_basis="Civil Contingencies Act, multi-agency coordination protocol",
        ),
        RoleAccessGrant(
            actor_name="David Osei",
            actor_role=ResilienceRole.COMMUNITY_PARTNER,
            role_label="Voluntary / Community Support Partner (British Red Cross)",
            can_see=[
                "Festival site layout", "Community centre locations",
                "Public water point positions", "Rest centre activation status",
                "Aggregate volunteer requirement numbers",
            ],
            cannot_see=[
                "Care facility details", "Vulnerable persons data",
                "Individual welfare records", "Transport operational planning",
                "Medical or safeguarding data",
            ],
            can_initiate=[
                "Volunteer water station deployment", "Cool-down shelter activation",
                "Public information distribution", "Befriending check-in calls (general population)",
            ],
            cannot_initiate=[
                "Welfare checks on registered vulnerable persons",
                "Care facility interventions", "Transport deployment",
                "Data requests for individual records",
            ],
            purpose="Deploy voluntary sector resources to public sites during compound incident",
            authority_basis="Local Resilience Forum mutual-aid agreement",
        ),
        RoleAccessGrant(
            actor_name="Dr Helen Brooks",
            actor_role=ResilienceRole.PUBLIC_HEALTH_OVERSIGHT,
            role_label="Public Health / Oversight (Read-Only)",
            can_see=[
                "Zone-level aggregate statistics", "Service pressure summary",
                "Response timeline (anonymised)", "Compare-run outcome metrics",
            ],
            cannot_see=[
                "Individual records of any kind", "Operational decision rationale",
                "Resource allocation specifics", "Care facility resident data",
                "Transport routing details",
            ],
            can_initiate=[],
            cannot_initiate=[
                "Any operational action", "Any data request beyond aggregate",
                "Any resource deployment",
            ],
            purpose="Situational awareness and reporting to regional health protection team",
            authority_basis="Health and Social Care Act 2012, public health protection duty",
        ),
    ]


def _build_handoffs(ts: str) -> list:
    return [
        GovernedHandoff(
            handoff_id=_uid("HO"),
            from_actor="Sarah Chen, Resilience Officer",
            from_role=ResilienceRole.RESILIENCE_OFFICER,
            to_actor="James Wright, Adult Social Care Lead",
            to_role=ResilienceRole.SOCIAL_CARE_LEAD,
            purpose="Initiate priority welfare checks in Riverside Care Cluster",
            data_shared=[
                "Zone-level facility list", "Aggregate vulnerability count (285)",
                "Compound stressor summary (heat + power)", "Generator fuel timeline (12hr)",
            ],
            data_withheld=[
                "Transport operational planning", "Festival logistics",
                "Community partner deployment details", "Financial cost projections",
            ],
            bounded_disclosure_note="Social Care receives zone and aggregate data only. "
                                   "Individual resident records remain with Social Care's own systems.",
            acknowledged=True,
            acknowledged_at=ts,
            receipt_hash=_hash(f"handoff-resilience-to-socialcare-{ts}"),
        ),
        GovernedHandoff(
            handoff_id=_uid("HO"),
            from_actor="James Wright, Adult Social Care Lead",
            from_role=ResilienceRole.SOCIAL_CARE_LEAD,
            to_actor="Priya Kapoor, Transport Coordinator",
            to_role=ResilienceRole.TRANSPORT_COORDINATOR,
            purpose="Request accessible transport to care facilities for medication transfer",
            data_shared=[
                "Facility addresses (3 care homes)", "Vehicle access type needed (accessible minibus)",
                "Time window (within 4 hours)", "Number of stops (4 facilities)",
            ],
            data_withheld=[
                "Resident names or identities", "Medical conditions",
                "Medication types", "Individual care needs", "Welfare check outcomes",
            ],
            bounded_disclosure_note="Transport receives facility locations and logistics requirements only. "
                                   "No individual or medical data crosses this boundary.",
            acknowledged=True,
            acknowledged_at=ts,
            receipt_hash=_hash(f"handoff-socialcare-to-transport-{ts}"),
        ),
        GovernedHandoff(
            handoff_id=_uid("HO"),
            from_actor="Sarah Chen, Resilience Officer",
            from_role=ResilienceRole.RESILIENCE_OFFICER,
            to_actor="David Osei, British Red Cross",
            to_role=ResilienceRole.COMMUNITY_PARTNER,
            purpose="Deploy volunteer water stations and cool-down shelters",
            data_shared=[
                "Festival site public areas", "Community centre addresses",
                "Suggested water station positions", "Expected footfall estimate",
            ],
            data_withheld=[
                "Care facility locations", "Vulnerable persons data",
                "Transport routes", "Social care operational detail",
                "Individual welfare records",
            ],
            bounded_disclosure_note="Community partner receives public site information only. "
                                   "All care, welfare and individual data restricted to statutory actors.",
            acknowledged=True,
            acknowledged_at=ts,
            receipt_hash=_hash(f"handoff-resilience-to-community-{ts}"),
        ),
    ]


def _build_actions(ts: str) -> list:
    return [
        ActionItem(
            action_id=_uid("ACT"),
            title="Activate coordinated response — Operation Summer Shield",
            description="Initiate multi-agency compound incident response protocol",
            initiated_by="Sarah Chen",
            initiated_by_role=ResilienceRole.RESILIENCE_OFFICER,
            assigned_to="All responding agencies",
            assigned_to_role=ResilienceRole.RESILIENCE_OFFICER,
            status=ActionStatus.COMPLETED,
            priority=ScenarioSeverity.CRITICAL,
            governance_gate_ref="Gate 1",
            timestamp=ts,
        ),
        ActionItem(
            action_id=_uid("ACT"),
            title="Priority welfare checks — Riverside Care Cluster",
            description="Visit all 285 vulnerable residents across 4 facilities within 4 hours",
            initiated_by="James Wright",
            initiated_by_role=ResilienceRole.SOCIAL_CARE_LEAD,
            assigned_to="Adult Social Care field teams",
            assigned_to_role=ResilienceRole.SOCIAL_CARE_LEAD,
            status=ActionStatus.IN_PROGRESS,
            priority=ScenarioSeverity.CRITICAL,
            governance_gate_ref="Gate 2",
            requires_handoff=False,
            timestamp=ts,
        ),
        ActionItem(
            action_id=_uid("ACT"),
            title="Medication cold-chain transfer",
            description="Transport temperature-sensitive medication from affected care homes to backup cold storage",
            initiated_by="James Wright",
            initiated_by_role=ResilienceRole.SOCIAL_CARE_LEAD,
            assigned_to="Priya Kapoor",
            assigned_to_role=ResilienceRole.TRANSPORT_COORDINATOR,
            status=ActionStatus.AUTHORISED,
            priority=ScenarioSeverity.HIGH,
            governance_gate_ref="Gate 3",
            requires_handoff=True,
            timestamp=ts,
        ),
        ActionItem(
            action_id=_uid("ACT"),
            title="Deploy water stations at festival perimeter",
            description="Set up 6 water distribution points around Central Park festival ground",
            initiated_by="Sarah Chen",
            initiated_by_role=ResilienceRole.RESILIENCE_OFFICER,
            assigned_to="David Osei, British Red Cross",
            assigned_to_role=ResilienceRole.COMMUNITY_PARTNER,
            status=ActionStatus.IN_PROGRESS,
            priority=ScenarioSeverity.HIGH,
            governance_gate_ref="Gate 4",
            requires_handoff=True,
            timestamp=ts,
        ),
        ActionItem(
            action_id=_uid("ACT"),
            title="Accessible transport for Northern District",
            description="Deploy 4 accessible minibuses for medical appointments and pharmacy access",
            initiated_by="Priya Kapoor",
            initiated_by_role=ResilienceRole.TRANSPORT_COORDINATOR,
            assigned_to="Community Transport fleet",
            assigned_to_role=ResilienceRole.TRANSPORT_COORDINATOR,
            status=ActionStatus.IN_PROGRESS,
            priority=ScenarioSeverity.MODERATE,
            governance_gate_ref="Gate 3",
            timestamp=ts,
        ),
        ActionItem(
            action_id=_uid("ACT"),
            title="Generator refuelling coordination",
            description="Coordinate with Western Power Distribution for generator refuelling schedule at Riverside",
            initiated_by="Sarah Chen",
            initiated_by_role=ResilienceRole.RESILIENCE_OFFICER,
            assigned_to="Energy supplier liaison",
            assigned_to_role=ResilienceRole.RESILIENCE_OFFICER,
            status=ActionStatus.PENDING_AUTHORISATION,
            priority=ScenarioSeverity.CRITICAL,
            timestamp=ts,
        ),
    ]


def _build_timeline(ts: str) -> list:
    return [
        TimelineEntry(entry_id=_uid("TL"), timestamp=ts, actor="System", actor_role=ResilienceRole.SYSTEM,
                      action="Scenario model generated",
                      detail="RWI compound incident model identifies 3 pressure zones, 2,105 vulnerable residents, 4 service gaps"),
        TimelineEntry(entry_id=_uid("TL"), timestamp=ts,
                      actor="Sarah Chen", actor_role=ResilienceRole.RESILIENCE_OFFICER,
                      action="Activated coordinated response",
                      detail="Operation Summer Shield initiated under Emergency Planning Act authority",
                      governance_note="KATLAS authority check: Category 1 Responder role verified",
                      receipt_ref="Gate 1"),
        TimelineEntry(entry_id=_uid("TL"), timestamp=ts,
                      actor="Sarah Chen", actor_role=ResilienceRole.RESILIENCE_OFFICER,
                      action="Requested welfare data from Social Care",
                      detail="Zone-level aggregate data for Riverside Care Cluster requested",
                      governance_note="KATLAS disclosure gate: aggregate data permitted, individual records withheld",
                      receipt_ref="Gate 1 + Handoff 1"),
        TimelineEntry(entry_id=_uid("TL"), timestamp=ts,
                      actor="James Wright", actor_role=ResilienceRole.SOCIAL_CARE_LEAD,
                      action="Initiated priority welfare checks",
                      detail="285 vulnerable residents across 4 facilities — field teams deployed",
                      governance_note="KATLAS authority check: Care Act Section 42 duty confirmed",
                      receipt_ref="Gate 2"),
        TimelineEntry(entry_id=_uid("TL"), timestamp=ts,
                      actor="James Wright", actor_role=ResilienceRole.SOCIAL_CARE_LEAD,
                      action="Handed off transport request to logistics",
                      detail="Facility addresses and vehicle requirements shared — no individual data",
                      governance_note="KATLAS bounded handoff: facility locations shared, resident data withheld",
                      receipt_ref="Gate 3 + Handoff 2"),
        TimelineEntry(entry_id=_uid("TL"), timestamp=ts,
                      actor="Priya Kapoor", actor_role=ResilienceRole.TRANSPORT_COORDINATOR,
                      action="Deployed accessible transport to care cluster",
                      detail="3 accessible minibuses dispatched to Riverside facilities",
                      governance_note="KATLAS verified: zone-level data only, no individual records accessed"),
        TimelineEntry(entry_id=_uid("TL"), timestamp=ts,
                      actor="David Osei", actor_role=ResilienceRole.COMMUNITY_PARTNER,
                      action="Deployed volunteer water stations",
                      detail="6 water points activated at festival perimeter, 2 rest centres opened",
                      governance_note="KATLAS bounded handoff: public site data only, no care or welfare data shared",
                      receipt_ref="Gate 4 + Handoff 3"),
        TimelineEntry(entry_id=_uid("TL"), timestamp=ts,
                      actor="Dr Helen Brooks", actor_role=ResilienceRole.PUBLIC_HEALTH_OVERSIGHT,
                      action="Accessed aggregate situation report",
                      detail="Read-only aggregate view of zone statistics and service pressure",
                      governance_note="KATLAS oversight gate: aggregate data only, no operational access",
                      receipt_ref="Gate 5"),
    ]


def _build_evidence_pack(scenario: ScenarioConfig, gates: list, handoffs: list, actions: list, ts: str) -> EvidencePack:
    entries = []

    for gate in gates:
        entries.append(EvidenceEntry(
            entry_id=gate.gate_id,
            timestamp=gate.timestamp,
            action=f"Governance Gate {gate.gate_number}: {gate.action_requested}",
            actor=gate.requesting_actor,
            actor_role=gate.requesting_role,
            data_involved=gate.information_permitted,
            data_withheld=gate.information_withheld,
            purpose=gate.purpose_declared,
            outcome=f"{gate.outcome.value}: {gate.outcome_reason[:100]}",
            authority_basis=gate.authority_checked,
            receipt_hash=gate.receipt_hash,
        ))

    for ho in handoffs:
        entries.append(EvidenceEntry(
            entry_id=ho.handoff_id,
            timestamp=ts,
            action=f"Governed Handoff: {ho.from_actor} to {ho.to_actor}",
            actor=ho.from_actor,
            actor_role=ho.from_role,
            data_involved=ho.data_shared,
            data_withheld=ho.data_withheld,
            purpose=ho.purpose,
            outcome=f"Acknowledged: {ho.acknowledged}",
            authority_basis=ho.bounded_disclosure_note,
            receipt_hash=ho.receipt_hash,
        ))

    for act in actions:
        entries.append(EvidenceEntry(
            entry_id=act.action_id,
            timestamp=act.timestamp,
            action=f"Action: {act.title}",
            actor=act.initiated_by,
            actor_role=act.initiated_by_role,
            data_involved=[act.description],
            data_withheld=[],
            purpose=act.description,
            outcome=act.status.value,
            authority_basis=act.governance_gate_ref or "Operational authority",
            receipt_hash=_hash(f"action-{act.action_id}-{ts}"),
        ))

    return EvidencePack(
        pack_id=_uid("EVD"),
        scenario_id=scenario.scenario_id,
        scenario_name=scenario.scenario_name,
        generated_at=ts,
        entries=entries,
        total_governance_gates=len(gates),
        total_handoffs=len(handoffs),
        total_actions=len(actions),
        roles_involved=[
            "Resilience Officer", "Adult Social Care Lead",
            "Transport Coordinator", "Community Support Partner",
            "Public Health Oversight",
        ],
        summary="Operation Summer Shield — compound incident response with governed multi-actor coordination. "
                "5 governance gates verified, 3 bounded handoffs recorded, 6 actions tracked. "
                "All data disclosure bounded by role, purpose, and statutory authority.",
    )


# ==================== PUBLIC API ====================

# Scenario parameter presets — altering these changes downstream outputs
def _stressor_type_to_labels(types: List[str]) -> List[str]:
    """Map stressor type strings to display labels used in zone stressors_active."""
    mapping = {
        "heatwave": "Heatwave",
        "transport_disruption": "Transport Disruption",
        "power_outage": "Power Outage",
        "flooding": "Flooding",
        "public_event": "Public Event",
        "supply_chain": "Supply Chain",
    }
    return [mapping.get(t, t) for t in types]


def _filter_downstream(gates, actions, timeline, stressor_filter):
    """When stressors are reduced, remove actions/gates that reference absent stressors."""
    # All gates stay (they're role-based, not stressor-specific)
    # But we tag which actions are still relevant
    stressor_labels = set(_stressor_type_to_labels(stressor_filter))
    has_power = "power_outage" in stressor_filter
    has_transport = "transport_disruption" in stressor_filter
    has_heatwave = "heatwave" in stressor_filter

    filtered_actions = []
    for a in actions:
        # Generator refuelling only relevant if power outage
        if "generator" in a.title.lower() and not has_power:
            continue
        # Transport actions only if transport disruption
        if "transport" in a.title.lower() and not has_transport:
            continue
        # Medication cold-chain relates to power outage
        if "cold-chain" in a.title.lower() and not has_power:
            continue
        filtered_actions.append(a)

    return gates, filtered_actions, timeline


SCENARIO_PRESETS = {
    "summer_shield": {
        "name": "Operation Summer Shield",
        "stressors": ["heatwave", "transport_disruption", "power_outage", "public_event"],
        "severity": ScenarioSeverity.HIGH,
        "geography": "Midlands Metropolitan Borough",
    },
    "winter_resilience": {
        "name": "Operation Winter Watch",
        "stressors": ["flooding", "power_outage", "transport_disruption"],
        "severity": ScenarioSeverity.CRITICAL,
        "geography": "Coastal Borough",
    },
    "heatwave_only": {
        "name": "Heatwave Response — Reduced Scope",
        "stressors": ["heatwave", "public_event"],
        "severity": ScenarioSeverity.MODERATE,
        "geography": "Midlands Metropolitan Borough",
    },
}


def _filter_stressors(scenario: ScenarioConfig, keep: List[str]) -> ScenarioConfig:
    """Return a copy of the scenario with only the selected stressors."""
    filtered = [s for s in scenario.stressors if s.stressor_type.value in keep]
    return scenario.model_copy(update={"stressors": filtered})


def _adjust_severity(insight: ScenarioInsight, severity: ScenarioSeverity) -> ScenarioInsight:
    """Scale zone risk levels and population numbers relative to severity."""
    multipliers = {
        ScenarioSeverity.LOW: 0.3,
        ScenarioSeverity.MODERATE: 0.6,
        ScenarioSeverity.HIGH: 1.0,
        ScenarioSeverity.CRITICAL: 1.4,
    }
    m = multipliers.get(severity, 1.0)
    zones = []
    for z in insight.pressure_zones:
        zones.append(z.model_copy(update={
            "affected_population": int(z.affected_population * m),
            "vulnerable_count": int(z.vulnerable_count * m),
        }))
    pressures = []
    for sp in insight.service_pressures:
        new_demand = int(sp.projected_demand * m)
        new_ratio = round(new_demand / sp.normal_capacity, 1) if sp.normal_capacity else sp.capacity_ratio
        pressures.append(sp.model_copy(update={
            "projected_demand": new_demand,
            "capacity_ratio": new_ratio,
            "status": "Severely Over-capacity" if new_ratio > 3 else "Over-capacity" if new_ratio > 2 else "Stretched" if new_ratio > 1.2 else "Normal",
        }))
    runs = []
    for r in insight.compare_runs:
        runs.append(r.model_copy(update={
            "high_risk_zones": max(0, int(r.high_risk_zones * m)),
            "service_gaps": max(0, int(r.service_gaps * m)),
            "estimated_response_hours": round(r.estimated_response_hours * m, 1),
        }))
    total_pop = sum(z.affected_population for z in zones)
    vuln_pop = sum(z.vulnerable_count for z in zones)
    return insight.model_copy(update={
        "pressure_zones": zones,
        "service_pressures": pressures,
        "compare_runs": runs,
        "total_population_affected": total_pop,
        "vulnerable_population": vuln_pop,
    })


def _filter_zones_by_stressors(insight: ScenarioInsight, active_stressor_labels: List[str]) -> ScenarioInsight:
    """Keep only zones whose stressors overlap with the active set."""
    zones = [z for z in insight.pressure_zones
             if any(s in active_stressor_labels for s in z.stressors_active)]
    total_pop = sum(z.affected_population for z in zones)
    vuln_pop = sum(z.vulnerable_count for z in zones)
    return insight.model_copy(update={
        "pressure_zones": zones,
        "total_population_affected": total_pop,
        "vulnerable_population": vuln_pop,
    })


class ResilienceService:
    """Generates the complete resilience demo state, parameterised by scenario config."""

    async def create_demo(
        self,
        preset: Optional[str] = None,
        severity_override: Optional[ScenarioSeverity] = None,
        stressor_filter: Optional[List[str]] = None,
    ) -> ResilienceDemoState:
        ts = _ts()
        scenario = _build_scenario()
        insight = _build_insight(scenario)
        gates = _build_governance_gates(ts)
        roles = _build_role_access()
        handoffs = _build_handoffs(ts)
        actions = _build_actions(ts)
        timeline = _build_timeline(ts)

        # ---------- Apply scenario parameter adjustments ----------
        preset_cfg = SCENARIO_PRESETS.get(preset) if preset else None
        if preset_cfg:
            scenario = scenario.model_copy(update={
                "scenario_name": preset_cfg["name"],
                "severity": preset_cfg["severity"],
                "geography": preset_cfg["geography"],
            })
            stressor_filter = stressor_filter or preset_cfg["stressors"]
            severity_override = severity_override or preset_cfg["severity"]

        if stressor_filter:
            scenario = _filter_stressors(scenario, stressor_filter)
            active_labels = [s.label for s in scenario.stressors]
            insight = _filter_zones_by_stressors(insight, _stressor_type_to_labels(stressor_filter))

        if severity_override:
            scenario = scenario.model_copy(update={"severity": severity_override})
            insight = _adjust_severity(insight, severity_override)

        # ---------- Sign governance gates through KATLAS node ----------
        for gate in gates:
            gate.receipt_hash = await _katlas_sign({
                "gate_id": gate.gate_id,
                "action": gate.action_requested,
                "actor_role": gate.requesting_role.value,
                "authority": gate.authority_checked,
                "outcome": gate.outcome.value,
                "timestamp": ts,
            })

        for ho in handoffs:
            ho.receipt_hash = await _katlas_sign({
                "handoff_id": ho.handoff_id,
                "from_role": ho.from_role.value,
                "to_role": ho.to_role.value,
                "purpose": ho.purpose,
                "timestamp": ts,
            })

        # Scale actions to match active zones
        if stressor_filter:
            gates, actions, timeline = _filter_downstream(gates, actions, timeline, stressor_filter)

        evidence = _build_evidence_pack(scenario, gates, handoffs, actions, ts)

        return ResilienceDemoState(
            scenario=scenario,
            insight=insight,
            governance_gates=gates,
            role_access_grants=roles,
            handoffs=handoffs,
            actions=actions,
            timeline=timeline,
            evidence_pack=evidence,
        )

    async def get_role_view(self, role: ResilienceRole, **kwargs) -> dict:
        """Get the bounded view for a specific role."""
        demo = await self.create_demo(**kwargs)
        role_grant = next((r for r in demo.role_access_grants if r.actor_role == role), None)
        if not role_grant:
            return {"error": "Role not found"}

        # Filter actions visible to this role
        visible_actions = [a for a in demo.actions
                          if a.initiated_by_role == role or a.assigned_to_role == role]

        # Filter timeline entries relevant to this role
        visible_timeline = [t for t in demo.timeline
                           if t.actor_role == role or t.actor_role == ResilienceRole.SYSTEM]

        # Filter governance gates this role participated in
        visible_gates = [g for g in demo.governance_gates
                        if g.requesting_role == role]

        # Filter handoffs involving this role
        visible_handoffs = [h for h in demo.handoffs
                           if h.from_role == role or h.to_role == role]

        return {
            "role": role_grant.model_dump(),
            "scenario_summary": {
                "name": demo.scenario.scenario_name,
                "severity": demo.scenario.severity.value,
                "headline_risk": demo.insight.headline_risk,
            },
            "visible_actions": [a.model_dump() for a in visible_actions],
            "visible_timeline": [t.model_dump() for t in visible_timeline],
            "visible_gates": [g.model_dump() for g in visible_gates],
            "visible_handoffs": [h.model_dump() for h in visible_handoffs],
        }


resilience_service = ResilienceService()
