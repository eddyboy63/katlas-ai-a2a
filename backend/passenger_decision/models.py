"""
Pydantic models for Passenger Decision module.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import date, datetime
from enum import Enum


class TimePreference(str, Enum):
    MORNING = "morning"
    AFTERNOON = "afternoon"
    EVENING = "evening"
    ANY = "any"


class JourneySearchRequest(BaseModel):
    """Request to search for journeys."""
    origin: str = Field(..., description="Departure city or station")
    destination: str = Field(..., description="Arrival city or station")
    travel_date: date = Field(..., description="Date of travel")
    time_preference: TimePreference = Field(default=TimePreference.ANY)


class PunctualityEvidence(BaseModel):
    """Punctuality metrics for a journey option."""
    on_time_percentage: float = Field(..., ge=0, le=100)
    average_delay_minutes: float = Field(..., ge=0)
    cancellation_rate_percentage: float = Field(..., ge=0, le=100)
    services_measured: int
    trend: str
    data_quality: str
    last_updated: str


class SatisfactionEvidence(BaseModel):
    """Customer satisfaction metrics."""
    overall_rating: float = Field(..., ge=1, le=5)
    total_reviews: int
    would_recommend_percentage: float
    nps_score: float
    positive_themes: List[str]
    negative_themes: List[str]
    last_updated: str


class EnvironmentalEvidence(BaseModel):
    """Environmental impact metrics."""
    co2_grams_per_passenger_km: float
    energy_source: str
    environmental_rating: str
    comparison_to_car_percentage: float
    comparison_to_flight_percentage: float
    last_updated: str


class JourneyEvidence(BaseModel):
    """Complete evidence package for a journey option."""
    punctuality: PunctualityEvidence
    satisfaction: SatisfactionEvidence
    environmental: EnvironmentalEvidence
    data_sources: List[Dict[str, str]]
    evidence_hash: str
    generated_at: str


class JourneyOption(BaseModel):
    """A single journey option with all evidence."""
    id: str
    operator: str
    operator_code: str
    origin: str
    destination: str
    departure_time: str
    arrival_time: str
    duration_formatted: str
    duration_minutes: int
    travel_date: str
    train_type: str
    price_gbp: float
    route_distance_km: int
    evidence: Optional[JourneyEvidence] = None
    evidence_score: Optional[float] = None  # Composite score 0-100


class JourneySearchResponse(BaseModel):
    """Response containing journey options with evidence."""
    search_id: str
    origin: str
    destination: str
    travel_date: str
    time_preference: str
    journeys: List[JourneyOption]
    total_options: int
    data_source_info: Dict[str, Any]
    generated_at: str


class DecisionRequest(BaseModel):
    """Request to make a proven decision on a journey."""
    search_id: str
    journey_id: str
    passenger_name: Optional[str] = Field(default="Anonymous Passenger")
    decision_criteria: List[str] = Field(
        default=["punctuality", "satisfaction"],
        description="Criteria the passenger prioritized"
    )


class ProvenDecisionReceipt(BaseModel):
    """A Katlas-backed receipt proving the decision was made with evidence."""
    receipt_id: str
    decision_timestamp: str
    
    # The decision
    passenger_name: str
    journey_selected: JourneyOption
    decision_criteria: List[str]
    
    # Evidence summary
    evidence_summary: Dict[str, Any]
    evidence_hash: str
    
    # Katlas provenance
    katlas_signed: bool
    katlas_receipt: Optional[Dict[str, Any]]
    provenance_chain: List[Dict[str, Any]]
    
    # Human-readable explanation
    decision_rationale: str
    confidence_level: str


class ComparisonRequest(BaseModel):
    """Request to compare specific journeys."""
    search_id: str
    journey_ids: List[str] = Field(..., min_length=2, max_length=5)
    comparison_criteria: List[str] = Field(
        default=["punctuality", "satisfaction", "price"]
    )


class ComparisonResult(BaseModel):
    """Result of comparing journeys."""
    search_id: str
    journeys_compared: List[JourneyOption]
    comparison_matrix: Dict[str, Dict[str, Any]]
    recommendation: Optional[str]
    recommendation_rationale: str
    generated_at: str
