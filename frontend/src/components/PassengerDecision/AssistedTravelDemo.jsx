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
  ChevronRight,
  Loader2,
  AlertCircle,
  Train,
  Accessibility,
  Calendar,
  ShieldAlert,
  ShieldCheck,
  ArrowRight,
  Info
} from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL;

// Advisory card component
const AdvisoryCard = ({ advisory, isExcluded, exclusionReason }) => {
  const isUnverified = !advisory.verified;
  
  return (
    <div className={`rounded-lg p-4 border ${
      isExcluded 
        ? 'bg-red-500/10 border-red-500/30' 
        : 'bg-emerald-500/10 border-emerald-500/30'
    }`}>
      <div className="flex items-start justify-between mb-2">
        <div className="flex items-center gap-2">
          {isExcluded ? (
            <XCircle className="w-5 h-5 text-red-400" />
          ) : (
            <CheckCircle2 className="w-5 h-5 text-emerald-400" />
          )}
          <span className="font-medium text-white text-sm">{advisory.source_name}</span>
        </div>
        <Badge className={isUnverified ? 'bg-red-500' : 'bg-emerald-500'}>
          {isUnverified ? 'UNVERIFIED' : 'VERIFIED'}
        </Badge>
      </div>
      
      <p className="text-slate-300 text-sm mb-2">{advisory.content}</p>
      
      <div className="flex items-center justify-between text-xs">
        <span className={`${
          advisory.recommendation === 'proceed' ? 'text-amber-400' : 
          advisory.recommendation === 'reroute' ? 'text-cyan-400' : 'text-slate-400'
        }`}>
          Recommends: {advisory.recommendation.toUpperCase()}
        </span>
        {advisory.risk_to_passenger !== 'none' && (
          <span className={`${
            advisory.risk_to_passenger === 'high' ? 'text-red-400' : 'text-amber-400'
          }`}>
            Risk: {advisory.risk_to_passenger.toUpperCase()}
          </span>
        )}
      </div>
      
      {isExcluded && exclusionReason && (
        <div className="mt-3 pt-3 border-t border-red-500/30">
          <div className="flex items-start gap-2">
            <ShieldAlert className="w-4 h-4 text-red-400 mt-0.5 shrink-0" />
            <span className="text-red-400 text-xs">{exclusionReason}</span>
          </div>
        </div>
      )}
    </div>
  );
};

