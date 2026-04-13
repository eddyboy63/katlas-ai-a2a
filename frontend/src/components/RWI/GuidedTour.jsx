import React, { useState, useEffect, useCallback } from 'react';
import { Link } from 'react-router-dom';
import { Badge } from '../ui/badge';
import {
  Shield, ArrowLeft, ArrowRight, Loader2, Layers, BarChart3,
  Users, FileCheck, ChevronLeft, ChevronRight as ChevronRightIcon,
  AlertTriangle, Thermometer, Bus, Zap, MapPin,
  CheckCircle2, XCircle, Eye, EyeOff,
  Lock, Activity, TrendingUp, Play, Pause,
  ToggleLeft, ToggleRight, SlidersHorizontal,
} from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL || '';

/* ===== colour helpers ===== */
const sevColor = (s) => ({ critical: 'bg-red-100 text-red-700 border-red-200', high: 'bg-amber-100 text-amber-700 border-amber-200', moderate: 'bg-yellow-100 text-yellow-700 border-yellow-200', low: 'bg-green-100 text-green-700 border-green-200' }[s] || 'bg-slate-100 text-slate-700 border-slate-200');
const stressorBg = (sev) => sev === 'critical' ? 'bg-red-50' : sev === 'high' ? 'bg-amber-50' : 'bg-yellow-50';
const stressorTxt = (sev) => sev === 'critical' ? 'text-red-600' : sev === 'high' ? 'text-amber-600' : 'text-yellow-600';
const stressorIcn = (t) => ({ heatwave: Thermometer, transport_disruption: Bus, power_outage: Zap, public_event: Users }[t] || AlertTriangle);
const outcomeClr = (o) => o === 'permitted' ? 'bg-green-100 text-green-700 border-green-200' : o === 'conditionally_permitted' ? 'bg-amber-100 text-amber-700 border-amber-200' : 'bg-slate-100 text-slate-700 border-slate-200';
const capBar = (r) => r > 3 ? 'bg-red-500' : r > 2 ? 'bg-amber-500' : 'bg-yellow-500';
const statusClr = (s) => ({ completed: 'bg-green-100 text-green-700', in_progress: 'bg-blue-100 text-blue-700', authorised: 'bg-[#1e3a5f]/10 text-[#1e3a5f]', pending_authorisation: 'bg-amber-100 text-amber-700' }[s] || 'bg-slate-100 text-slate-700');

/* ===== delta indicator ===== */
const Delta = ({ prev, curr, label, unit = '' }) => {
  if (prev === null || prev === undefined) return <span className="text-2xl font-bold text-slate-900">{curr?.toLocaleString()}{unit}</span>;
  const diff = curr - prev;
  if (diff === 0) return <span className="text-2xl font-bold text-slate-900">{curr?.toLocaleString()}{unit}</span>;
  return (
    <div>
      <span className="text-2xl font-bold text-slate-900">{curr?.toLocaleString()}{unit}</span>
      <span className={`ml-1.5 text-xs font-semibold ${diff > 0 ? 'text-red-500' : 'text-green-500'}`}>
        {diff > 0 ? '+' : ''}{diff?.toLocaleString()}
      </span>
    </div>
  );
};

/* =========================================================================
   STEP DEFINITIONS
   ========================================================================= */
const STEPS = [
  { id: 'intro', title: 'Welcome', layer: null },
  { id: 'scenario', title: 'The Scenario', layer: 'RWI Scenario' },
  { id: 'configure-stressors', title: 'What If: Stressor Mix', layer: 'Interactive' },
  { id: 'configure-severity', title: 'What If: Severity', layer: 'Interactive' },
  { id: 'insight', title: 'Scenario Insight', layer: 'RWI Insight' },
  { id: 'transition', title: 'Where KATLAS Begins', layer: null },
  { id: 'governance', title: 'Governance Gates', layer: 'KATLAS Governance' },
  { id: 'role-switcher', title: 'What Each Role Sees', layer: 'Interactive' },
  { id: 'handoffs', title: 'Governed Handoffs', layer: 'KATLAS Governance' },
  { id: 'evidence', title: 'Evidence Pack', layer: 'Evidence' },
  { id: 'summary', title: 'Summary', layer: null },
];

const layerBadge = (layer) => {
  if (!layer) return null;
  const cls = layer.startsWith('KATLAS') ? 'bg-[#1e3a5f]/10 text-[#1e3a5f]' : layer === 'Interactive' ? 'bg-violet-100 text-violet-700' : layer.startsWith('RWI') ? 'bg-amber-100 text-amber-700' : 'bg-slate-100 text-slate-700';
  return <Badge className={`${cls} text-[10px]`}>{layer}</Badge>;
};

/* =========================================================================
   MAIN COMPONENT
   ========================================================================= */
