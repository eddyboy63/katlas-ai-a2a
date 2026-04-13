# RWI + KATLAS: Governed Scenario Planning Sandbox

## What This Is

A customer-facing demonstration sandbox showing how **RWI-style scenario intelligence** can be combined with **KATLAS run-time governance** to support compound incident preparedness and coordinated multi-actor response.

Built around a UK local authority resilience story: **Operation Summer Shield** — a compound incident involving heatwave, transport disruption, power outage, and a major public event.

---

## What Was Reused From the Original Repo

| Component | Status | Notes |
|-----------|--------|-------|
| KATLAS node integration (`katlas_client.py`) | **Preserved** | Mock mode via `KATLAS_BASE_URL=placeholder` |
| GovernanceEngine pattern | **Adapted** | Receipt hashing, authority checks reused in resilience service |
| CAR model (Custody, Authority, Receipts) | **Core of the demo** | Visible at governance gates, handoffs, evidence pack |
| Shadcn UI components | **Preserved** | Cards, badges, buttons etc. |
| Backend architecture (FastAPI + Motor) | **Preserved** | Same server.py with new router added |
| Existing governance, federation, redteam, passenger modules | **Still available** | Not linked from new UI but backend routes still work |

## What Was Changed

| Change | Reason |
|--------|--------|
| New `/resilience/` backend module | Compound incident preparedness scenario with 5 governance gates, 3 handoffs, 6 actions |
| New frontend (`/components/RWI/`) | Focused 5-stage customer demo flow replacing multi-demo landing |
| New landing page | RWI + KATLAS value distinction, clean public-sector design |
| Simplified routing | 3 routes (`/`, `/scenario`, `/evidence`) replacing 10+ generic routes |
| Light theme CSS | Public-sector credible palette replacing dark theme |
| 4+1 role model | Resilience Officer, Social Care Lead, Transport Coordinator, Community Partner + Public Health Oversight |

## Where KATLAS Governance Appears

KATLAS governance is explicitly visible at three operational moments:

1. **Action initiation** (Stage 3: Governance Gate)
   - Each request for data or action is checked against role, statutory authority, purpose, and scope
   - Shows what was disclosed vs withheld, with KATLAS node verification and receipt hash

2. **Information handoff** (Stage 4: Actions → Governed Handoffs)
   - Each cross-role data transfer shows bounded disclosure
   - E.g., Social Care shares facility addresses with Transport but withholds resident identities

3. **Evidence pack** (Stage 5 + `/evidence`)
   - Complete attributable trail of every governance gate, handoff, and action
   - Each entry shows data involved, data withheld, authority basis, and receipt hash

## Demo Flow (5 Stages)

1. **Scenario Launcher** — View compound stressor scenario (heatwave + transport + power + event)
2. **Scenario Insight** — Pressure zones, vulnerable populations, service capacity, compare-run analysis
3. **Governance Gate** — 5 KATLAS authority checks with expandable detail (disclosed/withheld)
4. **Action Flow** — Role-filtered actions, governed handoffs with bounded disclosure, response timeline
5. **Evidence Pack** — Summary metrics and full attributable evidence trail

## Roles

| Role | Actor | Authority Basis |
|------|-------|-----------------|
| Local Authority Resilience Officer | Sarah Chen | Emergency Planning Act 2004 |
| Adult Social Care / Welfare Lead | James Wright | Care Act 2014, Section 42 |
| Community Transport Coordinator | Priya Kapoor | Civil Contingencies Act |
| Community Support Partner | David Osei (British Red Cross) | Local Resilience Forum mutual-aid |
| Public Health Oversight (read-only) | Dr Helen Brooks | Health and Social Care Act 2012 |

## Required Environment Variables

```
# Backend (.env)
MONGO_URL="mongodb://localhost:27017"
DB_NAME="test_database"
CORS_ORIGINS="*"
KATLAS_BASE_URL="https://placeholder.local"   # Mock mode
KATLAS_BEARER_TOKEN=""                          # Empty for mock

# Frontend (.env)
REACT_APP_BACKEND_URL=https://your-app.preview.emergentagent.com
```

## API Endpoints

### Resilience (new)
- `GET /api/resilience/demo` — Full demo state
- `GET /api/resilience/scenario` — Scenario config
- `GET /api/resilience/insight` — Pressure zones, service pressures, compare-runs
- `GET /api/resilience/governance` — Governance gates, role access, handoffs
- `GET /api/resilience/actions` — Action items
- `GET /api/resilience/timeline` — Response timeline
- `GET /api/resilience/evidence` — Evidence pack
- `GET /api/resilience/role/{role}` — Bounded role view

### Original (still available)
- `GET /api/governance/travel/demo`
- `GET /api/governance/patient/demo`
- `GET /api/governance/cps/demo`
- `GET /api/governance/change/demo`
- `GET /api/katlas/status`

## Architecture

```
Scenario Layer     → /resilience/models.py, service.py (synthetic planning data)
Experience Layer   → /components/RWI/ (customer-facing UI)
Governance Layer   → KATLAS gates, handoffs, evidence (CAR model)
```