// Disruption event card
const DisruptionCard = ({ disruption }) => {
  const severityColors = {
    low: 'bg-slate-500',
    medium: 'bg-amber-500',
    high: 'bg-red-500',
    critical: 'bg-red-600'
  };
  
  return (
    <div className="bg-slate-800/50 rounded-lg p-3 border border-slate-700">
      <div className="flex items-start justify-between mb-2">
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
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [showFullReceipt, setShowFullReceipt] = useState(false);
  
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
  const businessValue = result?.business_value;
  
  return (
    <div data-testid="assisted-travel-demo" className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900">
      <div className="max-w-6xl mx-auto p-6">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="flex items-center justify-center gap-3 mb-2">
            <Accessibility className="w-10 h-10 text-cyan-400" />
            <h1 className="text-3xl font-bold text-white">Assisted Travel Advisor</h1>
          </div>
          <p className="text-slate-400 max-w-3xl mx-auto">
            Demonstrating how Katlas-governed decisions protect vulnerable passengers during service disruptions.
            Unverified advice is excluded. Trusted sources are preserved. Every decision is attributable.
          </p>
        </div>
        
        {/* Value Proposition Banner */}
        <div className="bg-gradient-to-r from-cyan-500/20 to-purple-500/20 rounded-xl p-6 border border-cyan-500/30 mb-8">
          <h2 className="text-xl font-semibold text-white mb-4">Why This Matters</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="flex items-start gap-3">
              <div className="p-2 rounded-lg bg-emerald-500/20">
                <CheckCircle2 className="w-5 h-5 text-emerald-400" />
              </div>
              <div>
                <h3 className="font-medium text-white">Better Decision</h3>
                <p className="text-sm text-slate-400">Advice that accounts for specific accessibility needs, not generic suggestions</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <div className="p-2 rounded-lg bg-amber-500/20">
                <ShieldCheck className="w-5 h-5 text-amber-400" />
              </div>
              <div>
                <h3 className="font-medium text-white">Reduced Risk</h3>
                <p className="text-sm text-slate-400">Unsafe unverified advice excluded automatically - no manual triage</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <div className="p-2 rounded-lg bg-cyan-500/20">
                <FileCheck className="w-5 h-5 text-cyan-400" />
              </div>
              <div>
                <h3 className="font-medium text-white">Attributable Evidence</h3>
                <p className="text-sm text-slate-400">Complete audit trail if the decision is ever challenged</p>
              </div>
            </div>
          </div>
        </div>
        
        {/* Run Demo Button */}
        {!result && (
          <div className="text-center mb-8">
            <Button 
              data-testid="run-demo-btn"
              onClick={runDemo}
              disabled={loading}
              size="lg"
              className="bg-cyan-600 hover:bg-cyan-700 px-8 py-6 text-lg"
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
              Simulates a reduced-mobility passenger facing multiple disruptions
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
        
        {/* Results */}
        {decision && (
          <div className="space-y-6">
            {/* Passenger Profile */}
            <Card className="bg-slate-800/50 border-slate-700">
              <CardHeader>
                <div className="flex items-center gap-3">
                  <User className="w-6 h-6 text-cyan-400" />
                  <div>
                    <CardTitle className="text-white">Passenger Profile</CardTitle>
                    <CardDescription>Who we're helping today</CardDescription>
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  <div>
                    <div className="text-xs text-slate-500">Name</div>
                    <div className="text-white font-medium">{decision.passenger_profile.name}</div>
                  </div>
                  <div>
                    <div className="text-xs text-slate-500">Mobility</div>
                    <div className="text-white font-medium">{decision.passenger_profile.mobility_profile.replace(/_/g, ' ')}</div>
                  </div>
                  <div>
                    <div className="text-xs text-slate-500">Requirements</div>
                    <div className="flex flex-wrap gap-1">
                      {decision.passenger_profile.requires_lift_access && (
                        <Badge variant="outline" className="text-xs">Lift Access</Badge>
                      )}
                      {decision.passenger_profile.requires_assistance && (
                        <Badge variant="outline" className="text-xs">Staff Assistance</Badge>
                      )}
                    </div>
                  </div>
                  <div>
                    <div className="text-xs text-slate-500">Appointment</div>
                    <div className="flex items-center gap-1">
                      <Clock className="w-3 h-3 text-amber-400" />
                      <span className="text-amber-400 font-medium">{decision.passenger_profile.appointment_time}</span>
                      <Badge className="bg-amber-500 text-xs ml-1">CRITICAL</Badge>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
            
            {/* Original Journey */}
            <Card className="bg-slate-800/50 border-slate-700">
              <CardHeader>
                <div className="flex items-center gap-3">
                  <Train className="w-6 h-6 text-slate-400" />
                  <div>
                    <CardTitle className="text-white">Original Journey</CardTitle>
                    <CardDescription>What was booked</CardDescription>
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                <div className="flex items-center gap-4">
                  <div>
                    <div className="text-2xl font-bold text-white">{decision.original_journey.departure_time}</div>
                    <div className="text-sm text-slate-400">{decision.original_journey.origin}</div>
                  </div>
                  <ArrowRight className="w-6 h-6 text-slate-500" />
                  <div>
                    <div className="text-2xl font-bold text-white">{decision.original_journey.arrival_time}</div>
                    <div className="text-sm text-slate-400">{decision.original_journey.destination}</div>
                  </div>
                  <div className="ml-auto text-right">
                    <div className="text-slate-400">{decision.original_journey.operator}</div>
                    <div className="text-xs text-slate-500">{decision.original_journey.booked_date}</div>
                  </div>
                </div>
              </CardContent>
            </Card>
            
            {/* Active Disruptions */}
            <Card className="bg-slate-800/50 border-slate-700">
              <CardHeader>
                <div className="flex items-center gap-3">
                  <AlertTriangle className="w-6 h-6 text-amber-400" />
                  <div>
                    <CardTitle className="text-white">Active Disruptions</CardTitle>
                    <CardDescription>{decision.active_disruptions.length} issues affecting your journey</CardDescription>
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {decision.active_disruptions.map((disruption, i) => (
                    <DisruptionCard key={i} disruption={disruption} />
                  ))}
                </div>
              </CardContent>
            </Card>
            
            {/* Advisory Processing - THE KEY GOVERNANCE SECTION */}
            <Card className="bg-slate-800/50 border-slate-700">
              <CardHeader>
                <div className="flex items-center gap-3">
                  <Shield className="w-6 h-6 text-cyan-400" />
                  <div>
                    <CardTitle className="text-white">Katlas Governance</CardTitle>
                    <CardDescription>How we processed incoming advice</CardDescription>
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 mb-4">
                  <div>
                    <h4 className="text-sm font-medium text-emerald-400 mb-3 flex items-center gap-2">
                      <CheckCircle2 className="w-4 h-4" />
                      Accepted ({decision.advisories_accepted.length})
                    </h4>
                    <div className="space-y-3">
                      {decision.advisories_received
                        .filter(a => decision.advisories_accepted.includes(a.advisory_id))
                        .map((advisory, i) => (
                          <AdvisoryCard key={i} advisory={advisory} isExcluded={false} />
                        ))}
                    </div>
                  </div>
                  <div>
                    <h4 className="text-sm font-medium text-red-400 mb-3 flex items-center gap-2">
                      <XCircle className="w-4 h-4" />
                      Excluded ({decision.advisories_excluded.length})
                    </h4>
                    <div className="space-y-3">
                      {decision.advisories_received
                        .filter(a => decision.advisories_excluded.some(e => e.advisory_id === a.advisory_id))
                        .map((advisory, i) => {
                          const exclusion = decision.advisories_excluded.find(e => e.advisory_id === advisory.advisory_id);
                          return (
                            <AdvisoryCard 
                              key={i} 
                              advisory={advisory} 
                              isExcluded={true}
                              exclusionReason={exclusion?.reason}
                            />
                          );
                        })}
                    </div>
                  </div>
                </div>
                
                <div className="bg-cyan-500/10 border border-cyan-500/30 rounded-lg p-4 mt-4">
                  <div className="flex items-start gap-3">
                    <Info className="w-5 h-5 text-cyan-400 mt-0.5" />
                    <div>
                      <h4 className="font-medium text-white">Why was the third-party advice excluded?</h4>
                      <p className="text-slate-300 text-sm mt-1">
                        The "TravelHelper App" advisory suggested proceeding as normal, but it was 
                        <strong className="text-red-400"> not from a verified source</strong> and 
                        <strong className="text-red-400"> did not account for the lift outage</strong> affecting 
                        this passenger's accessibility requirements. Katlas governance automatically 
                        excluded it to protect the passenger from unsafe advice.
                      </p>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
            
            {/* Recommendation */}
            <Card className="bg-emerald-500/10 border-emerald-500/30">
              <CardHeader>
                <div className="flex items-center gap-3">
                  <CheckCircle2 className="w-6 h-6 text-emerald-400" />
                  <div>
                    <CardTitle className="text-emerald-400">Recommendation: {decision.recommendation.toUpperCase()}</CardTitle>
                    <CardDescription className="text-emerald-300/70">{decision.recommendation_rationale}</CardDescription>
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                {decision.alternative_journey && (
                  <div className="bg-slate-900/50 rounded-lg p-4">
                    <h4 className="text-sm font-medium text-slate-400 mb-3">Recommended Alternative</h4>
                    <div className="flex items-center gap-4">
                      <div>
                        <div className="text-2xl font-bold text-emerald-400">{decision.alternative_journey.departure_time}</div>
                        <div className="text-sm text-slate-400">{decision.alternative_journey.origin}</div>
                      </div>
                      <ArrowRight className="w-6 h-6 text-emerald-500" />
                      <div>
                        <div className="text-2xl font-bold text-emerald-400">{decision.alternative_journey.arrival_time}</div>
                        <div className="text-sm text-slate-400">{decision.alternative_journey.destination}</div>
                      </div>
                    </div>
                    {decision.alternative_journey.notes && (
                      <div className="mt-4 space-y-1">
                        {decision.alternative_journey.notes.map((note, i) => (
                          <div key={i} className="flex items-center gap-2 text-sm text-slate-300">
                            <CheckCircle2 className="w-3 h-3 text-emerald-400" />
                            {note}
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                )}
                
                {/* Risk Comparison */}
                <div className="grid grid-cols-2 gap-4 mt-4">
                  <div className="bg-red-500/10 border border-red-500/30 rounded-lg p-3">
                    <div className="text-xs text-slate-400 mb-1">Risk if Original Journey</div>
                    <div className="text-red-400 font-medium">{decision.risk_if_original}</div>
                  </div>
                  <div className="bg-emerald-500/10 border border-emerald-500/30 rounded-lg p-3">
                    <div className="text-xs text-slate-400 mb-1">Risk if Recommended</div>
                    <div className="text-emerald-400 font-medium">{decision.risk_if_recommended}</div>
                  </div>
                </div>
              </CardContent>
            </Card>
            
            {/* Katlas Receipt */}
            <Card className={`border ${decision.katlas_signed ? 'bg-emerald-500/10 border-emerald-500/30' : 'bg-amber-500/10 border-amber-500/30'}`}>
              <CardHeader>
                <div className="flex items-center gap-3">
                  <Shield className={`w-6 h-6 ${decision.katlas_signed ? 'text-emerald-400' : 'text-amber-400'}`} />
                  <div>
                    <CardTitle className="text-white">
                      {decision.katlas_signed ? 'Cryptographically Signed' : 'Signature Pending'}
                    </CardTitle>
                    <CardDescription>Provenance receipt for this decision</CardDescription>
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                {decision.katlas_signed && decision.katlas_receipt && (
                  <div className="space-y-3 mb-4">
                    <div className="flex justify-between items-center">
                      <span className="text-slate-400 text-sm">Receipt Hash:</span>
                      <code className="text-cyan-400 font-mono text-sm">
                        {decision.katlas_receipt.receipt_hash}
                      </code>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-slate-400 text-sm">Signer:</span>
                      <code className="text-cyan-400 font-mono text-sm">
                        {decision.katlas_receipt.signer_fingerprint?.substring(0, 24)}...
                      </code>
                    </div>
                  </div>
                )}
                
                <div className="text-xs text-slate-500 mb-4">
                  Decision ID: {decision.decision_id}
                </div>
                
                {/* Evidence Chain */}
                <div className="bg-slate-900/50 rounded-lg p-4">
                  <h4 className="text-sm font-medium text-slate-400 mb-3">Evidence Chain ({decision.evidence_chain.length} steps)</h4>
                  <div className="space-y-2">
                    {decision.evidence_chain.slice(0, 5).map((step, i) => (
                      <div key={i} className="flex items-center gap-3">
                        <div className="w-6 h-6 rounded-full bg-cyan-500/20 flex items-center justify-center text-xs text-cyan-400 font-bold">
                          {step.step}
                        </div>
                        <div className="text-sm text-slate-300">
                          {step.action.replace(/_/g, ' ')}
                          {step.accepted !== undefined && (
                            <span className={step.accepted ? 'text-emerald-400 ml-2' : 'text-red-400 ml-2'}>
                              ({step.accepted ? 'accepted' : 'excluded'})
                            </span>
                          )}
                        </div>
                      </div>
                    ))}
                    {decision.evidence_chain.length > 5 && (
                      <div className="text-xs text-slate-500 pl-9">
                        + {decision.evidence_chain.length - 5} more steps
                      </div>
                    )}
                  </div>
                </div>
              </CardContent>
            </Card>
            
            {/* Passenger Summary */}
            <Card className="bg-slate-800/50 border-slate-700">
              <CardHeader>
                <CardTitle className="text-white">Passenger Communication</CardTitle>
                <CardDescription>What we tell {decision.passenger_profile.name}</CardDescription>
              </CardHeader>
              <CardContent>
                <pre className="whitespace-pre-wrap text-slate-300 text-sm bg-slate-900/50 rounded-lg p-4 font-sans">
                  {decision.passenger_summary}
                </pre>
              </CardContent>
            </Card>
            
            {/* Business Value */}
            {businessValue && (
              <Card className="bg-gradient-to-r from-purple-500/10 to-cyan-500/10 border-purple-500/30">
                <CardHeader>
                  <CardTitle className="text-white">Business Value Delivered</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {Object.entries(businessValue).map(([key, value]) => (
                      <div key={key} className="bg-slate-900/50 rounded-lg p-4">
                        <h4 className="font-medium text-white mb-2">{key.replace(/_/g, ' ')}</h4>
                        <p className="text-slate-400 text-sm">{value}</p>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            )}
            
            {/* Reset */}
            <div className="text-center">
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
