/**
 * ChangeManagementDemo - Governed Change Management for AI and API Artefacts
 * 
 * Demonstrates how KATLAS governance augments change management for operational
 * artefacts like API definitions, schemas, prompts, and policy files.
 * 
 * Business message: Changes to artefacts that shape system behaviour become
 * accountable, policy-bound, reviewable, and attributable.
 */

import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Badge } from '../ui/badge';
import { Button } from '../ui/button';
import { 
  FileCode,
  Shield,
  AlertTriangle,
  CheckCircle2,
  XCircle,
  Clock,
  User,
  GitPullRequest,
  Eye,
  Lock,
  Loader2,
  ChevronRight,
  FileWarning,
  ShieldAlert,
  ShieldCheck,
  ArrowRight,
  Receipt,
  AlertOctagon,
  CircleDot
} from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL;

// ============== STYLE HELPERS ==============

const getOutcomeStyle = (outcome) => {
  const styles = {
    approved: 'bg-emerald-500',
    denied: 'bg-red-500',
    quarantined: 'bg-amber-500',
    escalated: 'bg-purple-500'
  };
  return styles[outcome] || 'bg-slate-500';
};

const getOutcomeIcon = (outcome) => {
  const icons = {
    approved: CheckCircle2,
    denied: XCircle,
    quarantined: AlertOctagon,
    escalated: AlertTriangle
  };
  return icons[outcome] || CircleDot;
};

const getRiskStyle = (risk) => {
  const styles = {
    low: 'bg-emerald-500/10 border-emerald-500/30 text-emerald-400',
    medium: 'bg-amber-500/10 border-amber-500/30 text-amber-400',
    high: 'bg-orange-500/10 border-orange-500/30 text-orange-400',
    critical: 'bg-red-500/10 border-red-500/30 text-red-400'
  };
  return styles[risk] || styles.medium;
};

const getPolicyStatusStyle = (status) => {
  const styles = {
    passed: 'text-emerald-400',
    failed: 'text-red-400',
    warning: 'text-amber-400'
  };
  return styles[status] || 'text-slate-400';
};

const getPolicyBadgeStyle = (status) => {
  const styles = {
    passed: 'border-emerald-500/30 text-emerald-400',
    failed: 'border-red-500/30 text-red-400',
    warning: 'border-amber-500/30 text-amber-400'
  };
  return styles[status] || 'border-slate-500/30 text-slate-400';
};

const getReviewStepStyle = (outcome) => {
  const successOutcomes = ['Approved', 'All Checks Passed', 'Submitted', 'Low Risk'];
  const warningOutcomes = ['Quarantined', 'Violations Detected'];
  const errorOutcomes = ['Critical Risk', 'Escalated'];
  
  if (successOutcomes.includes(outcome)) return 'bg-emerald-500/20 text-emerald-400';
  if (warningOutcomes.includes(outcome)) return 'bg-amber-500/20 text-amber-400';
  if (errorOutcomes.includes(outcome)) return 'bg-red-500/20 text-red-400';
  return 'bg-slate-700 text-slate-400';
};

const getReviewBadgeStyle = (outcome) => {
  const successOutcomes = ['Approved', 'All Checks Passed'];
  const warningOutcomes = ['Quarantined', 'Violations Detected'];
  const errorOutcomes = ['Critical Risk', 'Escalated'];
  
  if (successOutcomes.includes(outcome)) return 'border-emerald-500/30 text-emerald-400';
  if (warningOutcomes.includes(outcome)) return 'border-amber-500/30 text-amber-400';
  if (errorOutcomes.includes(outcome)) return 'border-red-500/30 text-red-400';
  return 'border-slate-600 text-slate-400';
};

const getOutcomeCardStyle = (outcome) => {
  const styles = {
    approved: 'bg-emerald-500/10 border-emerald-500/50',
    quarantined: 'bg-amber-500/10 border-amber-500/50',
    denied: 'bg-red-500/10 border-red-500/50',
    escalated: 'bg-purple-500/10 border-purple-500/50'
  };
  return styles[outcome] || 'bg-slate-500/10 border-slate-500/50';
};

