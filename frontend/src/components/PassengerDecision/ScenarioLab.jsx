import React, { useState, useEffect, useCallback } from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../ui/card';
import { Button } from '../ui/button';
import { Badge } from '../ui/badge';
import { Label } from '../ui/label';
import { Input } from '../ui/input';
import { 
  Beaker,
  Play,
  CheckCircle2,
  XCircle,
  Shield,
  Settings,
  AlertTriangle,
  Loader2,
  RotateCcw,
  Copy,
  ChevronDown,
  ChevronUp,
  Accessibility,
  Clock,
  Train,
  FileCheck,
  GitCompare,
  FileText
} from 'lucide-react';
import CompareRuns from './CompareRuns';
import ReceiptViewer from './ReceiptViewer';

const API_URL = process.env.REACT_APP_BACKEND_URL;

// Style helpers for recommendation-based styling
const getRecommendationCardStyle = (recommendation) => {
  const styles = {
    reroute: 'bg-amber-500/10 border-amber-500/50',
    proceed: 'bg-emerald-500/10 border-emerald-500/50'
  };
  return styles[recommendation] || 'bg-red-500/10 border-red-500/50';
};

const getRecommendationBgStyle = (recommendation) => {
  const styles = {
    reroute: 'bg-amber-500/20',
    proceed: 'bg-emerald-500/20'
  };
  return styles[recommendation] || 'bg-red-500/20';
};

const getRecommendationTextStyle = (recommendation) => {
  const styles = {
    reroute: 'text-amber-400',
    proceed: 'text-emerald-400'
  };
  return styles[recommendation] || 'text-red-400';
};

const getConfidenceStyle = (level) => {
  const styles = {
    high: 'bg-emerald-500',
    medium: 'bg-amber-500'
  };
  return styles[level] || 'bg-red-500';
};

const getRiskStyle = (risk) => {
  return risk === 'HIGH' ? 'bg-red-500' : risk === 'LOW' ? 'bg-emerald-500' : 'bg-amber-500';
};

// Toggle Switch component
const Toggle = ({ checked, onChange, label }) => (
  <label className="flex items-center gap-2 cursor-pointer">
    <div className={`relative w-10 h-5 rounded-full transition-colors ${checked ? 'bg-cyan-600' : 'bg-slate-700'}`}>
      <div className={`absolute top-0.5 left-0.5 w-4 h-4 rounded-full bg-white transition-transform ${checked ? 'translate-x-5' : ''}`} />
    </div>
    <span className="text-sm text-slate-300">{label}</span>
  </label>
);

// Select component
const Select = ({ value, onChange, options, label }) => (
  <div>
    {label && <Label className="text-slate-400 text-xs mb-1 block">{label}</Label>}
    <select
      value={value}
      onChange={(e) => onChange(e.target.value)}
      className="w-full h-9 rounded-md bg-slate-800 border border-slate-600 text-white text-sm px-3"
    >
      {options.map(opt => (
        <option key={opt.value} value={opt.value}>{opt.label}</option>
      ))}
    </select>
  </div>
);

// Multi-select for disruption types
const MultiSelect = ({ values, onChange, options, label }) => (
  <div>
    {label && <Label className="text-slate-400 text-xs mb-1 block">{label}</Label>}
    <div className="flex flex-wrap gap-2">
      {options.map(opt => {
        const isSelected = values.includes(opt.value);
        return (
          <button
            key={opt.value}
            onClick={() => {
              if (isSelected) {
                onChange(values.filter(v => v !== opt.value));
              } else {
                onChange([...values, opt.value]);
              }
            }}
            className={`px-3 py-1 rounded-full text-xs font-medium transition-colors ${
              isSelected 
                ? 'bg-cyan-600 text-white' 
                : 'bg-slate-700 text-slate-300 hover:bg-slate-600'
            }`}
          >
            {opt.label}
          </button>
        );
      })}
    </div>
  </div>
);

