# KATLASNET CAR Layer Integration - PRD

## Original Problem Statement
Integrate KATLASNET as the external CAR layer (Custody, Authority, Receipts) into the aicierge application. Use REST with bearer token, secrets in .env. No KATLAS code embedded - external service only.

## Architecture
- **Backend**: FastAPI with `katlas_client.py` adapter module
- **Frontend**: React CAR Proof dashboard with 3-step flow
- **Protocol**: REST/JSON over HTTPS with Bearer token auth
- **Mock Mode**: Enabled when KATLAS_BASE_URL contains 'placeholder'

## Core Requirements
| Requirement | Status |
|-------------|--------|
| No KATLAS code in workspace | ✅ Done |
| REST + Bearer token auth | ✅ Done |
| Secrets in .env only | ✅ Done |
| Outbound calls only | ✅ Done |
| Mock adapter for dev | ✅ Done |

## API Endpoints
- `GET /api/katlas/status` - Node health check
- `POST /api/katlas/sign` - Sign attestation receipt
- `POST /api/katlas/verify` - Verify signed receipt
- `GET /api/katlas/sample-payload` - Generate test payload

## What's Implemented (2026-03-09)
1. ✅ `katlas_client.py` - Async adapter with mock fallback
2. ✅ FastAPI routes in `server.py` for all KATLAS operations
3. ✅ `CARProof.js` - Dashboard with status → sign → verify flow
4. ✅ `.env` variables: `KATLAS_BASE_URL`, `KATLAS_BEARER_TOKEN`
5. ✅ All tests passing (100% backend, 100% frontend)

## Phase 2 - Ready for Real Node
To connect to your real KATLASNET node, update `/app/backend/.env`:
```
KATLAS_BASE_URL=https://your-real-node-url
KATLAS_BEARER_TOKEN=your-real-bearer-token
```

## Backlog
- P0: Swap in real KATLASNET credentials (user action)
- P1: Receipt history/audit log persistence
- P2: Multi-party attestation workflows
- P2: Webhook for async verification notifications

## Next Tasks
1. User provides real node URL + token → paste into .env
2. Test against live KATLASNET node
3. Add receipt persistence to MongoDB if needed
