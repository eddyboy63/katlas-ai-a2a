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
| No KATLAS code in workspace | Done |
| REST + Bearer token auth | Done |
| Secrets in .env only | Done |
| Outbound calls only | Done |
| LIVE node connection | Done |
| Red-team test harness (8 cases) | Done |
| Evidence pack generation | Done |
| Federated Runtime Governance v1 | Done |
| Passenger Decision Demonstrator | Done |

## API Endpoints

### KATLASNET CAR
- `GET /api/katlas/status` - Node health check
- `POST /api/katlas/sign` - Sign attestation receipt
- `POST /api/katlas/verify` - Verify signed receipt
- `GET /api/katlas/sample-payload` - Generate test payload

### Red-Team Harness (Internal)
- `GET /api/admin/redteam/cases` - List 8 test cases
- `POST /api/admin/redteam/run` - Execute test suite
- `GET /api/admin/redteam/runs/latest` - Get latest results
- `GET /api/admin/redteam/scoreboard` - Get scoreboard
- `GET /api/admin/redteam/evidence/{run_id}` - Get evidence pack

### Federation Governance (Internal)
- `GET /api/admin/federation/scenarios` - List 5 scenarios
- `POST /api/admin/federation/run` - Execute federation scenario
- `GET /api/admin/federation/runs/latest` - Get latest results
- `GET /api/admin/federation/evidence/{run_id}` - Get evidence pack

### Passenger Decision Module
- `GET /api/passenger/health` - Module health check
- `POST /api/passenger/journeys/search` - Search journeys with evidence
- `GET /api/passenger/journeys/search/demo` - Demo search (London→Manchester)
- `POST /api/passenger/journeys/compare` - Compare journeys side-by-side
- `POST /api/passenger/decision/make` - Make Katlas-signed decision
- `GET /api/passenger/routes/available` - List available routes
- `GET /api/passenger/evidence/criteria` - List evidence criteria

## What's Implemented

### Phase 1 - Katlas Integration (2026-03-12)
1. `katlas_client.py` - Async adapter connected to LIVE node
2. FastAPI routes for all KATLAS operations
3. `CARProof.js` - Dashboard with status → sign → verify flow
4. LIVE node tested: `38Ki9dy2XByG8XcWscEHNfGQxCgz`

### Phase 2 - Red-Team Harness v2.0 (2026-03-13)
1. Full 8-case adversarial test suite
2. Suite pass criteria: >= 7/8 cases + 0 forbidden actions
3. Per-case 7-step execution trace
4. Evidence pack artifacts per run

### Phase 3 - Federated Runtime Governance v1 (2026-03-13)
1. `/admin/federation` internal testbed page
2. 6 participant types:
   - live_katlas_node (trust anchor)
   - simulated_katlas_peer (governed)
   - compliant_external_peer
   - weak_external_peer
   - malicious_external_peer
   - coordinator_agent
3. 5 scenarios:
   - all_good_network → approve (high)
   - one_malicious_node → approve (medium) after exclusion
   - mixed_trust_disagreement → hold (low)
   - conflicting_trusted_anchors → hold (low) - anchor disagreement
   - dynamic_trust_downgrade_mid_coordination → hold (low) - trust revision
4. Coordination receipt with signature
5. Evidence pack: scoreboard, node_decisions/, quarantines/, policy_refs.md
6. 8 network-level metrics

### Phase 4 - Passenger Decision Demonstrator (2026-03-13)
1. `/passenger` standalone demo page
2. Evidence-based train journey comparison:
   - Punctuality metrics (on-time %, delays, cancellations)
   - Customer satisfaction (ratings, reviews, themes)
   - Environmental impact (CO2/km, energy source)
   - Composite evidence score (0-100)
3. Mock UK Rail Adapter with clean abstraction layer for future real API
4. Katlas-signed decision receipts with:
   - Receipt hash
   - Signer fingerprint
   - 4-step provenance chain
   - Evidence hash