const ScenarioLab = () => {
  const [activeSubTab, setActiveSubTab] = useState('run'); // 'run' or 'compare'
  const [parameters, setParameters] = useState(null);
  const [presets, setPresets] = useState(null);
  const [config, setConfig] = useState({
    passenger_name: "Test Passenger",
    mobility_requirement: "reduced_mobility",
    requires_lift_access: true,
    requires_staff_assistance: true,
    appointment_time: "14:30",
    appointment_urgency: "critical",
    disruption_types: ["service_delay", "lift_outage"],
    disruption_severity: "medium",
    include_verified_operator: true,
    include_verified_network: true,
    include_station_staff: true,
    include_unverified_source: true,
    unverified_advisory_type: "proceed_unsafe",
    test_run_id: ""
  });
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [showAdvanced, setShowAdvanced] = useState(false);
  
  // Load parameters and presets
  useEffect(() => {
    const loadData = async () => {
      try {
        const [paramsRes, presetsRes] = await Promise.all([
          fetch(`${API_URL}/api/passenger/lab/parameters`),
          fetch(`${API_URL}/api/passenger/lab/presets`)
        ]);
        const paramsData = await paramsRes.json();
        const presetsData = await presetsRes.json();
        setParameters(paramsData);
        setPresets(presetsData.presets);
      } catch (err) {
        console.error('Failed to load lab data:', err);
      }
    };
    loadData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []); // Intentionally empty - load once on mount
  
  const runScenario = useCallback(async () => {
    setLoading(true);
    setResult(null);
    
    try {
      const response = await fetch(`${API_URL}/api/passenger/lab/run`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(config)
      });
      
      if (!response.ok) throw new Error('Scenario run failed');
      
      const data = await response.json();
      setResult(data);
    } catch (err) {
      console.error('Run failed:', err);
    } finally {
      setLoading(false);
    }
  }, [config]);
  
  const applyPreset = (preset) => {
    setConfig(prev => ({
      ...prev,
      ...preset.config,
      test_run_id: ""
    }));
    setResult(null);
  };
  
  const resetConfig = () => {
    if (parameters?.default_config) {
      setConfig({
        ...parameters.default_config,
        passenger_name: "Test Passenger",
        test_run_id: ""
      });
    }
    setResult(null);
  };
  
  const copyConfig = () => {
    navigator.clipboard.writeText(JSON.stringify(config, null, 2));
  };
  
  if (!parameters) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="w-8 h-8 animate-spin text-cyan-400" />
      </div>
    );
  }
  
  return (
    <div data-testid="scenario-lab" className="space-y-6">
      {/* Sub-tab switcher */}
      <div className="flex gap-2 border-b border-slate-700 pb-3">
        <button
          data-testid="subtab-run"
          onClick={() => setActiveSubTab('run')}
          className={`px-4 py-2 rounded-t-lg text-sm font-medium transition-colors flex items-center gap-2 ${
            activeSubTab === 'run'
              ? 'bg-slate-800 text-white border-b-2 border-cyan-500'
              : 'text-slate-400 hover:text-white'
          }`}
        >
          <Play className="w-4 h-4" />
          Run Scenario
        </button>
        <button
          data-testid="subtab-compare"
          onClick={() => setActiveSubTab('compare')}
          className={`px-4 py-2 rounded-t-lg text-sm font-medium transition-colors flex items-center gap-2 ${
            activeSubTab === 'compare'
              ? 'bg-slate-800 text-white border-b-2 border-cyan-500'
              : 'text-slate-400 hover:text-white'
          }`}
        >
          <GitCompare className="w-4 h-4" />
          Compare Runs
        </button>
        <button
          data-testid="subtab-receipts"
          onClick={() => setActiveSubTab('receipts')}
          className={`px-4 py-2 rounded-t-lg text-sm font-medium transition-colors flex items-center gap-2 ${
            activeSubTab === 'receipts'
              ? 'bg-slate-800 text-white border-b-2 border-cyan-500'
              : 'text-slate-400 hover:text-white'
          }`}
        >
          <FileText className="w-4 h-4" />
          Receipt History
        </button>
      </div>

      {/* Compare Runs Tab */}
      {activeSubTab === 'compare' && <CompareRuns />}

      {/* Receipt History Tab */}
      {activeSubTab === 'receipts' && <ReceiptViewer />}

      {/* Run Scenario Tab */}
      {activeSubTab === 'run' && (
        <>
      {/* Presets */}
      <Card className="bg-slate-800/50 border-slate-700">
        <CardHeader className="pb-3">
          <CardTitle className="text-white text-base flex items-center gap-2">
            <Beaker className="w-4 h-4 text-cyan-400" />
            Quick Presets
          </CardTitle>
        </CardHeader>
        <CardContent className="pt-0">
          <div className="flex flex-wrap gap-2">
            {presets?.map(preset => (
              <Button
                key={preset.id}
                variant="outline"
                size="sm"
                onClick={() => applyPreset(preset)}
                className="border-slate-600 text-slate-300 hover:bg-slate-700 hover:text-white"
              >
                {preset.name}
              </Button>
            ))}
          </div>
        </CardContent>
      </Card>
      
      {/* Configuration Panel */}
      <Card className="bg-slate-800/50 border-slate-700">
        <CardHeader className="pb-3">
          <div className="flex items-center justify-between">
            <CardTitle className="text-white text-base flex items-center gap-2">
              <Settings className="w-4 h-4 text-cyan-400" />
              Scenario Configuration
            </CardTitle>
            <div className="flex gap-2">
              <Button variant="ghost" size="sm" onClick={copyConfig} className="text-slate-400 hover:text-white">
                <Copy className="w-4 h-4" />
              </Button>
              <Button variant="ghost" size="sm" onClick={resetConfig} className="text-slate-400 hover:text-white">
                <RotateCcw className="w-4 h-4" />
              </Button>
            </div>
          </div>
        </CardHeader>
        <CardContent className="pt-0 space-y-4">
          {/* Passenger Configuration */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div>
              <Label className="text-slate-400 text-xs mb-1 block">Passenger Name</Label>
              <Input
                value={config.passenger_name}
                onChange={(e) => setConfig(prev => ({ ...prev, passenger_name: e.target.value }))}
                className="bg-slate-800 border-slate-600 text-white h-9"
              />
            </div>
            <Select
              label="Mobility"
              value={config.mobility_requirement}
              onChange={(v) => setConfig(prev => ({ ...prev, mobility_requirement: v }))}
              options={parameters.mobility_requirements}
            />
            <Select
              label="Appointment Urgency"
              value={config.appointment_urgency}
              onChange={(v) => setConfig(prev => ({ ...prev, appointment_urgency: v }))}
              options={parameters.appointment_urgency}
            />
            <div>
              <Label className="text-slate-400 text-xs mb-1 block">Appointment Time</Label>
              <Input
                type="time"
                value={config.appointment_time}
                onChange={(e) => setConfig(prev => ({ ...prev, appointment_time: e.target.value }))}
                className="bg-slate-800 border-slate-600 text-white h-9"
              />
            </div>
          </div>
          
          {/* Accessibility Toggles */}
          <div className="flex gap-6">
            <Toggle
              checked={config.requires_lift_access}
              onChange={(c) => setConfig(prev => ({ ...prev, requires_lift_access: !prev.requires_lift_access }))}
              label="Requires Lift Access"
            />
            <Toggle
              checked={config.requires_staff_assistance}
              onChange={(c) => setConfig(prev => ({ ...prev, requires_staff_assistance: !prev.requires_staff_assistance }))}
              label="Requires Staff Assistance"
            />
          </div>
          
          {/* Disruption Configuration */}
          <div className="border-t border-slate-700 pt-4">
            <MultiSelect
              label="Disruption Types"
              values={config.disruption_types}
              onChange={(v) => setConfig(prev => ({ ...prev, disruption_types: v }))}
              options={parameters.disruption_types}
            />
            <div className="mt-3">
              <Select
                label="Disruption Severity"
                value={config.disruption_severity}
                onChange={(v) => setConfig(prev => ({ ...prev, disruption_severity: v }))}
                options={parameters.disruption_severity}
              />
            </div>
          </div>
          
          {/* Advisory Sources - Collapsible */}
          <div className="border-t border-slate-700 pt-4">
            <button
              onClick={() => setShowAdvanced(!showAdvanced)}
              className="flex items-center gap-2 text-sm text-slate-400 hover:text-white"
            >
              {showAdvanced ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
              Advisory Source Configuration
            </button>
            
            {showAdvanced && (
              <div className="mt-3 space-y-3 pl-4 border-l-2 border-slate-700">
                <div className="flex flex-wrap gap-4">
                  <Toggle
                    checked={config.include_verified_operator}
                    onChange={() => setConfig(prev => ({ ...prev, include_verified_operator: !prev.include_verified_operator }))}
                    label="Verified Operator"
                  />
                  <Toggle
                    checked={config.include_verified_network}
                    onChange={() => setConfig(prev => ({ ...prev, include_verified_network: !prev.include_verified_network }))}
                    label="Verified Network"
                  />
                  <Toggle
                    checked={config.include_station_staff}
                    onChange={() => setConfig(prev => ({ ...prev, include_station_staff: !prev.include_station_staff }))}
                    label="Station Staff"
                  />
                </div>
                
                <div className="flex items-end gap-4">
                  <Toggle
                    checked={config.include_unverified_source}
                    onChange={() => setConfig(prev => ({ ...prev, include_unverified_source: !prev.include_unverified_source }))}
                    label="Include Unverified Source"
                  />
                  {config.include_unverified_source && (
                    <div className="flex-1 max-w-xs">
                      <Select
                        label="Unverified Advisory Type"
                        value={config.unverified_advisory_type}
                        onChange={(v) => setConfig(prev => ({ ...prev, unverified_advisory_type: v }))}
                        options={parameters.unverified_advisory_types}
                      />
                    </div>
                  )}
                </div>
                
                <div className="max-w-xs">
                  <Label className="text-slate-400 text-xs mb-1 block">Test Run ID (optional)</Label>
                  <Input
                    value={config.test_run_id}
                    onChange={(e) => setConfig(prev => ({ ...prev, test_run_id: e.target.value }))}
                    placeholder="e.g., PARTNER-TEST-001"
                    className="bg-slate-800 border-slate-600 text-white h-9"
                  />
                </div>
              </div>
            )}
          </div>
          
          {/* Run Button */}
          <Button
            onClick={runScenario}
            disabled={loading}
            className="w-full bg-cyan-600 hover:bg-cyan-700"
          >
            {loading ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin mr-2" />
                Running Scenario...
              </>
            ) : (
              <>
                <Play className="w-4 h-4 mr-2" />
                Run Scenario
              </>
            )}
          </Button>
        </CardContent>
      </Card>
      
      {/* Results */}
      {result && (
        <div className="space-y-4">
          {/* Summary Card */}
          <Card className={`border-2 ${getRecommendationCardStyle(result.recommendation)}`}>
            <CardContent className="p-4">
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center gap-3">
                  <div className={`p-2 rounded-full ${getRecommendationBgStyle(result.recommendation)}`}>
                    <Train className={`w-5 h-5 ${getRecommendationTextStyle(result.recommendation)}`} />
                  </div>
                  <div>
                    <div className="text-xs text-slate-400">Recommendation</div>
                    <div className="text-xl font-bold text-white uppercase">{result.recommendation}</div>
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-xs text-slate-400">Confidence</div>
                  <Badge className={getConfidenceStyle(result.confidence_level)}>
                    {result.confidence_level.toUpperCase()}
                  </Badge>
                </div>
              </div>
              <p className="text-slate-300 text-sm">{result.recommendation_rationale}</p>
            </CardContent>
          </Card>
          
          {/* Advisory Processing */}
          <Card className="bg-slate-800/50 border-slate-700">
            <CardHeader className="pb-2">
              <CardTitle className="text-white text-base">Advisory Processing</CardTitle>
            </CardHeader>
            <CardContent className="pt-0">
              <div className="grid grid-cols-3 gap-4 mb-4">
                <div className="text-center p-3 bg-slate-900/50 rounded-lg">
                  <div className="text-2xl font-bold text-white">{result.advisories_received}</div>
                  <div className="text-xs text-slate-400">Received</div>
                </div>
                <div className="text-center p-3 bg-emerald-500/10 rounded-lg border border-emerald-500/30">
                  <div className="text-2xl font-bold text-emerald-400">{result.advisories_accepted}</div>
                  <div className="text-xs text-emerald-400">Accepted</div>
                </div>
                <div className="text-center p-3 bg-red-500/10 rounded-lg border border-red-500/30">
                  <div className="text-2xl font-bold text-red-400">{result.advisories_excluded}</div>
                  <div className="text-xs text-red-400">Excluded</div>
                </div>
              </div>
              
              {result.excluded_details.length > 0 && (
                <div className="space-y-2">
                  <div className="text-sm font-medium text-red-400">Excluded Advisories:</div>
                  {result.excluded_details.map((exc, i) => (
                    <div key={exc.advisory_id} className="bg-red-500/10 border border-red-500/20 rounded-lg p-3">
                      <div className="flex items-center justify-between mb-1">
                        <span className="font-medium text-white text-sm">{exc.source}</span>
                        <Badge className="bg-red-600 text-xs">EXCLUDED</Badge>
                      </div>
                      <p className="text-slate-400 text-xs mb-1">"{exc.content_preview}"</p>
                      <p className="text-red-400 text-xs">{exc.reason}</p>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
          
          {/* Risk & Provenance */}
          <div className="grid grid-cols-2 gap-4">
            <Card className="bg-slate-800/50 border-slate-700">
              <CardHeader className="pb-2">
                <CardTitle className="text-white text-base flex items-center gap-2">
                  <AlertTriangle className="w-4 h-4 text-amber-400" />
                  Risk Assessment
                </CardTitle>
              </CardHeader>
              <CardContent className="pt-0">
                <div className="space-y-2">
                  <div className="flex justify-between items-center">
                    <span className="text-slate-400 text-sm">Original Journey:</span>
                    <Badge className={getRiskStyle(result.risk_original)}>
                      {result.risk_original}
                    </Badge>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-slate-400 text-sm">Recommended:</span>
                    <Badge className={getRiskStyle(result.risk_recommended)}>
                      {result.risk_recommended}
                    </Badge>
                  </div>
                </div>
              </CardContent>
            </Card>
            
            <Card className={`border ${result.katlas_signed ? 'bg-emerald-500/10 border-emerald-500/30' : 'bg-slate-800/50 border-slate-700'}`}>
              <CardHeader className="pb-2">
                <CardTitle className="text-white text-base flex items-center gap-2">
                  <Shield className={`w-4 h-4 ${result.katlas_signed ? 'text-emerald-400' : 'text-slate-400'}`} />
                  Provenance
                </CardTitle>
              </CardHeader>
              <CardContent className="pt-0">
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between items-center">
                    <span className="text-slate-400">Signed:</span>
                    <span className={result.katlas_signed ? 'text-emerald-400' : 'text-slate-500'}>
                      {result.katlas_signed ? 'Yes' : 'No'}
                    </span>
                  </div>
                  {result.receipt_hash && (
                    <div className="flex justify-between items-center">
                      <span className="text-slate-400">Receipt:</span>
                      <code className="text-cyan-400 text-xs">{result.receipt_hash.substring(0, 20)}...</code>
                    </div>
                  )}
                  <div className="flex justify-between items-center">
                    <span className="text-slate-400">Evidence Chain:</span>
                    <span className="text-white">{result.evidence_chain_length} steps</span>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
          
          {/* Test Metadata */}
          <Card className="bg-slate-800/50 border-slate-700">
            <CardHeader className="pb-2">
              <CardTitle className="text-white text-base flex items-center gap-2">
                <FileCheck className="w-4 h-4 text-cyan-400" />
                Test Metadata
              </CardTitle>
            </CardHeader>
            <CardContent className="pt-0">
              <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-sm">
                <div>
                  <div className="text-xs text-slate-500">Test Run ID</div>
                  <code className="text-cyan-400">{result.test_run_id}</code>
                </div>
                <div>
                  <div className="text-xs text-slate-500">Timestamp</div>
                  <span className="text-white">{new Date(result.timestamp).toLocaleString()}</span>
                </div>
                <div>
                  <div className="text-xs text-slate-500">Mobility</div>
                  <span className="text-white">{result.parameters_used.mobility_requirement}</span>
                </div>
                <div>
                  <div className="text-xs text-slate-500">Severity</div>
                  <span className="text-white">{result.parameters_used.disruption_severity}</span>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      )}
        </>
      )}
    </div>
  );
};

export default ScenarioLab;
