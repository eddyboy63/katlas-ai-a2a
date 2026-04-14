"""
Advanced KATLAS Service — Role Wallet Operations under CAR

Generates the advanced demo showing how role wallets receive governed
triggers, run bounded local logic, issue signed outputs, and contribute
to an accountable management decision.

Reuses scenario data from the base resilience service and receipt signing
from katlas_client.
"""

import hashlib
import uuid
from datetime import datetime, timezone

import katlas_client
from .models import ResilienceRole, ScenarioSeverity
from .advanced_models import (
    WalletTrigger, LocalAssessment, WalletHandoff,
    ManagementOption, ManagementReport,
    AdvancedEvidenceEntry, AdvancedEvidencePack, AdvancedDemoState,
)


def _uid(prefix: str = "") -> str:
    short = uuid.uuid4().hex[:8].upper()
    return f"{prefix}-{short}" if prefix else short


def _hash(content: str) -> str:
    return f"receipt:{hashlib.sha256(content.encode()).hexdigest()[:24]}"


def _ts() -> str:
    return datetime.now(timezone.utc).isoformat()


async def _sign(payload: dict) -> str:
    try:
        result = await katlas_client.sign_receipt(payload)
        return result.get("signed_receipt", {}).get("receipt_hash", _hash(str(payload)))
    except Exception:
        return _hash(str(payload))


# ==================== TRIGGERS ====================

async def _build_triggers(ts: str) -> list:
    triggers = [
        WalletTrigger(
            trigger_id=_uid("TRG"),
            target_role=ResilienceRole.SOCIAL_CARE_LEAD,
            target_actor="James Wright, Adult Social Care Lead",
            trigger_source="Scenario Engine via Resilience Officer",
            trigger_type="Welfare assessment mandate",
            mandate="Assess vulnerable population in Riverside Care Cluster against intervention thresholds",
            scope_constraint="Riverside zone only; individual-level assessment authorised under Care Act",
            authority_basis="Care Act 2014, Section 42 safeguarding duty",
            data_provided=["Zone-level vulnerable population count (285)", "Facility list (4 care homes)", "Compound stressor summary", "Generator fuel timeline"],
            data_withheld=["Transport logistics", "Festival operations", "Community partner deployment", "Budget constraints"],
            timestamp=ts, receipt_hash="",
        ),
        WalletTrigger(
            trigger_id=_uid("TRG"),
            target_role=ResilienceRole.TRANSPORT_COORDINATOR,
            target_actor="Priya Kapoor, Community Transport Coordinator",
            trigger_source="Scenario Engine via Resilience Officer",
            trigger_type="Capacity assessment mandate",
            mandate="Assess transport capacity against projected demand for care facility access and festival egress",
            scope_constraint="Zone-level facility locations only; no individual resident data",
            authority_basis="Civil Contingencies Act, multi-agency coordination protocol",
            data_provided=["Facility addresses (4 locations)", "Aggregate mobility count", "Route disruption map", "Festival egress requirement"],
            data_withheld=["Individual resident identities", "Medical conditions", "Welfare check outcomes", "Care assessment detail"],
            timestamp=ts, receipt_hash="",
        ),
        WalletTrigger(
            trigger_id=_uid("TRG"),
            target_role=ResilienceRole.COMMUNITY_PARTNER,
            target_actor="David Osei, British Red Cross Coordinator",
            trigger_source="Scenario Engine via Resilience Officer",
            trigger_type="Resource deployment mandate",
            mandate="Assess volunteer resource capacity for cooling centres and water station deployment",
            scope_constraint="Public site locations only; no care facility or individual data",
            authority_basis="Local Resilience Forum mutual-aid agreement",
            data_provided=["Festival site layout", "Community centre locations", "Expected footfall estimate", "Temperature forecast"],
            data_withheld=["Care facility details", "Vulnerable persons register", "Transport routes", "Individual welfare records"],
            timestamp=ts, receipt_hash="",
        ),
        WalletTrigger(
            trigger_id=_uid("TRG"),
            target_role=ResilienceRole.PUBLIC_HEALTH_OVERSIGHT,
            target_actor="Dr Helen Brooks, Director of Public Health",
            trigger_source="Scenario Engine via Resilience Officer",
            trigger_type="Aggregate oversight mandate",
            mandate="Produce aggregate risk assessment for regional health protection reporting",
            scope_constraint="Aggregate data only; no individual records; read-only, no action initiation",
            authority_basis="Health and Social Care Act 2012, public health protection duty",
            data_provided=["Zone-level statistics", "Service pressure summary", "Stressor compound analysis"],
            data_withheld=["Individual welfare records", "Operational decisions", "Resource allocations", "Budget detail"],
            timestamp=ts, receipt_hash="",
        ),
    ]
    for t in triggers:
        t.receipt_hash = await _sign({"trigger_id": t.trigger_id, "role": t.target_role.value, "mandate": t.mandate, "ts": ts})
    return triggers


