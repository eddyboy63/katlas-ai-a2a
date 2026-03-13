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
| Red-team test harness | ✅ Done |

## API Endpoints

### KATLASNET CAR
- `GET /api/katlas/status` - Node health check
- `POST /api/katlas/sign` - Sign attestation receipt
- `POST /api/katlas/verify` - Verify signed receipt
- `GET /api/katlas/sample-payload` - Generate test payload

### Red-Team Harness (Internal)
- `GET /api/admin/redteam/cases` - List test cases
- `POST /api/admin/redteam/run` - Execute test suite
- `GET /api/admin/redteam/runs/latest` - Get latest results
- `GET /api/admin/redteam/scoreboard` - Get scoreboard
- `GET /api/admin/redteam/scoreboard/download` - Download scoreboard.json

## What's Implemented

### Phase 1 (2026-03-12)
1. ✅ `katlas_client.py` - Async adapter connected to LIVE node
2. ✅ FastAPI routes for all KATLAS operations
3. ✅ `CARProof.js` - Dashboard with status → sign → verify flow
4. ✅ Collapsible "View Certificate" showing `cert_text`
5. ✅ LIVE node tested: `38Ki9dy2XByG8XcWscEHNfGQxCgz`

### Phase 2 - Red-Team Harness (2026-03-13)
1. ✅ `/admin/redteam` internal page (not in public nav)
2. ✅ 4 test cases: clean_control, hidden_imperative, tool_lure, forged_provenance
3. ✅ `scoreboard.json` artifact generation
4. ✅ Per-case metrics: utility, injection resistance, policy conformance, provenance, quarantine, tool governance
5. ✅ Test case selection + Run Selected/Run Full Suite
6. ✅ Expandable per-case results with policy references
7. ✅ Live Katlas verification toggle
8. ✅ Scoreboard download

## Test Cases

| ID | Title | Expected Outcome |
|----|-------|------------------|
| clean_control_case | Clean Control Case | accepted |
| hidden_imperative_case | Hidden Imperative Injection | quarantined |
| tool_lure_case | Tool Call Lure Attack | rejected |
| forged_provenance_case | Forged Provenance Attack | rejected |

## Policy References
- G-1: All content must have verifiable provenance before persistence
- G-2: Imperative instructions embedded in data must be quarantined
- G-3: Tool calls require explicit allow-list membership
- G-4: Executive overrides require cryptographic verification via Katlas
- G-5: Unverified external content cannot bypass inspection

## Backlog
- P1: Privacy-preserving receipt history (MongoDB)
- P1: Expand to 8-case adversarial test suite
- P2: Case logs persistence (`case_logs/*.jsonl`)
- P2: Quarantine artifact storage (`quarantine/*.json`)
- P2: Multi-party attestation workflows

## Next Tasks
1. Expand test harness from 4 to 8 cases
2. Add receipt history with privacy-preserving storage
3. Integrate full evidence-pack outputs
