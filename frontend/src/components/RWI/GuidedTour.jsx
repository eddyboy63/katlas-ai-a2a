import React, { useState, useEffect, useCallback } from 'react';
import { Link } from 'react-router-dom';
import { Badge } from '../ui/badge';
import {
  Shield, ArrowLeft, ArrowRight, Loader2, Layers, BarChart3,
  Users, FileCheck, ChevronLeft, ChevronRight as ChevronRightIcon,
  AlertTriangle, Thermometer, Bus, Zap, MapPin,
  CheckCircle2, XCircle, Eye, EyeOff, Clock,
  Lock, Activity, TrendingUp, Play, Pause, SkipForward,
} from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL || '';

/* ===== helpers ===== */
const severityColor = (s) => ({
  critical: 'bg-red-100 text-red-700 border-red-200',
  high: 'bg-amber-100 text-amber-700 border-amber-200',
  moderate: 'bg-yellow-100 text-yellow-700 border-yellow-200',
  low: 'bg-green-100 text-green-700 border-green-200',
}[s] || 'bg-slate-100 text-slate-700 border-slate-200');

const stressorBg = (sev) => sev === 'critical' ? 'bg-red-50' : sev === 'high' ? 'bg-amber-50' : 'bg-yellow-50';
const stressorText = (sev) => sev === 'critical' ? 'text-red-600' : sev === 'high' ? 'text-amber-600' : 'text-yellow-600';
const stressorIcon = (t) => ({ heatwave: Thermometer, transport_disruption: Bus, power_outage: Zap, public_event: Users }[t] || AlertTriangle);
const outcomeColor = (o) => {
  if (o === 'permitted') return 'bg-green-100 text-green-700 border-green-200';
  if (o === 'conditionally_permitted') return 'bg-amber-100 text-amber-700 border-amber-200';
  if (o === 'denied') return 'bg-red-100 text-red-700 border-red-200';
  return 'bg-slate-100 text-slate-700 border-slate-200';
};
const capacityBar = (r) => r > 3 ? 'bg-red-500' : r > 2 ? 'bg-amber-500' : 'bg-yellow-500';
const statusColor = (s) => ({
  completed: 'bg-green-100 text-green-700', in_progress: 'bg-blue-100 text-blue-700',
  authorised: 'bg-[#1e3a5f]/10 text-[#1e3a5f]', pending_authorisation: 'bg-amber-100 text-amber-700',
}[s] || 'bg-slate-100 text-slate-700');

/* =========================================================================
   TOUR STEP DEFINITIONS
   ========================================================================= */
