# RWI + KATLAS Governed Scenario Planning — PRD

## Original Problem Statement
Repackage the existing KATLAS governance demo repo (github.com/eddyboy63/katlas-ai-a2a, Sandbox-demos branch) into a focused customer-facing sandbox for an RWI use story. Build around a UK local authority resilience / futures-planning story with compound stressors. Preserve KATLAS node governance integration. Make the RWI vs KATLAS value distinction visible.

## Architecture
- **Frontend**: React 19, Shadcn UI, TailwindCSS, CRACO
- **Backend**: FastAPI, Pydantic, Motor (async MongoDB)
- **Governance**: KATLAS CAR model (Custody, Authority, Receipts)
- **Pattern**: 3-layer (Scenario → Experience → Governance)

## Core Requirements
- Scenario Launcher with compound stressors
- Scenario Insight view (pressure zones, compare-runs)
- Governance Gate (KATLAS authority checks)
- Multi-actor Action Flow (role-based views)
- Evidence Pack (attributable receipts)
- 4+1 roles with bounded disclosure
- Public-sector credible design

## What's Been Implemented
| Date | Feature | Status |
|------|---------|--------|
| Apr 2026 | Repo pulled from GitHub (Sandbox-demos branch) | Done |
| Apr 2026 | New resilience backend module (models, service, routes) | Done |
| Apr 2026 | New RWI frontend (Landing, ScenarioDemo, EvidencePackView) | Done |
| Apr 2026 | 5-stage demo flow working end-to-end | Done |
| Apr 2026 | 5 governance gates with KATLAS verification | Done |
| Apr 2026 | 3 governed handoffs with bounded disclosure | Done |
| Apr 2026 | 6 tracked actions with role-based filtering | Done |
| Apr 2026 | 14-entry evidence pack with receipt hashes | Done |
| Apr 2026 | Role-based bounded views for all 5 roles | Done |
| Apr 2026 | Testing: 100% pass (27/27 tests) | Done |

## Prioritized Backlog
### P0 — None (stable)
### P1 — High
- Interactive scenario parameter adjustment (tweak severity, add/remove stressors)
- Real KATLAS node integration (replace mock with live)
### P2 — Medium
- PDF export for evidence pack
- Role-switching interactive view
- Map visualization for pressure zones
### P3 — Low
- Compare-run interactive charts
- Scenario library (multiple pre-seeded scenarios)
- Audit log persistence to MongoDB

## Key Files
- `/app/backend/resilience/models.py` — Scenario, governance, evidence models
- `/app/backend/resilience/service.py` — Seeded demo data generation
- `/app/backend/resilience/routes.py` — API endpoints
- `/app/frontend/src/components/RWI/Landing.jsx` — Landing page
- `/app/frontend/src/components/RWI/ScenarioDemo.jsx` — 5-stage demo flow
- `/app/frontend/src/components/RWI/EvidencePackView.jsx` — Standalone evidence pack
- `/app/backend/katlas_client.py` — KATLAS node integration (preserved)

## Environment Variables
- `KATLAS_BASE_URL=https://placeholder.local` (mock mode)
- `KATLAS_BEARER_TOKEN=""` (empty for mock)
- `MONGO_URL`, `DB_NAME`, `CORS_ORIGINS` (standard)
- `REACT_APP_BACKEND_URL` (frontend API base)