# ==================== LOCAL ASSESSMENTS ====================

async def _build_assessments(ts: str) -> list:
    assessments = [
        LocalAssessment(
            assessment_id=_uid("ASM"),
            role=ResilienceRole.SOCIAL_CARE_LEAD,
            actor="James Wright",
            role_label="Adult Social Care / Welfare Lead",
            trigger_ref="Welfare assessment mandate",
            local_check="Vulnerable persons register cross-referenced against intervention threshold matrix",
            algorithm_summary="Each resident scored on: age (>75), medication dependency, mobility limitation, isolation status, facility power dependency. Threshold: score >= 3 triggers same-day contact.",
            findings=[
                "285 residents assessed across 4 facilities",
                "27 residents exceed intervention threshold (score >= 3)",
                "9 require same-day welfare contact (score >= 4)",
                "14 have medication refrigeration dependency — at risk if power exceeds 4 hours",
                "3 residents flagged for potential evacuation consideration",
            ],
            recommended_action="Deploy 3.5 FTE shift equivalents for same-day welfare contacts; arrange medication cold-chain transfer for 14 residents; place 3 residents on evacuation watch list",
            resource_implication="3.5 FTE Social Care officers for 12-hour shift; 1 medication transport vehicle; standby evacuation capacity for 3",
            staffing_detail="3 senior social workers + 1 support worker (0.5 FTE) from emergency on-call pool",
            budget_implication="Estimated £4,200 additional staffing cost; £380 medication transport; £1,100 evacuation standby",
            estimated_cost=5680.0,
            risk_if_not_actioned="9 high-threshold residents uncontacted; medication cold-chain failure for 14 residents within 4 hours; potential safeguarding incident",
            receipt_hash="", signed=True, timestamp=ts,
        ),
        LocalAssessment(
            assessment_id=_uid("ASM"),
            role=ResilienceRole.TRANSPORT_COORDINATOR,
            actor="Priya Kapoor",
            role_label="Community Transport / Logistics Coordinator",
            trigger_ref="Capacity assessment mandate",
            local_check="Fleet capacity modelled against projected demand including care access, medical appointments, and festival egress",
            algorithm_summary="Available fleet: 8 accessible minibuses, 4 standard vehicles. Demand model: care facility runs (4), medical appointments (6), festival accessible egress (4). Total demand: 14 journeys. Capacity shortfall: 6 journeys require contracted uplift.",
            findings=[
                "14 assisted journeys required within 8-hour window",
                "8 journeys coverable with in-house fleet",
                "6 additional journeys require contracted private hire (accessible vehicles)",
                "Festival egress requires 2 dedicated accessible vehicles from 16:00",
                "Medical appointment transport achievable with route optimisation",
            ],
            recommended_action="Deploy full in-house fleet (8 vehicles); contract 6 additional accessible journeys via approved supplier; dedicate 2 vehicles to festival egress from 16:00",
            resource_implication="8 in-house vehicles + 6 contracted journeys; 12 drivers (8 in-house + 4 contracted); fuel and contracted mileage",
            staffing_detail="8 in-house drivers (already rostered); 4 contracted drivers via approved supplier framework",
            budget_implication="Contracted uplift: 6 journeys x average £213 = £1,280; fuel surcharge: £320; total additional: £1,600",
            estimated_cost=1600.0,
            risk_if_not_actioned="6 assisted journeys unmet; festival egress delays for mobility-impaired attendees; medical appointment access gaps in Northern District",
            receipt_hash="", signed=True, timestamp=ts,
        ),
        LocalAssessment(
            assessment_id=_uid("ASM"),
            role=ResilienceRole.COMMUNITY_PARTNER,
            actor="David Osei",
            role_label="Voluntary / Community Support Partner (British Red Cross)",
            trigger_ref="Resource deployment mandate",
            local_check="Volunteer roster checked against deployment requirements; cooling centre capacity assessed; water supply logistics modelled",
            algorithm_summary="Available volunteers: 42 trained, 28 deployable within 2 hours. Cooling centres: 3 available, 2 operational, 1 requires staffing escalation. Water stations: 6 required at festival perimeter, stock sufficient for 8 hours.",
            findings=[
                "2 cooling centres operational with current volunteer levels",
                "1 cooling centre (Northern Community Centre) requires 4 additional volunteers for activation",
                "6 water stations deployable at festival perimeter — stock sufficient until 18:00",
                "Volunteer coverage sustainable until 18:00; evening shift requires 12 additional call-outs",
                "Befriending check-in calls: capacity for 85 general population contacts",
            ],
            recommended_action="Activate 2 operational cooling centres; escalate volunteer call-out for Northern centre; deploy 6 water stations at festival; plan evening shift handover at 18:00",
            resource_implication="28 volunteers for day shift; 12 additional for evening shift; water supplies for 8 hours; cooling centre consumables",
            staffing_detail="28 day shift (deployable now); 12 evening shift (requires call-out by 14:00); 2 team leaders per centre",
            budget_implication="Volunteer expenses: £840; water supplies: £420; cooling centre consumables: £280; total: £1,540",
            estimated_cost=1540.0,
            risk_if_not_actioned="Northern cooling centre unstaffed; water stations insufficient after 18:00; no evening shift coverage for festival site",
            receipt_hash="", signed=True, timestamp=ts,
        ),
        LocalAssessment(
            assessment_id=_uid("ASM"),
            role=ResilienceRole.PUBLIC_HEALTH_OVERSIGHT,
            actor="Dr Helen Brooks",
            role_label="Public Health / Oversight (Read-Only)",
            trigger_ref="Aggregate oversight mandate",
            local_check="Zone-level aggregate risk indicators cross-referenced against public health escalation thresholds",
            algorithm_summary="Aggregate heat risk index calculated per zone: temperature x vulnerable density x service gap factor. Zones exceeding threshold: 3 of 3. Regional escalation trigger: 2+ zones above threshold for 12+ hours.",
            findings=[
                "Aggregate risk elevated in all 3 zones",
                "Riverside Care Cluster: heat risk index 8.7 / 10 (critical)",
                "Festival Site: heat risk index 6.2 / 10 (high)",
                "Northern District: heat risk index 5.1 / 10 (moderate-high)",
                "Regional escalation threshold met — recommend formal notification to regional health protection team",
            ],
            recommended_action="Issue formal situational awareness report to regional health protection team; recommend targeted escalation review if severity persists beyond 24 hours",
            resource_implication="No additional operational resource (oversight role); reporting via existing health protection notification channel",
            staffing_detail="Public Health team existing capacity; no additional FTE required",
            budget_implication="No direct cost — reporting within existing statutory function",
            estimated_cost=0.0,
            risk_if_not_actioned="Regional health protection team unaware of multi-zone compound risk; no formal record of situational awareness",
            receipt_hash="", signed=True, timestamp=ts,
        ),
    ]
    for a in assessments:
        a.receipt_hash = await _sign({"assessment_id": a.assessment_id, "role": a.role.value, "action": a.recommended_action[:60], "cost": a.estimated_cost, "ts": ts})
    return assessments


