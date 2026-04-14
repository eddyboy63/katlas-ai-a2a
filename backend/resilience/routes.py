"""
Resilience Scenario API Routes

Provides endpoints for the UK local authority compound-incident
preparedness demonstrator.  All demo endpoints are async so that
governance gates can be signed through the KATLAS node.
"""

from fastapi import APIRouter, Query
from typing import Optional, List
from .service import resilience_service, SCENARIO_PRESETS
from .models import ResilienceRole, ScenarioSeverity
from .advanced_service import advanced_service

router = APIRouter(prefix="/resilience", tags=["resilience"])


@router.get("/demo")
async def get_resilience_demo(
    preset: Optional[str] = Query(None, description="Scenario preset: summer_shield, winter_resilience, heatwave_only"),
    severity: Optional[ScenarioSeverity] = Query(None, description="Override severity: low, moderate, high, critical"),
    stressors: Optional[str] = Query(None, description="Comma-separated stressor types to include"),
):
    """Get the complete resilience demo state.
    Parameters alter the scenario and all downstream outputs."""
    stressor_list = [s.strip() for s in stressors.split(",")] if stressors else None
    state = await resilience_service.create_demo(
        preset=preset,
        severity_override=severity,
        stressor_filter=stressor_list,
    )
    return state.model_dump()


@router.get("/presets")
async def get_presets():
    """Get available scenario presets."""
    return {k: {"name": v["name"], "severity": v["severity"].value, "stressors": v["stressors"], "geography": v["geography"]}
            for k, v in SCENARIO_PRESETS.items()}


@router.get("/scenario")
async def get_scenario_config(
    preset: Optional[str] = Query(None),
    severity: Optional[ScenarioSeverity] = Query(None),
    stressors: Optional[str] = Query(None),
):
    """Get the scenario configuration and stressor details."""
    stressor_list = [s.strip() for s in stressors.split(",")] if stressors else None
    state = await resilience_service.create_demo(preset=preset, severity_override=severity, stressor_filter=stressor_list)
    return state.scenario.model_dump()


@router.get("/insight")
async def get_scenario_insight(
    preset: Optional[str] = Query(None),
    severity: Optional[ScenarioSeverity] = Query(None),
    stressors: Optional[str] = Query(None),
):
    """Get the scenario insight — pressure zones, service pressures, compare-runs."""
    stressor_list = [s.strip() for s in stressors.split(",")] if stressors else None
    state = await resilience_service.create_demo(preset=preset, severity_override=severity, stressor_filter=stressor_list)
    return state.insight.model_dump()


@router.get("/governance")
async def get_governance_gates(
    preset: Optional[str] = Query(None),
    severity: Optional[ScenarioSeverity] = Query(None),
    stressors: Optional[str] = Query(None),
):
    """Get all governance gates with KATLAS verification status."""
    stressor_list = [s.strip() for s in stressors.split(",")] if stressors else None
    state = await resilience_service.create_demo(preset=preset, severity_override=severity, stressor_filter=stressor_list)
    return {
        "gates": [g.model_dump() for g in state.governance_gates],
        "role_access": [r.model_dump() for r in state.role_access_grants],
        "handoffs": [h.model_dump() for h in state.handoffs],
    }


@router.get("/actions")
async def get_actions():
    """Get all action items with status."""
    state = await resilience_service.create_demo()
    return [a.model_dump() for a in state.actions]


@router.get("/timeline")
async def get_timeline():
    """Get the full response timeline."""
    state = await resilience_service.create_demo()
    return [t.model_dump() for t in state.timeline]


@router.get("/evidence")
async def get_evidence_pack(
    preset: Optional[str] = Query(None),
    severity: Optional[ScenarioSeverity] = Query(None),
    stressors: Optional[str] = Query(None),
):
    """Get the complete evidence pack."""
    stressor_list = [s.strip() for s in stressors.split(",")] if stressors else None
    state = await resilience_service.create_demo(preset=preset, severity_override=severity, stressor_filter=stressor_list)
    return state.evidence_pack.model_dump()


@router.get("/role/{role}")
async def get_role_view(role: ResilienceRole):
    """Get the bounded view for a specific role — shows only what that role can see."""
    return await resilience_service.get_role_view(role)


# ==================== ADVANCED DEMO ====================

@router.get("/advanced/demo")
async def get_advanced_demo():
    """Advanced demo: Role wallet operations under CAR."""
    state = await advanced_service.create_demo()
    return state.model_dump()


@router.get("/advanced/evidence")
async def get_advanced_evidence():
    """Evidence pack for the advanced CAR walkthrough."""
    state = await advanced_service.create_demo()
    return state.evidence_pack.model_dump()
