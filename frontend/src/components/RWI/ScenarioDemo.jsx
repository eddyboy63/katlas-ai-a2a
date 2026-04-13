import React, { useState, useEffect, useCallback } from 'react';
import { Link } from 'react-router-dom';
import { Badge } from '../ui/badge';
import {
  Shield, ArrowLeft, Loader2, Layers, BarChart3,
  Users, FileCheck, ChevronRight,
  AlertTriangle, Thermometer, Bus, Zap, MapPin,
  CheckCircle2, XCircle, Eye, EyeOff, Clock,
  ArrowRight, Lock, Activity, TrendingUp
} from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL || '';

/* ===== SEVERITY COLOURS ===== */
const severityColor = (s) => {
  const map = {
    critical: 'bg-red-100 text-red-700 border-red-200',
    high: 'bg-amber-100 text-amber-700 border-amber-200',
    moderate: 'bg-yellow-100 text-yellow-700 border-yellow-200',
    low: 'bg-green-100 text-green-700 border-green-200',
  };
  return map[s] || 'bg-slate-100 text-slate-700 border-slate-200';
};

const stressorBgColor = (severity) => {
  if (severity === 'critical') return 'bg-red-50';
  if (severity === 'high') return 'bg-amber-50';
  return 'bg-yellow-50';
};

const stressorTextColor = (severity) => {
  if (severity === 'critical') return 'text-red-600';
  if (severity === 'high') return 'text-amber-600';
  return 'text-yellow-600';
};

const capacityTextColor = (ratio) => {
  if (ratio > 3) return 'text-red-600';
  if (ratio > 2) return 'text-amber-600';
  return 'text-yellow-600';
};

const capacityBarColor = (ratio) => {
  if (ratio > 3) return 'bg-red-500';
  if (ratio > 2) return 'bg-amber-500';
  return 'bg-yellow-500';
};

const outcomeColorMap = (outcome) => {
  if (outcome === 'permitted') return 'bg-green-100 text-green-700 border-green-200';
  if (outcome === 'conditionally_permitted') return 'bg-amber-100 text-amber-700 border-amber-200';
  if (outcome === 'denied') return 'bg-red-100 text-red-700 border-red-200';
  return 'bg-slate-100 text-slate-700 border-slate-200';
};

const stressorIcon = (t) => {
  const map = {
    heatwave: Thermometer, transport_disruption: Bus,
    power_outage: Zap, public_event: Users,
  };
  return map[t] || AlertTriangle;
};

/* ===== STAGE TABS ===== */
const STAGES = [
  { id: 'launcher', num: 1, label: 'Scenario', icon: Layers },
  { id: 'insight', num: 2, label: 'Insight', icon: BarChart3 },
  { id: 'governance', num: 3, label: 'Governance', icon: Shield },
  { id: 'actions', num: 4, label: 'Actions', icon: Users },
  { id: 'evidence', num: 5, label: 'Evidence', icon: FileCheck },
];

/* ===================================================================
   STAGE 1 — SCENARIO LAUNCHER
   =================================================================== */