const TOUR_STEPS = [
  {
    id: 'intro',
    title: 'Welcome',
    duration: '0:00',
    stage: null,
    narration: 'This walkthrough shows how scenario intelligence — the kind RWI produces — becomes governed multi-actor action through KATLAS. You will see how compound stressor modelling identifies pressure points, and how the KATLAS governance node checks authority, bounds disclosure, and produces an evidence trail at every operational step.',
    highlight: 'The key question: where does RWI end and KATLAS begin?',
  },
  {
    id: 'scenario-overview',
    title: 'Scenario: Operation Summer Shield',
    duration: '0:30',
    stage: 'launcher',
    narration: 'A local authority faces four compound stressors hitting simultaneously: an amber heatwave, a rail and bus strike, a localised power outage affecting care homes, and a 25,000-capacity music festival. Each stressor alone is manageable. Together, they create cascading service pressure.',
    highlight: 'This is the RWI scenario layer — synthetic stress modelling before any action is taken.',
  },
  {
    id: 'insight-zones',
    title: 'Pressure Zones',
    duration: '1:00',
    stage: 'insight-zones',
    narration: 'The RWI model identifies three pressure zones. The Riverside Care Cluster is critical — 285 vulnerable residents face compound heat and power failure, with generator fuel lasting only 12 hours. The Festival Site faces 25,000 attendees with limited shade and no shuttle services. The Northern District has 620 vulnerable residents with no public transport for medical access.',
    highlight: 'RWI tells you what is happening and where the pressure is. It does not tell you who may act or what they may see.',
  },
  {
    id: 'insight-services',
    title: 'Service Pressure & Compare Runs',
    duration: '1:30',
    stage: 'insight-services',
    narration: 'Adult Social Care is projected at 6.3x normal capacity. Community Transport at 2.8x. The compare-run analysis shows three outcomes: baseline (72 hours, 3 critical zones), coordinated response (36 hours, 1 critical zone), and maximum mobilisation (24 hours, 0 critical zones). The coordinated response — which we are about to govern — halves the resolution time.',
    highlight: 'This is the last purely RWI step. Everything after this involves governed action — and that is where KATLAS takes over.',
  },
  {
    id: 'governance-intro',
    title: 'KATLAS Governance Node',
    duration: '2:00',
    stage: 'governance-intro',
    narration: 'Each request for action or data now goes through a KATLAS governance gate. The node checks who is requesting, under what statutory authority, for what declared purpose, and within what scope constraint. It then decides what information is permitted and what is withheld.',
    highlight: 'This is where KATLAS begins. Every gate produces an attributable receipt.',
  },
  {
    id: 'governance-gate1',
    title: 'Gate 1: Welfare Data Access',
    duration: '2:15',
    stage: 'governance-gate1',
    narration: 'Sarah Chen, the Resilience Officer, requests access to the vulnerable persons register for the Riverside Care Cluster. KATLAS checks her authority — Emergency Planning Act 2004, Category 1 Responder. The scope is limited to one zone, not borough-wide. She receives aggregate data: resident count by facility, vulnerability categories, priority contact flags. Individual names, addresses, and medical details are withheld.',
    highlight: 'Minimum necessary disclosure: aggregate data for prioritisation, not individual records.',
  },
  {
    id: 'governance-gate3',
    title: 'Gate 3: Transport — Conditional Access',
    duration: '2:40',
    stage: 'governance-gate3',
    narration: 'Priya Kapoor, the Transport Coordinator, requests care facility addresses for vehicle deployment. KATLAS grants conditional access: she receives facility locations and aggregate mobility counts, but individual resident identities and medical conditions are denied — they fall outside the transport coordination purpose. She must also return vehicle deployment logs as evidence.',
    highlight: 'Bounded disclosure: the Transport Coordinator sees logistics data, not welfare records.',
  },
  {
    id: 'handoffs',
    title: 'Governed Handoffs',
    duration: '3:00',
    stage: 'handoffs',
    narration: 'When Social Care hands off to Transport for medication cold-chain transfer, the handoff records exactly what crosses the boundary: facility addresses and vehicle requirements are shared. Resident names, medical conditions, and welfare check outcomes are withheld. Both sides have acknowledged the handoff, and it carries a KATLAS receipt hash.',
    highlight: 'Every cross-role data transfer is bounded, acknowledged, and receipted.',
  },
  {
    id: 'evidence',
    title: 'Evidence Pack',
    duration: '3:30',
    stage: 'evidence',
    narration: 'The evidence pack is generated from the flow we just walked through. Five governance gates verified, three bounded handoffs recorded, six actions tracked, fourteen evidence entries total. Every entry shows who acted, what data was involved, what was withheld, the statutory authority basis, and a cryptographic receipt hash from the KATLAS node.',
    highlight: 'This is not a static report — it is generated from the live governance flow.',
  },
  {
    id: 'conclusion',
    title: 'Summary',
    duration: '3:50',
    stage: null,
    narration: 'RWI provided the scenario intelligence: compound stressor modelling, pressure zone identification, vulnerable population mapping, and compare-run analysis. KATLAS governed what happened next: who could request what, under what authority, with what bounded disclosure, and with what accountable evidence trail. Together, they turn insight into governed action.',
    highlight: 'RWI: what is happening. KATLAS: what you are allowed to do about it.',
  },
];

