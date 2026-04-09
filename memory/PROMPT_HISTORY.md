# Prompt History: KATLAS Governance Demonstrators

This document reconstructs the key prompts used to create the 4 governance workflows on the unified KATLAS substrate.

---

## 1. Assisted Patient Advisor (Wallet-Centric Revision)

**Original prompt:**
> Revise the Assisted Patient Advisor demonstrator so it is faithful to the KATLAS model. The patient wallet should be the center of custody and authority. Use bounded disclosure - the patient decides what to share with whom. Provide an implementation plan.

**Follow-up approval:**
> Approved to implement Patient demonstrator with adjustments.

**Result:** 
- Patient Wallet as center of custody and authority
- 4 wallet credentials (referral, ECG, full history, symptom diary)
- 2 data requests (1 shared, 1 withheld)
- 6 receipt pack entries
- Bounded disclosure: ECG shared, full history withheld

---

## 2. Assisted Travel Advisor (Wallet-Centric Revision)

**Original prompt:**
> Revise the Assisted Travel Advisor demonstrator so it is faithful to the KATLAS model. Provide an implementation plan.

**Follow-up with tightening:**
> Approved implementation plan for Travel Advisor with adjustments, but need to tighten wording further.

**Final approval:**
> Approved to implement Travel demonstrator with adjustments.

**Result:**
- 6 wallet credentials (assistance request, ticket, confirmation, mobility profile, carer authorisation, disruption notice)
- 4 actor access grants (Euston staff, Birmingham team, Margaret carer, Avanti operator)
- Platform change disruption (8→12) with step-free route update
- 7 receipt pack entries with journey episode references
- Bounded disclosure: carer sees ETA and meeting point only

---

## 3. CPS Brief & Advocate Allocation Demo

**Original prompt:**
> Create a separate lightweight demonstrator for the CPS challenge (Governed Brief & Advocate Allocation Demo). Provide an implementation plan.

**Approval:**
> Approved to implement CPS demonstrator with adjustments.

**Result:**
- Three governed episodes: Advocate Validation, Governed Brief Sharing, Allocation Update
- Actor model: Sarah Chen (Case Officer), James Wright (Reviewing Manager), CPS Credentials Reviewer, Marcus Thompson (Allocation Officer), Helena Okonkwo (Qualified Advocate)
- Bundle model with scoped access (not monolithic)
- 7 receipt pack entries with human-readable IDs
- Bounded disclosure: Advocate sees Brief only, Case Officer sees Brief + Instruction + Allocation

---

## 4. Essential Baggage Handoff (Branch within Travel Demo)

**Original prompt:**
> Create a new lightweight workflow branch within the Assisted Travel demo called "Essential Baggage Handoff". Provide an implementation plan.

**Approval with 6 strict adjustments:**
> Approved implementation plan for Essential Baggage Handoff with 6 strict adjustments:
> 1. Passenger declares and authorises handling scope
> 2. Medication pack follows the exception path
> 3. Wheelchair / mobility items remain on standard path where intended
> 4. Carer sees revised ETA / status only, not item detail or medical sensitivity
> 5. Handler sees handling requirements only, not unnecessary passenger specifics
> 6. Receipts are readable and correspond to the custody transitions

**Result:**
- 3 baggage items: Medication Pack (high, rerouted), Powered Wheelchair (high, standard), Mobility Aids Bag (medium, standard)
- Temperature-controlled rerouting for medication (ETA 11:45 → 12:15)
- 5 actors with bounded disclosure (Passenger, Origin Support, Handler, Destination Support, Carer)
- Margaret (Carer) sees only: status, revised ETA, meeting point — NOT item details or medical sensitivity
- 6 baggage receipt entries with BAG-xxx IDs

---

## Key Design Constraints (Applied Across All Workflows)

These constraints were enforced throughout development:

### Language Rules
- **STRICT**: Only use enterprise-operational language
- **USE**: custody, authority, receipts, governed handoff, bounded disclosure
- **NEVER USE**: blockchain, ledger, smart contracts, public chain, crypto terminology

### Architecture Rules
- **Wallet-centric design** — passenger/patient wallet as center of custody
- **Bounded disclosure** — different actors see different information based on authorisation
- **Role-based actors** — no generic "System" as authority source
- **Human-readable receipt IDs** — not raw cryptographic hashes
- **Same governance substrate** — all 4 workflows use the same CAR (Custody, Authority, Receipts) model

### UI Rules
- Calm, humane user interfaces
- Tabbed navigation: Wallet | Who Sees What | Messages
- Receipt Pack modal with full audit trail
- Governance panel toggle for reviewer/operator view

---

## File Locations

| Workflow | Frontend | Backend |
|----------|----------|---------|
| Patient Advisor | `/frontend/src/components/Governance/PatientDemo.jsx` | `/backend/governance/service.py` (PatientDemoService) |
| Travel Advisor | `/frontend/src/components/Governance/TravelDemo.jsx` | `/backend/governance/service.py` (TravelDemoService) |
| CPS Demo | `/frontend/src/components/Governance/CPSDemo.jsx` | `/backend/governance/service.py` (CPSDemoService) |
| Essential Baggage | (within TravelDemo.jsx) | `/backend/governance/service.py` (_create_baggage_scenario) |

---

*Document created: 2026-04-09*
