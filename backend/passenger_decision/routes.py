"""
API Routes for Passenger Decision module.

Provides endpoints for:
- Journey search with evidence
- Journey comparison
- Making proven decisions (Katlas-backed)
- Assisted travel disruption scenarios (headline demo)
- Scenario Lab for partner testing
- Receipt Viewer for historical receipts
"""

from typing import Optional
from fastapi import APIRouter, HTTPException
from datetime import date
from .models import (
    JourneySearchRequest,
    JourneySearchResponse,
    DecisionRequest,
    ProvenDecisionReceipt,
    ComparisonRequest,
    ComparisonResult,
    TimePreference
)
from .disruption_models import (
    DisruptionScenarioRequest,
    DisruptionScenarioResponse
)
from .scenario_lab_models import (
    ScenarioLabRequest,
    ScenarioLabResponse,
    MobilityRequirement,
    AppointmentUrgency,
    DisruptionSeverity,
    DisruptionTypeOption,
    AdvisoryContentType
)
from .decision_service import get_decision_service
from .disruption_service import get_disruption_service
from .scenario_lab_service import get_scenario_lab_service

router = APIRouter(prefix="/passenger", tags=["Passenger Decision"])


@router.get("/health")
async def health_check():
    """Health check for the passenger decision module."""
    return {
        "status": "healthy",
        "module": "passenger_decision",
        "version": "1.0.0"
    }


