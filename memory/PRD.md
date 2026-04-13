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
| Apr 2026 | Resilience backend module (models, service, routes) | Done |
| Apr 2026 | RWI frontend (Landing, ScenarioDemo, EvidencePackView) | Done |
| Apr 2026 | KATLAS node receipt signing wired into governance gates | Done |
| Apr 2026 | Scenario parameterization (presets, severity, stressor filter) | Done |
| Apr 2026 | Code quality fixes (hooks, keys, ternaries, lint) | Done |
| Apr 2026 | Relative URL fix for multi-domain access | Done |
| Apr 2026 | **Interactive Guided Tour** — 11-step user-driven walkthrough | Done |
| Apr 2026 | Stressor toggles with delta cascade indicators | Done |
| Apr 2026 | Severity selector with population/capacity scaling | Done |
| Apr 2026 | Role switcher with live bounded-view comparison | Done |
| Apr 2026 | Testing: 100% (all 4 iterations passed) | Done |

## Routes
- `/` — Landing page
- `/scenario` — 5-stage demo
- `/evidence` — Standalone evidence pack
- `/tour` — 11-step interactive walkthrough

## Interactive Tour Steps
1. Welcome (intro)
2. Scenario: Operation Summer Shield
3. **Interactive: Stressor toggles** (toggle on/off, apply, see cascade)
4. **Interactive: Severity selector** (low/moderate/high/critical with deltas)
5. Scenario Insight (zones, pressures)
6. Transition: Where KATLAS Begins
7. Governance Gates (expandable)
8. **Interactive: Role Switcher** (5 roles with live bounded views)
9. Governed Handoffs
10. Evidence Pack
11. Summary + links

## Key Files
- `/app/frontend/src/components/RWI/GuidedTour.jsx` — Interactive walkthrough
- `/app/frontend/src/components/RWI/Landing.jsx` — Landing page
- `/app/frontend/src/components/RWI/ScenarioDemo.jsx` — 5-stage demo
- `/app/frontend/src/components/RWI/EvidencePackView.jsx` — Evidence pack
- `/app/backend/resilience/service.py` — Parameterized demo + KATLAS signing
- `/app/backend/resilience/routes.py` — API endpoints
- `/app/backend/katlas_client.py` — KATLAS node adapter
- `/app/memory/REVIEW_CHECKLIST.md` — Review checklist and demo script
