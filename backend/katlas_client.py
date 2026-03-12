"""
KATLASNET CAR (Custody, Authority, Receipts) Client Adapter

External service integration - NO KATLAS code embedded.
Uses REST with Bearer token authentication.
Mock responses enabled when KATLAS_BASE_URL contains 'placeholder'.
"""

import os
import httpx
from datetime import datetime, timezone
from typing import Optional
import hashlib
import secrets


def _is_mock_mode() -> bool:
    """Check if we're in mock mode (placeholder URL)"""
    base_url = os.environ.get('KATLAS_BASE_URL', '')
    return 'placeholder' in base_url.lower()


def _get_headers() -> dict:
    """Get authorization headers"""
    token = os.environ.get('KATLAS_BEARER_TOKEN', '')
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _get_base_url() -> str:
    """Get base URL from environment"""
    return os.environ.get('KATLAS_BASE_URL', 'https://placeholder.local')


# ============== MOCK RESPONSES ==============

def _mock_status_response() -> dict:
    return {
        "status": "ok",
        "service": "katlasnet",
        "version": "alpha-57-mock",
        "node_id": "katlasnet-mock-001",
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mock_mode": True
    }


def _mock_sign_response(payload: dict) -> dict:
    # Generate deterministic mock hashes
    payload_str = str(sorted(payload.items()))
    receipt_hash = f"sha256:{hashlib.sha256(payload_str.encode()).hexdigest()[:32]}"
    mock_signature = secrets.token_urlsafe(64)
    mock_key_id = "kid:9F3A" + secrets.token_hex(4).upper() + "C21D"
    
    return {
        "verification": "SUCCESS",
        "signed_receipt": {
            "payload": payload,
            "receipt_hash": receipt_hash,
            "signature": f"base64:{mock_signature}",
            "signer": {
                "issuer": "KATLASNET Attestation CA (MOCK)",
                "key_id": mock_key_id
            }
        },
        "signer_fingerprint": mock_key_id.replace("kid:", ""),
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mock_mode": True
    }


def _mock_verify_response(signed_receipt: dict) -> dict:
    # Extract data from signed receipt for mock verification
    receipt_hash = signed_receipt.get("receipt_hash", "sha256:unknown")
    signer = signed_receipt.get("signer", {})
    key_id = signer.get("key_id", "kid:UNKNOWN")
    
    return {
        "verification": "SUCCESS",
        "receipt_hash": receipt_hash,
        "signer_fingerprint": key_id.replace("kid:", ""),
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mock_mode": True
    }


# ============== PUBLIC API ==============

async def get_status() -> dict:
    """
    GET /status - Check KATLASNET node status
    Returns node health, version, and identity
    """
    if _is_mock_mode():
        return _mock_status_response()
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(
            f"{_get_base_url()}/status",
            headers=_get_headers()
        )
        
        if response.status_code == 401:
            return {"error": "unauthorized", "status_code": 401}
        
        response.raise_for_status()
        return response.json()


async def sign_receipt(payload: dict) -> dict:
    """
    POST /v1/receipts/sign - Sign a receipt/attestation
    
    Payload should contain:
    - receipt_type: Type of attestation (e.g., "handover_attestation")
    - event_id: Unique event identifier
    - timestamp_utc: ISO timestamp
    - actor_role: Role of the attesting party
    - counterparty_role: Role of the other party
    - artifact_hash: Hash of the artifact being attested
    - policy_id: Policy governing this attestation
    - assertions: Key assertions being made
    - evidence_hashes: List of evidence hashes
    - exceptions: Any exceptions noted
    """
    if _is_mock_mode():
        return _mock_sign_response(payload)
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            f"{_get_base_url()}/receipts/sign",
            headers=_get_headers(),
            json=payload
        )
        
        if response.status_code == 401:
            return {"error": "unauthorized", "status_code": 401}
        if response.status_code == 400:
            return {"error": "validation_error", "detail": response.json().get("detail", "Invalid payload")}
        
        response.raise_for_status()
        return response.json()


async def verify_receipt(signed_receipt: dict) -> dict:
    """
    POST /receipts/verify - Verify a signed receipt
    
    Input should be the signed_receipt object returned from sign_receipt
    """
    if _is_mock_mode():
        return _mock_verify_response(signed_receipt)
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            f"{_get_base_url()}/receipts/verify",
            headers=_get_headers(),
            json={"signed_receipt": signed_receipt}
        )
        
        if response.status_code == 401:
            return {"error": "unauthorized", "status_code": 401}
        
        response.raise_for_status()
        return response.json()


def generate_sample_payload(
    event_id: Optional[str] = None,
    actor_role: str = "TerminalOperator",
    counterparty_role: str = "Carrier",
    seal_id: str = "S-8891",
    artifact_hash: Optional[str] = None
) -> dict:
    """
    Generate a sample attestation payload for testing/demo
    Uses hashes instead of raw sensitive data
    """
    if event_id is None:
        event_id = f"FC-ATT-{datetime.now().year}-{secrets.randbelow(999999):06d}"
    
    if artifact_hash is None:
        artifact_hash = f"sha256:{secrets.token_hex(32)}"
    
    return {
        "receipt_type": "handover_attestation",
        "event_id": event_id,
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "actor_role": actor_role,
        "counterparty_role": counterparty_role,
        "artifact_hash": artifact_hash,
        "policy_id": "COU-FREIGHT-001",
        "assertions": {
            "seal_id": seal_id,
            "seal_intact": True,
            "damage_visible": False,
            "temp_range_ok": True
        },
        "evidence_hashes": [
            f"sha256:{secrets.token_hex(32)}",
            f"sha256:{secrets.token_hex(32)}"
        ],
        "exceptions": []
    }
