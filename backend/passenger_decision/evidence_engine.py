"""
Evidence Engine for Passenger Decision module.

Processes raw data from adapters into structured evidence metrics,
calculates composite scores, and generates evidence hashes for provenance.
"""

import hashlib
import json
from datetime import datetime, timezone
from typing import Dict, Any, List, Tuple
from .models import (
    PunctualityEvidence,
    SatisfactionEvidence,
    EnvironmentalEvidence,
    JourneyEvidence
)


class EvidenceEngine:
    """
    Processes raw rail data into structured evidence for passenger decisions.
    
    Responsibilities:
    - Transform raw adapter data into evidence metrics
    - Calculate composite evidence scores
    - Generate cryptographic hashes for evidence provenance
    - Prepare evidence packages for Katlas signing
    """
    
    def __init__(self):
        self.weights = {
            "punctuality": 0.40,
            "satisfaction": 0.35,
            "environmental": 0.15,
            "price": 0.10
        }
    
    def process_punctuality(self, raw_data: Dict[str, Any]) -> PunctualityEvidence:
        """Process raw punctuality data into evidence."""
        metrics = raw_data.get("metrics", {})
        
        return PunctualityEvidence(
            on_time_percentage=metrics.get("on_time_percentage", 0),
            average_delay_minutes=metrics.get("average_delay_minutes", 0),
            cancellation_rate_percentage=metrics.get("cancellation_rate_percentage", 0),
            services_measured=metrics.get("services_measured", 0),
            trend=raw_data.get("trend", "unknown"),
            data_quality=raw_data.get("data_quality", "unknown"),
            last_updated=raw_data.get("last_updated", datetime.now(timezone.utc).isoformat())
        )
    
    def process_satisfaction(self, raw_data: Dict[str, Any]) -> SatisfactionEvidence:
        """Process raw satisfaction data into evidence."""
        metrics = raw_data.get("metrics", {})
        themes = raw_data.get("themes", {})
        
        return SatisfactionEvidence(
            overall_rating=metrics.get("overall_rating", 0),
            total_reviews=metrics.get("total_reviews", 0),
            would_recommend_percentage=metrics.get("would_recommend_percentage", 0),
            nps_score=metrics.get("nps_score", 0),
            positive_themes=themes.get("positive", []),
            negative_themes=themes.get("negative", []),
            last_updated=raw_data.get("last_updated", datetime.now(timezone.utc).isoformat())
        )
    
    def process_environmental(self, raw_data: Dict[str, Any]) -> EnvironmentalEvidence:
        """Process raw environmental data into evidence."""
        metrics = raw_data.get("metrics", {})
        
        return EnvironmentalEvidence(
            co2_grams_per_passenger_km=metrics.get("co2_grams_per_passenger_km", 0),
            energy_source=metrics.get("energy_source", "unknown"),
            environmental_rating=raw_data.get("environmental_rating", "unknown"),
            comparison_to_car_percentage=metrics.get("comparison_to_car", 100),
            comparison_to_flight_percentage=metrics.get("comparison_to_flight", 100),
            last_updated=raw_data.get("last_updated", datetime.now(timezone.utc).isoformat())
        )
    
    def generate_evidence_hash(self, evidence_data: Dict[str, Any]) -> str:
        """Generate a SHA-256 hash of the evidence for provenance."""
        # Serialize to JSON with sorted keys for consistency
        json_str = json.dumps(evidence_data, sort_keys=True, default=str)
        return f"sha256:{hashlib.sha256(json_str.encode()).hexdigest()[:16]}"
    
    def build_journey_evidence(
        self,
        punctuality_raw: Dict[str, Any],
        satisfaction_raw: Dict[str, Any],
        environmental_raw: Dict[str, Any],
        data_source_info: Dict[str, Any]
    ) -> JourneyEvidence:
        """Build complete evidence package for a journey."""
        
        punctuality = self.process_punctuality(punctuality_raw)
        satisfaction = self.process_satisfaction(satisfaction_raw)
        environmental = self.process_environmental(environmental_raw)
        
        # Build data for hash
        evidence_data = {
            "punctuality": punctuality.model_dump(),
            "satisfaction": satisfaction.model_dump(),
            "environmental": environmental.model_dump()
        }
        
        evidence_hash = self.generate_evidence_hash(evidence_data)
        
        data_sources = [
            {
                "type": "punctuality",
                "source": data_source_info.get("name", "Unknown"),
                "last_updated": punctuality.last_updated
            },
            {
                "type": "satisfaction",
                "source": data_source_info.get("name", "Unknown"),
                "last_updated": satisfaction.last_updated
            },
            {
                "type": "environmental",
                "source": data_source_info.get("name", "Unknown"),
                "last_updated": environmental.last_updated
            }
        ]
        
        return JourneyEvidence(
            punctuality=punctuality,
            satisfaction=satisfaction,
            environmental=environmental,
            data_sources=data_sources,
            evidence_hash=evidence_hash,
            generated_at=datetime.now(timezone.utc).isoformat()
        )
    
    def calculate_evidence_score(
        self,
        evidence: JourneyEvidence,
        price_gbp: float,
        criteria_weights: Dict[str, float] = None
    ) -> Tuple[float, Dict[str, float]]:
        """
        Calculate a composite evidence score (0-100) for a journey.
        
        Returns:
            Tuple of (composite_score, component_scores)
        """
        weights = criteria_weights or self.weights
        
        # Punctuality score (0-100)
        # Higher on-time % is better, lower delays and cancellations are better
        punct_score = (
            evidence.punctuality.on_time_percentage * 0.6 +
            max(0, 100 - evidence.punctuality.average_delay_minutes * 5) * 0.25 +
            max(0, 100 - evidence.punctuality.cancellation_rate_percentage * 10) * 0.15
        )
        punct_score = max(0, min(100, punct_score))
        
        # Satisfaction score (0-100)
        # Convert 1-5 rating to 0-100
        sat_score = (evidence.satisfaction.overall_rating - 1) / 4 * 100
        sat_score = max(0, min(100, sat_score))
        
        # Environmental score (0-100)
        # Lower CO2 is better (baseline: 50g/km = 0, 0g/km = 100)
        env_score = max(0, 100 - evidence.environmental.co2_grams_per_passenger_km * 2)
        env_score = max(0, min(100, env_score))
        
        # Price score (0-100)
        # Baseline: £50 = 50, £0 = 100, £100 = 0
        price_score = max(0, 100 - price_gbp * 1.0)
        price_score = max(0, min(100, price_score))
        
        component_scores = {
            "punctuality": round(punct_score, 1),
            "satisfaction": round(sat_score, 1),
            "environmental": round(env_score, 1),
            "price": round(price_score, 1)
        }
        
        # Weighted composite
        composite = (
            punct_score * weights.get("punctuality", 0.4) +
            sat_score * weights.get("satisfaction", 0.35) +
            env_score * weights.get("environmental", 0.15) +
            price_score * weights.get("price", 0.10)
        )
        
        return round(composite, 1), component_scores
    
    def generate_decision_rationale(
        self,
        selected_journey: Dict[str, Any],
        all_journeys: List[Dict[str, Any]],
        criteria: List[str]
    ) -> str:
        """Generate a human-readable rationale for the decision."""
        
        operator = selected_journey.get("operator", "Unknown")
        evidence = selected_journey.get("evidence", {})
        
        rationale_parts = [
            f"You selected {operator} for your journey."
        ]
        
        if "punctuality" in criteria and evidence:
            punct = evidence.get("punctuality", {})
            on_time = punct.get("on_time_percentage", 0)
            rationale_parts.append(
                f"This service has a {on_time}% on-time record over the past 3 months."
            )
        
        if "satisfaction" in criteria and evidence:
            sat = evidence.get("satisfaction", {})
            rating = sat.get("overall_rating", 0)
            reviews = sat.get("total_reviews", 0)
            rationale_parts.append(
                f"Passengers rate this operator {rating}/5 based on {reviews:,} reviews."
            )
        
        # Compare to alternatives
        if len(all_journeys) > 1:
            scores = [j.get("evidence_score", 0) for j in all_journeys]
            selected_score = selected_journey.get("evidence_score", 0)
            rank = sorted(scores, reverse=True).index(selected_score) + 1
            
            if rank == 1:
                rationale_parts.append(
                    "This was the highest-scoring option based on your criteria."
                )
            else:
                rationale_parts.append(
                    f"This ranked #{rank} out of {len(all_journeys)} options based on your criteria."
                )
        
        return " ".join(rationale_parts)
    
    def prepare_for_katlas_signing(
        self,
        journey: Dict[str, Any],
        decision_criteria: List[str],
        passenger_name: str
    ) -> Dict[str, Any]:
        """Prepare decision data for Katlas signing."""
        
        evidence = journey.get("evidence", {})
        
        return {
            "event_type": "passenger_decision",
            "event_id": f"decision_{journey.get('id', 'unknown')}",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "payload": {
                "decision": {
                    "passenger": passenger_name,
                    "journey_id": journey.get("id"),
                    "operator": journey.get("operator"),
                    "route": f"{journey.get('origin')} to {journey.get('destination')}",
                    "departure": journey.get("departure_time"),
                    "travel_date": journey.get("travel_date"),
                    "criteria_used": decision_criteria
                },
                "evidence_summary": {
                    "punctuality_score": evidence.get("punctuality", {}).get("on_time_percentage"),
                    "satisfaction_score": evidence.get("satisfaction", {}).get("overall_rating"),
                    "evidence_hash": evidence.get("evidence_hash")
                },
                "composite_score": journey.get("evidence_score")
            }
        }