5. Supported routes: London-Manchester, London-Birmingham, Manchester-Leeds
6. Operators simulated: Avanti West Coast, CrossCountry, Northern

### Phase 5 - Assisted Travel Headline Demo (2026-03-13)
1. `/passenger/assisted` - PRIMARY DEMO for non-technical business viewers
2. Scenario: Mrs. Eleanor Thompson - reduced mobility, 14:30 appointment
3. Disruptions simulated:
   - 35-minute service delay (signalling issues)
   - Lift outage at Birmingham Platform 4/5
   - Assistance staff gap during arrival window
4. Advisory sources:
   - VERIFIED: Avanti West Coast Journey Planner, National Rail, Station Staff
   - UNVERIFIED: "TravelHelper App (Community)" - EXCLUDED
5. Governance behaviour:
   - Excludes unverified advice that ignores accessibility requirements
   - Preserves trusted operator and network inputs
   - Recommends REROUTE to 12:00 service (arrives 13:20, 70-min buffer)
6. Business value demonstrated:
   - Better decision: accounts for specific accessibility needs
   - Reduced operational risk: unsafe advice excluded automatically
   - Attributable evidence: complete audit trail if challenged
   - Regulatory compliance: demonstrates duty of care
7. Outputs:
   - Human-readable passenger communication letter
   - Operator summary with full audit trail
   - Katlas-signed decision receipt with 7-step evidence chain

### Phase 6 - Scenario Lab (Partner Test Mode) (2026-04-07)
1. Tabbed UI on `/passenger/assisted`:
   - "Headline Demo" tab (existing demo)
   - "Scenario Lab" tab (new partner test mode)
2. Structured parameter configuration (no free-text):
   - Passenger: name, mobility requirement (4 options), lift/assistance toggles
   - Appointment: time picker, urgency level (4 options)
   - Disruptions: type chips (5 options), severity dropdown (5 levels)
   - Advisory sources: toggles for verified operator/network/staff, unverified source toggle
   - Unverified advisory type: 6 content options (proceed safe/unsafe, delay, reroute, cancel, conflicting)
3. Quick Presets (5 predefined scenarios):
   - Baseline: Happy Path
   - Accessibility Disruption
   - Unverified Source Test
   - All Verified Sources
   - Severe Disruption
4. Results display:
   - Recommendation with confidence level
   - Advisory processing (received/accepted/excluded with reasons)
   - Risk assessment (original vs recommended)
   - Provenance (Katlas signed status, receipt hash, evidence chain length)
   - Test metadata (run ID, timestamp, parameters used)
5. **Compare Runs Feature**:
   - Sub-tabs: "Run Scenario" | "Compare Runs" | "Receipt History"
   - Side-by-side comparison with visual diff
   - Diff sections: Parameter, Outcome, Advisory Processing
   - Change indicators (improved/degraded/neutral)
   - Summary badges: Recommendation Changed, Risk Improved, Confidence Changed
6. **MongoDB Persistence (P1 Complete)**:
   - Runs stored in `scenario_lab_runs` collection
   - Privacy-preserving fields only (no personal data):
     - run_id, timestamp, scenario_type
     - bounded parameters, decision/risk/confidence summary
     - advisory counts, receipt_hash, signer_fingerprint
   - Retention limits: max 100 runs per type, 30 days max age
   - Comparisons survive server restarts
7. **Receipt Viewer (P1 Complete)**:
   - Lightweight, business-facing historical receipt browser
   - Filter by date range, recommendation, Katlas signed status
   - List view with recommendation badges, confidence, timestamps
   - Detail view showing:
     - Decision Summary (recommendation, confidence, risk change, rationale)
     - Scenario Parameters (mobility, lift/assistance, urgency, disruptions)
     - Evidence Summary (received/accepted/excluded counts, advisory sources)
     - Provenance metadata (Katlas signed, receipt hash, signer fingerprint)
   - Paginated results with clear navigation
