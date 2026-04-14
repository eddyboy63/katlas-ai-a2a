import React from 'react';
import { Link } from 'react-router-dom';
import {
  Shield,
  Activity,
  ArrowRight,
  Lock,
  FileCheck,
  Users,
  Layers,
  Eye,
  BarChart3,
  Zap,
} from 'lucide-react';

const Landing = () => {
  return (
    <div className="min-h-screen bg-[#f8f9fb]" data-testid="landing-page">
      {/* Header */}
      <header className="border-b border-slate-200 bg-white">
        <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded bg-[#1e3a5f] flex items-center justify-center">
              <Shield className="w-4 h-4 text-white" />
            </div>
            <div>
              <div className="text-sm font-semibold text-[#1e3a5f] tracking-tight">RWI + KATLAS</div>
              <div className="text-[11px] text-slate-400 -mt-0.5">Governed Scenario Planning</div>
            </div>
          </div>
          <Link
            to="/scenario"
            className="text-sm text-[#1e3a5f] hover:text-[#2d5a8e] font-medium flex items-center gap-1"
            data-testid="nav-launch-scenario"
          >
            Launch Demo <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>
      </header>

      {/* Hero */}
      <section className="py-20 bg-white border-b border-slate-200">
        <div className="max-w-3xl mx-auto px-6 text-center">
          <div className="inline-flex items-center gap-2 px-3 py-1.5 bg-[#1e3a5f]/5 border border-[#1e3a5f]/10 rounded-full mb-6">
            <Activity className="w-3.5 h-3.5 text-[#1e3a5f]" />
            <span className="text-[#1e3a5f] text-xs font-medium">Compound Incident Preparedness Sandbox</span>
          </div>
          <h1 className="text-3xl font-bold text-slate-900 mb-4 leading-tight">
            From scenario insight to governed action
          </h1>
          <p className="text-base text-slate-500 leading-relaxed mb-8 max-w-2xl mx-auto">
            See how RWI-style scenario modelling identifies compound stress points,
            and how KATLAS governance ensures that the resulting multi-actor response
            is authorised, bounded, and evidenced at every step.
          </p>
          <div className="flex flex-col items-center gap-3">
            <div className="flex items-center gap-3">
              <Link
                to="/tour"
                className="inline-flex items-center gap-2.5 px-6 py-3 bg-[#1e3a5f] hover:bg-[#2d5a8e] text-white text-sm font-semibold rounded-lg transition-colors"
                data-testid="hero-tour-btn"
              >
                Governed Scenario Planning
                <ArrowRight className="w-4 h-4" />
              </Link>
              <Link
                to="/tour/advanced"
                className="inline-flex items-center gap-2.5 px-6 py-3 bg-white border border-[#1e3a5f]/20 hover:border-[#1e3a5f]/40 text-[#1e3a5f] text-sm font-semibold rounded-lg transition-colors"
                data-testid="hero-advanced-btn"
              >
                Advanced: Role Action under CAR
              </Link>
            </div>
            <Link
              to="/scenario"
              className="text-sm text-slate-400 hover:text-[#1e3a5f] transition-colors"
              data-testid="hero-launch-btn"
            >
              or launch the sandbox directly
            </Link>
          </div>
        </div>
      </section>

      {/* Value distinction */}
      <section className="py-16">
        <div className="max-w-5xl mx-auto px-6">
          <div className="grid md:grid-cols-2 gap-8">
            {/* RWI side */}
            <div className="bg-white border border-slate-200 rounded-lg p-6" data-testid="rwi-value-card">
              <div className="flex items-center gap-2 mb-4">
                <div className="w-8 h-8 rounded bg-amber-50 flex items-center justify-center">
                  <BarChart3 className="w-4 h-4 text-amber-600" />
                </div>
                <h2 className="text-lg font-semibold text-slate-900">RWI Scenario Intelligence</h2>
              </div>
              <p className="text-sm text-slate-500 mb-4">
                Synthetic environment modelling that identifies where compound stressors
                create pressure, which populations are affected, and what interventions
                are needed.
              </p>
              <ul className="space-y-2">
                {[
                  'Compound stressor modelling',
                  'Pressure zone identification',
                  'Vulnerable population mapping',
                  'Compare-run analysis',
                  'Service capacity projection',
                ].map((item) => (
                  <li key={item} className="flex items-center gap-2 text-sm text-slate-600">
                    <Zap className="w-3.5 h-3.5 text-amber-500 shrink-0" />
                    {item}
                  </li>
                ))}
              </ul>
            </div>

            {/* KATLAS side */}
            <div className="bg-white border border-slate-200 rounded-lg p-6" data-testid="katlas-value-card">
              <div className="flex items-center gap-2 mb-4">
                <div className="w-8 h-8 rounded bg-[#1e3a5f]/5 flex items-center justify-center">
                  <Shield className="w-4 h-4 text-[#1e3a5f]" />
                </div>
                <h2 className="text-lg font-semibold text-slate-900">KATLAS Run-time Governance</h2>
              </div>
              <p className="text-sm text-slate-500 mb-4">
                Governance at the point of action — who may request what, under what authority,
                with what bounded disclosure, and with what accountable evidence trail.
              </p>
              <ul className="space-y-2">
                {[
                  'Authority checks before action',
                  'Role-based bounded disclosure',
                  'Governed multi-actor handoffs',
                  'Attributable receipt generation',
                  'Inspectable evidence packs',
                ].map((item) => (
                  <li key={item} className="flex items-center gap-2 text-sm text-slate-600">
                    <Lock className="w-3.5 h-3.5 text-[#1e3a5f] shrink-0" />
                    {item}
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      </section>

      {/* How it works */}
      <section className="py-16 bg-white border-y border-slate-200">
        <div className="max-w-5xl mx-auto px-6">
          <h2 className="text-lg font-semibold text-slate-900 mb-2 text-center">Demo walkthrough</h2>
          <p className="text-sm text-slate-500 mb-10 text-center">Five stages from scenario insight to evidence pack</p>
          <div className="grid grid-cols-5 gap-4" data-testid="stage-overview">
            {[
              { num: '1', label: 'Scenario Launcher', desc: 'Select compound stressor scenario', icon: Layers },
              { num: '2', label: 'Scenario Insight', desc: 'Pressure zones and service gaps', icon: BarChart3 },
              { num: '3', label: 'Governance Gate', desc: 'KATLAS authority and disclosure checks', icon: Shield },
              { num: '4', label: 'Action Flow', desc: 'Role-based views and handoffs', icon: Users },
              { num: '5', label: 'Evidence Pack', desc: 'Attributable receipt history', icon: FileCheck },
            ].map((stage) => (
              <div key={stage.num} className="text-center">
                <div className="w-10 h-10 rounded-full bg-[#1e3a5f]/5 border border-[#1e3a5f]/10 flex items-center justify-center mx-auto mb-2">
                  <stage.icon className="w-4 h-4 text-[#1e3a5f]" />
                </div>
                <div className="text-xs font-semibold text-slate-900 mb-0.5">{stage.label}</div>
                <div className="text-[11px] text-slate-400 leading-tight">{stage.desc}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CAR Principles */}
      <section className="py-16">
        <div className="max-w-5xl mx-auto px-6">
          <h2 className="text-lg font-semibold text-slate-900 mb-8 text-center">Governance principles</h2>
          <div className="grid md:grid-cols-3 gap-6">
            <div className="text-center">
              <div className="w-10 h-10 rounded-full bg-slate-100 flex items-center justify-center mx-auto mb-3">
                <Lock className="w-4 h-4 text-slate-600" />
              </div>
              <div className="text-sm font-semibold text-slate-900 mb-1">Custody</div>
              <div className="text-xs text-slate-500 leading-relaxed">
                Data stays with the responsible custodian unless governed disclosure is necessary and bounded
              </div>
            </div>
            <div className="text-center">
              <div className="w-10 h-10 rounded-full bg-slate-100 flex items-center justify-center mx-auto mb-3">
                <Eye className="w-4 h-4 text-slate-600" />
              </div>
              <div className="text-sm font-semibold text-slate-900 mb-1">Authority</div>
              <div className="text-xs text-slate-500 leading-relaxed">
                Every action is checked at run time against role, purpose, statutory basis, and scope constraint
              </div>
            </div>
            <div className="text-center">
              <div className="w-10 h-10 rounded-full bg-slate-100 flex items-center justify-center mx-auto mb-3">
                <FileCheck className="w-4 h-4 text-slate-600" />
              </div>
              <div className="text-sm font-semibold text-slate-900 mb-1">Receipts</div>
              <div className="text-xs text-slate-500 leading-relaxed">
                Every governed step produces an attributable receipt — who acted, what was shared, what was withheld
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-6 border-t border-slate-200 bg-white">
        <div className="max-w-5xl mx-auto px-6 text-center text-xs text-slate-400">
          RWI Scenario Intelligence + KATLAS Governance Substrate
        </div>
      </footer>
    </div>
  );
};

export default Landing;
