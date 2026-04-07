import React, { useState, useCallback } from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../ui/card';
import { Button } from '../ui/button';
import { Badge } from '../ui/badge';
import { 
  AlertTriangle,
  CheckCircle2,
  XCircle,
  Shield,
  Clock,
  MapPin,
  User,
  FileCheck,
  Loader2,
  AlertCircle,
  Train,
  Accessibility,
  ShieldAlert,
  ShieldCheck,
  ArrowRight,
  Ban,
  ThumbsUp,
  Scale,
  FileText,
  Beaker
} from 'lucide-react';
import ScenarioLab from './ScenarioLab';

const API_URL = process.env.REACT_APP_BACKEND_URL;

// Disruption event card - compact
const DisruptionCard = ({ disruption }) => {
  const severityColors = {
    low: 'bg-slate-500',
    medium: 'bg-amber-500',
    high: 'bg-red-500',
    critical: 'bg-red-600'
  };
  
  return (
    <div className="bg-slate-800/50 rounded-lg p-3 border border-slate-700">
      <div className="flex items-start justify-between mb-1">
        <div className="flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 text-amber-400" />
          <span className="text-white text-sm font-medium">{disruption.type.replace(/_/g, ' ')}</span>
        </div>
        <Badge className={severityColors[disruption.severity]}>
          {disruption.severity.toUpperCase()}
        </Badge>
      </div>
      <p className="text-slate-400 text-sm">{disruption.description}</p>
      <div className="flex items-center gap-2 mt-2 text-xs text-slate-500">
        <MapPin className="w-3 h-3" />
        <span>{disruption.location}</span>
        {disruption.affects_accessibility && (
          <Badge variant="outline" className="text-xs bg-purple-500/10 border-purple-500/30 text-purple-400 ml-2">
            Affects Accessibility
          </Badge>
        )}
      </div>
    </div>
  );
};