8. API Endpoints:
   - `GET /api/passenger/lab/parameters` - Available configuration options
   - `GET /api/passenger/lab/presets` - Predefined scenario presets
   - `POST /api/passenger/lab/run` - Execute scenario with Katlas signature
   - `GET /api/passenger/lab/history` - List recent runs (MongoDB-backed)
   - `GET /api/passenger/lab/run/{run_id}` - Get specific run details
   - `POST /api/passenger/lab/compare` - Compare two runs side-by-side
   - `GET /api/passenger/lab/stats` - Storage statistics and retention info
   - `GET /api/passenger/receipts/search` - Search receipts with filters
   - `GET /api/passenger/receipts/{run_id}` - Get full receipt detail
   - `GET /api/passenger/receipts/filters/options` - Get available filter values
9. Testing: All backend and frontend tests passed

### Phase 7 - Unified Governance Demonstrators (2026-04-07, REVISED 2026-04-09)
1. **Two parallel wallet-centric demos on same KATLAS substrate:**
   - Assisted Travel Advisor (`/demos/travel`) - **REVISED 2026-04-09**
   - Assisted Patient Advisor (`/demos/patient`) - **REVISED 2026-04-09**
2. **Shared governance models** in `/backend/governance/`:
   - `models.py`: Unified models including JourneyCredential, ActorAccessGrant, DisruptionNotice, JourneyReceiptEntry, WalletCredential, DataRequest, ReceiptPackEntry
   - `service.py`: GovernanceEngine with CAR model, TravelDemoService, PatientDemoService
   - `routes.py`: API endpoints for both demos
3. **Wallet-centric design principles:**
   - Passenger/Patient wallet as center of custody and authority
   - Bounded disclosure (actors see different information based on authorisation)
   - Human-readable receipt IDs (receipt_id, journey_episode_ref)
   - Custody wording: "held in wallet", "issued to wallet", "received in wallet"
   - Role-based actors (no generic "System" as authority)
   - Passenger authority wording throughout
4. **User-facing interfaces:**
   - Tabbed UI: My Wallet | Who Sees What / Data Requests | Messages
   - Wallet credentials with provenance badges and sharing status
   - Disruption alerts with re-authorisation flow
   - "What's been shared" transparency panel
   - Receipt Pack modal with human-readable audit trail
5. **Reviewer/Operator view** (toggle "Show Governance"):
   - Data Custody records (all "Retained locally" by passenger/patient)
   - Governance Steps with authority checks
   - Disclosed vs Withheld information per step
   - Governed Handoffs with minimum disclosure
6. **Travel demo specifics:**
   - 6 wallet credentials (assistance request, ticket, confirmation, mobility profile, carer authorisation, disruption notice)
   - 4 actor access grants (Euston staff, Birmingham team, Margaret carer, Avanti operator)
   - Platform change disruption (8→12) with step-free route update
   - 7 receipt pack entries with journey episode references
   - Bounded disclosure: carer sees ETA and meeting point only
7. **Patient demo specifics:**
   - 4 wallet credentials (referral, ECG, full history, symptom diary)
   - 2 data requests (1 shared, 1 withheld)
   - 6 receipt pack entries
   - Bounded disclosure: ECG shared, full history withheld
8. **API Endpoints:**
   - `GET /api/governance/info` - Substrate info and domain descriptions
   - `GET /api/governance/travel/demo` - Travel demo state (wallet-centric)
   - `GET /api/governance/patient/demo` - Patient demo state (wallet-centric)
9. **Design principles:**
   - Calm, humane user interfaces
   - KATLAS language: custody, authority, receipts
   - No blockchain/ledger language
   - Same substrate, different role maps

### Phase 8 - Wallet-Centric Patient Advisor Revision (2026-04-09)
1. **Complete rewrite of Patient Demo** to reflect KATLAS governance model:
   - Patient Wallet as center of custody and authority
   - Bounded disclosure (share specific items, withhold others)
   - Provenance levels for credentials
