"""
Receipt Store - MongoDB persistence for Scenario Lab runs and receipts.

Privacy-preserving storage with minimal metadata:
- run_id, timestamp, scenario_type
- bounded parameters (no personal data)
- decision/risk/confidence summary
- advisory counts
- receipt_hash, signer_fingerprint

Includes retention limits to prevent unbounded growth.
"""

import os
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional, Any
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

# Collection name
COLLECTION_NAME = "scenario_lab_runs"

# Retention limits
MAX_RUNS_PER_TYPE = 100  # Max runs per scenario type
MAX_AGE_DAYS = 30  # Auto-delete runs older than this


class ReceiptStore:
    """
    MongoDB-backed store for scenario lab runs and receipts.
    
    Stores only privacy-preserving metadata, no personal data.
    Applies retention limits on each write.
    """
    
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.collection = db[COLLECTION_NAME]
        self._indexes_created = False
    
    async def _ensure_indexes(self):
        """Create indexes for efficient querying."""
        if self._indexes_created:
            return
        
        await self.collection.create_index("run_id", unique=True)
        await self.collection.create_index("timestamp")
        await self.collection.create_index("scenario_type")
        await self.collection.create_index([("scenario_type", 1), ("timestamp", -1)])
        self._indexes_created = True
    
    async def _apply_retention(self, scenario_type: str):
        """
        Apply retention limits:
        1. Delete runs older than MAX_AGE_DAYS
        2. Keep only MAX_RUNS_PER_TYPE most recent runs per scenario type
        """
        # Delete old runs (by age)
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=MAX_AGE_DAYS)
        await self.collection.delete_many({
            "timestamp": {"$lt": cutoff_date.isoformat()}
        })
        
        # Count runs for this scenario type
        count = await self.collection.count_documents({"scenario_type": scenario_type})
        
        if count > MAX_RUNS_PER_TYPE:
            # Find the oldest runs to delete
            excess_count = count - MAX_RUNS_PER_TYPE
            oldest_runs = await self.collection.find(
                {"scenario_type": scenario_type},
                {"run_id": 1}
            ).sort("timestamp", 1).limit(excess_count).to_list(excess_count)
            
            if oldest_runs:
                run_ids = [r["run_id"] for r in oldest_runs]
                await self.collection.delete_many({"run_id": {"$in": run_ids}})
    
    def _to_storage_doc(self, run_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Convert a run response to a privacy-preserving storage document.
        
        Stores only:
        - run_id, timestamp, scenario_type
        - bounded parameters (mobility, urgency, severity, types, sources)
        - decision summary (recommendation, rationale, confidence)
        - risk summary (original, recommended)
        - advisory counts (received, accepted, excluded)
        - provenance (receipt_hash, signer_fingerprint, katlas_signed)
        """
        params = run_data.get("parameters_used", {})
        
        return {
            # Identity
            "run_id": run_data.get("test_run_id"),
            "timestamp": run_data.get("timestamp"),
            "scenario_type": "assisted_travel_lab",
            
            # Bounded parameters (no personal data)
            "parameters": {
                "mobility_requirement": params.get("mobility_requirement"),
                "requires_lift_access": params.get("requires_lift_access"),
                "requires_staff_assistance": params.get("requires_staff_assistance"),
                "appointment_urgency": params.get("appointment_urgency"),
                "disruption_types": params.get("disruption_types", []),
                "disruption_severity": params.get("disruption_severity"),
                "include_verified_operator": params.get("include_verified_operator"),
                "include_verified_network": params.get("include_verified_network"),
                "include_station_staff": params.get("include_station_staff"),
                "include_unverified_source": params.get("include_unverified_source"),
                "unverified_advisory_type": params.get("unverified_advisory_type"),
            },
            
            # Decision summary
            "decision": {
                "recommendation": run_data.get("recommendation"),
                "rationale": run_data.get("recommendation_rationale"),
                "confidence_level": run_data.get("confidence_level"),
            },
            
            # Risk summary
            "risk": {
                "original": run_data.get("risk_original"),
                "recommended": run_data.get("risk_recommended"),
            },
            
            # Advisory counts
            "advisories": {
                "received": run_data.get("advisories_received"),
                "accepted": run_data.get("advisories_accepted"),
                "excluded": run_data.get("advisories_excluded"),
            },
            
            # Provenance (privacy-preserving)
            "provenance": {
                "katlas_signed": run_data.get("katlas_signed"),
                "receipt_hash": run_data.get("receipt_hash"),
                "signer_fingerprint": run_data.get("governed_decision", {}).get("katlas_receipt", {}).get("signer_fingerprint") if run_data.get("governed_decision") else None,
                "evidence_chain_length": run_data.get("evidence_chain_length"),
            },
            
            # Excluded advisory details (for comparison, no personal data)
            "excluded_details": run_data.get("excluded_details", []),
        }
    
    def _from_storage_doc(self, doc: Dict[str, Any]) -> Dict[str, Any]:
        """
        Convert a storage document back to a run summary for API responses.
        """
        if not doc:
            return None
        
        return {
            "test_run_id": doc.get("run_id"),
            "timestamp": doc.get("timestamp"),
            "scenario_type": doc.get("scenario_type"),
            "recommendation": doc.get("decision", {}).get("recommendation"),
            "recommendation_rationale": doc.get("decision", {}).get("rationale"),
            "confidence_level": doc.get("decision", {}).get("confidence_level"),
            "risk_original": doc.get("risk", {}).get("original"),
            "risk_recommended": doc.get("risk", {}).get("recommended"),
            "advisories_received": doc.get("advisories", {}).get("received"),
            "advisories_accepted": doc.get("advisories", {}).get("accepted"),
            "advisories_excluded": doc.get("advisories", {}).get("excluded"),
            "excluded_details": doc.get("excluded_details", []),
            "katlas_signed": doc.get("provenance", {}).get("katlas_signed"),
            "receipt_hash": doc.get("provenance", {}).get("receipt_hash"),
            "signer_fingerprint": doc.get("provenance", {}).get("signer_fingerprint"),
            "evidence_chain_length": doc.get("provenance", {}).get("evidence_chain_length"),
            "parameters_used": doc.get("parameters", {}),
        }
    
    async def store_run(self, run_data: Dict[str, Any]) -> str:
        """
        Store a scenario lab run with privacy-preserving metadata.
        
        Returns the run_id.
        """
        await self._ensure_indexes()
        
        doc = self._to_storage_doc(run_data)
        scenario_type = doc.get("scenario_type", "assisted_travel_lab")
        
        # Upsert to handle potential duplicates
        await self.collection.update_one(
            {"run_id": doc["run_id"]},
            {"$set": doc},
            upsert=True
        )
        
        # Apply retention limits
        await self._apply_retention(scenario_type)
        
        return doc["run_id"]
    
    async def get_run(self, run_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific run by ID."""
        await self._ensure_indexes()
        
        doc = await self.collection.find_one(
            {"run_id": run_id},
            {"_id": 0}
        )
        return self._from_storage_doc(doc) if doc else None
    
    async def get_history(
        self,
        scenario_type: str = "assisted_travel_lab",
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Get recent runs for a scenario type.
        
        Returns most recent first.
        """
        await self._ensure_indexes()
        
        cursor = self.collection.find(
            {"scenario_type": scenario_type},
            {"_id": 0}
        ).sort("timestamp", -1).limit(limit)
        
        docs = await cursor.to_list(limit)
        return [self._from_storage_doc(doc) for doc in docs]
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get storage statistics."""
        await self._ensure_indexes()
        
        total_count = await self.collection.count_documents({})
        
        # Count by scenario type
        pipeline = [
            {"$group": {"_id": "$scenario_type", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}}
        ]
        type_counts = await self.collection.aggregate(pipeline).to_list(10)
        
        # Get oldest and newest
        oldest = await self.collection.find_one({}, {"_id": 0, "run_id": 1, "timestamp": 1}, sort=[("timestamp", 1)])
        newest = await self.collection.find_one({}, {"_id": 0, "run_id": 1, "timestamp": 1}, sort=[("timestamp", -1)])
        
        return {
            "total_runs": total_count,
            "by_scenario_type": {item["_id"]: item["count"] for item in type_counts},
            "oldest_run": oldest,
            "newest_run": newest,
            "retention": {
                "max_runs_per_type": MAX_RUNS_PER_TYPE,
                "max_age_days": MAX_AGE_DAYS
            }
        }
    
    async def search_receipts(
        self,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
        recommendation: Optional[str] = None,
        scenario_type: Optional[str] = None,
        katlas_signed: Optional[bool] = None,
        limit: int = 50,
        offset: int = 0
    ) -> Dict[str, Any]:
        """
        Search receipts with filters.
        
        Returns paginated results suitable for the Receipt Viewer.
        """
        await self._ensure_indexes()
        
        # Build query
        query = {}
        
        if scenario_type:
            query["scenario_type"] = scenario_type
        
        if recommendation:
            query["decision.recommendation"] = recommendation
        
        if katlas_signed is not None:
            query["provenance.katlas_signed"] = katlas_signed
        
        # Date range filter
        if date_from or date_to:
            date_query = {}
            if date_from:
                date_query["$gte"] = date_from
            if date_to:
                # Add time to make it inclusive of the end date
                date_query["$lte"] = date_to + "T23:59:59.999999"
            if date_query:
                query["timestamp"] = date_query
        
        # Get total count for pagination
        total_count = await self.collection.count_documents(query)
        
        # Get results
        cursor = self.collection.find(
            query,
            {"_id": 0}
        ).sort("timestamp", -1).skip(offset).limit(limit)
        
        docs = await cursor.to_list(limit)
        
        # Convert to viewer-friendly format
        results = []
        for doc in docs:
            results.append({
                "run_id": doc.get("run_id"),
                "timestamp": doc.get("timestamp"),
                "scenario_type": doc.get("scenario_type"),
                "recommendation": doc.get("decision", {}).get("recommendation"),
                "confidence_level": doc.get("decision", {}).get("confidence_level"),
                "risk_original": doc.get("risk", {}).get("original"),
                "risk_recommended": doc.get("risk", {}).get("recommended"),
                "advisories_received": doc.get("advisories", {}).get("received"),
                "advisories_accepted": doc.get("advisories", {}).get("accepted"),
                "advisories_excluded": doc.get("advisories", {}).get("excluded"),
                "katlas_signed": doc.get("provenance", {}).get("katlas_signed"),
                "receipt_hash": doc.get("provenance", {}).get("receipt_hash"),
                "mobility_requirement": doc.get("parameters", {}).get("mobility_requirement"),
                "disruption_severity": doc.get("parameters", {}).get("disruption_severity"),
            })
        
        return {
            "results": results,
            "total": total_count,
            "limit": limit,
            "offset": offset,
            "has_more": (offset + limit) < total_count
        }
    
    async def get_receipt_detail(self, run_id: str) -> Optional[Dict[str, Any]]:
        """
        Get full receipt details for the Receipt Viewer detail view.
        
        Returns a business-friendly format with all privacy-preserving fields.
        """
        await self._ensure_indexes()
        
        doc = await self.collection.find_one(
            {"run_id": run_id},
            {"_id": 0}
        )
        
        if not doc:
            return None
        
        return {
            # Identity
            "run_id": doc.get("run_id"),
            "timestamp": doc.get("timestamp"),
            "scenario_type": doc.get("scenario_type"),
            
            # Decision Summary
            "decision": {
                "recommendation": doc.get("decision", {}).get("recommendation"),
                "rationale": doc.get("decision", {}).get("rationale"),
                "confidence_level": doc.get("decision", {}).get("confidence_level"),
            },
            
            # Risk Assessment
            "risk": {
                "original_journey": doc.get("risk", {}).get("original"),
                "with_recommendation": doc.get("risk", {}).get("recommended"),
            },
            
            # Bounded Parameters (no personal data)
            "parameters": {
                "mobility_requirement": doc.get("parameters", {}).get("mobility_requirement"),
                "requires_lift_access": doc.get("parameters", {}).get("requires_lift_access"),
                "requires_staff_assistance": doc.get("parameters", {}).get("requires_staff_assistance"),
                "appointment_urgency": doc.get("parameters", {}).get("appointment_urgency"),
                "disruption_types": doc.get("parameters", {}).get("disruption_types", []),
                "disruption_severity": doc.get("parameters", {}).get("disruption_severity"),
            },
            
            # Advisory Sources
            "advisory_sources": {
                "verified_operator": doc.get("parameters", {}).get("include_verified_operator"),
                "verified_network": doc.get("parameters", {}).get("include_verified_network"),
                "station_staff": doc.get("parameters", {}).get("include_station_staff"),
                "unverified_included": doc.get("parameters", {}).get("include_unverified_source"),
                "unverified_type": doc.get("parameters", {}).get("unverified_advisory_type"),
            },
            
            # Evidence Summary
            "evidence": {
                "advisories_received": doc.get("advisories", {}).get("received"),
                "advisories_accepted": doc.get("advisories", {}).get("accepted"),
                "advisories_excluded": doc.get("advisories", {}).get("excluded"),
                "excluded_details": doc.get("excluded_details", []),
            },
            
            # Provenance & Receipt
            "provenance": {
                "katlas_signed": doc.get("provenance", {}).get("katlas_signed"),
                "receipt_hash": doc.get("provenance", {}).get("receipt_hash"),
                "signer_fingerprint": doc.get("provenance", {}).get("signer_fingerprint"),
                "evidence_chain_length": doc.get("provenance", {}).get("evidence_chain_length"),
            },
        }
    
    async def get_filter_options(self) -> Dict[str, Any]:
        """Get available filter options for the Receipt Viewer."""
        await self._ensure_indexes()
        
        # Get unique scenario types
        scenario_types = await self.collection.distinct("scenario_type")
        
        # Get unique recommendations
        recommendations = await self.collection.distinct("decision.recommendation")
        
        # Get date range
        oldest = await self.collection.find_one({}, {"timestamp": 1}, sort=[("timestamp", 1)])
        newest = await self.collection.find_one({}, {"timestamp": 1}, sort=[("timestamp", -1)])
        
        return {
            "scenario_types": scenario_types,
            "recommendations": recommendations,
            "date_range": {
                "earliest": oldest.get("timestamp") if oldest else None,
                "latest": newest.get("timestamp") if newest else None,
            }
        }


# Singleton instance
_receipt_store: Optional[ReceiptStore] = None


def get_receipt_store() -> ReceiptStore:
    """Get the receipt store singleton."""
    global _receipt_store
    if _receipt_store is None:
        raise RuntimeError("Receipt store not initialized. Call init_receipt_store() first.")
    return _receipt_store


def init_receipt_store(db: AsyncIOMotorDatabase):
    """Initialize the receipt store with a database connection."""
    global _receipt_store
    _receipt_store = ReceiptStore(db)
    return _receipt_store