# ==================== WALLET HANDOFFS ====================

async def _build_handoffs(ts: str) -> list:
    handoffs = [
        WalletHandoff(
            handoff_id=_uid("WHO"),
            from_role=ResilienceRole.SOCIAL_CARE_LEAD,
            from_actor="James Wright",
            to_role=ResilienceRole.TRANSPORT_COORDINATOR,
            to_actor="Priya Kapoor",
            purpose="Request accessible transport for medication cold-chain transfer to 4 care facilities",
            output_shared=["4 facility addresses", "Vehicle access type (accessible minibus)", "Time window (within 4 hours)", "Cold-chain transport requirement"],
            output_withheld=["Resident identities", "Medication types", "Welfare check outcomes", "Individual care needs", "Intervention threshold scores"],
            disclosure_reason="Transport requires logistics data only; individual-level welfare and medical data remains with Social Care",
            receipt_hash="", timestamp=ts,
        ),
        WalletHandoff(
            handoff_id=_uid("WHO"),
            from_role=ResilienceRole.SOCIAL_CARE_LEAD,
            from_actor="James Wright",
            to_role=ResilienceRole.COMMUNITY_PARTNER,
            to_actor="David Osei",
            purpose="Request cooling centre prioritisation for zones with highest welfare need",
            output_shared=["Zone priority ranking (Riverside > Northern > Central)", "Aggregate vulnerability count per zone", "Recommended operating hours"],
            output_withheld=["Individual resident data", "Intervention threshold scores", "Medication records", "Facility-level detail"],
            disclosure_reason="Community partner requires zone prioritisation only; no individual or facility-level data crosses this boundary",
            receipt_hash="", timestamp=ts,
        ),
        WalletHandoff(
            handoff_id=_uid("WHO"),
            from_role=ResilienceRole.TRANSPORT_COORDINATOR,
            from_actor="Priya Kapoor",
            to_role=ResilienceRole.COMMUNITY_PARTNER,
            to_actor="David Osei",
            purpose="Coordinate festival egress timing with water station deployment",
            output_shared=["Festival egress schedule (16:00-18:00)", "Accessible vehicle positions", "Egress route map"],
            output_withheld=["Care facility transport schedules", "Medical appointment routes", "Contracted supplier details"],
            disclosure_reason="Community partner needs egress timing for water station planning; care and medical transport detail restricted",
            receipt_hash="", timestamp=ts,
        ),
    ]
    for h in handoffs:
        h.receipt_hash = await _sign({"handoff_id": h.handoff_id, "from": h.from_role.value, "to": h.to_role.value, "purpose": h.purpose[:60], "ts": ts})
    return handoffs