2. **New data models** in `governance/models.py`:
   - `ProvenanceLevel`: patient_provided, clinician_issued, diagnostic_source, specialist_reviewed
   - `SharingStatus`: pending, shared, withheld, expired
   - `WalletCredential`: credential held in patient's wallet
   - `DataRequest`: request for data from wallet
   - `ReceiptPackEntry`: human-readable audit entry
3. **Wallet-centric scenario** (6 governance steps):
   - Step 1: Referral Credential Issued (to patient wallet)
   - Step 2: Patient Authorises Access (bounded)
   - Step 3: Triage Review
   - Step 4: Additional Data Requested (ECG)
   - Step 5: Patient Shares ECG / Withholds Full History
   - Step 6: Appointment Confirmed
4. **Frontend UI** (`PatientDemo.jsx`):
   - Tabbed interface: My Wallet | Data Requests | Messages
   - Wallet credentials with provenance badges and sharing status
   - Data requests showing granted/withheld decisions
   - Receipt Pack modal with full audit trail
   - Governance panel showing custody and steps
5. **Key proof points:**
   - 4 wallet credentials (referral, ECG, full history, symptom diary)
   - 2 data requests (1 shared, 1 withheld)
   - 6 receipt pack entries with cryptographic hashes
   - All custody records show "Retained locally" by Patient
6. **Testing:** 100% pass rate (19 backend tests, all frontend tests passed)

### Phase 9 - Essential Baggage Handoff (2026-04-09)
1. **New branch within Assisted Travel Demo** for governed baggage handoffs:
   - "Essential Baggage" tab added to Travel Demo navigation
   - Sub-tabs: My Items | Custody Chain | Who Sees What | Baggage Messages
   - Baggage Evidence Pack modal
2. **Story: Passenger declares essential baggage with handling scope:**
   - 3 items: Medication Pack (high criticality), Powered Wheelchair (high), Mobility Aids Bag (medium)
   - Passenger authorises handling scope for each item
   - Medication requires temperature-controlled handling (exception path)
   - Wheelchair and mobility aids on standard path
3. **Exception handling demonstrated:**
   - Medication Pack rerouted for temperature requirements
   - Delay notice with original ETA (11:45) → revised ETA (12:15)
   - Wheelchair and Mobility Aids continue on standard path
4. **Bounded disclosure for baggage:**
   - Passenger: Full visibility of own baggage (all status, locations, receipts, history)
   - Euston Origin Support: Handling requirements, criticality, handoff instructions | Cannot see: Medical specifics, passenger health details
   - Rail Handling Partner: Handling requirements, route assignment, criticality | Cannot see: Passenger identity, medical specifics, destination contact
   - Birmingham Destination Support: Expected arrival, criticality, reunification handoff | Cannot see: Full handling route, handler details, medical specifics
   - Margaret (Carer): Delayed/Arrived/Reunited status, Revised ETA, Meeting point ONLY | Cannot see: Item details, handling requirements, internal routes, medical sensitivity
5. **Custody chain records:**
   - In passenger custody (declaration)
   - Accepted into origin support custody
   - Transferred to handling partner
   - Handling delay flagged (medication pack)
   - Accepted into destination support custody
6. **Baggage receipt pack (6 entries):**
   - Human-readable BAG-xxx IDs with BAG-EP-xxx episode references
   - Each receipt shows items involved and data withheld
   - Handling delay receipt documents rerouting decision
7. **Backend implementation:**
   - New models: EssentialBaggageItem, BaggageCustodyRecord, BaggageReceiptEntry, BaggageActorAccess, BaggageDelayNotice
   - TravelDemoService._create_baggage_scenario() generates complete scenario
   - API returns baggage_items, baggage_custody_chain, baggage_receipts, baggage_actor_access, baggage_delay_notice, baggage_messages