@router.post("/journeys/search", response_model=JourneySearchResponse)
async def search_journeys(request: JourneySearchRequest):
    """
    Search for train journeys with evidence-based metrics.
    
    Returns journey options with:
    - Punctuality data (on-time %, delays, cancellations)
    - Customer satisfaction (ratings, reviews, themes)
    - Environmental impact (CO2 emissions)
    - Composite evidence score
    """
    try:
        service = get_decision_service()
        response = await service.search_journeys(request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/journeys/search/demo", response_model=JourneySearchResponse)
async def search_journeys_demo():
    """
    Demo endpoint: Search for London to Manchester afternoon trains.
    
    Provides a quick demo without requiring request body.
    """
    try:
        from datetime import timedelta
        
        request = JourneySearchRequest(
            origin="London",
            destination="Manchester",
            travel_date=date.today() + timedelta(days=7),
            time_preference=TimePreference.AFTERNOON
        )
        
        service = get_decision_service()
        response = await service.search_journeys(request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/journeys/compare", response_model=ComparisonResult)
async def compare_journeys(request: ComparisonRequest):
    """
    Compare selected journeys side-by-side.
    
    Provides a comparison matrix and recommendation based on criteria.
    """
    try:
        service = get_decision_service()
        response = await service.compare_journeys(request)
        return response
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/decision/make", response_model=ProvenDecisionReceipt)
async def make_decision(request: DecisionRequest):
    """
    Make a proven decision on a journey.
    
    The decision is signed with Katlas for provenance, creating
    a cryptographic receipt that proves the decision was made
    with access to the presented evidence.
    
    Returns a ProvenDecisionReceipt with:
    - Full journey and evidence details
    - Katlas signature and receipt
    - Provenance chain showing evidence flow
    - Human-readable decision rationale
    """
    try:
        service = get_decision_service()
        response = await service.make_proven_decision(request)
        return response
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/routes/available")
async def get_available_routes():
    """
    Get list of available routes for the demo.
    """
    return {
        "routes": [
            {
                "id": "london-manchester",
                "origin": "London",
                "destination": "Manchester",
                "distance_km": 296,
                "operators": ["Avanti West Coast", "CrossCountry"],
                "typical_duration": "2h 7m - 2h 30m"
            },
            {
                "id": "london-birmingham",
                "origin": "London",
                "destination": "Birmingham",
                "distance_km": 163,
                "operators": ["Avanti West Coast", "CrossCountry"],
                "typical_duration": "1h 20m - 1h 45m"
            },
            {
                "id": "manchester-leeds",
                "origin": "Manchester",
                "destination": "Leeds",
                "distance_km": 64,
                "operators": ["Northern", "CrossCountry"],
                "typical_duration": "50m - 1h 15m"
            }
        ],
        "demo_route": {
            "origin": "London",
            "destination": "Manchester",
            "description": "Classic UK intercity route for demonstration"
        }
    }


@router.get("/evidence/criteria")
async def get_evidence_criteria():
    """
    Get available evidence criteria and their weights.
    """
    return {
        "criteria": [
            {
                "id": "punctuality",
                "name": "Punctuality & Reliability",
                "description": "Historical on-time performance and cancellation rates",
                "default_weight": 0.40,
                "metrics": ["on_time_percentage", "average_delay_minutes", "cancellation_rate"]
            },
            {
                "id": "satisfaction",
                "name": "Customer Satisfaction",
                "description": "Passenger ratings and review themes",
                "default_weight": 0.35,
                "metrics": ["overall_rating", "would_recommend", "nps_score"]
            },
            {
                "id": "environmental",
                "name": "Environmental Impact",
                "description": "Carbon emissions and sustainability",
                "default_weight": 0.15,
                "metrics": ["co2_per_km", "energy_source", "environmental_rating"]
            },
            {
                "id": "price",
                "name": "Value for Money",
                "description": "Ticket price relative to service quality",
                "default_weight": 0.10,
                "metrics": ["price_gbp"]
            }
        ],
        "note": "Weights can be adjusted based on passenger priorities"
    }



# ============== HEADLINE DEMO: Assisted Travel Under Disruption ==============

@router.post("/disruption/scenario", response_model=DisruptionScenarioResponse)
async def run_disruption_scenario(request: DisruptionScenarioRequest):
    """
    Run the headline assisted-travel disruption scenario.
    
    This is the PRIMARY DEMO for non-technical business viewers.
    
    Demonstrates:
    - A passenger with reduced mobility travelling to an important appointment
    - Multiple service disruptions (delay, lift outage, assistance gap)
    - Mixed advisories (verified operator + unverified third-party)
    - Katlas governance excluding unsafe unverified advice
    - Clear recommendation with attributable evidence
    
    Business value:
    - Better decision for vulnerable passengers
    - Reduced operational risk (automated exclusion of unsafe advice)
    - Attributable evidence when challenged
    """
    try:
        service = get_disruption_service()
        response = await service.run_headline_scenario(request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/disruption/demo")
async def run_disruption_demo():
    """
    Quick demo endpoint - runs the headline scenario with default passenger.
    
    Use this for demonstrations to non-technical audiences.
    """
    try:
        request = DisruptionScenarioRequest(
            scenario_id="assisted_travel_disruption",
            passenger_name="Mrs. Eleanor Thompson"
        )
        service = get_disruption_service()
        response = await service.run_headline_scenario(request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/disruption/business-summary")
async def get_business_summary():
    """
    Get the business value summary for the disruption scenario.
    
    Use this to explain the value proposition to stakeholders.
    """
    return {
        "headline": "Assisted Travel Decision Under Disruption",
        "scenario": (
            "A passenger with reduced mobility is travelling to an important appointment. "
            "Service disruptions occur: delayed train, lift outage at interchange, "
            "reduced assistance staff. An unverified app suggests 'proceed as normal' - "
            "advice that ignores the passenger's accessibility needs."
        ),
        "what_katlas_does": {
            "excludes_unsafe_advice": (
                "The unverified 'proceed as normal' advisory is automatically excluded. "
                "It cannot be attributed to a verified source and does not account for "
                "the passenger's lift access requirements."
            ),
            "preserves_trusted_inputs": (
                "Verified advisories from the train operator, Network Rail, and station "
                "staff are accepted and weighted according to trust level."
            ),
            "recommends_safe_alternative": (
                "The system recommends a later train that avoids the worst of the "
                "disruptions, ensuring the passenger has adequate buffer time and "
                "full accessibility support."
            ),
            "provides_evidence": (
                "Every advisory received, whether accepted or excluded, is recorded "
                "with source attribution. The final decision is cryptographically "
                "signed, creating an immutable record."
            )
        },
        "business_value": {
            "better_decision": "Passenger gets advice that accounts for their specific needs",
            "reduced_operational_risk": "Unsafe advice excluded automatically - no manual review needed",
            "attributable_evidence": "Complete audit trail if decision is challenged",
            "regulatory_compliance": "Demonstrates duty of care to vulnerable passengers"
        },
        "demo_url": "/api/passenger/disruption/demo"
    }



# ============== SCENARIO LAB: Partner Test Mode ==============

@router.post("/lab/run", response_model=ScenarioLabResponse)
async def run_scenario_lab(request: ScenarioLabRequest):
    """
    Run a configurable test scenario in Scenario Lab.
    
    Partner Test Mode - No free-text input. All parameters are structured
    and bounded for repeatable testing.
    
    Configurable Parameters:
    - Passenger: name, mobility requirement, lift/assistance needs
    - Appointment: time, urgency level
    - Disruptions: types and severity
    - Advisories: which sources to include, unverified content type
    
    Returns governed decision with:
    - Recommendation and rationale
    - Accepted vs excluded advisories with reasons
    - Risk assessment
    - Katlas-signed receipt for attribution
    """
    try:
        service = get_scenario_lab_service()
        response = await service.run_scenario(request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/lab/parameters")
async def get_lab_parameters():
    """
    Get available parameter options for Scenario Lab.
    
    Use this to populate dropdowns and selectors in the UI.
    """
    return {
        "mobility_requirements": [
            {"value": "full_mobility", "label": "Full Mobility", "description": "No accessibility requirements"},
            {"value": "reduced_mobility", "label": "Reduced Mobility", "description": "May need lift access and assistance"},
            {"value": "wheelchair_user", "label": "Wheelchair User", "description": "Requires step-free access throughout"},
            {"value": "visual_impairment", "label": "Visual Impairment", "description": "Requires audio announcements and guidance"}
        ],
        "appointment_urgency": [
            {"value": "flexible", "label": "Flexible", "description": "No specific time requirement"},
            {"value": "preferred", "label": "Preferred", "description": "Would like to arrive by this time"},
            {"value": "important", "label": "Important", "description": "Should arrive by this time"},
            {"value": "critical", "label": "Critical", "description": "Must arrive by this time"}
        ],
        "disruption_types": [
            {"value": "service_delay", "label": "Service Delay", "affects_accessibility": False},
            {"value": "lift_outage", "label": "Lift Outage", "affects_accessibility": True},
            {"value": "assistance_unavailable", "label": "Assistance Unavailable", "affects_accessibility": True},
            {"value": "platform_change", "label": "Platform Change", "affects_accessibility": True},
            {"value": "cancellation", "label": "Cancellation", "affects_accessibility": False}
        ],
        "disruption_severity": [
            {"value": "none", "label": "None", "description": "No disruptions"},
            {"value": "low", "label": "Low", "description": "Minor impact"},
            {"value": "medium", "label": "Medium", "description": "Moderate impact"},
            {"value": "high", "label": "High", "description": "Significant impact"},
            {"value": "critical", "label": "Critical", "description": "Severe impact"}
        ],
        "unverified_advisory_types": [
            {"value": "proceed_safe", "label": "Proceed (Safe)", "description": "Unverified but reasonable advice"},
            {"value": "proceed_unsafe", "label": "Proceed (Unsafe)", "description": "Ignores accessibility needs"},
            {"value": "delay_recommended", "label": "Delay", "description": "Suggests waiting"},
            {"value": "reroute_recommended", "label": "Reroute", "description": "Suggests alternative"},
            {"value": "cancel_recommended", "label": "Cancel", "description": "Suggests cancelling"},
            {"value": "conflicting", "label": "Conflicting", "description": "Mixed/unclear advice"}
        ],
        "default_config": {
            "passenger_name": "Test Passenger",
            "mobility_requirement": "reduced_mobility",
            "requires_lift_access": True,
            "requires_staff_assistance": True,
            "appointment_time": "14:30",
            "appointment_urgency": "critical",
            "disruption_types": ["service_delay", "lift_outage"],
            "disruption_severity": "medium",
            "include_verified_operator": True,
            "include_verified_network": True,
            "include_station_staff": True,
            "include_unverified_source": True,
            "unverified_advisory_type": "proceed_unsafe"
        }
    }


@router.get("/lab/presets")
async def get_lab_presets():
    """
    Get predefined scenario presets for quick testing.
    """
    return {
        "presets": [
            {
                "id": "baseline",
                "name": "Baseline: Happy Path",
                "description": "No disruptions, all advisories positive",
                "config": {
                    "mobility_requirement": "reduced_mobility",
                    "requires_lift_access": True,
                    "appointment_urgency": "preferred",
                    "disruption_types": [],
                    "disruption_severity": "none",
                    "include_unverified_source": False
                }
            },
            {
                "id": "accessibility_disruption",
                "name": "Accessibility Disruption",
                "description": "Lift outage affecting wheelchair user",
                "config": {
                    "mobility_requirement": "wheelchair_user",
                    "requires_lift_access": True,
                    "appointment_urgency": "critical",
                    "disruption_types": ["lift_outage", "assistance_unavailable"],
                    "disruption_severity": "high",
                    "include_unverified_source": True,
                    "unverified_advisory_type": "proceed_unsafe"
                }
            },
            {
                "id": "unverified_exclusion",
                "name": "Unverified Source Test",
                "description": "Tests exclusion of unverified advice",
                "config": {
                    "mobility_requirement": "reduced_mobility",
                    "requires_lift_access": True,
                    "appointment_urgency": "important",
                    "disruption_types": ["service_delay"],
                    "disruption_severity": "medium",
                    "include_unverified_source": True,
                    "unverified_advisory_type": "proceed_unsafe"
                }
            },
            {
                "id": "all_verified",
                "name": "All Verified Sources",
                "description": "Only verified sources, no exclusions expected",
                "config": {
                    "mobility_requirement": "reduced_mobility",
                    "requires_lift_access": True,
                    "appointment_urgency": "critical",
                    "disruption_types": ["service_delay", "lift_outage"],
                    "disruption_severity": "medium",
                    "include_unverified_source": False
                }
            },
            {
                "id": "severe_disruption",
                "name": "Severe Disruption",
                "description": "Critical disruption level with multiple issues",
                "config": {
                    "mobility_requirement": "wheelchair_user",
                    "requires_lift_access": True,
                    "appointment_urgency": "critical",
                    "disruption_types": ["service_delay", "lift_outage", "assistance_unavailable"],
                    "disruption_severity": "critical",
                    "include_unverified_source": True,
                    "unverified_advisory_type": "proceed_unsafe"
                }
            }
        ]
    }


@router.get("/lab/history")
async def get_lab_history():
    """
    Get list of recent scenario lab runs for comparison.
    
    Runs are persisted in MongoDB and survive server restarts.
    Returns the last 20 runs with summary information.
    """
    service = get_scenario_lab_service()
    runs = await service.get_run_history()
    return {
        "runs": runs,
        "max_runs": 20,
        "persisted": True
    }


@router.get("/lab/run/{run_id}")
async def get_lab_run(run_id: str):
    """
    Get details of a specific scenario lab run from MongoDB.
    """
    service = get_scenario_lab_service()
    run = await service.get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail=f"Run not found: {run_id}")
    return run


@router.post("/lab/compare")
async def compare_lab_runs(run_id_a: str, run_id_b: str):
    """
    Compare two scenario lab runs side-by-side.
    
    Both runs are loaded from MongoDB persistence.
    
    Returns detailed diff showing:
    - Parameter changes (mobility, urgency, disruption, etc.)
    - Outcome changes (recommendation, confidence, risk)
    - Advisory processing changes (received/accepted/excluded)
    
    Use this to understand how configuration changes affect outcomes.
    """
    try:
        service = get_scenario_lab_service()
        comparison = await service.compare_runs(run_id_a, run_id_b)
        return comparison
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/lab/stats")
async def get_lab_stats():
    """
    Get storage statistics for scenario lab runs.
    
    Shows:
    - Total runs stored
    - Runs by scenario type
    - Oldest and newest runs
    - Retention policy settings
    """
    try:
        from .receipt_store import get_receipt_store
        store = get_receipt_store()
        return await store.get_stats()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============== RECEIPT VIEWER ENDPOINTS ==============

@router.get("/receipts/search")
async def search_receipts(
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    recommendation: Optional[str] = None,
    scenario_type: Optional[str] = None,
    katlas_signed: Optional[bool] = None,
    limit: int = 20,
    offset: int = 0
):
    """
    Search receipts with filters for the Receipt Viewer.
    
    Parameters:
    - date_from: Start date (YYYY-MM-DD)
    - date_to: End date (YYYY-MM-DD)
    - recommendation: Filter by recommendation (proceed, reroute, delay, cancel)
    - scenario_type: Filter by scenario type
    - katlas_signed: Filter by signature status
    - limit: Max results (default 20)
    - offset: Pagination offset
    
    Returns paginated results with summary information.
    """
    try:
        from .receipt_store import get_receipt_store
        store = get_receipt_store()
        return await store.search_receipts(
            date_from=date_from,
            date_to=date_to,
            recommendation=recommendation,
            scenario_type=scenario_type,
            katlas_signed=katlas_signed,
            limit=min(limit, 100),  # Cap at 100
            offset=offset
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/receipts/{run_id}")
async def get_receipt_detail(run_id: str):
    """
    Get full receipt details for the Receipt Viewer detail view.
    
    Returns business-friendly format with:
    - Decision summary and rationale
    - Bounded parameters (no personal data)
    - Advisory source configuration
    - Evidence summary (accepted/excluded)
    - Provenance and receipt metadata
    """
    try:
        from .receipt_store import get_receipt_store
        store = get_receipt_store()
        receipt = await store.get_receipt_detail(run_id)
        if not receipt:
            raise HTTPException(status_code=404, detail=f"Receipt not found: {run_id}")
        return receipt
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/receipts/filters/options")
async def get_filter_options():
    """
    Get available filter options for the Receipt Viewer.
    
    Returns:
    - Available scenario types
    - Available recommendations
    - Date range of stored receipts
    """
    try:
        from .receipt_store import get_receipt_store
        store = get_receipt_store()
        return await store.get_filter_options()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