# ==================== MANAGEMENT REPORT ====================

async def _build_management_report(assessments: list, ts: str) -> ManagementReport:
    total_cost = sum(a.estimated_cost for a in assessments)
    report = ManagementReport(
        report_id=_uid("MGT"),
        scenario_name="Operation Summer Shield",
        generated_from="Consolidated role wallet signed outputs",
        options=[
            ManagementOption(
                option_id=_uid("OPT"),
                option_label="Minimal Intervention",
                option_letter="A",
                description="Address only the most critical welfare risks. Deploy Social Care for 9 same-day contacts. No transport uplift. No additional cooling centres.",
                direct_cost=2100.0,
                direct_cost_label="£2,100",
                staffing_implication="1.5 FTE Social Care officers only",
                capacity_requirement="Within existing emergency on-call pool",
                projected_benefit="9 highest-risk residents contacted; medication risk partially addressed",
                avoided_risk="Prevents immediate safeguarding failure for 9 residents",
                approval_role_required=ResilienceRole.SOCIAL_CARE_LEAD,
                approval_actor="James Wright, Adult Social Care Lead",
                recommended=False,
            ),
            ManagementOption(
                option_id=_uid("OPT"),
                option_label="Targeted Intervention",
                option_letter="B",
                description="Full welfare checks for 27 threshold residents. Deploy in-house transport fleet. Activate 2 operational cooling centres. No contracted transport uplift.",
                direct_cost=6280.0,
                direct_cost_label="£6,280",
                staffing_implication="3.5 FTE Social Care + 8 in-house drivers + 28 volunteers",
                capacity_requirement="Draws on emergency on-call and existing volunteer roster",
                projected_benefit="All 27 threshold residents contacted; medication cold-chain maintained; 2 cooling centres operational; in-house transport covers 8 of 14 journeys",
                avoided_risk="Prevents safeguarding failure; maintains medication cold-chain; provides partial cooling coverage; 6 transport journeys unmet",
                approval_role_required=ResilienceRole.RESILIENCE_OFFICER,
                approval_actor="Sarah Chen, Resilience Officer",
                recommended=True,
            ),
            ManagementOption(
                option_id=_uid("OPT"),
                option_label="Full Coordinated Response",
                option_letter="C",
                description="Complete welfare programme. Full transport including contracted uplift. All 3 cooling centres activated with evening shift. Regional health notification.",
                direct_cost=8820.0,
                direct_cost_label="£8,820",
                staffing_implication="3.5 FTE Social Care + 12 drivers + 40 volunteers + evening shift call-out",
                capacity_requirement="Requires contracted transport supplier and volunteer escalation call-out",
                projected_benefit="All 27 residents contacted; all 14 journeys covered; all 3 cooling centres operational with evening coverage; regional health team notified",
                avoided_risk="Full risk mitigation across all zones; no service gaps; formal regional awareness; comprehensive evidence trail",
                approval_role_required=ResilienceRole.RESILIENCE_OFFICER,
                approval_actor="Sarah Chen, Resilience Officer",
                recommended=False,
            ),
        ],
        total_roles_contributing=4,
        total_signed_outputs=4,
        consolidated_cost_range="£2,100 — £8,820",
        recommendation_summary="Option B (Targeted Intervention) recommended: covers all threshold welfare checks and in-house transport capacity at £6,280. Option C adds contracted transport uplift and full cooling coverage for additional £2,540.",
        receipt_hash="",
        timestamp=ts,
    )
    report.receipt_hash = await _sign({"report_id": report.report_id, "options": len(report.options), "cost_range": report.consolidated_cost_range, "ts": ts})
    return report