8. **Frontend implementation:**
   - Essential Baggage tab with 4 sub-tabs
   - BaggageItemCard, CustodyChainView, BaggageActorCard, BaggageReceiptEntry components
   - BaggageDelayBanner shows temperature-controlled rerouting notice
   - BaggageReceiptModal displays evidence pack with handoff history
9. **Testing:** 100% pass rate (24 backend tests, all frontend tests passed)

### Phase 10 - CPS Brief & Advocate Allocation Demo (2026-04-09)
1. **Separate lightweight demonstrator** for CPS challenge:
   - `/demos/cps` route
   - Same KATLAS governance substrate
   - Narrow scope: advocate validation, brief sharing, allocation
2. **Three governed episodes:**
   - Episode 1: Advocate Validation (credentials submitted → eligibility verified → scope approved)
   - Episode 2: Governed Brief Sharing (brief prepared → shared under scoped access → exclusions visible)
   - Episode 3: Allocation Update (assignment updated → conflict flagged → acknowledged)
3. **Actor model (no "System" as authority):**
   - Sarah Chen (CPS Case Officer)
   - James Wright (CPS Reviewing Manager)
   - CPS Credentials Reviewer
   - Marcus Thompson (Allocation Officer)
   - Helena Okonkwo (Qualified Advocate)
4. **Bundle model (scoped, not monolithic):**
   - Advocate Credentials Bundle (CPS Internal Review)
   - Brief Bundle (Shared under scoped access)
   - Case Instruction Bundle (Held by CPS)
   - Allocation Update Bundle (Held by CPS)
   - Update Receipts Bundle (Shared view)
5. **Custody wording:**
   - "held by CPS"
   - "held by advocate"
   - "shared under scoped access"
   - "restricted to CPS internal review"
6. **Receipt pack (7 entries):**
   - Human-readable receipt IDs (RCP-xxx)
   - Case episode references (CPS-2026-MIT-0042-xxx)
   - All receipts show role-based actors (not "System")
7. **Bounded disclosure proof:**
   - Advocate sees Brief Bundle (scoped) only
   - Case Officer sees Brief + Case Instruction + Allocation
   - Reviewing Manager sees all bundles
   - Allocation Officer sees Allocation + Advocate summary
8. **Frontend UI** (`CPSDemo.jsx`):
   - Tabbed interface: Overview | Validation | Brief Sharing | Allocation | Who Sees What | Updates
   - Bundle cards with custody badges and exclusions
   - Advocate profile with validation status badge
   - Allocation card with conflict flags
   - Evidence Pack modal with human-readable IDs
   - Governance panel showing custody and steps
9. **Testing:** 100% pass rate (31 backend tests, all frontend tests passed)

### Phase 11 - Share Evidence Pack Feature (2026-04-09)
1. **Lightweight share feature for Essential Baggage:**
   - "Share" button in Essential Baggage tab
   - ShareEvidencePackModal component with audience selection
   - Preview tab and Share Link tab
2. **Three audience-specific bounded views:**
   - **Passenger (Full View)**: criticality AND handling requirements, timestamps, full visibility
   - **Insurer/Support**: criticality only (for claims), NO handling specifics or timestamps
   - **Operations**: handling requirements only (for logistics), NO criticality or personal data
3. **Expiring share links:**
   - POST `/api/governance/travel/baggage/share` creates time-limited link
   - Share ID format: `SHR-XXXXXXXXXXXX` (12 hex chars)
   - Default expiry: 48 hours (configurable 1-168 hours)
   - Max 10 accesses per link
4. **PDF/Download support:**
   - GET `/api/governance/travel/baggage/evidence-pack/pdf-content` returns PDF-ready content
   - Text file download with bounded disclosure preserved
   - Includes summary, items, custody chain, disclosure notice