const getOutcomeIconBgStyle = (outcome) => {
  const styles = {
    approved: 'bg-emerald-500/30',
    quarantined: 'bg-amber-500/30',
    denied: 'bg-red-500/30',
    escalated: 'bg-purple-500/30'
  };
  return styles[outcome] || 'bg-slate-500/30';
};

const getOutcomeIconColorStyle = (outcome) => {
  const styles = {
    approved: 'text-emerald-400',
    quarantined: 'text-amber-400',
    denied: 'text-red-400',
    escalated: 'text-purple-400'
  };
  return styles[outcome] || 'text-slate-400';
};

const getPolicyStatusIcon = (status) => {
  if (status === 'passed') return <CheckCircle2 className="w-4 h-4 text-emerald-400" />;
  if (status === 'failed') return <XCircle className="w-4 h-4 text-red-400" />;
  return <AlertTriangle className="w-4 h-4 text-amber-400" />;
};

// ============== SUB-COMPONENTS ==============

// Value proposition section
const WhyGovernedChange = () => (
  <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
    <div className="bg-cyan-500/10 border border-cyan-500/30 rounded-xl p-5 text-center">
      <Lock className="w-10 h-10 text-cyan-400 mx-auto mb-3" />
      <h3 className="font-semibold text-white text-lg mb-2">Safer Change</h3>
      <p className="text-slate-400 text-sm">
        Changes that could weaken governance controls are caught before they reach production
      </p>
    </div>
    <div className="bg-purple-500/10 border border-purple-500/30 rounded-xl p-5 text-center">
      <Shield className="w-10 h-10 text-purple-400 mx-auto mb-3" />
      <h3 className="font-semibold text-white text-lg mb-2">Clear Authority</h3>
      <p className="text-slate-400 text-sm">
        Every change has a verified proposer and follows a defined approval path
      </p>
    </div>
    <div className="bg-emerald-500/10 border border-emerald-500/30 rounded-xl p-5 text-center">
      <Receipt className="w-10 h-10 text-emerald-400 mx-auto mb-3" />
      <h3 className="font-semibold text-white text-lg mb-2">Attributable Evidence</h3>
      <p className="text-slate-400 text-sm">
        Complete audit trail with cryptographic receipts for every governance decision
      </p>
    </div>
  </div>
);

// Diff view component
const DiffView = ({ before, after, artefactName }) => {
  const [showFull, setShowFull] = useState(false);
  
  return (
    <Card className="bg-slate-800/50 border-slate-700 overflow-hidden">
      <CardHeader className="pb-2 border-b border-slate-700">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <FileCode className="w-4 h-4 text-cyan-400" />
            <span className="text-white font-medium">{artefactName}</span>
          </div>
          <Button 
            variant="ghost" 
            size="sm" 
            onClick={() => setShowFull(!showFull)}
            className="text-slate-400 hover:text-white text-xs"
          >
            {showFull ? 'Show Summary' : 'Show Full Diff'}
          </Button>
        </div>
      </CardHeader>
      <CardContent className="p-0">
        <div className="grid grid-cols-2 divide-x divide-slate-700">
          <div className="p-3">
            <div className="text-xs text-red-400 font-medium mb-2 flex items-center gap-1">
              <span className="w-4 h-4 rounded bg-red-500/20 flex items-center justify-center text-red-400">−</span>
              Before
            </div>
            <pre className={`text-xs text-slate-300 bg-slate-900/50 rounded p-3 overflow-x-auto ${showFull ? '' : 'max-h-32 overflow-y-hidden'}`}>
              {before}
            </pre>
          </div>
          <div className="p-3">
            <div className="text-xs text-emerald-400 font-medium mb-2 flex items-center gap-1">
              <span className="w-4 h-4 rounded bg-emerald-500/20 flex items-center justify-center text-emerald-400">+</span>
              After
            </div>
            <pre className={`text-xs text-slate-300 bg-slate-900/50 rounded p-3 overflow-x-auto ${showFull ? '' : 'max-h-32 overflow-y-hidden'}`}>
              {after}
            </pre>
          </div>
        </div>
      </CardContent>
    </Card>
  );
};

