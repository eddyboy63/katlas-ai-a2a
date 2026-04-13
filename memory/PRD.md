# KATLAS Governance Demo - Product Requirements Document

## Original Problem Statement
Pull repo from GitHub: https://github.com/eddyboy63/katlas-ai-a2a/tree/Sandbox-demos
This is a modification task — preserve existing KATLAS node governance integration. Goal is to adapt and repackage, not replace core working flows.

## Architecture
- **Frontend**: React 19, Shadcn UI, TailwindCSS, CRACO (with `@` alias)
- **Backend**: FastAPI, Pydantic, Motor (async MongoDB)
- **Database**: MongoDB (Motor AsyncIOMotorClient)
- **Pattern**: Mock-first adapter pattern simulating Katlas multi-node federation
- **External Integration**: KATLASNET CAR layer (mock mode when `KATLAS_BASE_URL` contains "placeholder")

## Core Requirements
- **"Wallet-Centric" demonstrators** for:
  - Assisted Travel Advisor (`/demos/travel`)
  - Assisted Patient Advisor (`/demos/patient`)
  - CPS Brief & Advocate Allocation (`/demos/cps`)
- **Governed Change Management** scenario
- **"Authorised Delivery Chain"** ribbon (5 stages)
- **Video Walkthrough Mode** (`/walkthrough`)
- **CAR Proof Dashboard** (`/technical`)
- **Red Team Harness** (`/admin/redteam`)
- **Federation Runtime** (`/admin/federation`)

## What's Been Implemented
| Date | Feature | Status |
|------|---------|--------|
| Apr 2026 | Repo pulled from GitHub (Sandbox-demos branch) | Done |
| Apr 2026 | Full backend setup with all modules (governance, federation, redteam, passenger_decision) | Done |
| Apr 2026 | Frontend setup with all components and routes | Done |
| Apr 2026 | Mock KATLAS node integration working | Done |
| Apr 2026 | All 4 governance demo endpoints verified | Done |
| Apr 2026 | Testing: 100% pass rate (21/21 tests) | Done |

## Key API Endpoints
- `GET /api/` - Root
- `GET /api/katlas/status` - KATLASNET node status (mock)
- `POST /api/katlas/sign` - Sign receipt (mock)
- `POST /api/katlas/verify` - Verify receipt (mock)
- `GET /api/governance/info` - Governance substrate info
- `GET /api/governance/travel/demo` - Travel advisor demo
- `GET /api/governance/patient/demo` - Patient advisor demo
- `GET /api/governance/cps/demo` - CPS demo
- `GET /api/governance/change/demo` - Change management demo
- `POST /api/governance/travel/baggage/share` - Baggage share link
- `GET /api/governance/travel/baggage/evidence-pack` - Evidence pack
- Red team endpoints: `/api/admin/redteam/*`
- Federation endpoints: `/api/admin/federation/*`
- Passenger decision endpoints: `/api/passenger/*`

## Frontend Routes
- `/` and `/demos` - Demo Landing (3 workflow cards)
- `/demos/travel` - Assisted Travel Demo
- `/demos/patient` - Assisted Patient Demo
- `/demos/cps` - CPS Brief & Advocate Allocation
- `/walkthrough` - Guided Walkthrough Mode
- `/technical` - CAR Proof Dashboard
- `/admin/redteam` - Red Team Admin
- `/admin/federation` - Federation Admin
- `/passenger` - Passenger Decision Demo
- `/governance` - KATLAS Governance

## Environment
- `KATLAS_BASE_URL=https://placeholder.local` (enables mock mode)
- `KATLAS_BEARER_TOKEN=""` (empty for mock)
- `MONGO_URL=mongodb://localhost:27017`
- `DB_NAME=test_database`

## Prioritized Backlog
### P0 - None (stable)
### P1 - High (On Hold per user directive)
- Code quality items flagged by automated scripts
### P2 - Medium (Future)
- Replace mock federation peers with real multi-node Katlas deployment
### P3 - Low (Future)
- CI/CD integration
- Refactor high-complexity functions
