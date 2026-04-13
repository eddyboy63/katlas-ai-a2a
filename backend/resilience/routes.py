"""
Resilience Scenario API Routes

Provides endpoints for the UK local authority compound-incident
preparedness demonstrator.
"""

from fastapi import APIRouter, Query
from .service import resilience_service
from .models import ResilienceRole

router = APIRouter(prefix="/resilience", tags=["resilience"])


@router.get("/demo")
async def get_resilience_demo():
    """Get the complete resilience demo state for Operation Summer Shield."""
    state = resilience_service.create_demo()
    return state.model_dump()


@router.get("/scenario")
async def get_scenario_config():
    """Get the scenario configuration and stressor details."""
    state = resilience_service.create_demo()
    return state.scenario.model_dump()


@router.get("/insight")
async def get_scenario_insight():
    """Get the scenario insight — pressure zones, service pressures, compare-runs."""
    state = resilience_service.create_demo()
    return state.insight.model_dump()


@router.get("/governance")
async def get_governance_gates():
    """Get all governance gates with KATLAS verification status."""
    state = resilience_service.create_demo()
    return {
        "gates": [g.model_dump() for g in state.governance_gates],
        "role_access": [r.model_dump() for r in state.role_access_grants],
        "handoffs": [h.model_dump() for h in state.handoffs],
    }


@router.get("/actions")
async def get_actions():
    """Get all action items with status."""
    state = resilience_service.create_demo()
    return [a.model_dump() for a in state.actions]


@router.get("/timeline")
async def get_timeline():
    """Get the full response timeline."""
    state = resilience_service.create_demo()
    return [t.model_dump() for t in state.timeline]


@router.get("/evidence")
async def get_evidence_pack():
    """Get the complete evidence pack."""
    state = resilience_service.create_demo()
    return state.evidence_pack.model_dump()


@router.get("/role/{role}")
async def get_role_view(role: ResilienceRole):
    """Get the bounded view for a specific role — shows only what that role can see."""
    return resilience_service.get_role_view(role)