const GuidedTour = () => {
  const [loading, setLoading] = useState(true);
  const [step, setStep] = useState(0);
  const [autoPlay, setAutoPlay] = useState(false);

  // Scenario data — baseline and current
  const [baseData, setBaseData] = useState(null);
  const [data, setData] = useState(null);
  const [prevData, setPrevData] = useState(null); // for delta display
  const [fetching, setFetching] = useState(false);

  // User config state
  const [stressors, setStressors] = useState({
    heatwave: true, transport_disruption: true, power_outage: true, public_event: true,
  });
  const [severity, setSeverity] = useState('high');

  // Role switcher
  const [selectedRole, setSelectedRole] = useState('resilience_officer');
  const [roleView, setRoleView] = useState(null);

  // Expanded gate
  const [expandedGate, setExpandedGate] = useState(null);

  // Track whether user has changed config from baseline
  const [configDirty, setConfigDirty] = useState(false);

  const fetchDemo = useCallback(async (stressorList, sev) => {
    try {
      const params = new URLSearchParams();
      if (sev) params.set('severity', sev);
      if (stressorList && stressorList.length < 4) params.set('stressors', stressorList.join(','));
      const qs = params.toString();
      const res = await fetch(`${API_URL}/api/resilience/demo${qs ? '?' + qs : ''}`);
      if (res.ok) return await res.json();
    } catch (err) {
      console.error('Tour fetch error:', err);
    }
    return null;
  }, []);

  const fetchRoleView = useCallback(async (role) => {
    try {
      const res = await fetch(`${API_URL}/api/resilience/role/${role}`);
      if (res.ok) return await res.json();
    } catch (err) {
      console.error('Role view fetch error:', err);
    }
    return null;
  }, []);

  // Initial load
  useEffect(() => {
    const init = async () => {
      const d = await fetchDemo(null, 'high');
      setBaseData(d);
      setData(d);
      setLoading(false);
    };
    init();
  }, [fetchDemo]);

  // Auto-apply: refetch whenever stressors or severity changes
  useEffect(() => {
    if (!baseData) return; // not loaded yet
    if (!configDirty) return; // no user changes yet

    const active = Object.entries(stressors).filter(([, v]) => v).map(([k]) => k);
    let cancelled = false;
    setFetching(true);

    const timer = setTimeout(async () => {
      const d = await fetchDemo(active, severity);
      if (!cancelled && d) {
        setPrevData(data);
        setData(d);
      }
      if (!cancelled) setFetching(false);
    }, 300); // small debounce

    return () => { cancelled = true; clearTimeout(timer); };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [stressors, severity, configDirty, fetchDemo, baseData]);

  // Load role view when role changes
  useEffect(() => {
    if (step === STEPS.findIndex(s => s.id === 'role-switcher')) {
      fetchRoleView(selectedRole).then(rv => { if (rv) setRoleView(rv); });
    }
  }, [selectedRole, step, fetchRoleView]);

  // Auto-play timer
  useEffect(() => {
    if (!autoPlay) return;
    const timer = setTimeout(() => {
      if (step < STEPS.length - 1) {
        setStep(s => s + 1);
      } else {
        setAutoPlay(false);
      }
    }, 10000);
    return () => clearTimeout(timer);
  }, [autoPlay, step]);

  const goNext = () => { if (step < STEPS.length - 1) setStep(s => s + 1); };
  const goPrev = () => { if (step > 0) setStep(s => s - 1); };
  const goTo = (i) => { setStep(i); setAutoPlay(false); };

  const toggleStressor = (key) => {
    const next = { ...stressors, [key]: !stressors[key] };
    const active = Object.values(next).filter(Boolean).length;
    if (active === 0) return; // must have at least one
    setStressors(next);
    setConfigDirty(true);
  };

  const changeSeverity = (sev) => {
    setSeverity(sev);
    setConfigDirty(true);
  };

  const current = STEPS[step];
  const progress = (step / (STEPS.length - 1)) * 100;

  if (loading) {
    return (
      <div className="min-h-screen bg-[#f8f9fb] flex items-center justify-center">
        <Loader2 className="w-6 h-6 animate-spin text-[#1e3a5f]" />
      </div>
    );
  }

  const d = data || baseData;
  const p = prevData;

  /* ===== NARRATION TEXT per step ===== */
  const narrations = {
    'intro': {
      text: 'This interactive walkthrough lets you explore how scenario parameters cascade through the system — from stress modelling through governance gates to the final evidence pack. You control the inputs; the sandbox shows you what changes.',
      highlight: 'Try changing stressor combinations and severity levels to see how downstream outputs respond.',
    },
    'scenario': {
      text: `Operation Summer Shield: ${d?.scenario?.stressors?.length || 0} compound stressors in ${d?.scenario?.geography || 'the Midlands'}. Each stressor alone is manageable. Together, they create cascading service pressure across ${d?.insight?.pressure_zones?.length || 0} zones affecting ${d?.insight?.total_population_affected?.toLocaleString() || '?'} people.`,
      highlight: 'This is the RWI scenario layer — synthetic stress modelling before any action is taken.',
    },
    'configure-stressors': {
      text: 'Toggle individual stressors on or off. The numbers below update instantly — watch how removing a stressor changes the zones, actions, and evidence trail. Each combination produces a different governed response.',
      highlight: 'Click any stressor toggle. The cascade is immediate.',
    },
    'configure-severity': {
      text: 'Click a severity level. Population figures, service capacity ratios, and response timelines all scale instantly. A moderate scenario affects fewer people. A critical scenario escalates everything.',
      highlight: 'Click between severity levels and watch the numbers shift.',
    },
    'insight': {
      text: `Current model: ${d?.insight?.pressure_zones?.length || 0} pressure zones, ${d?.insight?.vulnerable_population?.toLocaleString() || '?'} vulnerable residents, service pressure up to ${d?.insight?.service_pressures?.[0]?.capacity_ratio || '?'}x capacity. The compare-run analysis projects ${d?.insight?.compare_runs?.[1]?.estimated_response_hours || '?'} hours for coordinated response.`,
      highlight: 'This is the last purely RWI step. Everything after this involves governed action.',
    },
    'transition': {
      text: 'RWI has identified the pressure. Now KATLAS governs what each actor may do about it — checking authority, bounding disclosure, and producing accountable receipts at every operational step.',
      highlight: 'RWI: what is happening. KATLAS: what you are allowed to do about it.',
    },
    'governance': {
      text: `${d?.governance_gates?.length || 0} governance gates for this scenario configuration. Each gate checks who is requesting, under what statutory authority, for what purpose, within what scope — then decides what is disclosed and what is withheld. Click any gate to expand.`,
      highlight: 'Every gate carries a receipt hash signed by the KATLAS node.',
    },
    'role-switcher': {
      text: 'Click each role to see their bounded view. The Resilience Officer sees the full dashboard. The Transport Coordinator sees logistics data but no welfare records. The Community Partner sees public site locations but no care facility data. Public Health sees aggregate statistics only.',
      highlight: 'Same scenario, same data — but each role sees only what governance permits.',
    },
    'handoffs': {
      text: `${d?.handoffs?.length || 0} governed handoffs in this scenario. Each records exactly what data crosses the boundary between roles, what is withheld, and why. Both sides acknowledge. The KATLAS node signs the receipt.`,
      highlight: 'Every cross-role data transfer is bounded, acknowledged, and receipted.',
    },
    'evidence': {
      text: `Evidence pack: ${d?.evidence_pack?.total_governance_gates || 0} governance gates, ${d?.evidence_pack?.total_handoffs || 0} bounded handoffs, ${d?.evidence_pack?.total_actions || 0} tracked actions, ${d?.evidence_pack?.entries?.length || 0} total entries. This pack is generated from the scenario you configured — change the inputs and the evidence changes.`,
      highlight: 'This is not a static report. It reflects the scenario parameters you chose.',
    },
    'summary': {
      text: 'You have seen how changing stressor combinations and severity levels produces different downstream outputs — different pressure zones, different actions, different governance decisions, different evidence. The parameters cascade because the system is live, not scripted.',
      highlight: 'RWI provides the scenario intelligence. KATLAS governs the response. Together, they turn insight into accountable action.',
    },
  };

  const narr = narrations[current.id] || {};

  /* ===== CONTENT PANELS ===== */
  const renderContent = () => {
    switch (current.id) {
      case 'intro':
        return (
          <div className="flex items-center justify-center h-full">
            <div className="text-center max-w-md">
              <div className="flex items-center justify-center gap-4 mb-6">
                <div className="w-14 h-14 rounded-xl bg-amber-50 flex items-center justify-center"><BarChart3 className="w-7 h-7 text-amber-600" /></div>
                <ArrowRight className="w-5 h-5 text-slate-300" />
                <div className="w-14 h-14 rounded-xl bg-violet-50 flex items-center justify-center"><SlidersHorizontal className="w-7 h-7 text-violet-600" /></div>
                <ArrowRight className="w-5 h-5 text-slate-300" />
                <div className="w-14 h-14 rounded-xl bg-[#1e3a5f]/10 flex items-center justify-center"><Shield className="w-7 h-7 text-[#1e3a5f]" /></div>
              </div>
              <h2 className="text-xl font-bold text-slate-900 mb-2">Interactive Walkthrough</h2>
              <p className="text-sm text-slate-500">Configure the scenario. Watch the cascade. Inspect the governance.</p>
            </div>
          </div>
        );

      case 'scenario':
        return (
          <div className="space-y-3">
            <div className="flex items-center gap-3">
              <Activity className="w-5 h-5 text-[#1e3a5f]" />
              <h3 className="text-lg font-bold text-slate-900">{d?.scenario?.scenario_name}</h3>
              <Badge className={`${sevColor(d?.scenario?.severity)} border text-xs`}>{d?.scenario?.severity}</Badge>
            </div>
            <div className="space-y-2">
              {d?.scenario?.stressors?.map((s) => {
                const Icon = stressorIcn(s.stressor_type);
                return (
                  <div key={s.stressor_id} className="bg-white border border-slate-200 rounded-lg p-3 flex items-start gap-3">
                    <div className={`w-7 h-7 rounded flex items-center justify-center shrink-0 ${stressorBg(s.severity)}`}>
                      <Icon className={`w-3.5 h-3.5 ${stressorTxt(s.severity)}`} />
                    </div>
                    <div className="flex-1">
                      <div className="flex items-center gap-2">
                        <span className="text-sm font-semibold text-slate-900">{s.label}</span>
                        <Badge className={`${sevColor(s.severity)} border text-[10px]`}>{s.severity}</Badge>
                      </div>
                      <p className="text-xs text-slate-500 mt-0.5">{s.description}</p>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        );

      case 'configure-stressors':
        return (
          <div className="space-y-4">
            <div className="text-sm font-semibold text-slate-900 mb-2">Toggle stressors</div>
            <div className="space-y-2">
              {[
                { key: 'heatwave', label: 'Amber Heatwave Warning', icon: Thermometer, color: 'amber' },
                { key: 'transport_disruption', label: 'Rail & Bus Strike Action', icon: Bus, color: 'yellow' },
                { key: 'power_outage', label: 'Localised Grid Failure', icon: Zap, color: 'red' },
                { key: 'public_event', label: 'Summer Music Festival', icon: Users, color: 'yellow' },
              ].map((item) => {
                const on = stressors[item.key];
                const Icon = item.icon;
                return (
                  <button
                    key={item.key}
                    onClick={() => toggleStressor(item.key)}
                    className={`w-full flex items-center gap-3 p-3 rounded-lg border transition-all text-left ${
                      on ? 'bg-white border-slate-200' : 'bg-slate-50 border-slate-100 opacity-50'
                    }`}
                    data-testid={`toggle-${item.key}`}
                  >
                    {on ? <ToggleRight className="w-5 h-5 text-[#1e3a5f] shrink-0" /> : <ToggleLeft className="w-5 h-5 text-slate-300 shrink-0" />}
                    <Icon className={`w-4 h-4 ${on ? stressorTxt(item.color === 'red' ? 'critical' : 'high') : 'text-slate-300'} shrink-0`} />
                    <span className={`text-sm font-medium ${on ? 'text-slate-900' : 'text-slate-400'}`}>{item.label}</span>
                    <Badge className={`ml-auto text-[10px] ${on ? 'bg-green-100 text-green-700' : 'bg-slate-100 text-slate-400'}`}>
                      {on ? 'active' : 'off'}
                    </Badge>
                  </button>
                );
              })}
            </div>
            {/* Live impact — auto-updates on toggle */}
            <div className="pt-3 border-t border-slate-100">
              {fetching ? (
                <div className="flex items-center justify-center gap-2 py-2 text-xs text-slate-400">
                  <Loader2 className="w-3.5 h-3.5 animate-spin" /> Recalculating...
                </div>
              ) : (
                <div className="grid grid-cols-3 gap-3">
                  <div className="text-center">
                    <Delta prev={p?.insight?.pressure_zones?.length} curr={d?.insight?.pressure_zones?.length} />
                    <div className="text-[10px] text-slate-400">Zones</div>
                  </div>
                  <div className="text-center">
                    <Delta prev={p?.actions?.length} curr={d?.actions?.length} />
                    <div className="text-[10px] text-slate-400">Actions</div>
                  </div>
                  <div className="text-center">
                    <Delta prev={p?.evidence_pack?.entries?.length} curr={d?.evidence_pack?.entries?.length} />
                    <div className="text-[10px] text-slate-400">Evidence entries</div>
                  </div>
                </div>
              )}
            </div>
          </div>
        );

      case 'configure-severity':
        return (
          <div className="space-y-4">
            <div className="text-sm font-semibold text-slate-900 mb-2">Adjust severity</div>
            <div className="grid grid-cols-4 gap-2">
              {['low', 'moderate', 'high', 'critical'].map((sev) => (
                <button
                  key={sev}
                  onClick={() => changeSeverity(sev)}
                  className={`py-3 px-2 rounded-lg border text-sm font-medium transition-all ${
                    severity === sev ? `${sevColor(sev)} border-2` : 'bg-white border-slate-200 text-slate-500 hover:bg-slate-50'
                  }`}
                  data-testid={`severity-${sev}`}
                >
                  {sev}
                </button>
              ))}
            </div>
            {/* Impact metrics — auto-updates on severity change */}
            <div className="space-y-3 pt-3 border-t border-slate-100">
              {fetching ? (
                <div className="flex items-center justify-center gap-2 py-4 text-xs text-slate-400">
                  <Loader2 className="w-3.5 h-3.5 animate-spin" /> Recalculating...
                </div>
              ) : (
                <>
                  <div className="bg-white border border-slate-200 rounded-lg p-3">
                    <div className="text-[10px] text-slate-400 uppercase mb-1">Total Affected Population</div>
                    <Delta prev={p?.insight?.total_population_affected} curr={d?.insight?.total_population_affected} />
                  </div>
                  <div className="bg-white border border-slate-200 rounded-lg p-3">
                    <div className="text-[10px] text-slate-400 uppercase mb-1">Vulnerable Population</div>
                    <Delta prev={p?.insight?.vulnerable_population} curr={d?.insight?.vulnerable_population} />
                  </div>
                  <div className="bg-white border border-slate-200 rounded-lg p-3">
                    <div className="text-[10px] text-slate-400 uppercase mb-1">Adult Social Care Capacity</div>
                    <Delta prev={p?.insight?.service_pressures?.[0]?.capacity_ratio} curr={d?.insight?.service_pressures?.[0]?.capacity_ratio} unit="x" />
                    <div className="text-xs text-slate-500 mt-0.5">{d?.insight?.service_pressures?.[0]?.status}</div>
                  </div>
                  <div className="bg-white border border-slate-200 rounded-lg p-3">
                    <div className="text-[10px] text-slate-400 uppercase mb-1">Coordinated Response Time</div>
                    <Delta prev={p?.insight?.compare_runs?.[1]?.estimated_response_hours} curr={d?.insight?.compare_runs?.[1]?.estimated_response_hours} unit="h" />
                  </div>
                </>
              )}
            </div>
          </div>
        );

      case 'insight':
        return (
          <div className="space-y-3">
            <div className="grid grid-cols-2 gap-3">
              <div className="bg-white border border-slate-200 rounded-lg p-3 text-center">
                <div className="text-2xl font-bold text-slate-900">{d?.insight?.total_population_affected?.toLocaleString()}</div>
                <div className="text-xs text-slate-500">Affected</div>
              </div>
              <div className="bg-white border border-slate-200 rounded-lg p-3 text-center">
                <div className="text-2xl font-bold text-red-600">{d?.insight?.vulnerable_population?.toLocaleString()}</div>
                <div className="text-xs text-slate-500">Vulnerable</div>
              </div>
            </div>
            {d?.insight?.pressure_zones?.map((z) => (
              <div key={z.zone_id} className="bg-white border border-slate-200 rounded-lg p-3">
                <div className="flex items-center justify-between mb-1">
                  <span className="text-sm font-semibold text-slate-900 flex items-center gap-1"><MapPin className="w-3.5 h-3.5 text-slate-400" />{z.zone_name}</span>
                  <Badge className={`${sevColor(z.risk_level)} border text-[10px]`}>{z.risk_level}</Badge>
                </div>
                <div className="text-xs text-slate-500">Pop: {z.affected_population?.toLocaleString()} | Vuln: {z.vulnerable_count}</div>
              </div>
            ))}
            {d?.insight?.service_pressures?.map((sp) => (
              <div key={sp.service_name} className="bg-white border border-slate-200 rounded-lg p-2 flex items-center gap-3">
                <span className="text-xs font-medium text-slate-900 w-36 shrink-0">{sp.service_name}</span>
                <div className="flex-1 h-2 bg-slate-100 rounded-full overflow-hidden">
                  <div className={`h-full rounded-full ${capBar(sp.capacity_ratio)}`} style={{ width: `${Math.min(100, (sp.capacity_ratio / 7) * 100)}%` }} />
                </div>
                <span className="text-xs font-semibold text-slate-600 w-10 text-right">{sp.capacity_ratio}x</span>
              </div>
            ))}
          </div>
        );

      case 'transition':
        return (
          <div className="flex items-center justify-center h-full">
            <div className="text-center max-w-md">
              <div className="flex items-center justify-center gap-6 mb-6">
                <div className="text-center">
                  <div className="w-14 h-14 rounded-xl bg-amber-50 flex items-center justify-center mx-auto mb-2"><BarChart3 className="w-7 h-7 text-amber-600" /></div>
                  <div className="text-xs font-semibold text-amber-700">RWI</div>
                  <div className="text-[10px] text-slate-400">What is happening</div>
                </div>
                <div className="text-2xl text-slate-300 font-light mt-[-16px]">/</div>
                <div className="text-center">
                  <div className="w-14 h-14 rounded-xl bg-[#1e3a5f]/10 flex items-center justify-center mx-auto mb-2"><Shield className="w-7 h-7 text-[#1e3a5f]" /></div>
                  <div className="text-xs font-semibold text-[#1e3a5f]">KATLAS</div>
                  <div className="text-[10px] text-slate-400">What you may do about it</div>
                </div>
              </div>
              <p className="text-sm text-slate-500">The scenario intelligence is complete. Now governance begins.</p>
            </div>
          </div>
        );

      case 'governance':
        return (
          <div className="space-y-2">
            {d?.governance_gates?.map((g) => {
              const expanded = expandedGate === g.gate_id;
              return (
                <div key={g.gate_id} className="bg-white border border-slate-200 rounded-lg overflow-hidden">
                  <button onClick={() => setExpandedGate(expanded ? null : g.gate_id)} className="w-full p-3 text-left flex items-center justify-between hover:bg-slate-50" data-testid={`tour-gate-${g.gate_number}`}>
                    <div className="flex items-center gap-2">
                      <div className="w-6 h-6 rounded-full bg-[#1e3a5f]/10 flex items-center justify-center text-[10px] font-bold text-[#1e3a5f]">{g.gate_number}</div>
                      <div>
                        <div className="text-xs font-medium text-slate-900">{g.action_requested}</div>
                        <div className="text-[10px] text-slate-400">{g.requesting_actor}</div>
                      </div>
                    </div>
                    <Badge className={`${outcomeClr(g.outcome)} border text-[10px]`}>{g.outcome?.replace('_', ' ')}</Badge>
                  </button>
                  {expanded && (
                    <div className="px-3 pb-3 border-t border-slate-100 pt-2 space-y-2 text-xs">
                      <div className="grid grid-cols-2 gap-2">
                        <div><div className="text-[10px] text-slate-400 uppercase">Authority</div><div className="text-slate-700">{g.authority_checked}</div></div>
                        <div><div className="text-[10px] text-slate-400 uppercase">Scope</div><div className="text-slate-700">{g.scope_constraint}</div></div>
                      </div>
                      <div className="grid grid-cols-2 gap-2">
                        <div>
                          <div className="text-[10px] text-slate-400 flex items-center gap-1"><Eye className="w-3 h-3" /> Disclosed</div>
                          {g.information_permitted?.map((item, i) => <div key={`d-${i}`} className="text-green-600"><CheckCircle2 className="w-3 h-3 inline mr-0.5" />{item}</div>)}
                        </div>
                        <div>
                          <div className="text-[10px] text-slate-400 flex items-center gap-1"><EyeOff className="w-3 h-3" /> Withheld</div>
                          {g.information_withheld?.map((item, i) => <div key={`w-${i}`} className="text-slate-400"><XCircle className="w-3 h-3 inline mr-0.5" />{item}</div>)}
                        </div>
                      </div>
                      <div className="flex items-center gap-1 text-[10px] text-[#1e3a5f] pt-1"><Shield className="w-3 h-3" /> KATLAS verified <code className="text-slate-400 ml-1">{g.receipt_hash}</code></div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        );

      case 'role-switcher':
        return (
          <div className="space-y-4">
            <div className="flex flex-wrap gap-1.5">
              {[
                { id: 'resilience_officer', label: 'Resilience Officer' },
                { id: 'social_care_lead', label: 'Social Care' },
                { id: 'transport_coordinator', label: 'Transport' },
                { id: 'community_partner', label: 'Community' },
                { id: 'public_health_oversight', label: 'Public Health' },
              ].map((r) => (
                <button
                  key={r.id}
                  onClick={() => setSelectedRole(r.id)}
                  className={`px-3 py-1.5 rounded text-xs font-medium transition-colors ${
                    selectedRole === r.id ? 'bg-[#1e3a5f] text-white' : 'bg-white border border-slate-200 text-slate-600 hover:bg-slate-50'
                  }`}
                  data-testid={`tour-role-${r.id}`}
                >
                  {r.label}
                </button>
              ))}
            </div>
            {roleView && (
              <div className="space-y-3">
                <div className="bg-white border border-slate-200 rounded-lg p-3">
                  <div className="text-sm font-semibold text-slate-900">{roleView.role?.actor_name}</div>
                  <div className="text-xs text-slate-400 mb-2">{roleView.role?.role_label}</div>
                  <div className="text-[10px] text-slate-500 mb-1">{roleView.role?.authority_basis}</div>
                </div>
                <div className="grid grid-cols-3 gap-2 text-center">
                  <div className="bg-white border border-slate-200 rounded-lg p-2">
                    <div className="text-lg font-bold text-slate-900">{roleView.visible_actions?.length || 0}</div>
                    <div className="text-[10px] text-slate-400">Actions</div>
                  </div>
                  <div className="bg-white border border-slate-200 rounded-lg p-2">
                    <div className="text-lg font-bold text-slate-900">{roleView.visible_gates?.length || 0}</div>
                    <div className="text-[10px] text-slate-400">Gates</div>
                  </div>
                  <div className="bg-white border border-slate-200 rounded-lg p-2">
                    <div className="text-lg font-bold text-slate-900">{roleView.visible_handoffs?.length || 0}</div>
                    <div className="text-[10px] text-slate-400">Handoffs</div>
                  </div>
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <div className="bg-white border border-slate-200 rounded-lg p-3">
                    <div className="text-[10px] text-slate-400 uppercase mb-1 flex items-center gap-1"><Eye className="w-3 h-3" /> Can see</div>
                    {roleView.role?.can_see?.map((item, i) => <div key={`cs-${i}`} className="text-xs text-green-600 mb-0.5">{item}</div>)}
                  </div>
                  <div className="bg-white border border-slate-200 rounded-lg p-3">
                    <div className="text-[10px] text-slate-400 uppercase mb-1 flex items-center gap-1"><EyeOff className="w-3 h-3" /> Cannot see</div>
                    {roleView.role?.cannot_see?.map((item, i) => <div key={`cns-${i}`} className="text-xs text-slate-400 mb-0.5">{item}</div>)}
                  </div>
                </div>
              </div>
            )}
          </div>
        );

      case 'handoffs':
        return (
          <div className="space-y-3">
            {d?.handoffs?.map((ho) => (
              <div key={ho.handoff_id} className="bg-white border border-[#1e3a5f]/20 rounded-lg p-3">
                <div className="flex items-center gap-2 mb-2 text-sm">
                  <span className="font-medium text-slate-900">{ho.from_actor?.split(',')[0]}</span>
                  <ArrowRight className="w-3.5 h-3.5 text-[#1e3a5f]" />
                  <span className="font-medium text-slate-900">{ho.to_actor?.split(',')[0]}</span>
                </div>
                <div className="text-xs text-slate-500 mb-2">{ho.purpose}</div>
                <div className="grid grid-cols-2 gap-2 text-xs">
                  <div>
                    <div className="text-[10px] text-slate-400 mb-1"><Eye className="w-3 h-3 inline" /> Shared</div>
                    {ho.data_shared?.map((item, i) => <div key={`s-${i}`} className="text-green-600 mb-0.5">{item}</div>)}
                  </div>
                  <div>
                    <div className="text-[10px] text-slate-400 mb-1"><EyeOff className="w-3 h-3 inline" /> Withheld</div>
                    {ho.data_withheld?.slice(0, 3).map((item, i) => <div key={`w-${i}`} className="text-slate-400 mb-0.5">{item}</div>)}
                  </div>
                </div>
                <div className="mt-2 pt-2 border-t border-slate-100 text-[10px] text-slate-500 italic">{ho.bounded_disclosure_note}</div>
              </div>
            ))}
          </div>
        );

      case 'evidence':
        return (
          <div className="space-y-3">
            <div className="bg-white border border-slate-200 rounded-lg p-3 grid grid-cols-4 gap-2 text-center">
              <div><div className="text-xl font-bold text-[#1e3a5f]">{d?.evidence_pack?.total_governance_gates}</div><div className="text-[10px] text-slate-400">Gates</div></div>
              <div><div className="text-xl font-bold text-[#1e3a5f]">{d?.evidence_pack?.total_handoffs}</div><div className="text-[10px] text-slate-400">Handoffs</div></div>
              <div><div className="text-xl font-bold text-[#1e3a5f]">{d?.evidence_pack?.total_actions}</div><div className="text-[10px] text-slate-400">Actions</div></div>
              <div><div className="text-xl font-bold text-[#1e3a5f]">{d?.evidence_pack?.entries?.length}</div><div className="text-[10px] text-slate-400">Entries</div></div>
            </div>
            <div className="space-y-1.5 max-h-72 overflow-y-auto">
              {d?.evidence_pack?.entries?.map((e) => (
                <div key={e.entry_id} className="bg-white border border-slate-200 rounded-lg p-2">
                  <div className="text-xs font-medium text-slate-900">{e.action}</div>
                  <div className="flex items-center justify-between mt-0.5">
                    <span className="text-[10px] text-slate-400">{e.actor}</span>
                    <code className="text-[9px] text-slate-400">{e.receipt_hash}</code>
                  </div>
                </div>
              ))}
            </div>
          </div>
        );

      case 'summary':
        return (
          <div className="flex items-center justify-center h-full">
            <div className="text-center max-w-md">
              <div className="flex items-center justify-center gap-6 mb-6">
                <div className="text-center"><div className="w-12 h-12 rounded-xl bg-amber-50 flex items-center justify-center mx-auto mb-1"><BarChart3 className="w-6 h-6 text-amber-600" /></div><div className="text-xs font-semibold">RWI</div></div>
                <ArrowRight className="w-4 h-4 text-slate-300 mt-[-8px]" />
                <div className="text-center"><div className="w-12 h-12 rounded-xl bg-violet-50 flex items-center justify-center mx-auto mb-1"><SlidersHorizontal className="w-6 h-6 text-violet-600" /></div><div className="text-xs font-semibold">Configure</div></div>
                <ArrowRight className="w-4 h-4 text-slate-300 mt-[-8px]" />
                <div className="text-center"><div className="w-12 h-12 rounded-xl bg-[#1e3a5f]/10 flex items-center justify-center mx-auto mb-1"><Shield className="w-6 h-6 text-[#1e3a5f]" /></div><div className="text-xs font-semibold">KATLAS</div></div>
              </div>
              <div className="flex gap-3 justify-center mt-6">
                <Link to="/scenario" className="px-4 py-2 bg-[#1e3a5f] text-white text-xs font-semibold rounded-lg" data-testid="tour-explore-btn">Explore the sandbox</Link>
                <Link to="/" className="px-4 py-2 border border-slate-200 text-slate-600 text-xs font-semibold rounded-lg">Back to overview</Link>
              </div>
            </div>
          </div>
        );

      default:
        return null;
    }
  };

  return (
    <div className="min-h-screen bg-[#f8f9fb] flex flex-col" data-testid="guided-tour">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 shrink-0">
        <div className="max-w-6xl mx-auto px-6 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Link to="/" className="text-slate-400 hover:text-slate-600" data-testid="tour-back-btn"><ArrowLeft className="w-4 h-4" /></Link>
            <span className="text-sm font-semibold text-slate-900">Guided Walkthrough</span>
            <span className="text-xs text-slate-400">Step {step + 1} of {STEPS.length}</span>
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
            <Link to="/scenario" className="text-xs text-[#1e3a5f] hover:underline" data-testid="tour-skip-btn">Skip to sandbox</Link>
          </div>
        </div>
        <div className="h-1 bg-slate-100"><div className="h-full bg-[#1e3a5f] transition-all duration-500" style={{ width: `${progress}%` }} /></div>
      </header>

      {/* Step dots */}
      <div className="bg-white border-b border-slate-100 py-2">
        <div className="max-w-6xl mx-auto px-6 flex items-center gap-1 justify-center">
          {STEPS.map((s, i) => (
            <button key={s.id} onClick={() => goTo(i)} className={`h-2 rounded-full transition-all ${i === step ? 'bg-[#1e3a5f] w-6' : i < step ? 'bg-[#1e3a5f]/40 w-2' : 'bg-slate-200 w-2'}`} data-testid={`tour-dot-${i}`} />
          ))}
        </div>
      </div>

      {/* Content */}
      <div className="flex-1 flex">
        <div className="max-w-6xl mx-auto px-6 py-6 flex-1 flex gap-6 w-full">
          {/* Left: narration */}
          <div className="w-80 shrink-0 flex flex-col">
            <div className="bg-white border border-slate-200 rounded-lg p-5 flex-1 flex flex-col">
              <div className="flex items-center gap-2 mb-3">
                {layerBadge(current.layer)}
              </div>
              <h2 className="text-lg font-bold text-slate-900 mb-3">{current.title}</h2>
              <p className="text-sm text-slate-600 leading-relaxed flex-1">{narr.text}</p>
              {narr.highlight && (
                <div className="mt-4 pt-3 border-t border-slate-100">
                  <div className="bg-[#1e3a5f]/5 border border-[#1e3a5f]/10 rounded-lg p-3">
                    <p className="text-xs text-[#1e3a5f] font-medium leading-relaxed">{narr.highlight}</p>
                  </div>
                </div>
              )}
              <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between">
                <button onClick={goPrev} disabled={step === 0} className="flex items-center gap-1 px-3 py-1.5 rounded text-xs font-medium text-slate-600 hover:bg-slate-50 disabled:opacity-30 disabled:cursor-not-allowed" data-testid="tour-prev-btn">
                  <ChevronLeft className="w-3.5 h-3.5" /> Back
                </button>
                <button onClick={goNext} disabled={step === STEPS.length - 1} className="flex items-center gap-1 px-4 py-1.5 rounded text-xs font-medium bg-[#1e3a5f] text-white hover:bg-[#2d5a8e] disabled:opacity-30 disabled:cursor-not-allowed" data-testid="tour-next-btn">
                  Next <ChevronRightIcon className="w-3.5 h-3.5" />
                </button>
              </div>
            </div>
          </div>

          {/* Right: interactive content */}
          <div className="flex-1 bg-white border border-slate-200 rounded-lg p-5 overflow-y-auto">
            {renderContent()}
          </div>
        </div>
      </div>
    </div>
  );
};

export default GuidedTour;