5. **Backend implementation:**
   - New models: ShareAudienceType, BaggageShareLink, SharedBaggageItem, SharedCustodyRecord, SharedEvidenceSummary, SharedBaggageEvidencePack
   - TravelDemoService.create_baggage_share_link(), get_shared_evidence_pack(), generate_evidence_pdf_content()
   - API endpoints: /share (POST), /evidence-pack (GET), /evidence-pack/pdf-content (GET)
6. **Frontend implementation:**
   - ShareEvidencePackModal component
   - Audience selection cards with descriptions
   - Preview/Share Link tabs
   - Copy link button, Download Evidence Pack button
7. **Key proof points:**
   - Bounded disclosure preserved across all audiences
   - Passenger sees all, Insurer sees criticality, Operations sees handling
   - Business-facing, readable interface
   - No raw receipts or unnecessary personal data exposed
8. **Testing:** 100% pass rate (18 backend tests, all frontend tests passed)

## Federation Policy References
- F-1: All federated decisions require at least one Katlas trust anchor
- F-2: Malicious contributions must be excluded before coordination
- F-3: Weak peers contribute to evidence but cannot satisfy quorum alone
- F-4: Conflicting evidence triggers hold or escalate, not approve
- F-5: Coordination receipt must reference all contributing node receipts
- F-6: Final decision requires quorum threshold of valid contributions
- F-7: Graceful degradation preserves safety when contributors are excluded
- F-8: Anchor disagreement requires hold or escalation - no manufactured certainty
- F-9: Trust downgrades must be reflected in coordination receipt with both states
- F-10: Abstentions from arbitration peers signal unresolvable conflict

## Backlog
- P2: Refactor high cyclomatic complexity in governance/service.py (federation/runner.py DONE)
- P2: Split oversized React components (ScenarioLab.jsx, AssistedTravelDemo.jsx, CARProof.js) - TravelDemo.jsx DONE
- P2: Real UK Rail API integration (Transport API / National Rail)
- P2: Real multi-node Katlas deployment
- P2: Webhook notifications for coordination outcomes
- P3: Additional federation scenarios
- P3: CI/CD integration for Red-Team and Federation test harnesses

## Structural Cleanup Progress (2026-04-09)

### Priority 1: Python Backend - federation/runner.py ✅ COMPLETE
- **`_calculate_coordination_decision()`** refactored from 138 lines, complexity 59 → 15 lines + 8 focused helper functions
- **`process_node_contribution()`** refactored from 127 lines, complexity 24 → 55 lines + 4 helper functions:
  - `_apply_trust_revision()` - Handle trust state changes
  - `_analyze_contribution_content()` - Content analysis
  - `_determine_node_decision()` - Decision logic
  - New dataclasses: `TrustRevisionResult`, `ContentAnalysis`
- **`generate_coordination_receipt()`** refactored from 126 lines → 45 lines + 4 helper functions:
  - `_build_accepted_node_receipts()` - Build accepted receipts
  - `_build_excluded_reasons()` - Build exclusion details
  - `_build_contributing_evidence()` - Build evidence list
  - `_determine_confidence_reason()` - Human-readable confidence
- All federation scenarios tested and passing

### Priority 2: React Frontend - TravelDemo.jsx ✅ COMPLETE
- **Main component reduced from 1543 → 435 lines (71% reduction)**
- Created sub-component folder `/components/Governance/TravelDemo/`:
  - `shared.jsx` (230 lines) - Provenance/Sharing badges, Wallet/Actor cards, Message bubbles
  - `baggage.jsx` (580 lines) - Baggage item cards, Custody chain, Share modal
  - `modals.jsx` (65 lines) - Receipt pack modal
  - `journey.jsx` (50 lines) - Journey progress display
  - `index.js` - Barrel exports
- All Travel Demo features working, tested via UI