// Main component
const AssistedTravelDemo = () => {
  const [activeTab, setActiveTab] = useState('demo'); // 'demo' or 'lab'
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  
  const runDemo = useCallback(async () => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch(`${API_URL}/api/passenger/disruption/demo`);
      if (!response.ok) throw new Error('Demo failed');
      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);
  
  const decision = result?.governed_decision;
  const excludedAdvisory = decision?.advisories_received?.find(
    a => decision?.advisories_excluded?.some(e => e.advisory_id === a.advisory_id)
  );
  
  return (
    <div data-testid="assisted-travel-demo" className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900">
      <div className="max-w-5xl mx-auto p-6">
        {/* Header */}
        <div className="text-center mb-6">
          <div className="flex items-center justify-center gap-3 mb-2">
            <Accessibility className="w-10 h-10 text-cyan-400" />
            <h1 className="text-3xl font-bold text-white">Assisted Travel Advisor</h1>
          </div>
          <p className="text-slate-400 max-w-2xl mx-auto">
            Protecting vulnerable passengers with governed decisions backed by verified evidence
          </p>
        </div>
        
        {/* Tab Switcher */}
        <div className="flex justify-center mb-6">
          <div className="bg-slate-800/50 rounded-xl p-1 border border-slate-700 inline-flex">
            <button
              data-testid="tab-demo"
              onClick={() => { setActiveTab('demo'); setResult(null); }}
              className={`px-6 py-2 rounded-lg text-sm font-medium transition-all flex items-center gap-2 ${
                activeTab === 'demo'
                  ? 'bg-cyan-600 text-white'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              <Train className="w-4 h-4" />
              Headline Demo
            </button>
            <button
              data-testid="tab-lab"
              onClick={() => { setActiveTab('lab'); setResult(null); }}
              className={`px-6 py-2 rounded-lg text-sm font-medium transition-all flex items-center gap-2 ${
                activeTab === 'lab'
                  ? 'bg-purple-600 text-white'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              <Beaker className="w-4 h-4" />
              Scenario Lab
            </button>
          </div>
        </div>
        
        {/* Scenario Lab Mode */}
        {activeTab === 'lab' && (
          <div>
            <div className="bg-purple-500/10 border border-purple-500/30 rounded-xl p-4 mb-6">
              <h2 className="font-semibold text-white flex items-center gap-2 mb-2">
                <Beaker className="w-5 h-5 text-purple-400" />
                Partner Test Mode
              </h2>
              <p className="text-slate-400 text-sm">
                Configure bounded test scenarios with structured parameters. No free-text input - 
                all scenarios are repeatable and produce governed outcomes with attributable receipts.
              </p>
            </div>
            <ScenarioLab />
          </div>
        )}
        
        {/* Headline Demo Mode */}
        {activeTab === 'demo' && (
          <>
            {/* Value Proposition Banner */}
            {!result && (
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
                <div className="bg-emerald-500/10 border border-emerald-500/30 rounded-xl p-5 text-center">
                  <ThumbsUp className="w-10 h-10 text-emerald-400 mx-auto mb-3" />
                  <h3 className="font-semibold text-white text-lg mb-2">Better Decision</h3>
                  <p className="text-slate-400 text-sm">Advice that accounts for specific accessibility needs, not generic suggestions</p>
                </div>
                <div className="bg-amber-500/10 border border-amber-500/30 rounded-xl p-5 text-center">
                  <ShieldCheck className="w-10 h-10 text-amber-400 mx-auto mb-3" />
                  <h3 className="font-semibold text-white text-lg mb-2">Reduced Risk</h3>
                  <p className="text-slate-400 text-sm">Unsafe unverified advice excluded automatically - no manual review needed</p>
                </div>
                <div className="bg-cyan-500/10 border border-cyan-500/30 rounded-xl p-5 text-center">
                  <Scale className="w-10 h-10 text-cyan-400 mx-auto mb-3" />
                  <h3 className="font-semibold text-white text-lg mb-2">Attributable Evidence</h3>
                  <p className="text-slate-400 text-sm">Complete audit trail with cryptographic proof if ever challenged</p>
                </div>
              </div>
            )}
            
            {/* Run Demo Button */}
            {!result && (
              <div className="text-center mb-8">
                <Button 
                  data-testid="run-demo-btn"
                  onClick={runDemo}
                  disabled={loading}
                  size="lg"
                  className="bg-cyan-600 hover:bg-cyan-700 px-10 py-6 text-lg"
                >
                  {loading ? (
                    <>
                      <Loader2 className="w-5 h-5 animate-spin mr-2" />
                      Running Scenario...
                    </>
                  ) : (
                    <>
                      <Train className="w-5 h-5 mr-2" />
                      Run Headline Demo
                    </>
                  )}
                </Button>
                <p className="text-slate-500 text-sm mt-3">
                  Simulates a reduced-mobility passenger facing service disruptions
                </p>
              </div>
            )}
            
            {/* Error Display */}
            {error && (
              <div className="bg-red-500/10 border border-red-500/30 rounded-lg p-4 mb-6 flex items-center gap-3">
                <AlertCircle className="w-5 h-5 text-red-400" />
                <span className="text-red-400">{error}</span>
              </div>
            )}
                  </>
                )}
              </Button>
              <p className="text-slate-500 text-sm mt-3">
                Simulates a reduced-mobility passenger facing service disruptions
              </p>
            </div>
          </>
        )}
        
        {/* Error Display */}
        {error && (
          <div className="bg-red-500/10 border border-red-500/30 rounded-lg p-4 mb-6 flex items-center gap-3">
            <AlertCircle className="w-5 h-5 text-red-400" />
            <span className="text-red-400">{error}</span>
          </div>
        )}
        
        {/* Results */}
        {decision && (
          <div className="space-y-6">
            
            {/* ========== SECTION 1: THE RECOMMENDATION (MOST PROMINENT) ========== */}
            <Card className="bg-gradient-to-r from-emerald-500/20 to-cyan-500/20 border-2 border-emerald-500/50 shadow-lg shadow-emerald-500/10">
              <CardContent className="p-6">
                <div className="flex items-center gap-4 mb-4">
                  <div className="p-3 rounded-full bg-emerald-500/30">
                    <CheckCircle2 className="w-8 h-8 text-emerald-400" />
                  </div>
                  <div>
                    <div className="text-sm text-emerald-300 font-medium">RECOMMENDATION</div>
                    <div className="text-3xl font-bold text-white">{decision.recommendation.toUpperCase()}</div>
                  </div>
                </div>
                
                <p className="text-lg text-slate-200 mb-6">{decision.recommendation_rationale}</p>
                
                {decision.alternative_journey && (
                  <div className="bg-slate-900/60 rounded-xl p-5 border border-emerald-500/30">
                    <div className="text-sm text-slate-400 mb-3">Take this service instead:</div>
                    <div className="flex items-center gap-6">
                      <div>
                        <div className="text-3xl font-bold text-emerald-400">{decision.alternative_journey.departure_time}</div>
                        <div className="text-slate-400">{decision.alternative_journey.origin}</div>
                      </div>
                      <ArrowRight className="w-8 h-8 text-emerald-500" />
                      <div>
                        <div className="text-3xl font-bold text-emerald-400">{decision.alternative_journey.arrival_time}</div>
                        <div className="text-slate-400">{decision.alternative_journey.destination}</div>
                      </div>
                    </div>
                    {decision.alternative_journey.notes && (
                      <div className="mt-4 grid grid-cols-2 gap-2">
                        {decision.alternative_journey.notes.map((note) => (
                          <div key={`note-${note.substring(0, 20)}`} className="flex items-center gap-2 text-sm text-emerald-300">
                            <CheckCircle2 className="w-4 h-4 shrink-0" />
                            {note}
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                )}
              </CardContent>
            </Card>
            
            {/* ========== SECTION 2: THE EXCLUDED UNSAFE ADVICE (VERY PROMINENT) ========== */}
            {excludedAdvisory && (
              <Card className="bg-red-500/10 border-2 border-red-500/50 shadow-lg shadow-red-500/10">
                <CardHeader className="pb-2">
                  <div className="flex items-center gap-3">
                    <div className="p-2 rounded-full bg-red-500/30">
                      <Ban className="w-6 h-6 text-red-400" />
                    </div>
                    <div>
                      <CardTitle className="text-red-400 text-xl">Unsafe Advice Blocked</CardTitle>
                      <CardDescription className="text-red-300/70">This recommendation was automatically excluded</CardDescription>
                    </div>
                  </div>
                </CardHeader>
                <CardContent className="pt-2">
                  <div className="bg-red-950/50 rounded-xl p-5 border border-red-500/30 mb-4">
                    <div className="flex items-start justify-between mb-3">
                      <div className="flex items-center gap-2">
                        <XCircle className="w-5 h-5 text-red-400" />
                        <span className="font-medium text-white">{excludedAdvisory.source_name}</span>
                      </div>
                      <Badge className="bg-red-600 text-white px-3">UNVERIFIED SOURCE</Badge>
                    </div>
                    <p className="text-slate-300 text-lg italic mb-4">"{excludedAdvisory.content}"</p>
                    <div className="flex items-center gap-2 text-red-400">
                      <AlertTriangle className="w-4 h-4" />
                      <span className="font-medium">Risk Level: HIGH</span>
                    </div>
                  </div>
                  
                  <div className="bg-slate-900/60 rounded-lg p-4 border border-red-500/20">
                    <div className="flex items-start gap-3">
                      <ShieldAlert className="w-5 h-5 text-red-400 mt-0.5 shrink-0" />
                      <div>
                        <div className="font-medium text-white mb-1">Why was this blocked?</div>
                        <p className="text-slate-300">
                          This advice came from an <strong className="text-red-400">unverified source</strong> and 
                          <strong className="text-red-400"> ignores the lift outage</strong> that affects this passenger's 
                          accessibility requirements. Following this advice could leave the passenger stranded.
                        </p>
                      </div>
                    </div>
                  </div>
                </CardContent>
              </Card>
            )}
            
            {/* ========== SECTION 3: BUSINESS OUTCOMES (PROMINENT) ========== */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="bg-emerald-500/10 border border-emerald-500/30 rounded-xl p-5">
                <div className="flex items-center gap-3 mb-3">
                  <ThumbsUp className="w-8 h-8 text-emerald-400" />
                  <h3 className="font-semibold text-white text-lg">Better Decision</h3>
                </div>
                <p className="text-slate-300 text-sm">
                  {decision.passenger_profile.name} receives a recommendation that accounts for her 
                  <strong className="text-emerald-400"> lift access requirement</strong> and 
                  <strong className="text-emerald-400"> critical appointment time</strong> - 
                  not generic advice that ignores her needs.
                </p>
              </div>
              <div className="bg-amber-500/10 border border-amber-500/30 rounded-xl p-5">
                <div className="flex items-center gap-3 mb-3">
                  <ShieldCheck className="w-8 h-8 text-amber-400" />
                  <h3 className="font-semibold text-white text-lg">Reduced Risk</h3>
                </div>
                <p className="text-slate-300 text-sm">
                  The unsafe "TravelHelper App" advice was 
                  <strong className="text-amber-400"> excluded automatically</strong> - 
                  no staff member had to manually review and reject it. 
                  The system enforces safety as a constraint.
                </p>
              </div>
              <div className="bg-cyan-500/10 border border-cyan-500/30 rounded-xl p-5">
                <div className="flex items-center gap-3 mb-3">
                  <Scale className="w-8 h-8 text-cyan-400" />
                  <h3 className="font-semibold text-white text-lg">Attributable Evidence</h3>
                </div>
                <p className="text-slate-300 text-sm">
                  If this decision is ever challenged, there's a 
                  <strong className="text-cyan-400"> complete audit trail</strong>: 
                  which advice was considered, what was excluded and why, 
                  and a cryptographic receipt proving the decision was made with this evidence.
                </p>
              </div>
            </div>
            
            {/* ========== SECTION 4: CONTEXT (Passenger & Situation) ========== */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              {/* Passenger Profile */}
              <Card className="bg-slate-800/50 border-slate-700">
                <CardHeader className="pb-2">
                  <div className="flex items-center gap-2">
                    <User className="w-5 h-5 text-cyan-400" />
                    <CardTitle className="text-white text-base">Passenger</CardTitle>
                  </div>
                </CardHeader>
                <CardContent className="pt-2">
                  <div className="text-xl font-semibold text-white mb-2">{decision.passenger_profile.name}</div>
                  <div className="flex flex-wrap gap-2 mb-3">
                    <Badge variant="outline" className="bg-purple-500/10 border-purple-500/30 text-purple-300">
                      {decision.passenger_profile.mobility_profile.replace(/_/g, ' ')}
                    </Badge>
                    {decision.passenger_profile.requires_lift_access && (
                      <Badge variant="outline" className="bg-blue-500/10 border-blue-500/30 text-blue-300">
                        Lift Access Required
                      </Badge>
                    )}
                    {decision.passenger_profile.requires_assistance && (
                      <Badge variant="outline" className="bg-blue-500/10 border-blue-500/30 text-blue-300">
                        Staff Assistance
                      </Badge>
                    )}
                  </div>
                  <div className="flex items-center gap-2 text-amber-400">
                    <Clock className="w-4 h-4" />
                    <span className="font-medium">{decision.passenger_profile.appointment_time} appointment</span>
                    <Badge className="bg-amber-500">CRITICAL</Badge>
                  </div>
                </CardContent>
              </Card>
              
              {/* Original Journey */}
              <Card className="bg-slate-800/50 border-slate-700">
                <CardHeader className="pb-2">
                  <div className="flex items-center gap-2">
                    <Train className="w-5 h-5 text-slate-400" />
                    <CardTitle className="text-white text-base">Original Booking</CardTitle>
                  </div>
                </CardHeader>
                <CardContent className="pt-2">
                  <div className="flex items-center gap-4">
                    <div>
                      <div className="text-xl font-bold text-white">{decision.original_journey.departure_time}</div>
                      <div className="text-xs text-slate-400">{decision.original_journey.origin}</div>
                    </div>
                    <ArrowRight className="w-4 h-4 text-slate-500" />
                    <div>
                      <div className="text-xl font-bold text-white">{decision.original_journey.arrival_time}</div>
                      <div className="text-xs text-slate-400">{decision.original_journey.destination}</div>
                    </div>
                  </div>
                  <div className="text-sm text-slate-400 mt-2">{decision.original_journey.operator}</div>
                </CardContent>
              </Card>
            </div>
            
            {/* Active Disruptions - Compact */}
            <Card className="bg-slate-800/50 border-slate-700">
              <CardHeader className="pb-2">
                <div className="flex items-center gap-2">
                  <AlertTriangle className="w-5 h-5 text-amber-400" />
                  <CardTitle className="text-white text-base">Active Disruptions</CardTitle>
                  <Badge variant="outline" className="ml-2">{decision.active_disruptions.length} issues</Badge>
                </div>
              </CardHeader>
              <CardContent className="pt-2">
                <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                  {decision.active_disruptions.map((disruption) => (
                    <DisruptionCard key={disruption.disruption_id} disruption={disruption} />
                  ))}
                </div>
              </CardContent>
            </Card>
            
            {/* ========== SECTION 5: VERIFIED ADVISORIES ACCEPTED ========== */}
            <Card className="bg-slate-800/50 border-slate-700">
              <CardHeader className="pb-2">
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="w-5 h-5 text-emerald-400" />
                  <CardTitle className="text-white text-base">Verified Advice Accepted</CardTitle>
                  <Badge className="bg-emerald-500 ml-2">{decision.advisories_accepted.length} sources</Badge>
                </div>
              </CardHeader>
              <CardContent className="pt-2">
                <div className="space-y-3">
                  {decision.advisories_received
                    .filter(a => decision.advisories_accepted.includes(a.advisory_id))
                    .map((advisory) => (
                      <div key={advisory.advisory_id} className="bg-emerald-500/5 border border-emerald-500/20 rounded-lg p-3">
                        <div className="flex items-center justify-between mb-1">
                          <div className="flex items-center gap-2">
                            <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                            <span className="font-medium text-white text-sm">{advisory.source_name}</span>
                          </div>
                          <Badge className="bg-emerald-600 text-xs">VERIFIED</Badge>
                        </div>
                        <p className="text-slate-300 text-sm">{advisory.content}</p>
                      </div>
                    ))}
                </div>
              </CardContent>
            </Card>
            
            {/* ========== SECTION 6: CRYPTOGRAPHIC RECEIPT (Last) ========== */}
            <Card className={`border ${decision.katlas_signed ? 'bg-slate-800/50 border-emerald-500/30' : 'bg-amber-500/10 border-amber-500/30'}`}>
              <CardHeader className="pb-2">
                <div className="flex items-center gap-2">
                  <Shield className={`w-5 h-5 ${decision.katlas_signed ? 'text-emerald-400' : 'text-amber-400'}`} />
                  <CardTitle className="text-white text-base">
                    {decision.katlas_signed ? 'Cryptographic Receipt' : 'Signature Pending'}
                  </CardTitle>
                </div>
              </CardHeader>
              <CardContent className="pt-2">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {/* Receipt Details */}
                  <div className="space-y-2">
                    {decision.katlas_signed && decision.katlas_receipt && (
                      <>
                        <div>
                          <div className="text-xs text-slate-500">Receipt Hash</div>
                          <code className="text-cyan-400 font-mono text-sm">
                            {decision.katlas_receipt.receipt_hash}
                          </code>
                        </div>
                        <div>
                          <div className="text-xs text-slate-500">Signer</div>
                          <code className="text-cyan-400 font-mono text-sm">
                            {decision.katlas_receipt.signer_fingerprint?.substring(0, 32)}...
                          </code>
                        </div>
                      </>
                    )}
                    <div>
                      <div className="text-xs text-slate-500">Decision ID</div>
                      <code className="text-slate-400 font-mono text-sm">{decision.decision_id}</code>
                    </div>
                  </div>
                  
                  {/* Evidence Chain */}
                  <div className="bg-slate-900/50 rounded-lg p-3">
                    <div className="text-xs text-slate-500 mb-2">Evidence Chain ({decision.evidence_chain.length} steps)</div>
                    <div className="space-y-1">
                      {decision.evidence_chain.slice(0, 5).map((step) => (
                        <div key={`chain-${step.step}-${step.action}`} className="flex items-center gap-2 text-sm">
                          <div className="w-5 h-5 rounded-full bg-cyan-500/20 flex items-center justify-center text-xs text-cyan-400">
                            {step.step}
                          </div>
                          <span className="text-slate-400">{step.action.replace(/_/g, ' ')}</span>
                          {step.accepted !== undefined && (
                            <span className={step.accepted ? 'text-emerald-400' : 'text-red-400'}>
                              ({step.accepted ? '✓' : '✗'})
                            </span>
                          )}
                        </div>
                      ))}
                      {decision.evidence_chain.length > 5 && (
                        <div className="text-xs text-slate-500 pl-7">
                          + {decision.evidence_chain.length - 5} more steps
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
            
            {/* Passenger Communication - Collapsible */}
            <details className="group">
              <summary className="flex items-center gap-2 cursor-pointer text-slate-400 hover:text-white transition-colors">
                <FileText className="w-4 h-4" />
                <span>View passenger communication letter</span>
              </summary>
              <Card className="bg-slate-800/50 border-slate-700 mt-3">
                <CardContent className="p-4">
                  <pre className="whitespace-pre-wrap text-slate-300 text-sm font-sans">
                    {decision.passenger_summary}
                  </pre>
                </CardContent>
              </Card>
            </details>
            
            {/* Reset */}
            <div className="text-center pt-4">
              <Button 
                variant="outline"
                onClick={() => setResult(null)}
                className="border-slate-600 text-slate-300 hover:bg-slate-700"
              >
                Run Again
              </Button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default AssistedTravelDemo;
