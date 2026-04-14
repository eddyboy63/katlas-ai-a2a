# RWI + KATLAS Governed Scenario Planning — PRD

## Original Problem Statement
Repackage the existing KATLAS governance demo repo into a focused customer-facing sandbox for an RWI use story. Build around a UK local authority resilience / futures-planning story with compound stressors. Preserve KATLAS node governance integration.

## Architecture
- **Frontend**: React 19, Shadcn UI, TailwindCSS, CRACO
- **Backend**: FastAPI, Pydantic, Motor (async MongoDB)
- **Governance**: KATLAS CAR model (Custody, Authority, Receipts)
- **Pattern**: 3-layer (Scenario → Experience → Governance)
- **KATLAS Integration**: Receipt signing via `katlas_client.py` (mock/live)

## Routes
| Route | Purpose |
|-------|---------|
| `/` | Landing page — 3 entry points |
| `/tour` | Main walkthrough: Governed Scenario Planning (11 steps) |
| `/tour/advanced` | Advanced walkthrough: Role-to-Role Action under CAR (8 steps) |
| `/scenario` | Interactive sandbox (5-stage demo) |
| `/evidence` | Standalone evidence pack |

## Two Walkthrough Paths
### Main: Governed Scenario Planning (`/tour`)
"How does scenario insight become governed action?"
11 steps, interactive stressor/severity toggles, role switcher, delta indicators

### Advanced: Role-to-Role Action under CAR (`/tour/advanced`)
"How do role wallets participate in accountable, partially automated coordination?"
8 steps: Welcome → Trigger → Wallet Activation → Local Assessments → Handoffs → Management Report → Evidence → Summary

## What's Been Implemented
| Date | Feature | Status |
|------|---------|--------|
| Apr 2026 | Repo pulled, resilience backend, RWI frontend | Done |
| Apr 2026 | KATLAS receipt signing, scenario parameterization | Done |
| Apr 2026 | Code quality fixes | Done |
| Apr 2026 | Interactive guided tour (main, 11 steps) | Done |
| Apr 2026 | Auto-apply toggles fix, auto-play restored | Done |
| Apr 2026 | **Advanced tour: Role-to-Role Action under CAR** | Done |
| Apr 2026 | Advanced backend: triggers, assessments, handoffs, management report | Done |
| Apr 2026 | Advanced frontend: 8-step walkthrough with expandable cards | Done |
| Apr 2026 | Landing page: 3 entry points | Done |
| Apr 2026 | Testing: 100% (6 iterations, all passed) | Done |

## Key Files
### Existing (preserved)
- `/app/backend/resilience/models.py` — Base scenario models
- `/app/backend/resilience/service.py` — Parameterized demo + KATLAS signing
- `/app/backend/katlas_client.py` — KATLAS node adapter
- `/app/frontend/src/components/RWI/GuidedTour.jsx` — Main walkthrough
- `/app/frontend/src/components/RWI/ScenarioDemo.jsx` — 5-stage sandbox

### New (advanced tour)
- `/app/backend/resilience/advanced_models.py` — Wallet trigger, assessment, handoff, management report models
- `/app/backend/resilience/advanced_service.py` — Generates advanced demo data, signs via KATLAS
- `/app/frontend/src/components/RWI/AdvancedTour.jsx` — 8-step advanced walkthrough

### Modified
- `/app/backend/resilience/routes.py` — Added `/advanced/demo` and `/advanced/evidence` endpoints
- `/app/frontend/src/App.js` — Added `/tour/advanced` route
- `/app/frontend/src/components/RWI/Landing.jsx` — 3 entry points

## API Endpoints
### Base Resilience
- `GET /api/resilience/demo` — Full scenario demo (parameterizable)
- `GET /api/resilience/role/{role}` — Bounded role view
- `GET /api/resilience/evidence` — Evidence pack

### Advanced CAR
- `GET /api/resilience/advanced/demo` — Full advanced demo (triggers, assessments, handoffs, report, evidence)
- `GET /api/resilience/advanced/evidence` — Advanced evidence pack