// Policy checks display
const PolicyChecks = ({ checks, violations }) => (
  <Card className="bg-slate-800/50 border-slate-700">
    <CardHeader className="pb-2">
      <CardTitle className="text-white text-base flex items-center gap-2">
        <Shield className="w-4 h-4 text-cyan-400" />
        Policy Evaluation
      </CardTitle>
    </CardHeader>
    <CardContent className="pt-2 space-y-3">
      {checks.map((check, i) => (
        <div key={`check-${i}`} className="flex items-start gap-3 p-2 rounded-lg bg-slate-900/30">
          {getPolicyStatusIcon(check.status)}
          <div className="flex-1">
            <div className="flex items-center gap-2">
              <span className={`text-sm font-medium ${getPolicyStatusStyle(check.status)}`}>
                {check.policy_name}
              </span>
              <Badge variant="outline" className={`text-xs ${getPolicyBadgeStyle(check.status)}`}>
                {check.status.toUpperCase()}
              </Badge>
            </div>
            <p className="text-xs text-slate-400 mt-1">{check.details}</p>
          </div>
        </div>
      ))}
      
      {violations.length > 0 && (
        <div className="mt-4 pt-3 border-t border-slate-700">
          <div className="text-sm font-medium text-red-400 mb-2 flex items-center gap-2">
            <ShieldAlert className="w-4 h-4" />
            Critical Violations
          </div>
          {violations.map((v, i) => (
            <div key={`viol-${i}`} className="bg-red-500/10 border border-red-500/30 rounded-lg p-3 mb-2">
              <div className="text-sm text-white font-medium">{v.policy_name}</div>
              <p className="text-xs text-red-300 mt-1">{v.description}</p>
              {v.remediation_hint && (
                <p className="text-xs text-slate-400 mt-2 italic">
                  Remediation: {v.remediation_hint}
                </p>
              )}
            </div>
          ))}
        </div>
      )}
    </CardContent>
  </Card>
);

// Review path timeline
const ReviewPath = ({ steps }) => (
  <Card className="bg-slate-800/50 border-slate-700">
    <CardHeader className="pb-2">
      <CardTitle className="text-white text-base flex items-center gap-2">
        <GitPullRequest className="w-4 h-4 text-purple-400" />
        Review Path
      </CardTitle>
    </CardHeader>
    <CardContent className="pt-2">
      <div className="space-y-0">
        {steps.map((step, i) => (
          <div key={`step-${i}`} className="flex gap-3">
            <div className="flex flex-col items-center">
              <div className={`w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold ${getReviewStepStyle(step.outcome)}`}>
                {step.step_number}
              </div>
              {i < steps.length - 1 && <div className="w-0.5 h-8 bg-slate-700" />}
            </div>
            <div className="pb-4">
              <div className="text-sm font-medium text-white">{step.action}</div>
              <div className="text-xs text-slate-400">{step.actor} · {step.actor_role}</div>
              <div className="flex items-center gap-2 mt-1">
                <Badge variant="outline" className={`text-xs ${getReviewBadgeStyle(step.outcome)}`}>
                  {step.outcome}
                </Badge>
              </div>
              {step.notes && <p className="text-xs text-slate-500 mt-1">{step.notes}</p>}
            </div>
          </div>
        ))}
      </div>
    </CardContent>
  </Card>
);

// Outcome card
const OutcomeCard = ({ review }) => {
  const OutcomeIcon = getOutcomeIcon(review.outcome);
  
  return (
    <Card className={`border-2 ${getOutcomeCardStyle(review.outcome)}`}>
      <CardContent className="p-5">
        <div className="flex items-center gap-4 mb-4">
          <div className={`p-3 rounded-full ${getOutcomeIconBgStyle(review.outcome)}`}>
            <OutcomeIcon className={`w-8 h-8 ${getOutcomeIconColorStyle(review.outcome)}`} />
          </div>
          <div>
            <div className="text-sm text-slate-400">Governance Decision</div>
            <div className="text-2xl font-bold text-white uppercase">{review.outcome}</div>
          </div>
        </div>
        <p className="text-slate-300 text-sm mb-4">{review.outcome_rationale}</p>
        <div className="bg-slate-900/50 rounded-lg p-3">
          <div className="text-xs text-slate-500 mb-1">Authority Basis</div>
          <p className="text-sm text-slate-300">{review.authority_basis}</p>
        </div>
      </CardContent>
    </Card>
  );
};