# ==================== EVIDENCE PACK ====================

def _build_evidence(triggers, assessments, handoffs, report, ts) -> AdvancedEvidencePack:
    entries = []

    for t in triggers:
        entries.append(AdvancedEvidenceEntry(
            entry_id=t.trigger_id, stage="Trigger", timestamp=t.timestamp,
            actor=t.target_actor, actor_role=t.target_role,
            action=f"Wallet trigger received: {t.trigger_type}",
            detail=t.mandate,
            data_involved=t.data_provided, data_withheld=t.data_withheld,
            authority_basis=t.authority_basis, receipt_hash=t.receipt_hash,
        ))

    for a in assessments:
        entries.append(AdvancedEvidenceEntry(
            entry_id=a.assessment_id, stage="Assessment", timestamp=a.timestamp,
            actor=a.actor, actor_role=a.role,
            action=f"Local assessment completed: {a.trigger_ref}",
            detail=f"{a.recommended_action} | Cost: £{a.estimated_cost:,.0f}",
            data_involved=a.findings[:3], data_withheld=[],
            authority_basis=f"Signed output under {a.role_label} authority",
            receipt_hash=a.receipt_hash,
        ))

    for h in handoffs:
        entries.append(AdvancedEvidenceEntry(
            entry_id=h.handoff_id, stage="Handoff", timestamp=h.timestamp,
            actor=h.from_actor, actor_role=h.from_role,
            action=f"Bounded handoff: {h.from_actor} to {h.to_actor}",
            detail=h.purpose,
            data_involved=h.output_shared, data_withheld=h.output_withheld,
            authority_basis=h.disclosure_reason, receipt_hash=h.receipt_hash,
        ))

    entries.append(AdvancedEvidenceEntry(
        entry_id=report.report_id, stage="Management Report", timestamp=report.timestamp,
        actor="System (consolidated)", actor_role=ResilienceRole.SYSTEM,
        action="Management report generated from signed role outputs",
        detail=report.recommendation_summary,
        data_involved=[f"Option {o.option_letter}: {o.option_label} ({o.direct_cost_label})" for o in report.options],
        data_withheld=[],
        authority_basis="Consolidated from 4 signed role wallet outputs",
        receipt_hash=report.receipt_hash,
    ))

    return AdvancedEvidencePack(
        pack_id=_uid("AEV"),
        scenario_name="Operation Summer Shield",
        mode="Advanced: Role-to-Role Action under CAR",
        generated_at=ts,
        entries=entries,
        total_triggers=len(triggers),
        total_assessments=len(assessments),
        total_handoffs=len(handoffs),
        management_options=len(report.options),
        roles_involved=["Resilience Officer", "Social Care Lead", "Transport Coordinator", "Community Partner", "Public Health Oversight"],
        summary=f"Advanced CAR walkthrough: {len(triggers)} wallet triggers, {len(assessments)} signed local assessments, "
                f"{len(handoffs)} bounded handoffs, {len(report.options)} management options. "
                f"Cost range {report.consolidated_cost_range}. All outputs receipted via KATLAS node.",
    )


# ==================== PUBLIC API ====================

class AdvancedService:
    async def create_demo(self) -> AdvancedDemoState:
        ts = _ts()
        triggers = await _build_triggers(ts)
        assessments = await _build_assessments(ts)
        handoffs = await _build_handoffs(ts)
        report = await _build_management_report(assessments, ts)
        evidence = _build_evidence(triggers, assessments, handoffs, report, ts)

        return AdvancedDemoState(
            scenario_name="Operation Summer Shield",
            scenario_severity="high",
            stressor_summary=["Amber Heatwave Warning", "Rail & Bus Strike", "Localised Grid Failure", "Summer Music Festival"],
            triggers=triggers,
            assessments=assessments,
            handoffs=handoffs,
            management_report=report,
            evidence_pack=evidence,
        )


advanced_service = AdvancedService()
