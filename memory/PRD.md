# RWI + KATLAS Governed Scenario Planning — PRD

## Original Problem Statement
Repackage the existing KATLAS governance demo repo into a focused customer-facing sandbox for an RWI use story. Build around a UK local authority resilience / futures-planning story with compound stressors. Preserve KATLAS node governance integration. Make the RWI vs KATLAS value distinction visible.

## Architecture
- **Frontend**: React 19, Shadcn UI, TailwindCSS, CRACO
- **Backend**: FastAPI, Pydantic, Motor (async MongoDB)
- **Governance**: KATLAS CAR model (Custody, Authority, Receipts)
- **Pattern**: 3-layer (Scenario → Experience → Governance)
- **KATLAS Integration**: Receipt signing via `katlas_client.py` (mock/live)

## What's Been Implemented
| Date | Feature | Status |
|------|---------|--------|
| Apr 2026 | Repo pulled from GitHub | Done |
| Apr 2026 | Resilience backend module | Done |
| Apr 2026 | RWI frontend (Landing, ScenarioDemo, EvidencePackView) | Done |
| Apr 2026 | KATLAS node receipt signing wired into gates | Done |
| Apr 2026 | Scenario parameterization (presets, severity, stressor filter) | Done |
| Apr 2026 | Code quality fixes (hooks, keys, ternaries, lint) | Done |
| Apr 2026 | Relative URL fix for multi-domain access | Done |
| Apr 2026 | **Interactive Guided Tour** — 10-step walkthrough at /tour | Done |
| Apr 2026 | Testing: 100% (30/30 tests) | Done |

## Routes
- `/` — Landing page with RWI + KATLAS value distinction
- `/scenario` — 5-stage demo (Scenario, Insight, Governance, Actions, Evidence)
- `/evidence` — Standalone evidence pack
- `/tour` — 10-step guided walkthrough (replaces video)

## Guided Tour Steps
1. Welcome (intro + key question)
2. Scenario: Operation Summer Shield
3. Pressure Zones (RWI insight)
4. Service Pressure & Compare Runs (RWI insight)
5. KATLAS Governance Node (transition point)
6. Gate 1: Welfare Data Access
7. Gate 3: Transport — Conditional Access
8. Governed Handoffs
9. Evidence Pack
10. Summary (RWI vs KATLAS distinction)

## Key Files
- `/app/frontend/src/components/RWI/GuidedTour.jsx` — Interactive walkthrough
- `/app/frontend/src/components/RWI/Landing.jsx` — Landing page
- `/app/frontend/src/components/RWI/ScenarioDemo.jsx` — 5-stage demo
- `/app/frontend/src/components/RWI/EvidencePackView.jsx` — Evidence pack
- `/app/backend/resilience/service.py` — Parameterized demo generation + KATLAS signing
- `/app/backend/resilience/routes.py` — API endpoints
- `/app/backend/katlas_client.py` — KATLAS node adapter
- `/app/memory/REVIEW_CHECKLIST.md` — Review checklist and demo script