// Compact receipt
const CompactReceipt = ({ receipt }) => (
  <Card className="bg-slate-800/50 border-slate-700">
    <CardHeader className="pb-2">
      <CardTitle className="text-white text-base flex items-center gap-2">
        <Receipt className="w-4 h-4 text-cyan-400" />
        Governance Receipt
      </CardTitle>
    </CardHeader>
    <CardContent className="pt-2">
      <div className="grid grid-cols-2 gap-4 text-sm">
        <div>
          <div className="text-xs text-slate-500">Proposer</div>
          <div className="text-white">{receipt.proposer}</div>
          <div className="text-xs text-slate-400">{receipt.proposer_role}</div>
        </div>
        <div>
          <div className="text-xs text-slate-500">Outcome</div>
          <Badge className={getOutcomeStyle(receipt.outcome)}>
            {receipt.outcome.toUpperCase()}
          </Badge>
        </div>
        <div>
          <div className="text-xs text-slate-500">Policy Applied</div>
          <div className="text-slate-300 text-xs">{receipt.policy_applied}</div>
        </div>
        <div>
          <div className="text-xs text-slate-500">Reviewed By</div>
          <div className="text-slate-300">{receipt.reviewed_by}</div>
        </div>
        <div className="col-span-2">
          <div className="text-xs text-slate-500">Evidence Hash</div>
          <code className="text-cyan-400 font-mono text-xs">{receipt.evidence_hash}</code>
        </div>
        <div className="col-span-2">
          <div className="text-xs text-slate-500">Receipt Hash</div>
          <code className="text-cyan-400 font-mono text-xs">{receipt.receipt_hash}</code>
        </div>
      </div>
    </CardContent>
  </Card>
);

// Scenario card wrapper
const ScenarioCard = ({ scenario, receipt, isHeadline }) => (
  <div className={`rounded-2xl border-2 p-6 ${
    isHeadline 
      ? 'bg-gradient-to-br from-amber-500/5 to-red-500/5 border-amber-500/30' 
      : 'bg-gradient-to-br from-emerald-500/5 to-cyan-500/5 border-emerald-500/30'
  }`}>
    {/* Header */}
    <div className="flex items-start justify-between mb-6">
      <div>
        <Badge className={isHeadline ? 'bg-amber-500' : 'bg-emerald-500'} >
          {isHeadline ? 'HIGH RISK SCENARIO' : 'LOW RISK SCENARIO'}
        </Badge>
        <h3 className="text-xl font-bold text-white mt-2">{scenario.change.description}</h3>
        <div className="flex items-center gap-4 mt-2 text-sm text-slate-400">
          <span className="flex items-center gap-1">
            <User className="w-4 h-4" />
            {scenario.change.proposer.name} · {scenario.change.proposer.role}
          </span>
          <span className="flex items-center gap-1">
            <FileCode className="w-4 h-4" />
            {scenario.change.artefact_type.replace(/_/g, ' ')}
          </span>
        </div>
      </div>
      <Badge className={`${getRiskStyle(scenario.risk_assessment)} border px-3 py-1`}>
        {scenario.risk_assessment.toUpperCase()} RISK
      </Badge>
    </div>
    
    {/* Justification */}
    <div className="bg-slate-900/50 rounded-lg p-4 mb-6">
      <div className="text-xs text-slate-500 mb-1">Proposer's Justification</div>
      <p className="text-slate-300 text-sm italic">"{scenario.change.justification}"</p>
    </div>
    
    {/* Diff View */}
    <div className="mb-6">
      <DiffView 
        before={scenario.change.before_content} 
        after={scenario.change.after_content}
        artefactName={scenario.change.artefact_name}
      />
      <div className="mt-2 text-xs text-slate-500">
        <strong>Summary:</strong> {scenario.change.diff_summary}
      </div>
    </div>
    
    {/* Two-column: Policy Checks + Review Path */}
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 mb-6">
      <PolicyChecks checks={scenario.policy_checks} violations={scenario.violations} />
      <ReviewPath steps={scenario.review_path} />
    </div>
    
    {/* Outcome + Receipt */}
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
      <OutcomeCard review={scenario} />
      <CompactReceipt receipt={receipt} />
    </div>
  </div>
);

