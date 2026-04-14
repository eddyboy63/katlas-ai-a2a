import React, { useState, useEffect, useCallback } from 'react';
import { Link } from 'react-router-dom';
import { Badge } from '../ui/badge';
import {
  Shield, ArrowLeft, ArrowRight, Loader2,
  ChevronLeft, ChevronRight as ChevronRightIcon,
  CheckCircle2, XCircle, Eye, EyeOff,
  Lock, FileCheck, Users, Wallet, Zap,
  Play, Pause, ClipboardCheck, BarChart3,
  AlertTriangle, DollarSign, UserCheck,
} from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL || '';

/* ===== helpers ===== */
const roleColor = (r) => ({
  social_care_lead: 'border-teal-300 bg-teal-50',
  transport_coordinator: 'border-amber-300 bg-amber-50',
  community_partner: 'border-rose-300 bg-rose-50',
  public_health_oversight: 'border-slate-300 bg-slate-50',
  resilience_officer: 'border-[#1e3a5f]/30 bg-[#1e3a5f]/5',
  system: 'border-slate-200 bg-slate-50',
}[r] || 'border-slate-200 bg-white');

const roleDot = (r) => ({
  social_care_lead: 'bg-teal-600',
  transport_coordinator: 'bg-amber-600',
  community_partner: 'bg-rose-600',
  public_health_oversight: 'bg-slate-500',
  resilience_officer: 'bg-[#1e3a5f]',
  system: 'bg-slate-400',
}[r] || 'bg-slate-400');

const formatCost = (n) => `£${n.toLocaleString()}`;

/* ===== STEPS ===== */
const STEPS = [
  { id: 'welcome', title: 'Advanced Mode', layer: null },
  { id: 'trigger', title: 'Scenario Trigger', layer: 'KATLAS Trigger' },
  { id: 'activation', title: 'Wallet Activation', layer: 'KATLAS Wallets' },
  { id: 'assessments', title: 'Local Role Assessments', layer: 'KATLAS Wallets' },
  { id: 'handoffs', title: 'Role-to-Role Handoffs', layer: 'KATLAS Governance' },
  { id: 'report', title: 'Management Report', layer: 'Decision' },
  { id: 'evidence', title: 'Evidence Pack', layer: 'Evidence' },
  { id: 'summary', title: 'Summary', layer: null },
];

const layerBadge = (layer) => {
  if (!layer) return null;
  const cls = layer.startsWith('KATLAS') ? 'bg-[#1e3a5f]/10 text-[#1e3a5f]' : layer === 'Decision' ? 'bg-violet-100 text-violet-700' : 'bg-slate-100 text-slate-700';
  return <Badge className={`${cls} text-[10px]`}>{layer}</Badge>;
};

/* =========================================================================
   MAIN COMPONENT
   ========================================================================= */
