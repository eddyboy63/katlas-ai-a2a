"""
Decision Service for Passenger Decision module.

Orchestrates the journey search, evidence gathering, and Katlas-backed decision process.
"""

import uuid
import hashlib
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional, Tuple
from .adapters import MockUKRailAdapter, BaseRailAdapter
from .evidence_engine import EvidenceEngine
from .models import (
    JourneySearchRequest,
    JourneySearchResponse,
    JourneyOption,
    DecisionRequest,
    ProvenDecisionReceipt,
    ComparisonRequest,
    ComparisonResult
)

# Import Katlas client for provenance
import katlas_client


class DecisionService:
    """
    Orchestrates the passenger decision flow:
    1. Search for journeys
    2. Gather evidence for each option
    3. Calculate composite scores
    4. Support decision-making with comparisons
    5. Sign decisions with Katlas for provenance
    """
    
    def __init__(self, adapter: BaseRailAdapter = None):
        self.adapter = adapter or MockUKRailAdapter()
        self.evidence_engine = EvidenceEngine()
        self.search_cache: Dict[str, JourneySearchResponse] = {}
    
    async def search_journeys(
        self,
        request: JourneySearchRequest
    ) -> JourneySearchResponse:
        """
        Search for journeys and gather evidence for each option.
        """
        search_id = str(uuid.uuid4())[:8]
        
        # Get journey options from adapter
        raw_journeys = await self.adapter.search_journeys(
            origin=request.origin,
            destination=request.destination,
            travel_date=request.travel_date,
            time_preference=request.time_preference.value
        )
        
        data_source_info = self.adapter.get_data_source_info()
        
        # Process each journey with evidence
        journey_options = []
        route_key = f"{request.origin}-{request.destination}"
        
        for raw_journey in raw_journeys:
            operator = raw_journey["operator"]
            
            # Gather evidence from adapter
            punctuality_raw = await self.adapter.get_punctuality_data(
                operator=operator,
                route=route_key
            )
            satisfaction_raw = await self.adapter.get_satisfaction_data(
                operator=operator
            )
            environmental_raw = await self.adapter.get_environmental_data(
                operator=operator,
                train_type=raw_journey.get("train_type", "unknown")
            )
            
            # Build evidence package
            evidence = self.evidence_engine.build_journey_evidence(
                punctuality_raw=punctuality_raw,
                satisfaction_raw=satisfaction_raw,
                environmental_raw=environmental_raw,
                data_source_info=data_source_info
            )
            
            # Calculate evidence score
            score, _ = self.evidence_engine.calculate_evidence_score(
                evidence=evidence,
                price_gbp=raw_journey.get("price_gbp", 50)
            )
            
            journey_option = JourneyOption(
                id=raw_journey["id"],
                operator=raw_journey["operator"],
                operator_code=raw_journey["operator_code"],
                origin=raw_journey["origin"],
                destination=raw_journey["destination"],
                departure_time=raw_journey["departure_time"],
                arrival_time=raw_journey["arrival_time"],
                duration_formatted=raw_journey["duration_formatted"],
                duration_minutes=raw_journey["duration_minutes"],
                travel_date=raw_journey["travel_date"],
                train_type=raw_journey["train_type"],
                price_gbp=raw_journey["price_gbp"],
                route_distance_km=raw_journey["route_distance_km"],
                evidence=evidence,
                evidence_score=score
            )
            
            journey_options.append(journey_option)
        
        # Sort by evidence score (best first)
        journey_options.sort(key=lambda x: x.evidence_score or 0, reverse=True)
        
        response = JourneySearchResponse(
            search_id=search_id,
            origin=request.origin,
            destination=request.destination,
            travel_date=request.travel_date.isoformat(),
            time_preference=request.time_preference.value,
            journeys=journey_options,
            total_options=len(journey_options),
            data_source_info=data_source_info,
            generated_at=datetime.now(timezone.utc).isoformat()
        )
        
        # Cache for later decision
        self.search_cache[search_id] = response
        
        return response
    
    async def make_proven_decision(
        self,
        request: DecisionRequest
    ) -> ProvenDecisionReceipt:
        """
        Make a decision and sign it with Katlas for provenance.
        """
        # Retrieve cached search
        search_response = self.search_cache.get(request.search_id)
        if not search_response:
            raise ValueError(f"Search {request.search_id} not found. Please search again.")
        
        # Find the selected journey
        selected_journey = None
        for journey in search_response.journeys:
            if journey.id == request.journey_id:
                selected_journey = journey
                break
        
        if not selected_journey:
            raise ValueError(f"Journey {request.journey_id} not found in search results.")
        
        receipt_id = f"decision-{str(uuid.uuid4())[:8]}"
        timestamp = datetime.now(timezone.utc).isoformat()
        
        # Prepare decision data for Katlas signing
        journey_dict = selected_journey.model_dump()
        all_journeys_dict = [j.model_dump() for j in search_response.journeys]
        
        katlas_payload = self.evidence_engine.prepare_for_katlas_signing(
            journey=journey_dict,
            decision_criteria=request.decision_criteria,
            passenger_name=request.passenger_name
        )
        
        # Sign with Katlas - use sign_receipt API
        katlas_receipt = None
        katlas_signed = False
        
        try:
            # Build a proper receipt payload for Katlas
            receipt_payload = {
                "receipt_type": "passenger_decision",
                "event_id": katlas_payload["event_id"],
                "timestamp_utc": katlas_payload["timestamp"],
                "actor_role": "Passenger",
                "counterparty_role": "RailOperator",
                "artifact_hash": selected_journey.evidence.evidence_hash if selected_journey.evidence else "",
                "policy_id": "PAX-DECISION-001",
                "assertions": {
                    "journey_id": journey_dict.get("id"),
                    "operator": journey_dict.get("operator"),
                    "evidence_score": journey_dict.get("evidence_score"),
                    "criteria_used": request.decision_criteria,
                    "passenger": request.passenger_name
                },
                "evidence_hashes": [
                    selected_journey.evidence.evidence_hash if selected_journey.evidence else ""
                ],
                "exceptions": []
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
        except Exception as e:
            # Log but don't fail - decision can proceed without signature
            print(f"Katlas signing failed: {e}")
        
        # Generate rationale
        rationale = self.evidence_engine.generate_decision_rationale(
            selected_journey=journey_dict,
            all_journeys=all_journeys_dict,
            criteria=request.decision_criteria
        )
        
        # Build provenance chain
        evidence = selected_journey.evidence
        provenance_chain = [
            {
                "step": 1,
                "action": "evidence_gathered",
                "sources": evidence.data_sources if evidence else [],
                "timestamp": evidence.generated_at if evidence else timestamp
            },
            {
                "step": 2,
                "action": "evidence_scored",
                "score": selected_journey.evidence_score,
                "criteria": request.decision_criteria,
                "timestamp": timestamp
            },
            {
                "step": 3,
                "action": "decision_made",
                "passenger": request.passenger_name,
                "journey_id": request.journey_id,
                "timestamp": timestamp
            }
        ]
        
        if katlas_signed:
            provenance_chain.append({
                "step": 4,
                "action": "katlas_signed",
                "receipt_hash": katlas_receipt.get("receipt_hash", ""),
                "signer": katlas_receipt.get("signer_fingerprint", ""),
                "timestamp": timestamp
            })
        
        # Evidence summary for receipt
        evidence_summary = {}
        if evidence:
            evidence_summary = {
                "punctuality": {
                    "on_time_percentage": evidence.punctuality.on_time_percentage,
                    "average_delay_minutes": evidence.punctuality.average_delay_minutes,
                    "trend": evidence.punctuality.trend
                },
                "satisfaction": {
                    "overall_rating": evidence.satisfaction.overall_rating,
                    "total_reviews": evidence.satisfaction.total_reviews,
                    "positive_themes": evidence.satisfaction.positive_themes[:3],
                    "negative_themes": evidence.satisfaction.negative_themes[:2]
                },
                "composite_score": selected_journey.evidence_score
            }
        
        # Determine confidence level
        if katlas_signed and selected_journey.evidence_score and selected_journey.evidence_score > 70:
            confidence_level = "high"
        elif selected_journey.evidence_score and selected_journey.evidence_score > 50:
            confidence_level = "medium"
        else:
            confidence_level = "low"
        
        return ProvenDecisionReceipt(
            receipt_id=receipt_id,
            decision_timestamp=timestamp,
            passenger_name=request.passenger_name,
            journey_selected=selected_journey,
            decision_criteria=request.decision_criteria,
            evidence_summary=evidence_summary,
            evidence_hash=evidence.evidence_hash if evidence else "",
            katlas_signed=katlas_signed,
            katlas_receipt=katlas_receipt,
            provenance_chain=provenance_chain,
            decision_rationale=rationale,
            confidence_level=confidence_level
        )
    
    async def compare_journeys(
        self,
        request: ComparisonRequest
    ) -> ComparisonResult:
        """
        Compare selected journeys side-by-side.
        """
        # Retrieve cached search
        search_response = self.search_cache.get(request.search_id)
        if not search_response:
            raise ValueError(f"Search {request.search_id} not found.")
        
        # Find requested journeys
        journeys_to_compare = []
        for journey in search_response.journeys:
            if journey.id in request.journey_ids:
                journeys_to_compare.append(journey)
        
        if len(journeys_to_compare) < 2:
            raise ValueError("Need at least 2 valid journeys to compare.")
        
        # Build comparison matrix
        comparison_matrix = {}
        
        for journey in journeys_to_compare:
            evidence = journey.evidence
            
            journey_data = {
                "operator": journey.operator,
                "departure": journey.departure_time,
                "arrival": journey.arrival_time,
                "duration": journey.duration_formatted,
                "price": f"£{journey.price_gbp:.2f}",
                "evidence_score": journey.evidence_score
            }
            
            if evidence:
                journey_data.update({
                    "punctuality_percent": evidence.punctuality.on_time_percentage,
                    "satisfaction_rating": evidence.satisfaction.overall_rating,
                    "co2_per_km": evidence.environmental.co2_grams_per_passenger_km,
                    "environmental_rating": evidence.environmental.environmental_rating
                })
            
            comparison_matrix[journey.id] = journey_data
        
        # Generate recommendation
        best_journey = max(journeys_to_compare, key=lambda x: x.evidence_score or 0)
        recommendation = best_journey.id
        
        rationale_parts = [f"Based on your criteria ({', '.join(request.comparison_criteria)}), "]
        rationale_parts.append(f"{best_journey.operator} scores highest at {best_journey.evidence_score}/100. ")
        
        if best_journey.evidence:
            rationale_parts.append(
                f"It offers {best_journey.evidence.punctuality.on_time_percentage}% punctuality "
                f"and {best_journey.evidence.satisfaction.overall_rating}/5 customer satisfaction."
            )
        
        return ComparisonResult(
            search_id=request.search_id,
            journeys_compared=journeys_to_compare,
            comparison_matrix=comparison_matrix,
            recommendation=recommendation,
            recommendation_rationale="".join(rationale_parts),
            generated_at=datetime.now(timezone.utc).isoformat()
        )


# Singleton instance for the module
_decision_service: Optional[DecisionService] = None


def get_decision_service() -> DecisionService:
    """Get or create the decision service singleton."""
    global _decision_service
    if _decision_service is None:
        _decision_service = DecisionService()
    return _decision_service