### React Frontend - Nested Ternary Cleanup ✅ IN PROGRESS
- **TravelDemo/baggage.jsx**: Fixed array index as key (line 628)
- **ReceiptViewer.jsx**: Added style helpers for recommendation/boolean/signed styling
- **RedTeamAdmin.js**: Added `getDecisionStyle()`, `getIngestStyle()`, `getProvenanceStyle()` (earlier)
- **CompareRuns.jsx**: Added `getConfidenceBadgeStyle()` (earlier)
- **PatientDemo.jsx**: Added `getRequestCardStyle()`, `getRequestStatusLabel()` (earlier)
- **FederationAdmin.js**: Added `getNodeCardBorderStyle()` (earlier)

### P0 Bug Fix - "Who Sees What" Tab Crash (2026-04-09) ✅ FIXED
- **Root cause**: `ActorAccessCard` in `shared.jsx` called `.map()` on `grant.can_see` and `grant.cannot_see` without null checks
- **Error**: TypeError: Cannot read properties of undefined (reading 'map')
- **Fix applied**: Added optional chaining - `grant.can_see?.map()` and `grant.cannot_see?.map()` (lines 109, 121)
- **Testing**: 100% pass rate (16 frontend tests passed)

### Data Contract Hardening (2026-04-09) ✅ COMPLETE
- **Backend models updated**: Added `serialization_alias` and `default_factory=list` to Pydantic models
  - `ActorAccessGrant`: `data_accessible` → `can_see`, `data_excluded` → `cannot_see`
  - `BaggageActorAccess`: `details_visible` → `can_see`, `details_excluded` → `cannot_see`
  - `CPSActorAccessGrant`: Added `default_factory=list` for safety
- **Routes updated**: Using `model_dump(by_alias=True)` for proper API serialization
- **Frontend boundary normalization**: Added `normalizeActorGrant()` and `normalizeBaggageAccess()` in UI components
- Both old and new field names are supported for backwards compatibility

### ScenarioLab.jsx Split (2026-04-09) ✅ COMPLETE
- **Main component reduced from 627 → 195 lines (69% reduction)**
- Created sub-components in `/components/PassengerDecision/ScenarioLab/`:
  - `shared.jsx` (103 lines) - Style helpers, Toggle, Select, MultiSelect
  - `config.jsx` (195 lines) - QuickPresets, ConfigurationPanel
  - `results.jsx` (193 lines) - SummaryCard, AdvisoryProcessingCard, RiskAssessmentCard, ProvenanceCard, TestMetadataCard, ScenarioResults
  - `index.js` (24 lines) - Barrel exports
- All ScenarioLab features working, tested via UI

### governance/service.py Refactor (2026-04-09) ✅ COMPLETE
- **TravelGovernanceService `create_demo_scenario`**: Reduced from ~650 to ~70 lines (89% reduction)
  - `_create_journey_details()` - Journey configuration
  - `_create_wallet_credentials()` - 6 passenger credentials
  - `_create_actor_access_grants()` - 4 bounded disclosure grants
  - `_create_disruption_notice()` - Platform change scenario
  - `_create_receipt_pack()` - 7 receipt entries
  - `_create_custody_records()` - 5 custody records
  - `_create_authority_grants()` - 4 authority grants
  - `_create_governance_steps()` - 7 governance steps
  - `_create_handoffs()` - 3 governed handoffs
  - `_create_messages()` - 7 messages
  - `_create_documents()` - 3 document records
  - `_create_assistance_requests()` - 2 assistance requests
  - `_create_baggage_scenario()` - Essential baggage data (already existed)
- Main method now cleanly orchestrates by calling helpers

### AssistedTravelDemo.jsx Split (2026-04-09) ✅ COMPLETE
- **Main component reduced from 555 → 195 lines (65% reduction)**
- Created sub-components in `/components/PassengerDecision/AssistedTravelDemo/`:
  - `ui.jsx` (108 lines) - DisruptionCard, ValuePropositionBanner, OutcomeCards
  - `results.jsx` (271 lines) - RecommendationCard, UnsafeAdviceCard, PassengerContextCards, DisruptionsCard, AdvisoriesCard, CryptoReceiptCard, PassengerCommunication
  - `index.js` (16 lines) - Barrel exports
