# Internal Review Checklist & 4-Minute Demo Script

## Pre-review Checklist

Before the first external walkthrough, verify these five points hold.

### 1. Is the KATLAS governance step real?
- [ ] Governance gates route receipt signing through `katlas_client.sign_receipt()`
- [ ] Receipt hashes are returned from the KATLAS node (mock or live), not locally computed
- [ ] Verify: `GET /api/resilience/governance` → each gate has a `receipt_hash` starting with `sha256:` (mock node format)
- [ ] The code path is identical for mock and live: only the `KATLAS_BASE_URL` env var changes behaviour
- **Status**: Fixed. All gate and handoff receipts are now signed through the KATLAS client.

### 2. Is the Evidence Pack generated from the flow?
- [ ] Evidence entries are built programmatically from the gates, handoffs, and actions generated for that API call
- [ ] Changing scenario parameters changes the evidence pack (fewer gates → fewer entries)
- [ ] Verify: `GET /api/resilience/evidence` → `entries` array count matches `total_governance_gates + total_handoffs + total_actions`
- [ ] Verify: `GET /api/resilience/evidence?preset=heatwave_only` → fewer entries than default
- **Status**: Fixed. Evidence is generated from the live flow, not a static template.

### 3. Are the role views genuinely different?
- [ ] `GET /api/resilience/role/resilience_officer` → sees 3 actions, 2 handoffs
- [ ] `GET /api/resilience/role/transport_coordinator` → sees 2 actions, 1 handoff, **cannot see** individual records
- [ ] `GET /api/resilience/role/community_partner` → sees 1 action, **cannot see** care facility data
- [ ] `GET /api/resilience/role/public_health_oversight` → sees 0 actions (read-only), 0 handoffs
- **Status**: Verified. Each role returns genuinely filtered data.

### 4. Does changing the scenario alter the downstream flow?
- [ ] Change preset from default to "heatwave_only" → stressors drop from 4 to 2
- [ ] Actions drop from 6 to 3 (transport/generator actions removed)
- [ ] Population figures scale with severity override
- [ ] Evidence pack entry count changes
- [ ] The header badge, scenario name, and all metrics update
- **Status**: Fixed. Scenario parameterisation is live and visible.

### 5. Has the old demo clutter been contained?
- [ ] Landing page shows only the RWI + KATLAS story
- [ ] Three frontend routes: `/`, `/scenario`, `/evidence`
- [ ] No links to Travel, Patient, CPS, Red Team, Federation, or Passenger modules
- [ ] Old backend endpoints still accessible (for regression) but not surfaced in UI
- **Status**: Verified. Single coherent story.

---

## 4-Minute Demo Script

**Question the viewer should leave with answered:**
*Where does RWI end and KATLAS begin?*

### 0:00 – 0:30 | Landing Page (/)

> "This sandbox shows how scenario intelligence — the kind RWI produces — becomes governed multi-actor action through KATLAS."

Point to the two value cards:
- **Left**: RWI — stress modelling, pressure zones, compare-runs
- **Right**: KATLAS — authority checks, bounded disclosure, receipts

> "RWI tells you what's happening. KATLAS governs what you're allowed to do about it."

Click **Launch Scenario Demo**.

### 0:30 – 1:15 | Stage 1: Scenario Configuration

> "We're looking at Operation Summer Shield. A local authority faces a heatwave, transport strike, power outage, and a music festival — all at once."

Show the 4 compound stressors. Point out severity badges.

**Key demo move**: Change the preset to "Heatwave + Event (reduced scope)". Click Apply.

> "Notice the stressors drop to two. Everything downstream — pressure zones, actions, governance gates, evidence — regenerates. This isn't a static walkthrough."

Change back to default before moving on.

### 1:15 – 2:00 | Stage 2: Scenario Insight

Click **Insight** tab.

> "This is the RWI output. Three pressure zones. The Riverside Care Cluster is critical — 285 vulnerable residents, compound heat and power failure, generators with 12 hours of fuel."

Point to service pressure bars.

> "Social Care is at 6x capacity. Transport at 2.8x. These are the model outputs before any action is taken."

Scroll to Compare Runs.

> "Three model runs: baseline, coordinated response, maximum mobilisation. The coordinated response — which is what we're about to govern — halves the response time."

### 2:00 – 3:00 | Stage 3: Governance Gate

Click **Governance** tab. This is the most important stage.

> "This is where KATLAS takes over. Each request for action or data goes through a governance gate."

Expand Gate 1.

> "Sarah Chen, the Resilience Officer, requests welfare data. KATLAS checks her authority — Emergency Planning Act 2004, Category 1 Responder. It checks the scope — Riverside zone only, not borough-wide. And it controls disclosure: resident count by facility is permitted; individual names and addresses are withheld."

Point to the receipt hash at the bottom.

> "That receipt hash comes from the KATLAS node. It's the same code path whether we're in mock mode or live."

Expand Gate 3 (Transport Coordinator — conditionally permitted).

> "Priya Kapoor, Transport Coordinator, asks for facility data. She gets zone-level addresses but individual resident data is denied. That's bounded disclosure — she sees what she needs for logistics, nothing more."

### 3:00 – 3:30 | Stage 4: Actions & Handoffs

Click **Actions** tab. Scroll to Governed Handoffs.

> "When Social Care hands off to Transport for medication transfer, the handoff records exactly what was shared — facility addresses, vehicle requirements — and what was withheld — resident names, medical conditions. Both sides acknowledged."

Click a role filter button (e.g., "Transport") to show bounded view.

> "Filter by Transport Coordinator — you see only their actions and handoffs. No welfare data appears."

### 3:30 – 4:00 | Stage 5: Evidence Pack

Click **Evidence** tab.

> "The evidence pack is generated from the flow we just walked through. 5 governance gates, 3 bounded handoffs, 6 actions, 14 evidence entries. Every entry shows who acted, what data was involved, what was withheld, the authority basis, and a receipt hash."

> "The question was: where does RWI end and KATLAS begin? RWI gave us the scenario intelligence — the pressure zones, the vulnerable populations, the service gaps. KATLAS governed what happened next — who could request what, under what authority, with what disclosure boundaries, and with what accountable evidence."

---

## Post-Demo Questions to Anticipate

| Question | Answer |
|----------|--------|
| "Is the KATLAS node real?" | The code path is identical for mock and live. Swap `KATLAS_BASE_URL` from `placeholder.local` to a real node endpoint and the receipts come from the live KATLAS signing service. |
| "Can we change the scenario?" | Yes — presets and severity overrides are live. You can also pass custom stressor combinations via the API. |
| "What happens with a real KATLAS node?" | Receipt hashes come from KATLAS cryptographic signing instead of mock hashes. All authority checks, disclosure decisions, and handoff records remain identical. |
| "Is the role filtering real?" | Yes — each role endpoint returns genuinely different data. Transport cannot see welfare records. Community partner cannot see care facility data. |
| "Can this connect to our systems?" | The adapter pattern is designed for this. `katlas_client.py` is a thin HTTP adapter that calls any KATLAS-compatible node. The resilience service is a domain adapter on top. |