const AdvancedTour = () => {
  const [loading, setLoading] = useState(true);
  const [data, setData] = useState(null);
  const [step, setStep] = useState(0);
  const [autoPlay, setAutoPlay] = useState(false);
  const [expandedAssessment, setExpandedAssessment] = useState(null);
  const [expandedHandoff, setExpandedHandoff] = useState(null);

  const fetchData = useCallback(async () => {
    try {
      const res = await fetch(`${API_URL}/api/resilience/advanced/demo`);
      if (res.ok) setData(await res.json());
    } catch (err) {
      console.error('Advanced tour fetch error:', err);
    }
    setLoading(false);
  }, []);

  useEffect(() => { fetchData(); }, [fetchData]);

  useEffect(() => {
    if (!autoPlay) return;
    const timer = setTimeout(() => {
      if (step < STEPS.length - 1) setStep(s => s + 1);
      else setAutoPlay(false);
    }, 12000);
    return () => clearTimeout(timer);
  }, [autoPlay, step]);

  const goNext = () => { if (step < STEPS.length - 1) setStep(s => s + 1); };
  const goPrev = () => { if (step > 0) setStep(s => s - 1); };
  const goTo = (i) => { setStep(i); setAutoPlay(false); };

  const current = STEPS[step];
  const progress = (step / (STEPS.length - 1)) * 100;
  const d = data;

  if (loading) {
    return <div className="min-h-screen bg-[#f8f9fb] flex items-center justify-center"><Loader2 className="w-6 h-6 animate-spin text-[#1e3a5f]" /></div>;
  }

  /* ===== NARRATIONS ===== */
  const narrations = {
    welcome: {
      text: 'This advanced walkthrough shows that KATLAS role wallets do more than gate access. Each role wallet can receive governed triggers, run bounded local logic, issue signed outputs, and contribute to accountable shared decisions under CAR (Custody, Authority, Receipts).',
      highlight: 'RWI still provides the scenario context. The focus here is on what each role wallet does operationally.',
    },
    trigger: {
      text: `The compound incident scenario has triggered governed follow-on actions. ${d?.triggers?.length || 0} role wallets receive bounded mandates — each scoped to their statutory authority, with only the data they need to perform their assessment.`,
      highlight: 'Each trigger is receipted. Data provided is bounded by role and purpose.',
    },
    activation: {
      text: 'Each role wallet has received its mandate and is now activated. This is not centralised data sharing — each role uses local logic within its own authority boundary and returns only its necessary outputs.',
      highlight: 'Wallets operate independently under their own authority. No role sees another role\'s raw data.',
    },
    assessments: {
      text: `${d?.assessments?.length || 0} local assessments completed. Each role has run its own bounded algorithm, produced findings, and issued a signed output with resource and budget implications. Click any card to expand.`,
      highlight: 'Every assessment is signed and receipted. Cost and resource implications are part of the accountable output.',
    },
    handoffs: {
      text: `${d?.handoffs?.length || 0} bounded handoffs between role wallets. Each records what data crosses the boundary and what is withheld. Transport never sees welfare data. Community only sees zone priorities. Click to expand.`,
      highlight: 'KATLAS is the governance fabric around these handoffs — bounding disclosure at each crossing.',
    },
    report: {
      text: `The management report consolidates ${d?.management_report?.total_signed_outputs || 0} signed role outputs into ${d?.management_report?.options?.length || 0} costed options. Cost range: ${d?.management_report?.consolidated_cost_range || ''}. Each option shows direct cost, staffing, projected benefit, and which role must approve.`,
      highlight: 'The decision is attributable — built from signed role outputs, not a single person\'s judgment.',
    },
    evidence: {
      text: `The evidence pack contains ${d?.evidence_pack?.entries?.length || 0} entries: the original triggers, each role's signed assessment, bounded handoffs, and the management report. Every entry carries a KATLAS receipt hash.`,
      highlight: 'This proves how the coordinated response was assembled — trigger by trigger, wallet by wallet, handoff by handoff.',
    },
    summary: {
      text: 'KATLAS wallets received governed triggers, ran bounded local assessments, shared outputs under disclosure rules, and contributed to an accountable management decision. The evidence pack proves every step.',
      highlight: 'Wallets do more than gate access. They participate in accountable, partially automated coordination under CAR.',
    },
  };
  const narr = narrations[current.id] || {};

  /* ===== CONTENT PANELS ===== */
  const renderContent = () => {
    switch (current.id) {
      case 'welcome':
        return (
          <div className="flex items-center justify-center h-full">
            <div className="text-center max-w-md">
              <div className="flex items-center justify-center gap-4 mb-6">
                <div className="w-14 h-14 rounded-xl bg-[#1e3a5f]/10 flex items-center justify-center">
                  <Wallet className="w-7 h-7 text-[#1e3a5f]" />
                </div>
                <ArrowRight className="w-5 h-5 text-slate-300" />
                <div className="w-14 h-14 rounded-xl bg-[#1e3a5f]/10 flex items-center justify-center">
                  <ClipboardCheck className="w-7 h-7 text-[#1e3a5f]" />
                </div>
                <ArrowRight className="w-5 h-5 text-slate-300" />
                <div className="w-14 h-14 rounded-xl bg-[#1e3a5f]/10 flex items-center justify-center">
                  <FileCheck className="w-7 h-7 text-[#1e3a5f]" />
                </div>
              </div>
              <h2 className="text-xl font-bold text-slate-900 mb-2">Role-to-Role Action under CAR</h2>
              <p className="text-sm text-slate-500 mb-4">Trigger → Local assessment → Bounded handoff → Accountable decision → Evidence</p>
              <div className="flex flex-wrap gap-1.5 justify-center">
                {d?.stressor_summary?.map((s) => (
                  <Badge key={s} variant="outline" className="text-[10px] border-slate-300 text-slate-500">{s}</Badge>
                ))}
              </div>
            </div>
          </div>
        );

      case 'trigger':
        return (
          <div className="space-y-3">
            <div className="bg-[#1e3a5f]/5 border border-[#1e3a5f]/10 rounded-lg p-3 flex items-center gap-2 mb-2">
              <Zap className="w-4 h-4 text-[#1e3a5f]" />
              <span className="text-sm font-medium text-[#1e3a5f]">{d?.scenario_name} — governed triggers issued</span>
            </div>
            {d?.triggers?.map((t) => (
              <div key={t.trigger_id} className={`border rounded-lg p-3 ${roleColor(t.target_role)}`}>
                <div className="flex items-center justify-between mb-1">
                  <div className="flex items-center gap-2">
                    <div className={`w-2 h-2 rounded-full ${roleDot(t.target_role)}`} />
                    <span className="text-sm font-semibold text-slate-900">{t.target_actor}</span>
                  </div>
                  <Badge className="bg-[#1e3a5f]/10 text-[#1e3a5f] text-[10px]">{t.trigger_type}</Badge>
                </div>
                <div className="text-xs text-slate-600 mb-2">{t.mandate}</div>
                <div className="grid grid-cols-2 gap-2 text-xs">
                  <div>
                    <div className="text-[10px] text-slate-400 flex items-center gap-1"><Eye className="w-3 h-3" /> Data provided</div>
                    {t.data_provided?.slice(0, 3).map((item, i) => <div key={`p-${i}`} className="text-green-600">{item}</div>)}
                    {t.data_provided?.length > 3 && <div className="text-slate-300 text-[10px]">+{t.data_provided.length - 3} more</div>}
                  </div>
                  <div>
                    <div className="text-[10px] text-slate-400 flex items-center gap-1"><EyeOff className="w-3 h-3" /> Withheld</div>
                    {t.data_withheld?.slice(0, 3).map((item, i) => <div key={`w-${i}`} className="text-slate-400">{item}</div>)}
                  </div>
                </div>
                <div className="mt-2 pt-1 border-t border-slate-200/50 flex items-center gap-1 text-[10px] text-[#1e3a5f]">
                  <Shield className="w-3 h-3" /> {t.authority_basis}
                  <code className="ml-auto text-slate-400">{t.receipt_hash}</code>
                </div>
              </div>
            ))}
          </div>
        );

      case 'activation':
        return (
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-3">
              {d?.triggers?.map((t) => (
                <div key={t.trigger_id} className={`border rounded-lg p-3 ${roleColor(t.target_role)}`}>
                  <div className="flex items-center gap-2 mb-2">
                    <div className={`w-6 h-6 rounded-full ${roleDot(t.target_role)} flex items-center justify-center`}>
                      <Wallet className="w-3 h-3 text-white" />
                    </div>
                    <div>
                      <div className="text-xs font-semibold text-slate-900">{t.target_actor?.split(',')[0]}</div>
                      <div className="text-[10px] text-slate-400">{t.trigger_type}</div>
                    </div>
                  </div>
                  <div className="text-[10px] text-slate-500 mb-1">{t.scope_constraint}</div>
                  <div className="flex items-center gap-1 text-[10px] text-green-600">
                    <CheckCircle2 className="w-3 h-3" /> Wallet activated
                  </div>
                </div>
              ))}
            </div>
            <div className="bg-slate-50 border border-slate-200 rounded-lg p-3 text-xs text-slate-500 text-center">
              Each wallet now runs its own local assessment independently under its own authority boundary
            </div>
          </div>
        );

      case 'assessments':
        return (
          <div className="space-y-2">
            {d?.assessments?.map((a) => {
              const expanded = expandedAssessment === a.assessment_id;
              return (
                <div key={a.assessment_id} className={`border rounded-lg overflow-hidden ${roleColor(a.role)}`}>
                  <button onClick={() => setExpandedAssessment(expanded ? null : a.assessment_id)} className="w-full p-3 text-left flex items-center justify-between hover:opacity-80" data-testid={`asm-${a.role}`}>
                    <div className="flex items-center gap-2">
                      <div className={`w-2 h-2 rounded-full ${roleDot(a.role)}`} />
                      <div>
                        <div className="text-sm font-semibold text-slate-900">{a.actor}</div>
                        <div className="text-[10px] text-slate-400">{a.role_label}</div>
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      <Badge className="bg-white/80 text-slate-700 text-[10px]">{formatCost(a.estimated_cost)}</Badge>
                      <ChevronRightIcon className={`w-4 h-4 text-slate-400 transition-transform ${expanded ? 'rotate-90' : ''}`} />
                    </div>
                  </button>
                  {expanded && (
                    <div className="px-3 pb-3 border-t border-slate-200/50 pt-2 space-y-2">
                      <div className="text-[10px] text-slate-400 uppercase">Local check</div>
                      <div className="text-xs text-slate-700">{a.local_check}</div>
                      <div className="text-[10px] text-slate-400 uppercase">Algorithm</div>
                      <div className="text-xs text-slate-600">{a.algorithm_summary}</div>
                      <div className="text-[10px] text-slate-400 uppercase">Findings</div>
                      <ul className="space-y-0.5">
                        {a.findings?.map((f, i) => <li key={`f-${i}`} className="text-xs text-slate-700 flex items-start gap-1"><CheckCircle2 className="w-3 h-3 text-green-500 mt-0.5 shrink-0" />{f}</li>)}
                      </ul>
                      <div className="text-[10px] text-slate-400 uppercase">Recommended action</div>
                      <div className="text-xs text-slate-800 font-medium">{a.recommended_action}</div>
                      <div className="grid grid-cols-2 gap-2">
                        <div><div className="text-[10px] text-slate-400">Staffing</div><div className="text-xs text-slate-700">{a.staffing_detail}</div></div>
                        <div><div className="text-[10px] text-slate-400">Budget</div><div className="text-xs text-slate-700">{a.budget_implication}</div></div>
                      </div>
                      <div className="bg-red-50 border border-red-200 rounded p-2">
                        <div className="text-[10px] text-red-600 font-medium">Risk if not actioned</div>
                        <div className="text-xs text-red-700">{a.risk_if_not_actioned}</div>
                      </div>
                      <div className="flex items-center gap-1 text-[10px] text-[#1e3a5f] pt-1">
                        <Shield className="w-3 h-3" /> Signed output <code className="ml-1 text-slate-400">{a.receipt_hash}</code>
                      </div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        );

      case 'handoffs':
        return (
          <div className="space-y-2">
            {d?.handoffs?.map((h) => {
              const expanded = expandedHandoff === h.handoff_id;
              return (
                <div key={h.handoff_id} className="bg-white border border-[#1e3a5f]/20 rounded-lg overflow-hidden">
                  <button onClick={() => setExpandedHandoff(expanded ? null : h.handoff_id)} className="w-full p-3 text-left flex items-center justify-between hover:bg-slate-50" data-testid={`ho-${h.handoff_id}`}>
                    <div className="flex items-center gap-2 text-sm">
                      <div className={`w-2 h-2 rounded-full ${roleDot(h.from_role)}`} />
                      <span className="font-medium text-slate-900">{h.from_actor}</span>
                      <ArrowRight className="w-3.5 h-3.5 text-[#1e3a5f]" />
                      <div className={`w-2 h-2 rounded-full ${roleDot(h.to_role)}`} />
                      <span className="font-medium text-slate-900">{h.to_actor}</span>
                    </div>
                    <ChevronRightIcon className={`w-4 h-4 text-slate-400 transition-transform ${expanded ? 'rotate-90' : ''}`} />
                  </button>
                  {expanded && (
                    <div className="px-3 pb-3 border-t border-slate-100 pt-2 space-y-2">
                      <div className="text-xs text-slate-600">{h.purpose}</div>
                      <div className="grid grid-cols-2 gap-2 text-xs">
                        <div>
                          <div className="text-[10px] text-slate-400 flex items-center gap-1"><Eye className="w-3 h-3" /> Shared</div>
                          {h.output_shared?.map((s, i) => <div key={`s-${i}`} className="text-green-600">{s}</div>)}
                        </div>
                        <div>
                          <div className="text-[10px] text-slate-400 flex items-center gap-1"><EyeOff className="w-3 h-3" /> Withheld</div>
                          {h.output_withheld?.slice(0, 4).map((w, i) => <div key={`w-${i}`} className="text-slate-400">{w}</div>)}
                          {h.output_withheld?.length > 4 && <div className="text-slate-300 text-[10px]">+{h.output_withheld.length - 4} more</div>}
                        </div>
                      </div>
                      <div className="text-[10px] text-slate-500 italic">{h.disclosure_reason}</div>
                      <div className="flex items-center gap-1 text-[10px] text-[#1e3a5f]">
                        <Shield className="w-3 h-3" /> KATLAS verified <code className="ml-1 text-slate-400">{h.receipt_hash}</code>
                      </div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        );

      case 'report':
        return (
          <div className="space-y-3">
            <div className="bg-white border border-slate-200 rounded-lg p-3 grid grid-cols-3 gap-3 text-center">
              <div><div className="text-lg font-bold text-[#1e3a5f]">{d?.management_report?.total_roles_contributing}</div><div className="text-[10px] text-slate-400">Roles contributing</div></div>
              <div><div className="text-lg font-bold text-[#1e3a5f]">{d?.management_report?.total_signed_outputs}</div><div className="text-[10px] text-slate-400">Signed outputs</div></div>
              <div><div className="text-lg font-bold text-slate-900">{d?.management_report?.consolidated_cost_range}</div><div className="text-[10px] text-slate-400">Cost range</div></div>
            </div>
            {d?.management_report?.options?.map((opt) => (
              <div key={opt.option_id} className={`bg-white border rounded-lg p-4 ${opt.recommended ? 'border-[#1e3a5f] ring-1 ring-[#1e3a5f]/20' : 'border-slate-200'}`}>
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-2">
                    <div className={`w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold ${opt.recommended ? 'bg-[#1e3a5f] text-white' : 'bg-slate-100 text-slate-600'}`}>
                      {opt.option_letter}
                    </div>
                    <div>
                      <div className="text-sm font-semibold text-slate-900">{opt.option_label}</div>
                      {opt.recommended && <Badge className="bg-[#1e3a5f]/10 text-[#1e3a5f] text-[10px]">Recommended</Badge>}
                    </div>
                  </div>
                  <div className="text-lg font-bold text-slate-900">{opt.direct_cost_label}</div>
                </div>
                <div className="text-xs text-slate-600 mb-3">{opt.description}</div>
                <div className="grid grid-cols-2 gap-2 text-xs">
                  <div className="flex items-start gap-1"><Users className="w-3 h-3 text-slate-400 mt-0.5 shrink-0" /><div><span className="text-[10px] text-slate-400">Staffing: </span>{opt.staffing_implication}</div></div>
                  <div className="flex items-start gap-1"><BarChart3 className="w-3 h-3 text-green-500 mt-0.5 shrink-0" /><div><span className="text-[10px] text-slate-400">Benefit: </span>{opt.projected_benefit}</div></div>
                  <div className="flex items-start gap-1"><AlertTriangle className="w-3 h-3 text-amber-500 mt-0.5 shrink-0" /><div><span className="text-[10px] text-slate-400">Risk avoided: </span>{opt.avoided_risk}</div></div>
                  <div className="flex items-start gap-1"><UserCheck className="w-3 h-3 text-[#1e3a5f] mt-0.5 shrink-0" /><div><span className="text-[10px] text-slate-400">Approval: </span>{opt.approval_actor}</div></div>
                </div>
              </div>
            ))}
            <div className="bg-slate-50 border border-slate-200 rounded-lg p-3 text-xs text-slate-600">
              {d?.management_report?.recommendation_summary}
            </div>
          </div>
        );

      case 'evidence':
        return (
          <div className="space-y-3">
            <div className="bg-white border border-slate-200 rounded-lg p-3 grid grid-cols-4 gap-2 text-center">
              <div><div className="text-xl font-bold text-[#1e3a5f]">{d?.evidence_pack?.total_triggers}</div><div className="text-[10px] text-slate-400">Triggers</div></div>
              <div><div className="text-xl font-bold text-[#1e3a5f]">{d?.evidence_pack?.total_assessments}</div><div className="text-[10px] text-slate-400">Assessments</div></div>
              <div><div className="text-xl font-bold text-[#1e3a5f]">{d?.evidence_pack?.total_handoffs}</div><div className="text-[10px] text-slate-400">Handoffs</div></div>
              <div><div className="text-xl font-bold text-[#1e3a5f]">{d?.evidence_pack?.management_options}</div><div className="text-[10px] text-slate-400">Options</div></div>
            </div>
            <div className="space-y-1.5 max-h-72 overflow-y-auto">
              {d?.evidence_pack?.entries?.map((e) => (
                <div key={e.entry_id} className="bg-white border border-slate-200 rounded-lg p-2.5">
                  <div className="flex items-center gap-2 mb-0.5">
                    <Badge variant="outline" className="text-[9px] border-slate-300 text-slate-500">{e.stage}</Badge>
                    <span className="text-xs font-medium text-slate-900">{e.action}</span>
                  </div>
                  <div className="text-[10px] text-slate-500">{e.actor} | {e.detail?.slice(0, 80)}{e.detail?.length > 80 ? '...' : ''}</div>
                  <div className="flex items-center justify-between mt-1 text-[10px]">
                    <span className="text-slate-400">{e.authority_basis?.slice(0, 50)}</span>
                    <code className="text-[9px] text-[#1e3a5f]/50">{e.receipt_hash}</code>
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
              <div className="flex items-center justify-center gap-4 mb-6">
                <div className="text-center"><div className="w-11 h-11 rounded-xl bg-[#1e3a5f]/10 flex items-center justify-center mx-auto mb-1"><Wallet className="w-5 h-5 text-[#1e3a5f]" /></div><div className="text-[10px] font-semibold">Trigger</div></div>
                <ArrowRight className="w-3.5 h-3.5 text-slate-300 mt-[-8px]" />
                <div className="text-center"><div className="w-11 h-11 rounded-xl bg-[#1e3a5f]/10 flex items-center justify-center mx-auto mb-1"><ClipboardCheck className="w-5 h-5 text-[#1e3a5f]" /></div><div className="text-[10px] font-semibold">Assess</div></div>
                <ArrowRight className="w-3.5 h-3.5 text-slate-300 mt-[-8px]" />
                <div className="text-center"><div className="w-11 h-11 rounded-xl bg-[#1e3a5f]/10 flex items-center justify-center mx-auto mb-1"><Lock className="w-5 h-5 text-[#1e3a5f]" /></div><div className="text-[10px] font-semibold">Handoff</div></div>
                <ArrowRight className="w-3.5 h-3.5 text-slate-300 mt-[-8px]" />
                <div className="text-center"><div className="w-11 h-11 rounded-xl bg-violet-50 flex items-center justify-center mx-auto mb-1"><DollarSign className="w-5 h-5 text-violet-600" /></div><div className="text-[10px] font-semibold">Decide</div></div>
                <ArrowRight className="w-3.5 h-3.5 text-slate-300 mt-[-8px]" />
                <div className="text-center"><div className="w-11 h-11 rounded-xl bg-[#1e3a5f]/10 flex items-center justify-center mx-auto mb-1"><FileCheck className="w-5 h-5 text-[#1e3a5f]" /></div><div className="text-[10px] font-semibold">Evidence</div></div>
              </div>
              <p className="text-sm text-slate-500 mb-4">Wallets do more than gate access. They participate in accountable coordination under CAR.</p>
              <div className="flex gap-3 justify-center">
                <Link to="/tour" className="px-4 py-2 bg-white border border-slate-200 text-slate-600 text-xs font-semibold rounded-lg" data-testid="adv-basic-tour-btn">Basic walkthrough</Link>
                <Link to="/scenario" className="px-4 py-2 bg-[#1e3a5f] text-white text-xs font-semibold rounded-lg" data-testid="adv-sandbox-btn">Explore sandbox</Link>
                <Link to="/" className="px-4 py-2 border border-slate-200 text-slate-600 text-xs font-semibold rounded-lg">Overview</Link>
              </div>
            </div>
          </div>
        );

      default: return null;
    }
  };

  return (
    <div className="min-h-screen bg-[#f8f9fb] flex flex-col" data-testid="advanced-tour">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 shrink-0">
        <div className="max-w-6xl mx-auto px-6 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Link to="/" className="text-slate-400 hover:text-slate-600" data-testid="adv-back-btn"><ArrowLeft className="w-4 h-4" /></Link>
            <span className="text-sm font-semibold text-slate-900">Advanced: Role Action under CAR</span>
            <span className="text-xs text-slate-400">Step {step + 1} of {STEPS.length}</span>
          </div>
          <div className="flex items-center gap-2">
            <button onClick={() => setAutoPlay(!autoPlay)} className={`flex items-center gap-1.5 px-3 py-1.5 rounded text-xs font-medium transition-colors ${autoPlay ? 'bg-[#1e3a5f] text-white' : 'bg-white border border-slate-200 text-slate-600 hover:bg-slate-50'}`} data-testid="adv-autoplay-btn">
              {autoPlay ? <Pause className="w-3 h-3" /> : <Play className="w-3 h-3" />}
              {autoPlay ? 'Pause' : 'Auto-play'}
            </button>
            <Link to="/scenario" className="text-xs text-[#1e3a5f] hover:underline">Skip to sandbox</Link>
          </div>
        </div>
        <div className="h-1 bg-slate-100"><div className="h-full bg-[#1e3a5f] transition-all duration-500" style={{ width: `${progress}%` }} /></div>
      </header>

      {/* Step dots */}
      <div className="bg-white border-b border-slate-100 py-2">
        <div className="max-w-6xl mx-auto px-6 flex items-center gap-1 justify-center">
          {STEPS.map((s, i) => (
            <button key={s.id} onClick={() => goTo(i)} className={`h-2 rounded-full transition-all ${i === step ? 'bg-[#1e3a5f] w-6' : i < step ? 'bg-[#1e3a5f]/40 w-2' : 'bg-slate-200 w-2'}`} data-testid={`adv-dot-${i}`} />
          ))}
        </div>
      </div>

      {/* Content */}
      <div className="flex-1 flex">
        <div className="max-w-6xl mx-auto px-6 py-6 flex-1 flex gap-6 w-full">
          <div className="w-80 shrink-0 flex flex-col">
            <div className="bg-white border border-slate-200 rounded-lg p-5 flex-1 flex flex-col">
              <div className="flex items-center gap-2 mb-3">{layerBadge(current.layer)}</div>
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
                <button onClick={goPrev} disabled={step === 0} className="flex items-center gap-1 px-3 py-1.5 rounded text-xs font-medium text-slate-600 hover:bg-slate-50 disabled:opacity-30 disabled:cursor-not-allowed" data-testid="adv-prev-btn"><ChevronLeft className="w-3.5 h-3.5" /> Back</button>
                <button onClick={goNext} disabled={step === STEPS.length - 1} className="flex items-center gap-1 px-4 py-1.5 rounded text-xs font-medium bg-[#1e3a5f] text-white hover:bg-[#2d5a8e] disabled:opacity-30 disabled:cursor-not-allowed" data-testid="adv-next-btn">Next <ChevronRightIcon className="w-3.5 h-3.5" /></button>
              </div>
            </div>
          </div>
          <div className="flex-1 bg-white border border-slate-200 rounded-lg p-5 overflow-y-auto">{renderContent()}</div>
        </div>
      </div>
    </div>
  );
};

export default AdvancedTour;
