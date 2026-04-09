"""
API Routes for Unified Governance Demonstrators

Provides endpoints for both Assisted Travel and Assisted Patient demos,
demonstrating the same governance substrate across different domains.
"""

from fastapi import APIRouter, HTTPException
from .service import get_travel_service, get_patient_service, get_cps_service


router = APIRouter(prefix="/governance", tags=["governance"])


# ============== TRAVEL DEMO ENDPOINTS ==============

@router.get("/travel/demo")
async def get_travel_demo():
    """
    Get the Assisted Travel Advisor demo state.
    
    Wallet-Centric Model: The passenger's journey wallet is the center
    of custody and authority. Returns scenario showing:
    - Wallet credentials with custody notes and sharing status
    - Actor access grants showing bounded disclosure
    - Disruption notice requiring re-authorisation
    - Receipt pack documenting all governance actions
    - Governed message thread with passenger-authorised sharing
    - Essential Baggage branch with governed handoffs
    """
    service = get_travel_service()
    state = service.create_demo_scenario()
    
    return {
        "domain": "assisted_travel",
        "workflow": state.workflow.model_dump(),
        "journey": state.journey.model_dump(),
        "wallet_credentials": [c.model_dump() for c in state.wallet_credentials],
        "actor_access_grants": [g.model_dump() for g in state.actor_access_grants],
        "disruption_notice": state.disruption_notice.model_dump() if state.disruption_notice else None,
        "receipt_pack": [r.model_dump() for r in state.receipt_pack],
        "assistance_requests": [r.model_dump() for r in state.assistance_requests],
        "messages": [m.model_dump() for m in state.messages],
        "documents": [d.model_dump() for d in state.documents],
        # Essential Baggage branch
        "baggage_items": [i.model_dump() for i in state.baggage_items],
        "baggage_custody_chain": [c.model_dump() for c in state.baggage_custody_chain],
        "baggage_receipts": [r.model_dump() for r in state.baggage_receipts],
        "baggage_actor_access": [a.model_dump() for a in state.baggage_actor_access],
        "baggage_delay_notice": state.baggage_delay_notice.model_dump() if state.baggage_delay_notice else None,
        "baggage_messages": [m.model_dump() for m in state.baggage_messages]
    }


# ============== PATIENT DEMO ENDPOINTS ==============

@router.get("/patient/demo")
async def get_patient_demo():
    """
    Get the Assisted Patient Advisor demo state.
    
    Wallet-Centric Model: The patient's wallet is the center of custody
    and authority. Returns scenario showing:
    - Patient wallet credentials with provenance levels
    - Data sharing requests (granted/withheld)
    - Receipt pack documenting all governance actions
    - Care pathway progress and appointments
    """
    service = get_patient_service()
    state = service.create_demo_scenario()
    
    return {
        "domain": "assisted_patient",
        "workflow": state.workflow.model_dump(),
        "pathway": state.pathway.model_dump(),
        "wallet_credentials": [c.model_dump() for c in state.wallet_credentials],
        "pending_requests": [r.model_dump() for r in state.pending_requests],
        "receipt_pack": [r.model_dump() for r in state.receipt_pack],
        "appointments": [a.model_dump() for a in state.appointments],
        "referrals": [r.model_dump() for r in state.referrals],
        "messages": [m.model_dump() for m in state.messages],
        "documents": [d.model_dump() for d in state.documents]
    }


# ============== SHARED INFO ENDPOINT ==============

@router.get("/info")
async def get_governance_info():
    """
    Get information about the governance substrate.
    
    Explains how the same CAR model supports both workflows.
    """
    return {
        "substrate": "KATLAS Governance Substrate",
        "model": "Custody, Authority, Receipts (CAR)",
        "description": "Run-time operational governance for multi-actor workflows",
        "domains": [
            {
                "id": "assisted_travel",
                "name": "Assisted Travel Advisor",
                "description": "Governs assistance requests, operator coordination, and station handoffs",
                "actors": ["Passenger", "Station Staff", "Train Operator", "Assistance Coordinator"],
                "gates": ["Assistance Request", "Journey Validation", "Station Readiness", "Operator Confirmation"]
            },
            {
                "id": "assisted_patient",
                "name": "Assisted Patient Advisor",
                "description": "Governs referrals, clinical handoffs, and care pathway coordination",
                "actors": ["Patient", "GP", "Specialist", "Care Coordinator", "Nurse"],
                "gates": ["Referral Entry", "Consent Check", "Clinical Review", "Appointment Readiness", "Discharge Handoff"]
            },
            {
                "id": "cps_brief_allocation",
                "name": "CPS Brief & Advocate Allocation",
                "description": "Governs advocate validation, brief sharing, and allocation decisions",
                "actors": ["CPS Case Officer", "Reviewing Manager", "Credentials Reviewer", "Allocation Officer", "Qualified Advocate"],
                "gates": ["Credential Submission", "Eligibility Verification", "Scope Approval", "Brief Preparation", "Brief Sharing", "Allocation Update", "Conflict Review"]
            }
        ],
        "shared_principles": [
            "Data remains with the responsible custodian unless governed disclosure is necessary",
            "Authority is checked at run time before action, not reconstructed afterwards",
            "Minimum necessary information is disclosed for each handoff",
            "Each material step produces an attributable receipt",
            "The same governance pattern applies across different workflow domains"
        ]
    }


# ============== CPS DEMO ENDPOINTS ==============

@router.get("/cps/demo")
async def get_cps_demo():
    """
    Get the CPS Brief & Advocate Allocation demo state.
    
    Proves governed custody, authority, and receipts for:
    - Advocate validation (credentials reviewed, scope approved)
    - Scoped brief sharing (exclusions visible)
    - Attributable allocation updates (conflicts flagged)
    
    Returns scenario for R v Mitchell showing:
    - Scoped document bundles with custody locations
    - Actor access grants showing bounded disclosure
    - Allocation record with conflict flags
    - Receipt pack documenting all governed actions
    - Governed message thread showing update flow
    """
    service = get_cps_service()
    state = service.create_demo_scenario()
    
    return {
        "domain": "cps_brief_allocation",
        "case_reference": state.case_reference,
        "case_title": state.case_title,
        "advocate_profile": state.advocate_profile.model_dump(),
        "bundles": [b.model_dump() for b in state.bundles],
        "actor_access_grants": [g.model_dump() for g in state.actor_access_grants],
        "allocation_record": state.allocation_record.model_dump(),
        "receipt_pack": [r.model_dump() for r in state.receipt_pack],
        "messages": [m.model_dump() for m in state.messages],
        "workflow": state.workflow.model_dump()
    }
