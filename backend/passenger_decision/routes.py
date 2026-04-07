"""
API Routes for Passenger Decision module.

Provides endpoints for:
- Journey search with evidence
- Journey comparison
- Making proven decisions (Katlas-backed)
"""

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
from .decision_service import get_decision_service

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
