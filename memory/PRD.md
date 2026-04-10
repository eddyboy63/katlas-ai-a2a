# KATLAS Governance Demo - Product Requirements Document

## Original Problem Statement
Build demonstrators illustrating the KATLAS runtime governance model based on the "CAR" (Custody, Authority, Receipts) framework. Demonstrate bounded disclosure, passenger-authorized sharing, and operational accountability.

## Core Requirements
- **"Wallet-Centric" demonstrators** for:
  - Assisted Patient Advisor
  - Assisted Travel Advisor  
  - Governed Brief & Advocate Allocation Demo (CPS)
- **Governed Change Management** scenario showing safe changes vs quarantined changes
- **"Authorised Delivery Chain"** ribbon showing 5 governance stages:
  1. Idea Logged
  2. Requirement Authorised
  3. Work Delegated
  4. Change Governed
  5. Release Allowed

## Architecture
- **Frontend**: React, Shadcn UI, TailwindCSS
- **Backend**: FastAPI, Pydantic
- **Database**: MongoDB (Motor AsyncIOMotorClient)
- **Pattern**: Mock-first adapter pattern simulating Katlas multi-node federation

## What's Been Implemented
| Date | Feature | Status |
|------|---------|--------|
| Dec 2024 | 3-workflow demo structure (Travel, Patient, CPS) | ✅ Complete |
| Dec 2024 | CAR Proof Dashboard | ✅ Complete |
| Dec 2024 | Authorised Delivery Chain ribbon | ✅ Complete |
| Dec 2024 | Governed Change Management backend | ✅ Complete |
| Dec 2024 | "Who Sees What" tab bug fix | ✅ Complete |
| Dec 2024 | ScenarioLab.jsx split (config, results, ui) | ✅ Complete |
| Dec 2024 | AssistedTravelDemo.jsx split | ✅ Complete |
| Dec 2024 | Security hardening (secrets.SystemRandom) | ✅ Complete |
| Dec 2024 | API_CONTRACT.md documentation | ✅ Complete |
| Dec 2024 | Front-page routing fix (demos-first) | ✅ Complete |
| Dec 2024 | Technical dashboard isolation (/technical) | ✅ Complete |
| Dec 2024 | **Video Walkthrough Mode** (/walkthrough) | ✅ Complete |

## Current Status
**STABLE - HOLDING**

Per user directive: "Treat the current sandbox as stable. Do not proceed with additional refactoring, code-quality clean-up, or new features unless a user-facing bug is identified or a real partner requirement justifies the change."

### Latest Fix (Dec 2024)
- Fixed front-page routing: Public landing now demos-first, CAR Proof Dashboard isolated to `/technical`
- KATLASNET connection verified working (status: OK)

## Prioritized Backlog

### P0 - Critical (None)
No active bugs.

### P1 - High (On Hold)
- Code quality items flagged by automated scripts (intentionally deferred for stability)

### P2 - Medium (Future)
- Replace mock federation peers with real multi-node Katlas deployment

### P3 - Low (Future)
- CI/CD integration
- Refactor high-complexity Python functions in federation/runner.py
- Split oversized React components (CPSDemo.jsx, CARProof.js)

## Key Files
- `/app/frontend/src/components/Governance/DemoLanding.jsx` - Main demo landing
- `/app/frontend/src/components/Governance/AuthorisedDeliveryChain.jsx` - 5-stage ribbon
- `/app/frontend/src/components/Governance/WalkthroughMode.jsx` - Video walkthrough component
- `/app/backend/governance/change_models.py` - Change management models
- `/app/backend/governance/change_service.py` - Change management service
- `/app/memory/API_CONTRACT.md` - API data contracts
- `/app/memory/VIDEO_WALKTHROUGH_SCRIPT.md` - Scene-by-scene narration script
- `/app/memory/VIDEO_SHOT_LIST.md` - Recording shot list

## API Endpoints
- `GET /api/governance/travel/demo` - Travel advisor demo
- `GET /api/governance/change/demo` - Change management demo

## Credentials
- `KATLAS_BEARER_TOKEN` in `/app/backend/.env`
- `MONGO_URL` in `/app/backend/.env`