const ScenarioLauncher = ({ scenario, onConfigChange, selectedPreset, setSelectedPreset, selectedSeverity, setSelectedSeverity, onApply, configChanged }) => {
  if (!scenario) return null;

  const PRESETS = [
    { id: '', label: 'Default — Operation Summer Shield' },
    { id: 'heatwave_only', label: 'Heatwave + Event (reduced scope)' },
    { id: 'winter_resilience', label: 'Winter Watch (flooding + power)' },
  ];
  const SEVERITIES = [
    { id: '', label: 'As configured' },
    { id: 'low', label: 'Low' },
    { id: 'moderate', label: 'Moderate' },
    { id: 'high', label: 'High' },
    { id: 'critical', label: 'Critical' },
  ];

  return (
    <div className="space-y-6" data-testid="stage-launcher">
      {/* Scenario config controls */}
      <div className="bg-white border border-slate-200 rounded-lg p-4">
        <div className="text-xs text-slate-400 uppercase tracking-wider mb-3 font-medium">Configure Scenario</div>
        <div className="grid grid-cols-2 gap-4 mb-3">
          <div>
            <label className="text-xs text-slate-500 block mb-1">Scenario Preset</label>
            <select
              value={selectedPreset}
              onChange={e => { setSelectedPreset(e.target.value); onConfigChange(); }}
              className="w-full text-sm border border-slate-200 rounded px-3 py-1.5 bg-white text-slate-800 focus:outline-none focus:ring-1 focus:ring-[#1e3a5f]"
              data-testid="preset-select"
            >
              {PRESETS.map(p => <option key={p.id} value={p.id}>{p.label}</option>)}
            </select>
          </div>
          <div>
            <label className="text-xs text-slate-500 block mb-1">Severity Override</label>
            <select
              value={selectedSeverity}
              onChange={e => { setSelectedSeverity(e.target.value); onConfigChange(); }}
              className="w-full text-sm border border-slate-200 rounded px-3 py-1.5 bg-white text-slate-800 focus:outline-none focus:ring-1 focus:ring-[#1e3a5f]"
              data-testid="severity-select"
            >
              {SEVERITIES.map(s => <option key={s.id} value={s.id}>{s.label}</option>)}
            </select>
          </div>
        </div>
        {configChanged && (
          <button
            onClick={onApply}
            className="px-4 py-1.5 bg-[#1e3a5f] text-white text-xs font-semibold rounded hover:bg-[#2d5a8e] transition-colors"
            data-testid="apply-config-btn"
          >
            Apply &amp; regenerate scenario
          </button>
        )}
        <div className="text-[10px] text-slate-400 mt-2">
          Changing parameters regenerates all downstream outputs: pressure zones, governance gates, actions, and evidence pack.
        </div>
      </div>

      <div>
        <h2 className="text-xl font-bold text-slate-900 mb-1">{scenario.scenario_name}</h2>
        <p className="text-sm text-slate-500">{scenario.scenario_type}</p>
      </div>

      {/* Config summary */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        {[
          { label: 'Geography', value: scenario.geography },
          { label: 'Region', value: scenario.region_detail },
          { label: 'Time Horizon', value: `${scenario.time_horizon_hours} hours` },
          { label: 'Severity', value: scenario.severity, isBadge: true },
        ].map((item) => (
          <div key={item.label} className="bg-white border border-slate-200 rounded-lg p-3">
            <div className="text-[11px] text-slate-400 uppercase tracking-wider mb-1">{item.label}</div>
            {item.isBadge ? (
              <Badge className={`${severityColor(item.value)} border text-xs`}>{item.value}</Badge>
            ) : (
              <div className="text-sm font-medium text-slate-800">{item.value}</div>
            )}
          </div>
        ))}
      </div>

      {/* Compound stressors */}
      <div>
        <h3 className="text-sm font-semibold text-slate-900 mb-3">Compound Stressors</h3>
        <div className="space-y-2">
          {scenario.stressors?.map((s) => {
            const Icon = stressorIcon(s.stressor_type);
            return (
              <div key={s.stressor_id} className="bg-white border border-slate-200 rounded-lg p-4 flex items-start gap-3">
                <div className={`w-8 h-8 rounded flex items-center justify-center shrink-0 ${stressorBgColor(s.severity)}`}>
                  <Icon className={`w-4 h-4 ${stressorTextColor(s.severity)}`} />
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="text-sm font-semibold text-slate-900">{s.label}</span>
                    <Badge className={`${severityColor(s.severity)} border text-[10px]`}>{s.severity}</Badge>
                  </div>
                  <p className="text-xs text-slate-500 leading-relaxed">{s.description}</p>
                  <div className="flex gap-4 mt-2 text-[11px] text-slate-400">
                    <span>Onset: +{s.onset_hours}h</span>
                    <span>Duration: {s.duration_hours}h</span>
                    <span>Peak: hour {s.peak_hour}</span>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

/* ===================================================================
   STAGE 2 — SCENARIO INSIGHT
   =================================================================== */
const ScenarioInsightView = ({ insight }) => {
  if (!insight) return null;
  return (
    <div className="space-y-6" data-testid="stage-insight">
      {/* Headline */}
      <div className="bg-red-50 border border-red-200 rounded-lg p-4">
        <div className="flex items-start gap-2">
          <AlertTriangle className="w-4 h-4 text-red-600 mt-0.5 shrink-0" />
          <div>
            <div className="text-sm font-semibold text-red-800 mb-1">Headline Risk</div>
            <p className="text-xs text-red-700 leading-relaxed">{insight.headline_risk}</p>
          </div>
        </div>
      </div>

      {/* Summary metrics */}
      <div className="grid grid-cols-2 gap-3">
        <div className="bg-white border border-slate-200 rounded-lg p-4 text-center">
          <div className="text-2xl font-bold text-slate-900">{insight.total_population_affected?.toLocaleString()}</div>
          <div className="text-xs text-slate-500">Total affected</div>
        </div>
        <div className="bg-white border border-slate-200 rounded-lg p-4 text-center">
          <div className="text-2xl font-bold text-red-600">{insight.vulnerable_population?.toLocaleString()}</div>
          <div className="text-xs text-slate-500">Vulnerable population</div>
        </div>
      </div>

      {/* Pressure Zones */}
      <div>
        <h3 className="text-sm font-semibold text-slate-900 mb-3">Pressure Zones</h3>
        <div className="space-y-3">
          {insight.pressure_zones?.map((zone) => (
            <div key={zone.zone_id} className="bg-white border border-slate-200 rounded-lg p-4">
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center gap-2">
                  <MapPin className="w-4 h-4 text-slate-400" />
                  <span className="text-sm font-semibold text-slate-900">{zone.zone_name}</span>
                </div>
                <Badge className={`${severityColor(zone.risk_level)} border text-[10px]`}>{zone.risk_level}</Badge>
              </div>
              <div className="text-xs text-slate-500 mb-2">{zone.zone_type} | Pop: {zone.affected_population?.toLocaleString()} | Vulnerable: {zone.vulnerable_count}</div>
              <div className="flex flex-wrap gap-1 mb-3">
                {zone.stressors_active?.map((s, i) => (
                  <Badge key={i} variant="outline" className="text-[10px] border-slate-300 text-slate-500">{s}</Badge>
                ))}
              </div>
              <div className="text-[11px] text-slate-400 mb-1 font-medium uppercase tracking-wider">Pressure factors</div>
              <ul className="space-y-1 mb-3">
                {zone.pressure_factors?.map((f, i) => (
                  <li key={i} className="text-xs text-slate-600 flex items-start gap-1.5">
                    <span className="text-red-400 mt-0.5">-</span>{f}
                  </li>
                ))}
              </ul>
              <div className="text-[11px] text-slate-400 mb-1 font-medium uppercase tracking-wider">Priority actions</div>
              <ul className="space-y-1">
                {zone.priority_actions?.map((a, i) => (
                  <li key={i} className="text-xs text-slate-600 flex items-start gap-1.5">
                    <CheckCircle2 className="w-3 h-3 text-green-500 mt-0.5 shrink-0" />{a}
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      </div>

      {/* Service Pressures */}
      <div>
        <h3 className="text-sm font-semibold text-slate-900 mb-3">Service Pressure</h3>
        <div className="space-y-2">
          {insight.service_pressures?.map((sp) => (
            <div key={sp.service_name} className="bg-white border border-slate-200 rounded-lg p-3">
              <div className="flex items-center justify-between mb-1">
                <span className="text-sm font-medium text-slate-900">{sp.service_name}</span>
                <span className={`text-xs font-semibold ${capacityTextColor(sp.capacity_ratio)}`}>
                  {sp.capacity_ratio}x capacity
                </span>
              </div>
              <div className="w-full h-2 bg-slate-100 rounded-full overflow-hidden mb-1">
                <div
                  className={`h-full rounded-full ${capacityBarColor(sp.capacity_ratio)}`}
                  style={{ width: `${Math.min(100, (sp.capacity_ratio / 7) * 100)}%` }}
                />
              </div>
              <div className="text-[11px] text-slate-400">
                Normal: {sp.normal_capacity} | Projected: {sp.projected_demand} | {sp.status}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Compare Runs */}
      <div>
        <h3 className="text-sm font-semibold text-slate-900 mb-3 flex items-center gap-2">
          <TrendingUp className="w-4 h-4 text-slate-400" /> Compare Runs
        </h3>
        <div className="space-y-2">
          {insight.compare_runs?.map((run) => (
            <div key={run.run_id} className="bg-white border border-slate-200 rounded-lg p-3">
              <div className="text-sm font-medium text-slate-900 mb-0.5">{run.run_label}</div>
              <div className="text-xs text-slate-500 mb-2">{run.description}</div>
              <div className="grid grid-cols-3 gap-2 text-center mb-2">
                <div>
                  <div className="text-lg font-bold text-slate-900">{run.high_risk_zones}</div>
                  <div className="text-[10px] text-slate-400">High-risk zones</div>
                </div>
                <div>
                  <div className="text-lg font-bold text-slate-900">{run.service_gaps}</div>
                  <div className="text-[10px] text-slate-400">Service gaps</div>
                </div>
                <div>
                  <div className="text-lg font-bold text-slate-900">{run.estimated_response_hours}h</div>
                  <div className="text-[10px] text-slate-400">Response time</div>
                </div>
              </div>
              <div className="text-xs text-slate-500 italic">{run.key_difference}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

/* ===================================================================
   STAGE 3 — GOVERNANCE GATE
   =================================================================== */
const GovernanceGateView = ({ gates, roleAccess }) => {
  const [expandedGate, setExpandedGate] = useState(null);
  if (!gates) return null;
  return (
    <div className="space-y-6" data-testid="stage-governance">
      <div className="bg-[#1e3a5f]/5 border border-[#1e3a5f]/10 rounded-lg p-4">
        <div className="flex items-start gap-2">
          <Shield className="w-4 h-4 text-[#1e3a5f] mt-0.5" />
          <div>
            <div className="text-sm font-semibold text-[#1e3a5f]">KATLAS Governance Node</div>
            <p className="text-xs text-slate-500 mt-0.5">
              Each request for action or data is checked against role, authority, purpose, and scope
              before it is permitted. These are the governance gates for this scenario.
            </p>
          </div>
        </div>
      </div>

      {/* Gates list */}
      <div className="space-y-3">
        {gates.map((gate) => {
          const expanded = expandedGate === gate.gate_id;
          const outcomeColor = outcomeColorMap(gate.outcome);
          return (
            <div key={gate.gate_id} className="bg-white border border-slate-200 rounded-lg overflow-hidden">
              <button
                onClick={() => setExpandedGate(expanded ? null : gate.gate_id)}
                className="w-full p-4 text-left flex items-center justify-between hover:bg-slate-50 transition-colors"
                data-testid={`gate-${gate.gate_number}`}
              >
                <div className="flex items-center gap-3">
                  <div className="w-7 h-7 rounded-full bg-[#1e3a5f]/10 flex items-center justify-center text-xs font-bold text-[#1e3a5f]">
                    {gate.gate_number}
                  </div>
                  <div>
                    <div className="text-sm font-medium text-slate-900">{gate.action_requested}</div>
                    <div className="text-xs text-slate-400">{gate.requesting_actor}</div>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <Badge className={`${outcomeColor} border text-[10px]`}>
                    {gate.outcome?.replace('_', ' ')}
                  </Badge>
                  <ChevronRight className={`w-4 h-4 text-slate-400 transition-transform ${expanded ? 'rotate-90' : ''}`} />
                </div>
              </button>
              {expanded && (
                <div className="px-4 pb-4 border-t border-slate-100 pt-3 space-y-3">
                  <div className="grid grid-cols-2 gap-3">
                    <div>
                      <div className="text-[10px] text-slate-400 uppercase tracking-wider mb-1">Authority Checked</div>
                      <div className="text-xs text-slate-700">{gate.authority_checked}</div>
                    </div>
                    <div>
                      <div className="text-[10px] text-slate-400 uppercase tracking-wider mb-1">Purpose</div>
                      <div className="text-xs text-slate-700">{gate.purpose_declared}</div>
                    </div>
                  </div>
                  <div>
                    <div className="text-[10px] text-slate-400 uppercase tracking-wider mb-1">Scope Constraint</div>
                    <div className="text-xs text-slate-700">{gate.scope_constraint}</div>
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <div>
                      <div className="text-[10px] text-slate-400 uppercase tracking-wider mb-1 flex items-center gap-1">
                        <Eye className="w-3 h-3" /> Disclosed
                      </div>
                      <ul className="space-y-0.5">
                        {gate.information_permitted?.map((d, i) => (
                          <li key={i} className="text-xs text-green-700 flex items-start gap-1">
                            <CheckCircle2 className="w-3 h-3 mt-0.5 shrink-0" />{d}
                          </li>
                        ))}
                      </ul>
                    </div>
                    <div>
                      <div className="text-[10px] text-slate-400 uppercase tracking-wider mb-1 flex items-center gap-1">
                        <EyeOff className="w-3 h-3" /> Withheld
                      </div>
                      <ul className="space-y-0.5">
                        {gate.information_withheld?.map((w, i) => (
                          <li key={i} className="text-xs text-slate-400 flex items-start gap-1">
                            <XCircle className="w-3 h-3 mt-0.5 shrink-0" />{w}
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>
                  <div className="bg-slate-50 rounded p-2">
                    <div className="text-[10px] text-slate-400 uppercase tracking-wider mb-0.5">Outcome</div>
                    <div className="text-xs text-slate-700">{gate.outcome_reason}</div>
                  </div>
                  {gate.katlas_node_verified && (
                    <div className="flex items-center gap-1 text-[10px] text-[#1e3a5f]">
                      <Shield className="w-3 h-3" /> KATLAS node verified
                      <code className="ml-1 text-slate-400">{gate.receipt_hash}</code>
                    </div>
                  )}
                </div>
              )}
            </div>
          );
        })}
      </div>

      {/* Role Access Summary */}
      {roleAccess && (
        <div>
          <h3 className="text-sm font-semibold text-slate-900 mb-3">Role-based Access</h3>
          <div className="space-y-2">
            {roleAccess.map((role) => (
              <div key={role.actor_role} className="bg-white border border-slate-200 rounded-lg p-3">
                <div className="flex items-center justify-between mb-2">
                  <div>
                    <div className="text-sm font-medium text-slate-900">{role.actor_name}</div>
                    <div className="text-xs text-slate-400">{role.role_label}</div>
                  </div>
                </div>
                <div className="grid grid-cols-2 gap-2 text-xs">
                  <div>
                    <div className="text-[10px] text-slate-400 mb-1">Can see</div>
                    {role.can_see?.slice(0, 3).map((s, j) => (
                      <div key={j} className="text-green-600 flex items-center gap-1"><Eye className="w-3 h-3" />{s}</div>
                    ))}
                    {role.can_see?.length > 3 && <div className="text-slate-400 text-[10px]">+{role.can_see.length - 3} more</div>}
                  </div>
                  <div>
                    <div className="text-[10px] text-slate-400 mb-1">Cannot see</div>
                    {role.cannot_see?.slice(0, 3).map((s, j) => (
                      <div key={j} className="text-slate-400 flex items-center gap-1"><EyeOff className="w-3 h-3" />{s}</div>
                    ))}
                    {role.cannot_see?.length > 3 && <div className="text-slate-400 text-[10px]">+{role.cannot_see.length - 3} more</div>}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

/* ===================================================================
   STAGE 4 — MULTI-ACTOR ACTION FLOW
   =================================================================== */
const ActionFlowView = ({ actions, handoffs, timeline }) => {
  const [roleFilter, setRoleFilter] = useState('all');
  if (!actions) return null;

  const ROLE_FILTERS = [
    { id: 'all', label: 'All Roles' },
    { id: 'resilience_officer', label: 'Resilience Officer' },
    { id: 'social_care_lead', label: 'Social Care' },
    { id: 'transport_coordinator', label: 'Transport' },
    { id: 'community_partner', label: 'Community' },
  ];

  const filteredTimeline = roleFilter === 'all'
    ? timeline
    : timeline?.filter(t => t.actor_role === roleFilter || t.actor_role === 'system');

  const statusColor = (s) => {
    const map = {
      completed: 'bg-green-100 text-green-700',
      in_progress: 'bg-blue-100 text-blue-700',
      authorised: 'bg-[#1e3a5f]/10 text-[#1e3a5f]',
      pending_authorisation: 'bg-amber-100 text-amber-700',
      blocked: 'bg-red-100 text-red-700',
    };
    return map[s] || 'bg-slate-100 text-slate-700';
  };

  const roleColor = (r) => {
    const map = {
      resilience_officer: 'bg-[#1e3a5f] text-white',
      social_care_lead: 'bg-teal-600 text-white',
      transport_coordinator: 'bg-amber-600 text-white',
      community_partner: 'bg-rose-600 text-white',
      public_health_oversight: 'bg-slate-500 text-white',
      system: 'bg-slate-300 text-slate-700',
    };
    return map[r] || 'bg-slate-400 text-white';
  };

  return (
    <div className="space-y-6" data-testid="stage-actions">
      {/* Role filter */}
      <div className="flex gap-1.5 flex-wrap">
        {ROLE_FILTERS.map((f) => (
          <button
            key={f.id}
            onClick={() => setRoleFilter(f.id)}
            className={`px-3 py-1.5 rounded text-xs font-medium transition-colors ${
              roleFilter === f.id ? 'bg-[#1e3a5f] text-white' : 'bg-white border border-slate-200 text-slate-600 hover:bg-slate-50'
            }`}
            data-testid={`filter-${f.id}`}
          >
            {f.label}
          </button>
        ))}
      </div>

      {/* Active Actions */}
      <div>
        <h3 className="text-sm font-semibold text-slate-900 mb-3">Active Actions</h3>
        <div className="space-y-2">
          {actions.map((action) => (
            <div key={action.action_id} className="bg-white border border-slate-200 rounded-lg p-3">
              <div className="flex items-start justify-between mb-1">
                <div className="text-sm font-medium text-slate-900">{action.title}</div>
                <Badge className={`${statusColor(action.status)} text-[10px] shrink-0 ml-2`}>{action.status?.replace('_', ' ')}</Badge>
              </div>
              <div className="text-xs text-slate-500 mb-2">{action.description}</div>
              <div className="flex items-center gap-3 text-[11px] text-slate-400">
                <span>By: {action.initiated_by}</span>
                <span>Assigned: {action.assigned_to}</span>
                {action.governance_gate_ref && (
                  <span className="flex items-center gap-0.5 text-[#1e3a5f]">
                    <Shield className="w-3 h-3" />{action.governance_gate_ref}
                  </span>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Governed Handoffs */}
      {handoffs?.length > 0 && (
        <div>
          <h3 className="text-sm font-semibold text-slate-900 mb-3 flex items-center gap-2">
            <ArrowRight className="w-4 h-4 text-slate-400" /> Governed Handoffs
          </h3>
          <div className="space-y-2">
            {handoffs.map((ho) => (
              <div key={ho.handoff_id} className="bg-white border border-[#1e3a5f]/20 rounded-lg p-4">
                <div className="flex items-center gap-2 mb-2 text-sm">
                  <span className="font-medium text-slate-900">{ho.from_actor?.split(',')[0]}</span>
                  <ArrowRight className="w-3.5 h-3.5 text-[#1e3a5f]" />
                  <span className="font-medium text-slate-900">{ho.to_actor?.split(',')[0]}</span>
                </div>
                <div className="text-xs text-slate-500 mb-3">{ho.purpose}</div>
                <div className="grid grid-cols-2 gap-3 text-xs">
                  <div>
                    <div className="text-[10px] text-slate-400 mb-1 flex items-center gap-1"><Eye className="w-3 h-3" /> Data shared</div>
                    {ho.data_shared?.map((d, i) => (
                      <div key={i} className="text-green-600 mb-0.5">{d}</div>
                    ))}
                  </div>
                  <div>
                    <div className="text-[10px] text-slate-400 mb-1 flex items-center gap-1"><EyeOff className="w-3 h-3" /> Data withheld</div>
                    {ho.data_withheld?.map((w, i) => (
                      <div key={i} className="text-slate-400 mb-0.5">{w}</div>
                    ))}
                  </div>
                </div>
                <div className="mt-2 pt-2 border-t border-slate-100 text-[10px] text-slate-500 italic">
                  {ho.bounded_disclosure_note}
                </div>
                <div className="flex items-center justify-between mt-2">
                  {ho.acknowledged && <Badge className="bg-green-100 text-green-700 text-[10px]">Acknowledged</Badge>}
                  <code className="text-[10px] text-slate-400">{ho.receipt_hash}</code>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Timeline */}
      <div>
        <h3 className="text-sm font-semibold text-slate-900 mb-3 flex items-center gap-2">
          <Clock className="w-4 h-4 text-slate-400" /> Response Timeline
        </h3>
        <div className="space-y-0 relative">
          <div className="absolute left-3 top-2 bottom-2 w-px bg-slate-200" />
          {filteredTimeline?.map((entry, i) => (
            <div key={entry.entry_id} className="flex items-start gap-3 py-2 relative">
              <div className={`w-6 h-6 rounded-full flex items-center justify-center shrink-0 text-[10px] font-bold z-10 ${roleColor(entry.actor_role)}`}>
                {entry.actor?.charAt(0)}
              </div>
              <div className="flex-1 min-w-0">
                <div className="text-sm font-medium text-slate-900">{entry.action}</div>
                <div className="text-xs text-slate-500">{entry.detail}</div>
                {entry.governance_note && (
                  <div className="flex items-center gap-1 mt-1 text-[10px] text-[#1e3a5f]">
                    <Shield className="w-3 h-3" /> {entry.governance_note}
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

/* ===================================================================
   STAGE 5 — EVIDENCE PACK
   =================================================================== */
const EvidencePackStage = ({ evidence }) => {
  if (!evidence) return null;
  return (
    <div className="space-y-6" data-testid="stage-evidence">
      {/* Summary */}
      <div className="bg-white border border-slate-200 rounded-lg p-4">
        <div className="text-sm font-semibold text-slate-900 mb-1">{evidence.scenario_name}</div>
        <p className="text-xs text-slate-500 mb-3">{evidence.summary}</p>
        <div className="grid grid-cols-4 gap-3 text-center">
          <div>
            <div className="text-lg font-bold text-[#1e3a5f]">{evidence.total_governance_gates}</div>
            <div className="text-[10px] text-slate-400">Governance gates</div>
          </div>
          <div>
            <div className="text-lg font-bold text-[#1e3a5f]">{evidence.total_handoffs}</div>
            <div className="text-[10px] text-slate-400">Handoffs</div>
          </div>
          <div>
            <div className="text-lg font-bold text-[#1e3a5f]">{evidence.total_actions}</div>
            <div className="text-[10px] text-slate-400">Actions</div>
          </div>
          <div>
            <div className="text-lg font-bold text-[#1e3a5f]">{evidence.roles_involved?.length}</div>
            <div className="text-[10px] text-slate-400">Roles</div>
          </div>
        </div>
      </div>

      {/* Evidence entries */}
      <div>
        <h3 className="text-sm font-semibold text-slate-900 mb-3">Attributable Evidence Trail</h3>
        <div className="space-y-2">
          {evidence.entries?.map((entry, i) => (
            <div key={entry.entry_id} className="bg-white border border-slate-200 rounded-lg p-3">
              <div className="flex items-start justify-between mb-1">
                <div className="text-sm font-medium text-slate-900">{entry.action}</div>
                <Badge variant="outline" className="text-[10px] border-slate-300 shrink-0 ml-2">{entry.actor_role?.replace('_', ' ')}</Badge>
              </div>
              <div className="text-xs text-slate-500 mb-2">
                <span className="font-medium">{entry.actor}</span> | {entry.purpose}
              </div>
              <div className="grid grid-cols-2 gap-2 text-xs">
                <div>
                  <div className="text-[10px] text-slate-400 mb-0.5">Data involved</div>
                  {entry.data_involved?.slice(0, 3).map((d, j) => (
                    <div key={j} className="text-green-600">{d}</div>
                  ))}
                </div>
                <div>
                  <div className="text-[10px] text-slate-400 mb-0.5">Data withheld</div>
                  {entry.data_withheld?.slice(0, 3).map((w, j) => (
                    <div key={j} className="text-slate-400">{w}</div>
                  ))}
                  {(!entry.data_withheld || entry.data_withheld.length === 0) && <div className="text-slate-300">-</div>}
                </div>
              </div>
              <div className="flex items-center justify-between mt-2 pt-2 border-t border-slate-100">
                <div className="text-[10px] text-slate-400">{entry.authority_basis}</div>
                <code className="text-[10px] text-slate-400">{entry.receipt_hash}</code>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

/* ===================================================================
   MAIN SCENARIO DEMO COMPONENT
   =================================================================== */
const ScenarioDemo = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [activeStage, setActiveStage] = useState('launcher');

  // Scenario configuration state
  const [selectedPreset, setSelectedPreset] = useState('');
  const [selectedSeverity, setSelectedSeverity] = useState('');
  const [configChanged, setConfigChanged] = useState(false);

  const fetchScenario = useCallback(async (preset, severity) => {
    setLoading(true);
    setError(null);
    try {
      const params = new URLSearchParams();
      if (preset) params.set('preset', preset);
      if (severity) params.set('severity', severity);
      const qs = params.toString();
      const res = await fetch(`${API_URL}/api/resilience/demo${qs ? '?' + qs : ''}`);
      if (res.ok) {
        setData(await res.json());
        setConfigChanged(false);
      } else {
        setError('Failed to load scenario');
      }
    } catch (err) {
      console.error('Failed to load scenario:', err);
      setError('Failed to load scenario');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { fetchScenario('', ''); }, [fetchScenario]);

  const handleApplyConfig = () => {
    fetchScenario(selectedPreset, selectedSeverity);
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-[#f8f9fb] flex items-center justify-center">
        <div className="text-center">
          <Loader2 className="w-6 h-6 animate-spin text-[#1e3a5f] mx-auto mb-3" />
          <div className="text-sm text-slate-500">Loading scenario...</div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-[#f8f9fb] flex items-center justify-center">
        <div className="text-sm text-red-600">{error}</div>
      </div>
    );
  }

  const { scenario, insight, governance_gates, role_access_grants, handoffs, actions, timeline, evidence_pack } = data || {};

  return (
    <div className="min-h-screen bg-[#f8f9fb]" data-testid="scenario-demo">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 sticky top-0 z-40">
        <div className="max-w-6xl mx-auto px-6 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Link to="/" className="text-slate-400 hover:text-slate-600 transition-colors" data-testid="back-btn">
              <ArrowLeft className="w-4 h-4" />
            </Link>
            <div className="flex items-center gap-2">
              <Activity className="w-4 h-4 text-[#1e3a5f]" />
              <span className="text-sm font-semibold text-slate-900">{scenario?.scenario_name || 'Scenario'}</span>
              {scenario?.severity && (
                <Badge className={`${severityColor(scenario.severity)} border text-[10px]`}>{scenario.severity}</Badge>
              )}
            </div>
          </div>
          <Link
            to="/evidence"
            className="text-xs text-[#1e3a5f] hover:underline flex items-center gap-1"
            data-testid="nav-evidence"
          >
            <FileCheck className="w-3.5 h-3.5" /> Full Evidence Pack
          </Link>
        </div>
      </header>

      {/* Stage navigation */}
      <div className="bg-white border-b border-slate-200">
        <div className="max-w-6xl mx-auto px-6">
          <div className="flex">
            {STAGES.map((stage, i) => {
              const active = activeStage === stage.id;
              return (
                <button
                  key={stage.id}
                  onClick={() => setActiveStage(stage.id)}
                  className={`flex items-center gap-2 px-4 py-3 text-xs font-medium border-b-2 transition-colors ${
                    active
                      ? 'border-[#1e3a5f] text-[#1e3a5f]'
                      : 'border-transparent text-slate-400 hover:text-slate-600'
                  }`}
                  data-testid={`stage-tab-${stage.id}`}
                >
                  <div className={`w-5 h-5 rounded-full flex items-center justify-center text-[10px] font-bold ${
                    active ? 'bg-[#1e3a5f] text-white' : 'bg-slate-100 text-slate-400'
                  }`}>
                    {stage.num}
                  </div>
                  <stage.icon className="w-3.5 h-3.5" />
                  {stage.label}
                </button>
              );
            })}
          </div>
        </div>
      </div>

      {/* Stage content */}
      <main className="max-w-3xl mx-auto px-6 py-8">
        {activeStage === 'launcher' && (
          <ScenarioLauncher
            scenario={scenario}
            selectedPreset={selectedPreset}
            setSelectedPreset={setSelectedPreset}
            selectedSeverity={selectedSeverity}
            setSelectedSeverity={setSelectedSeverity}
            onConfigChange={() => setConfigChanged(true)}
            onApply={handleApplyConfig}
            configChanged={configChanged}
          />
        )}
        {activeStage === 'insight' && <ScenarioInsightView insight={insight} />}
        {activeStage === 'governance' && <GovernanceGateView gates={governance_gates} roleAccess={role_access_grants} />}
        {activeStage === 'actions' && <ActionFlowView actions={actions} handoffs={handoffs} timeline={timeline} />}
        {activeStage === 'evidence' && <EvidencePackStage evidence={evidence_pack} />}
      </main>
    </div>
  );
};

export default ScenarioDemo;