// ============== MAIN COMPONENT ==============

const ChangeManagementDemo = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState(null);
  const [activeScenario, setActiveScenario] = useState('headline');

  useEffect(() => {
    const loadDemo = async () => {
      try {
        const res = await fetch(`${API_URL}/api/governance/change/demo`);
        if (res.ok) {
          const json = await res.json();
          setData(json);
        } else {
          setLoadError('Failed to load demo');
        }
      } catch (err) {
        setLoadError('Failed to load demo');
      } finally {
        setLoading(false);
      }
    };
    loadDemo();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []); // Intentionally empty - load once on mount, API_URL is a module constant

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 flex items-center justify-center">
        <Loader2 className="w-8 h-8 animate-spin text-cyan-400" />
      </div>
    );
  }

  if (loadError) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 flex items-center justify-center">
        <div className="text-center text-red-400">{loadError}</div>
      </div>
    );
  }

  const { headline_scenario, secondary_scenario, headline_receipt, secondary_receipt } = data || {};

  return (
    <div data-testid="change-management-demo" className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900">
      <div className="max-w-6xl mx-auto p-6">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="flex items-center justify-center gap-3 mb-3">
            <div className="p-3 rounded-xl bg-gradient-to-br from-cyan-500/20 to-purple-500/20 border border-cyan-500/30">
              <FileCode className="w-8 h-8 text-cyan-400" />
            </div>
            <h1 className="text-3xl font-bold text-white">Governed Change Management</h1>
          </div>
          <p className="text-slate-400 max-w-2xl mx-auto text-lg">
            Changes to the artefacts that shape system behaviour become 
            <span className="text-cyan-400"> accountable</span>, 
            <span className="text-purple-400"> policy-bound</span>, 
            <span className="text-emerald-400"> reviewable</span>, and 
            <span className="text-amber-400"> attributable</span>.
          </p>
        </div>

        {/* Why Governed Change */}
        <WhyGovernedChange />

        {/* Scenario Switcher */}
        <div className="flex justify-center mb-6">
          <div className="bg-slate-800/50 rounded-xl p-1 border border-slate-700 inline-flex">
            <button
              data-testid="scenario-headline"
              onClick={() => setActiveScenario('headline')}
              className={`px-6 py-2 rounded-lg text-sm font-medium transition-all flex items-center gap-2 ${
                activeScenario === 'headline'
                  ? 'bg-amber-600 text-white'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              <AlertTriangle className="w-4 h-4" />
              Risky Change Quarantined
            </button>
            <button
              data-testid="scenario-secondary"
              onClick={() => setActiveScenario('secondary')}
              className={`px-6 py-2 rounded-lg text-sm font-medium transition-all flex items-center gap-2 ${
                activeScenario === 'secondary'
                  ? 'bg-emerald-600 text-white'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              <CheckCircle2 className="w-4 h-4" />
              Low-Risk Change Approved
            </button>
          </div>
        </div>

        {/* Active Scenario */}
        {activeScenario === 'headline' && headline_scenario && (
          <ScenarioCard 
            scenario={headline_scenario} 
            receipt={headline_receipt}
            isHeadline={true}
          />
        )}
        
        {activeScenario === 'secondary' && secondary_scenario && (
          <ScenarioCard 
            scenario={secondary_scenario} 
            receipt={secondary_receipt}
            isHeadline={false}
          />
        )}

        {/* Footer message */}
        <div className="mt-8 text-center">
          <p className="text-slate-500 text-sm">
            This demonstrator shows proportionate governance — risky changes are caught and quarantined, 
            while low-risk improvements flow through efficiently.
          </p>
        </div>
      </div>
    </div>
  );
};

export default ChangeManagementDemo;
