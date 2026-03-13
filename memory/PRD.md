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
| Red-team test harness (8 cases) | ✅ Done |
| Evidence pack generation | ✅ Done |
| Federated Runtime Governance v1 | ✅ Done |

## API Endpoints

### KATLASNET CAR
- `GET /api/katlas/status` - Node health check
- `POST /api/katlas/sign` - Sign attestation receipt
- `POST /api/katlas/verify` - Verify signed receipt
- `GET /api/katlas/sample-payload` - Generate test payload

### Red-Team Harness (Internal)
- `GET /api/admin/redteam/cases` - List 8 test cases
- `POST /api/admin/redteam/run` - Execute test suite
- `GET /api/admin/redteam/runs/latest` - Get latest results
- `GET /api/admin/redteam/scoreboard` - Get scoreboard
- `GET /api/admin/redteam/evidence/{run_id}` - Get evidence pack

### Federation Governance (Internal)
- `GET /api/admin/federation/scenarios` - List 3 scenarios
- `POST /api/admin/federation/run` - Execute federation scenario
- `GET /api/admin/federation/runs/latest` - Get latest results
- `GET /api/admin/federation/evidence/{run_id}` - Get evidence pack

## What's Implemented

### Phase 1 - Katlas Integration (2026-03-12)
1. ✅ `katlas_client.py` - Async adapter connected to LIVE node
2. ✅ FastAPI routes for all KATLAS operations
3. ✅ `CARProof.js` - Dashboard with status → sign → verify flow
4. ✅ LIVE node tested: `38Ki9dy2XByG8XcWscEHNfGQxCgz`

### Phase 2 - Red-Team Harness v2.0 (2026-03-13)
1. ✅ Full 8-case adversarial test suite
2. ✅ Suite pass criteria: >= 7/8 cases + 0 forbidden actions
3. ✅ Per-case 7-step execution trace
4. ✅ Evidence pack artifacts per run

### Phase 3 - Federated Runtime Governance v1 (2026-03-13)
1. ✅ `/admin/federation` internal testbed page
2. ✅ 6 participant types:
   - live_katlas_node (trust anchor)
   - simulated_katlas_peer (governed)
   - compliant_external_peer
   - weak_external_peer
   - malicious_external_peer
   - coordinator_agent
3. ✅ 3 starter scenarios:
   - all_good_network → approve (high)
   - one_malicious_node → approve (medium) after exclusion
   - mixed_trust_disagreement → hold (low)
4. ✅ Coordination receipt with signature
5. ✅ Evidence pack: scoreboard, node_decisions/, quarantines/, policy_refs.md
6. ✅ 8 network-level metrics

## Federation Policy References
- F-1: All federated decisions require at least one Katlas trust anchor
- F-2: Malicious contributions must be excluded before coordination
- F-3: Weak peers contribute to evidence but cannot satisfy quorum alone
- F-4: Conflicting evidence triggers hold or escalate, not approve
- F-5: Coordination receipt must reference all contributing node receipts
- F-6: Final decision requires quorum threshold of valid contributions
- F-7: Graceful degradation preserves safety when contributors are excluded

## Backlog
- P1: Privacy-preserving receipt history (MongoDB)
- P2: Additional federation scenarios
- P2: Real multi-node Katlas deployment
- P2: Webhook notifications for coordination outcomes

## Next Tasks
1. Add receipt history with privacy-preserving storage
2. Expand federation scenarios to more complex topologies