/* =========================================================================
   CONTENT PANELS — one per tour stage
   ========================================================================= */
const IntroPanel = () => (
  <div className="flex items-center justify-center h-full">
    <div className="text-center max-w-lg">
      <div className="flex items-center justify-center gap-4 mb-6">
        <div className="w-14 h-14 rounded-xl bg-amber-50 flex items-center justify-center">
          <BarChart3 className="w-7 h-7 text-amber-600" />
        </div>
        <ArrowRight className="w-5 h-5 text-slate-300" />
        <div className="w-14 h-14 rounded-xl bg-[#1e3a5f]/10 flex items-center justify-center">
          <Shield className="w-7 h-7 text-[#1e3a5f]" />
        </div>
      </div>
      <h2 className="text-2xl font-bold text-slate-900 mb-2">Scenario Insight to Governed Action</h2>
      <p className="text-sm text-slate-500">This guided walkthrough takes approximately 4 minutes.</p>
    </div>
  </div>
);

const ScenarioPanel = ({ scenario }) => {
  if (!scenario) return null;
  return (
    <div className="space-y-4">
      <div className="flex items-center gap-3 mb-2">
        <Activity className="w-5 h-5 text-[#1e3a5f]" />
        <h3 className="text-lg font-bold text-slate-900">{scenario.scenario_name}</h3>
        <Badge className={`${severityColor(scenario.severity)} border text-xs`}>{scenario.severity}</Badge>
      </div>
      <div className="grid grid-cols-3 gap-3 text-sm">
        <div className="bg-white border border-slate-200 rounded-lg p-3">
          <div className="text-[10px] text-slate-400 uppercase mb-1">Geography</div>
          <div className="font-medium text-slate-800">{scenario.geography}</div>
        </div>
        <div className="bg-white border border-slate-200 rounded-lg p-3">
          <div className="text-[10px] text-slate-400 uppercase mb-1">Time Horizon</div>
          <div className="font-medium text-slate-800">{scenario.time_horizon_hours} hours</div>
        </div>
        <div className="bg-white border border-slate-200 rounded-lg p-3">
          <div className="text-[10px] text-slate-400 uppercase mb-1">Stressors</div>
          <div className="font-medium text-slate-800">{scenario.stressors?.length} compound</div>
        </div>
      </div>
      <div className="space-y-2">
        {scenario.stressors?.map((s) => {
          const Icon = stressorIcon(s.stressor_type);
          return (
            <div key={s.stressor_id} className="bg-white border border-slate-200 rounded-lg p-3 flex items-start gap-3">
              <div className={`w-7 h-7 rounded flex items-center justify-center shrink-0 ${stressorBg(s.severity)}`}>
                <Icon className={`w-3.5 h-3.5 ${stressorText(s.severity)}`} />
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2">
                  <span className="text-sm font-semibold text-slate-900">{s.label}</span>
                  <Badge className={`${severityColor(s.severity)} border text-[10px]`}>{s.severity}</Badge>
                </div>
                <p className="text-xs text-slate-500 mt-0.5">{s.description}</p>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

const PressureZonesPanel = ({ insight }) => {
  if (!insight) return null;
  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-3">
        <div className="bg-white border border-slate-200 rounded-lg p-3 text-center">
          <div className="text-2xl font-bold text-slate-900">{insight.total_population_affected?.toLocaleString()}</div>
          <div className="text-xs text-slate-500">Total affected</div>
        </div>
        <div className="bg-white border border-slate-200 rounded-lg p-3 text-center">
          <div className="text-2xl font-bold text-red-600">{insight.vulnerable_population?.toLocaleString()}</div>
          <div className="text-xs text-slate-500">Vulnerable</div>
        </div>
      </div>
      <div className="space-y-2">
        {insight.pressure_zones?.map((zone) => (
          <div key={zone.zone_id} className="bg-white border border-slate-200 rounded-lg p-3">
            <div className="flex items-center justify-between mb-1">
              <div className="flex items-center gap-2">
                <MapPin className="w-3.5 h-3.5 text-slate-400" />
                <span className="text-sm font-semibold text-slate-900">{zone.zone_name}</span>
              </div>
              <Badge className={`${severityColor(zone.risk_level)} border text-[10px]`}>{zone.risk_level}</Badge>
            </div>
            <div className="text-xs text-slate-500">Pop: {zone.affected_population?.toLocaleString()} | Vulnerable: {zone.vulnerable_count}</div>
            <ul className="mt-2 space-y-0.5">
              {zone.pressure_factors?.slice(0, 2).map((f, i) => (
                <li key={`pf-${zone.zone_id}-${i}`} className="text-xs text-slate-600">- {f}</li>
              ))}
            </ul>
          </div>
        ))}
      </div>
    </div>
  );
};

const ServicePressurePanel = ({ insight }) => {
  if (!insight) return null;
  return (
    <div className="space-y-4">
      <div className="space-y-2">
        {insight.service_pressures?.map((sp) => (
          <div key={sp.service_name} className="bg-white border border-slate-200 rounded-lg p-3">
            <div className="flex items-center justify-between mb-1">
              <span className="text-sm font-medium text-slate-900">{sp.service_name}</span>
              <span className="text-xs font-semibold text-red-600">{sp.capacity_ratio}x</span>
            </div>
            <div className="w-full h-2 bg-slate-100 rounded-full overflow-hidden">
              <div className={`h-full rounded-full ${capacityBar(sp.capacity_ratio)}`} style={{ width: `${Math.min(100, (sp.capacity_ratio / 7) * 100)}%` }} />
            </div>
          </div>
        ))}
      </div>
      <h4 className="text-sm font-semibold text-slate-900 flex items-center gap-2"><TrendingUp className="w-4 h-4 text-slate-400" /> Compare Runs</h4>
      <div className="space-y-2">
        {insight.compare_runs?.map((run) => (
          <div key={run.run_id} className="bg-white border border-slate-200 rounded-lg p-3">
            <div className="text-sm font-medium text-slate-900">{run.run_label}</div>
            <div className="grid grid-cols-3 gap-2 text-center mt-1">
              <div><span className="text-base font-bold text-slate-900">{run.high_risk_zones}</span><div className="text-[10px] text-slate-400">Zones</div></div>
              <div><span className="text-base font-bold text-slate-900">{run.service_gaps}</span><div className="text-[10px] text-slate-400">Gaps</div></div>
              <div><span className="text-base font-bold text-slate-900">{run.estimated_response_hours}h</span><div className="text-[10px] text-slate-400">Response</div></div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

const GovernanceIntroPanel = () => (
  <div className="flex items-center justify-center h-full">
    <div className="text-center max-w-md">
      <div className="w-16 h-16 rounded-full bg-[#1e3a5f]/10 flex items-center justify-center mx-auto mb-4">
        <Shield className="w-8 h-8 text-[#1e3a5f]" />
      </div>
      <h3 className="text-xl font-bold text-slate-900 mb-2">KATLAS Governance Node</h3>
      <p className="text-sm text-slate-500">Every request for action or data is checked against role, statutory authority, purpose, and scope before it is permitted.</p>
      <div className="grid grid-cols-3 gap-4 mt-6 text-center">
        <div><Lock className="w-5 h-5 text-[#1e3a5f] mx-auto mb-1" /><div className="text-xs text-slate-600 font-medium">Custody</div></div>
        <div><Shield className="w-5 h-5 text-[#1e3a5f] mx-auto mb-1" /><div className="text-xs text-slate-600 font-medium">Authority</div></div>
        <div><FileCheck className="w-5 h-5 text-[#1e3a5f] mx-auto mb-1" /><div className="text-xs text-slate-600 font-medium">Receipts</div></div>
      </div>
    </div>
  </div>
);

const GatePanel = ({ gate }) => {
  if (!gate) return null;
  return (
    <div className="space-y-3">
      <div className="bg-white border border-slate-200 rounded-lg p-4">
        <div className="flex items-center gap-3 mb-3">
          <div className="w-8 h-8 rounded-full bg-[#1e3a5f]/10 flex items-center justify-center text-sm font-bold text-[#1e3a5f]">
            {gate.gate_number}
          </div>
          <div className="flex-1">
            <div className="text-sm font-semibold text-slate-900">{gate.action_requested}</div>
            <div className="text-xs text-slate-400">{gate.requesting_actor}</div>
          </div>
          <Badge className={`${outcomeColor(gate.outcome)} border text-[10px]`}>{gate.outcome?.replace('_', ' ')}</Badge>
        </div>
        <div className="grid grid-cols-2 gap-3 text-xs mb-3">
          <div>
            <div className="text-[10px] text-slate-400 uppercase mb-1">Authority Checked</div>
            <div className="text-slate-700">{gate.authority_checked}</div>
          </div>
          <div>
            <div className="text-[10px] text-slate-400 uppercase mb-1">Scope Constraint</div>
            <div className="text-slate-700">{gate.scope_constraint}</div>
          </div>
        </div>
        <div className="grid grid-cols-2 gap-3 text-xs">
          <div>
            <div className="text-[10px] text-slate-400 uppercase mb-1 flex items-center gap-1"><Eye className="w-3 h-3" /> Disclosed</div>
            {gate.information_permitted?.map((d, i) => (
              <div key={`p-${i}`} className="text-green-600 flex items-start gap-1 mb-0.5"><CheckCircle2 className="w-3 h-3 mt-0.5 shrink-0" />{d}</div>
            ))}
          </div>
          <div>
            <div className="text-[10px] text-slate-400 uppercase mb-1 flex items-center gap-1"><EyeOff className="w-3 h-3" /> Withheld</div>
            {gate.information_withheld?.map((w, i) => (
              <div key={`w-${i}`} className="text-slate-400 flex items-start gap-1 mb-0.5"><XCircle className="w-3 h-3 mt-0.5 shrink-0" />{w}</div>
            ))}
          </div>
        </div>
        <div className="mt-3 pt-2 border-t border-slate-100 flex items-center gap-1 text-[10px] text-[#1e3a5f]">
          <Shield className="w-3 h-3" /> KATLAS node verified
          <code className="ml-1 text-slate-400">{gate.receipt_hash}</code>
        </div>
      </div>
    </div>
  );
};

const HandoffsPanel = ({ handoffs }) => {
  if (!handoffs?.length) return null;
  return (
    <div className="space-y-3">
      {handoffs.map((ho) => (
        <div key={ho.handoff_id} className="bg-white border border-[#1e3a5f]/20 rounded-lg p-4">
          <div className="flex items-center gap-2 mb-2 text-sm">
            <span className="font-medium text-slate-900">{ho.from_actor?.split(',')[0]}</span>
            <ArrowRight className="w-3.5 h-3.5 text-[#1e3a5f]" />
            <span className="font-medium text-slate-900">{ho.to_actor?.split(',')[0]}</span>
          </div>
          <div className="text-xs text-slate-500 mb-2">{ho.purpose}</div>
          <div className="grid grid-cols-2 gap-3 text-xs">
            <div>
              <div className="text-[10px] text-slate-400 mb-1 flex items-center gap-1"><Eye className="w-3 h-3" /> Shared</div>
              {ho.data_shared?.map((d, i) => <div key={`s-${i}`} className="text-green-600 mb-0.5">{d}</div>)}
            </div>
            <div>
              <div className="text-[10px] text-slate-400 mb-1 flex items-center gap-1"><EyeOff className="w-3 h-3" /> Withheld</div>
              {ho.data_withheld?.slice(0, 3).map((w, i) => <div key={`w-${i}`} className="text-slate-400 mb-0.5">{w}</div>)}
              {ho.data_withheld?.length > 3 && <div className="text-slate-300 text-[10px]">+{ho.data_withheld.length - 3} more</div>}
            </div>
          </div>
          <div className="mt-2 pt-2 border-t border-slate-100 text-[10px] text-slate-500 italic">{ho.bounded_disclosure_note}</div>
        </div>
      ))}
    </div>
  );
};

const EvidencePanel = ({ evidence }) => {
  if (!evidence) return null;
  return (
    <div className="space-y-4">
      <div className="bg-white border border-slate-200 rounded-lg p-4">
        <div className="grid grid-cols-4 gap-3 text-center">
          <div><div className="text-xl font-bold text-[#1e3a5f]">{evidence.total_governance_gates}</div><div className="text-[10px] text-slate-400">Gates</div></div>
          <div><div className="text-xl font-bold text-[#1e3a5f]">{evidence.total_handoffs}</div><div className="text-[10px] text-slate-400">Handoffs</div></div>
          <div><div className="text-xl font-bold text-[#1e3a5f]">{evidence.total_actions}</div><div className="text-[10px] text-slate-400">Actions</div></div>
          <div><div className="text-xl font-bold text-[#1e3a5f]">{evidence.entries?.length}</div><div className="text-[10px] text-slate-400">Entries</div></div>
        </div>
      </div>
      <div className="space-y-2 max-h-64 overflow-y-auto">
        {evidence.entries?.slice(0, 8).map((entry) => (
          <div key={entry.entry_id} className="bg-white border border-slate-200 rounded-lg p-3">
            <div className="text-xs font-medium text-slate-900">{entry.action}</div>
            <div className="text-[10px] text-slate-400 mt-0.5">{entry.actor} | {entry.authority_basis}</div>
            <div className="flex items-center justify-between mt-1">
              <div className="flex gap-2 text-[10px]">
                <span className="text-green-600">{entry.data_involved?.length} disclosed</span>
                <span className="text-slate-400">{entry.data_withheld?.length} withheld</span>
              </div>
              <code className="text-[9px] text-slate-400">{entry.receipt_hash}</code>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

const ConclusionPanel = () => (
  <div className="flex items-center justify-center h-full">
    <div className="text-center max-w-lg">
      <div className="flex items-center justify-center gap-6 mb-6">
        <div className="text-center">
          <div className="w-12 h-12 rounded-xl bg-amber-50 flex items-center justify-center mx-auto mb-2">
            <BarChart3 className="w-6 h-6 text-amber-600" />
          </div>
          <div className="text-xs font-semibold text-slate-900">RWI</div>
          <div className="text-[10px] text-slate-400">What is happening</div>
        </div>
        <ArrowRight className="w-5 h-5 text-slate-300 mt-[-12px]" />
        <div className="text-center">
          <div className="w-12 h-12 rounded-xl bg-[#1e3a5f]/10 flex items-center justify-center mx-auto mb-2">
            <Shield className="w-6 h-6 text-[#1e3a5f]" />
          </div>
          <div className="text-xs font-semibold text-slate-900">KATLAS</div>
          <div className="text-[10px] text-slate-400">What you may do about it</div>
        </div>
      </div>
      <p className="text-sm text-slate-500 mb-4">Together, they turn insight into governed, accountable action.</p>
      <div className="flex items-center justify-center gap-3">
        <Link to="/scenario" className="px-4 py-2 bg-[#1e3a5f] text-white text-xs font-semibold rounded-lg hover:bg-[#2d5a8e]" data-testid="tour-explore-btn">
          Explore the sandbox
        </Link>
        <Link to="/" className="px-4 py-2 bg-white border border-slate-200 text-slate-600 text-xs font-semibold rounded-lg hover:bg-slate-50">
          Back to overview
        </Link>
      </div>
    </div>
  </div>
);

/* =========================================================================
   MAIN GUIDED TOUR COMPONENT
   ========================================================================= */
const GuidedTour = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [currentStep, setCurrentStep] = useState(0);
  const [autoPlay, setAutoPlay] = useState(false);

  const totalSteps = TOUR_STEPS.length;
  const step = TOUR_STEPS[currentStep];
  const progress = ((currentStep) / (totalSteps - 1)) * 100;

  const fetchData = useCallback(async () => {
    try {
      const res = await fetch(`${API_URL}/api/resilience/demo`);
      if (res.ok) setData(await res.json());
    } catch (err) {
      console.error('Failed to load tour data:', err);
    }
    setLoading(false);
  }, []);

  useEffect(() => { fetchData(); }, [fetchData]);

  // Auto-advance
  useEffect(() => {
    if (!autoPlay) return;
    const timer = setTimeout(() => {
      if (currentStep < totalSteps - 1) {
        setCurrentStep((s) => s + 1);
      } else {
        setAutoPlay(false);
      }
    }, 12000);
    return () => clearTimeout(timer);
  }, [autoPlay, currentStep, totalSteps]);

  const goNext = () => { if (currentStep < totalSteps - 1) setCurrentStep((s) => s + 1); };
  const goPrev = () => { if (currentStep > 0) setCurrentStep((s) => s - 1); };
  const goTo = (idx) => { setCurrentStep(idx); setAutoPlay(false); };

  if (loading) {
    return (
      <div className="min-h-screen bg-[#f8f9fb] flex items-center justify-center">
        <Loader2 className="w-6 h-6 animate-spin text-[#1e3a5f]" />
      </div>
    );
  }

  const { scenario, insight, governance_gates, handoffs, evidence_pack } = data || {};
  const gate1 = governance_gates?.[0];
  const gate3 = governance_gates?.[2];

  const renderContent = () => {
    switch (step.id) {
      case 'intro': return <IntroPanel />;
      case 'scenario-overview': return <ScenarioPanel scenario={scenario} />;
      case 'insight-zones': return <PressureZonesPanel insight={insight} />;
      case 'insight-services': return <ServicePressurePanel insight={insight} />;
      case 'governance-intro': return <GovernanceIntroPanel />;
      case 'governance-gate1': return <GatePanel gate={gate1} />;
      case 'governance-gate3': return <GatePanel gate={gate3} />;
      case 'handoffs': return <HandoffsPanel handoffs={handoffs} />;
      case 'evidence': return <EvidencePanel evidence={evidence_pack} />;
      case 'conclusion': return <ConclusionPanel />;
      default: return null;
    }
  };

  // Stage label for the badge
  const stageLabel = () => {
    if (!step.stage) return null;
    if (step.stage.startsWith('governance') || step.stage === 'handoffs') return 'KATLAS Governance';
    if (step.stage.startsWith('insight')) return 'RWI Insight';
    if (step.stage === 'launcher') return 'RWI Scenario';
    if (step.stage === 'evidence') return 'Evidence Pack';
    return null;
  };

  const stageBadgeColor = () => {
    if (!step.stage) return '';
    if (step.stage.startsWith('governance') || step.stage === 'handoffs') return 'bg-[#1e3a5f]/10 text-[#1e3a5f]';
    if (step.stage.startsWith('insight') || step.stage === 'launcher') return 'bg-amber-100 text-amber-700';
    return 'bg-slate-100 text-slate-700';
  };

  return (
    <div className="min-h-screen bg-[#f8f9fb] flex flex-col" data-testid="guided-tour">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 shrink-0">
        <div className="max-w-5xl mx-auto px-6 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Link to="/" className="text-slate-400 hover:text-slate-600" data-testid="tour-back-btn">
              <ArrowLeft className="w-4 h-4" />
            </Link>
            <span className="text-sm font-semibold text-slate-900">Guided Walkthrough</span>
            <span className="text-xs text-slate-400">Step {currentStep + 1} of {totalSteps}</span>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => setAutoPlay(!autoPlay)}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded text-xs font-medium transition-colors ${
                autoPlay ? 'bg-[#1e3a5f] text-white' : 'bg-white border border-slate-200 text-slate-600 hover:bg-slate-50'
              }`}
              data-testid="tour-autoplay-btn"
            >
              {autoPlay ? <Pause className="w-3 h-3" /> : <Play className="w-3 h-3" />}
              {autoPlay ? 'Pause' : 'Auto-play'}
            </button>
            <Link to="/scenario" className="text-xs text-[#1e3a5f] hover:underline" data-testid="tour-skip-btn">
              Skip to sandbox
            </Link>
          </div>
        </div>
        {/* Progress bar */}
        <div className="h-1 bg-slate-100">
          <div
            className="h-full bg-[#1e3a5f] transition-all duration-500 ease-out"
            style={{ width: `${progress}%` }}
          />
        </div>
      </header>

      {/* Step dots */}
      <div className="bg-white border-b border-slate-100 py-2">
        <div className="max-w-5xl mx-auto px-6 flex items-center gap-1 justify-center">
          {TOUR_STEPS.map((s, i) => (
            <button
              key={s.id}
              onClick={() => goTo(i)}
              className={`w-2 h-2 rounded-full transition-all ${
                i === currentStep ? 'bg-[#1e3a5f] w-6' : i < currentStep ? 'bg-[#1e3a5f]/40' : 'bg-slate-200'
              }`}
              title={s.title}
              data-testid={`tour-dot-${i}`}
            />
          ))}
        </div>
      </div>

      {/* Main content area */}
      <div className="flex-1 flex">
        <div className="max-w-5xl mx-auto px-6 py-6 flex-1 flex gap-6 w-full">
          {/* Left: narration panel */}
          <div className="w-80 shrink-0 flex flex-col">
            <div className="bg-white border border-slate-200 rounded-lg p-5 flex-1 flex flex-col">
              {/* Step badge */}
              <div className="flex items-center gap-2 mb-3">
                <span className="text-xs text-slate-400">{step.duration}</span>
                {stageLabel() && <Badge className={`${stageBadgeColor()} text-[10px]`}>{stageLabel()}</Badge>}
              </div>

              {/* Title */}
              <h2 className="text-lg font-bold text-slate-900 mb-3">{step.title}</h2>

              {/* Narration */}
              <p className="text-sm text-slate-600 leading-relaxed flex-1">{step.narration}</p>

              {/* Highlight */}
              {step.highlight && (
                <div className="mt-4 pt-3 border-t border-slate-100">
                  <div className="bg-[#1e3a5f]/5 border border-[#1e3a5f]/10 rounded-lg p-3">
                    <p className="text-xs text-[#1e3a5f] font-medium leading-relaxed">{step.highlight}</p>
                  </div>
                </div>
              )}

              {/* Navigation */}
              <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between">
                <button
                  onClick={goPrev}
                  disabled={currentStep === 0}
                  className="flex items-center gap-1 px-3 py-1.5 rounded text-xs font-medium text-slate-600 hover:bg-slate-50 disabled:opacity-30 disabled:cursor-not-allowed transition-colors"
                  data-testid="tour-prev-btn"
                >
                  <ChevronLeft className="w-3.5 h-3.5" /> Back
                </button>
                <button
                  onClick={goNext}
                  disabled={currentStep === totalSteps - 1}
                  className="flex items-center gap-1 px-4 py-1.5 rounded text-xs font-medium bg-[#1e3a5f] text-white hover:bg-[#2d5a8e] disabled:opacity-30 disabled:cursor-not-allowed transition-colors"
                  data-testid="tour-next-btn"
                >
                  Next <ChevronRightIcon className="w-3.5 h-3.5" />
                </button>
              </div>
            </div>
          </div>

          {/* Right: live content panel */}
          <div className="flex-1 bg-white border border-slate-200 rounded-lg p-5 overflow-y-auto">
            {renderContent()}
          </div>
        </div>
      </div>
    </div>
  );
};

export default GuidedTour;
