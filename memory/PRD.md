# KATLASNET CAR Layer Integration - PRD

## Original Problem Statement
Integrate KATLASNET as the external CAR layer (Custody, Authority, Receipts) into the aicierge application. Use REST with bearer token, secrets in .env. No KATLAS code embedded - external service only.

## Architecture
- **Backend**: FastAPI with `katlas_client.py` adapter module
- **Frontend**: React CAR Proof dashboard with 3-step flow
- **Protocol**: REST/JSON over HTTPS with Bearer token auth
- **Node**: `https://katlasnet.katlastechnology.io/api/v1`

## Core Requirements
| Requirement | Status |
|-------------|--------|
| No KATLAS code in workspace | ✅ Done |
| REST + Bearer token auth | ✅ Done |
| Secrets in .env only | ✅ Done |
| Outbound calls only | ✅ Done |
| LIVE node connection | ✅ Done |

## API Endpoints
- `GET /api/katlas/status` - Node health check
- `POST /api/katlas/sign` - Sign attestation receipt
- `POST /api/katlas/verify` - Verify signed receipt (requires cert_encoded)
- `GET /api/katlas/sample-payload` - Generate test payload

## What's Implemented (2026-03-12)
1. ✅ `katlas_client.py` - Async adapter connected to LIVE node
2. ✅ FastAPI routes in `server.py` for all KATLAS operations
3. ✅ `CARProof.js` - Dashboard with status → sign → verify flow
4. ✅ Collapsible "View Certificate" showing `cert_text`
5. ✅ LIVE node tested: `38Ki9dy2XByG8XcWscEHNfGQxCgz`
6. ✅ All tests passing (100% backend, 100% frontend)

## Key Learnings from LIVE Integration
- Verify endpoint requires `cert_encoded` field in signed_receipt
- Receipt hash format: `ripemd160:...` (not sha256)
- Response includes `cert_text` (plain-English certificate)

## Backlog
- P1: Receipt history (privacy-preserving: hashes + metadata only)
- P2: Adversarial test harness integration (8-case suite)
- P2: Scoreboard + evidence-pack outputs

## Next Tasks
1. Implement privacy-preserving receipt history (MongoDB)
2. Integrate adversarial test harness from prompts_MM.pdf
