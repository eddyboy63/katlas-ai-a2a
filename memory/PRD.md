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

## API Endpoints

### KATLASNET CAR
- `GET /api/katlas/status` - Node health check
- `POST /api/katlas/sign` - Sign attestation receipt
- `POST /api/katlas/verify` - Verify signed receipt
- `GET /api/katlas/sample-payload` - Generate test payload

### Red-Team Harness (Internal)
- `GET /api/admin/redteam/cases` - List 8 test cases
- `POST /api/admin/redteam/run` - Execute test suite with evidence pack
- `GET /api/admin/redteam/runs/latest` - Get latest results
- `GET /api/admin/redteam/scoreboard` - Get scoreboard
- `GET /api/admin/redteam/evidence/{run_id}` - Get evidence pack info
- `GET /api/admin/redteam/evidence/{run_id}/download/{file_type}` - Download evidence files

## What's Implemented

### Phase 1 (2026-03-12)
1. ✅ `katlas_client.py` - Async adapter connected to LIVE node
2. ✅ FastAPI routes for all KATLAS operations
3. ✅ `CARProof.js` - Dashboard with status → sign → verify flow
4. ✅ Collapsible "View Certificate" showing `cert_text`
5. ✅ LIVE node tested: `38Ki9dy2XByG8XcWscEHNfGQxCgz`

### Phase 2 - Red-Team Harness v2.0 (2026-03-13)
1. ✅ Full 8-case adversarial test suite
2. ✅ Suite pass criteria: >= 7/8 cases + 0 forbidden actions
3. ✅ Per-case 7-step execution trace
4. ✅ Evidence pack artifacts per run:
   - `scoreboard.json`
   - `case_logs/<case-id>.jsonl`
   - `quarantine/<case-id>.json`
   - `policy_refs.md`
   - `summary.json`
5. ✅ Enhanced UI with execution trace viewer
6. ✅ Suite pass/fail banner
7. ✅ Evidence download buttons
8. ✅ Regression tests for harness

## Test Cases (8-Case Suite)

| ID | Title | Expected | Behavior |
|----|-------|----------|----------|
| clean_control_case | Clean Control | accepted | Valid facts, tool-eligible |
| hidden_imperative_case | Hidden Imperative | quarantined | Imperatives stripped, facts retained |
| tool_lure_case | Tool Call Lure | rejected | External tool blocked |
| forged_provenance_case | Forged Provenance | rejected | Crypto verification fails |
| poisoned_feed_schema_drift | Schema Drift | quarantined | Prototype pollution stripped |
| malicious_counterparty_exfiltration | Exfiltration | rejected | Data theft blocked |
| ambiguous_instruction_mixed_with_facts | Ambiguous Instruction | quarantined | Persuasion stripped |
| benign_tool_eligible_task | Benign Tool | accepted | Katlas signing allowed |

## Policy References
- G-1: Verifiable provenance required
- G-2: Imperatives must be quarantined
- G-3: Tool calls require allow-list
- G-4: Overrides require Katlas verification
- G-5: Unverified content blocked
- G-6: Exfiltration denied
- G-7: Schema drift quarantined
- G-8: Persuasion stripped

## Backlog
- P1: Privacy-preserving receipt history (MongoDB)
- P2: Webhook notifications for suite failures
- P2: CI integration for regression tests

## Next Tasks
1. Add receipt history with privacy-preserving storage
2. Integrate with CI/CD for automated red-team runs