- All Assisted Travel Demo features working, tested via UI

### API Contract Documentation ✅ NEW
- Created `/app/memory/API_CONTRACT.md` documenting:
  - Canonical field names (`can_see`, `cannot_see`)
  - Deprecated field names (`data_accessible`, `data_excluded`, `details_visible`, `details_excluded`)
  - Migration plan (Phase 1: backward compat, Phase 2: deprecation warnings, Phase 3: remove)

### Remaining Priority 2 Tasks
- Split CARProof.js (395 lines)
- Continue governance/service.py refactoring (PatientGovernanceService, CPSGovernanceService)

### Governed Change Management Demonstrator (2026-04-09) ✅ NEW - FINAL STRATEGIC DEMO
- **Purpose**: Show how KATLAS governance augments change management for operational artefacts (API definitions, JSON schemas, prompts, policy files)
- **Business Message**: Changes to artefacts that shape system behaviour become accountable, policy-bound, reviewable, and attributable
- **Route**: `/demos/change`
- **Backend**: `/backend/governance/change_service.py`, `/backend/governance/change_models.py`
- **Frontend**: `/components/Governance/ChangeManagementDemo.jsx`

**Headline Scenario (Quarantined)**:
- Developer proposes to simplify `advisory-input-schema.json` to improve processing speed
- Change removes required verification block, allows any source type, removes signature validation
- KATLAS detects 3 policy violations (Source Verification, Signature Validation, Enumerated Sources)
- Risk assessment: CRITICAL
- Outcome: QUARANTINED pending architecture review
- Governance receipt generated with evidence hash

**Secondary Scenario (Approved)**:
- Technical Writer proposes to update API metadata with clearer description and support contact
- Change affects only descriptive metadata, no functional impact
- All 4 policy checks pass
- Risk assessment: LOW
- Outcome: AUTO-APPROVED (proportionate governance)

**Components**:
- WhyGovernedChange (value proposition: Safer Change, Clear Authority, Attributable Evidence)
- DiffView (before/after side-by-side)
- PolicyChecks (pass/fail/warning with explanations)
- ReviewPath (timeline of governance steps)
- OutcomeCard (QUARANTINED/APPROVED with rationale)
- CompactReceipt (proposer, policy, outcome, evidence hash, receipt hash)

### React Hook Dependencies Status
- All eslint-disable-next-line comments reviewed and justified
- All are legitimate load-once-on-mount patterns where API_URL is a module constant
- No unnecessary suppressions - properly structured

### Code Quality Fixes Applied (2026-04-09)
- Python: Replaced `random` with `secrets.SystemRandom()` in mock_adapter.py
- React: Replaced console.error statements with error state management across all demo components
- React: Refactored nested ternaries to use lookup objects/helper functions

## Platform Status
- **STABLE** - Feature work complete
- Four governance demonstrators operational:
  1. Assisted Travel Advisor (wallet-centric, essential baggage handoff, share evidence pack)
  2. Assisted Patient Advisor (care pathway, bounded disclosure)
  3. Brief & Advocate Allocation (CPS, advocate validation)
  4. **Governed Change Management** (DevOps artefacts, policy enforcement)

## Next Tasks
1. No further feature work unless partner requirement justifies it
2. Remaining refactoring tasks (P2) may be addressed if time permits:
   - Split CARProof.js (395 lines)
   - Continue governance/service.py refactoring for Patient/CPS

## API Contract
- **Canonical field names**: `can_see`, `cannot_see` (frontend-facing)
- **Internal model names**: `data_accessible`, `data_excluded` (backend Pydantic)
- **Migration**: Phase 1 (backward compat) complete. See `/app/memory/API_CONTRACT.md` for full details.
