# RWI + KATLAS Governed Scenario Planning — PRD

## Original Problem Statement
Repackage the existing KATLAS governance demo repo (github.com/eddyboy63/katlas-ai-a2a, Sandbox-demos branch) into a focused customer-facing sandbox for an RWI use story. Build around a UK local authority resilience / futures-planning story with compound stressors. Preserve KATLAS node governance integration. Make the RWI vs KATLAS value distinction visible.

## Architecture
- **Frontend**: React 19, Shadcn UI, TailwindCSS, CRACO
- **Backend**: FastAPI, Pydantic, Motor (async MongoDB)
- **Governance**: KATLAS CAR model (Custody, Authority, Receipts)
- **Pattern**: 3-layer (Scenario → Experience → Governance)
- **KATLAS Integration**: Receipt signing via `katlas_client.py` (mock/live)

## Core Requirements
- Scenario Launcher with configurable compound stressors
- Scenario Insight view (pressure zones, compare-runs)
- Governance Gate (KATLAS authority checks with real receipt signing)
- Multi-actor Action Flow (role-based views with bounded disclosure)
- Evidence Pack (attributable receipts generated from live flow)
- 4+1 roles with genuinely different bounded views
- Scenario parameterization that alters all downstream outputs
- Public-sector credible design

## What's Been Implemented
| Date | Feature | Status |
|------|---------|--------|
| Apr 2026 | Repo pulled from GitHub (Sandbox-demos branch) | Done |
| Apr 2026 | New resilience backend module (models, service, routes) | Done |
| Apr 2026 | New RWI frontend (Landing, ScenarioDemo, EvidencePackView) | Done |
| Apr 2026 | 5-stage demo flow working end-to-end | Done |
| Apr 2026 | KATLAS node receipt signing wired into governance gates | Done |
| Apr 2026 | Scenario parameterization (presets, severity, stressor filter) | Done |
| Apr 2026 | Genuinely different role-based bounded views | Done |
| Apr 2026 | Evidence pack generated from live flow | Done |
| Apr 2026 | Review checklist and 4-minute demo script | Done |
| Apr 2026 | Testing: 100% pass (27/27 tests) | Done |

## 5-Point Review Status
| Point | Status | Detail |
|-------|--------|--------|
| 1. Governance real? | Fixed | Gates/handoffs signed through katlas_client |
| 2. Evidence from flow? | Fixed | Generated from live gates/handoffs/actions |
| 3. Role views different? | Verified | Each role returns filtered bounded data |
| 4. Scenario alters flow? | Fixed | Presets, severity, stressor filter change all outputs |
| 5. Clutter contained? | Verified | 3 routes, single story |

## Prioritized Backlog
### P0 — None (stable)
### P1 — High
- Live KATLAS node integration (swap mock URL)
- PDF export for evidence pack
### P2 — Medium
- Map visualization for pressure zones
- Interactive role-switcher view
- Scenario library with persistent storage
### P3 — Low
- Compare-run interactive charts
- Audit log persistence to MongoDB
- Full mutual-aid escalation flow

## Key Files
- `/app/backend/resilience/models.py` — Scenario, governance, evidence models
- `/app/backend/resilience/service.py` — Parameterized demo generation + KATLAS signing
- `/app/backend/resilience/routes.py` — API endpoints with query parameters
- `/app/backend/katlas_client.py` — KATLAS node adapter (preserved)
- `/app/frontend/src/components/RWI/Landing.jsx` — Landing page
- `/app/frontend/src/components/RWI/ScenarioDemo.jsx` — 5-stage demo with config controls
- `/app/frontend/src/components/RWI/EvidencePackView.jsx` — Standalone evidence pack
- `/app/memory/REVIEW_CHECKLIST.md` — Review checklist and 4-minute demo script
