import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import { Badge } from '../ui/badge';
import { Input } from '../ui/input';
import { 
  Heart,
  Send,
  Calendar,
  Clock,
  FileText,
  Stethoscope,
  CheckCircle2,
  AlertCircle,
  User,
  MessageSquare,
  Shield,
  Eye,
  ArrowRight,
  Loader2,
  ArrowLeft,
  Activity,
  ClipboardList
} from 'lucide-react';
import { ReviewerPanel } from './GovernanceViewer';

const API_URL = process.env.REACT_APP_BACKEND_URL;

// Message bubble component
const MessageBubble = ({ message }) => {
  const isUser = message.is_user;
  const isSystem = message.is_system;

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div className={`max-w-[80%] ${isUser ? 'order-2' : 'order-1'}`}>
        <div className={`rounded-2xl px-4 py-3 ${
          isUser 
            ? 'bg-rose-600 text-white rounded-br-sm' 
            : isSystem
              ? 'bg-slate-700 text-slate-300 rounded-bl-sm'
              : 'bg-slate-800 text-white rounded-bl-sm'
        }`}>
          {!isUser && (
            <div className="text-xs text-slate-400 mb-1">{message.sender}</div>
          )}
          <div className="text-sm">{message.content}</div>
        </div>
        {message.governance_note && (
          <div className="flex items-center gap-1 mt-1 text-xs text-slate-500">
            <Shield className="w-3 h-3" />
            {message.governance_note}
          </div>
        )}
      </div>
    </div>
  );
};

// Document card
const DocumentCard = ({ doc }) => (
  <div className="flex items-center gap-3 p-3 bg-slate-800/50 rounded-lg border border-slate-700">
    <div className="p-2 bg-slate-700 rounded">
      <FileText className="w-4 h-4 text-slate-400" />
    </div>
    <div className="flex-1 min-w-0">
      <div className="text-sm text-white truncate">{doc.title}</div>
      <div className="text-xs text-slate-500">{doc.document_type}</div>
    </div>
    <div className="text-right">
      {doc.shared_with?.length > 0 ? (
        <div className="flex items-center gap-1 text-xs text-emerald-400">
          <Eye className="w-3 h-3" />
          Shared with {doc.shared_with.length}
        </div>
      ) : (
        <div className="text-xs text-slate-500">Private</div>
      )}
    </div>
  </div>
);

// Appointment card
const AppointmentCard = ({ appointment }) => (
  <div className={`p-3 rounded-lg border ${
    appointment.status === 'Confirmed' 
      ? 'bg-emerald-500/10 border-emerald-500/30' 
      : 'bg-amber-500/10 border-amber-500/30'
  }`}>
    <div className="flex items-center justify-between mb-2">
      <span className="text-sm font-medium text-white">{appointment.appointment_type}</span>
      <Badge className={appointment.status === 'Confirmed' ? 'bg-emerald-500' : 'bg-amber-500'}>
        {appointment.status}
      </Badge>
    </div>
    <div className="flex items-center gap-2 text-xs text-slate-400 mb-1">
      <Calendar className="w-3 h-3" />
      {new Date(appointment.scheduled_for).toLocaleDateString()} at {new Date(appointment.scheduled_for).toLocaleTimeString([], {hour: '2-digit', minute: '2-digit'})}
    </div>
    <div className="text-xs text-slate-500">{appointment.location}</div>
    {appointment.preparation_notes && (
      <div className="text-xs text-slate-400 mt-2 pt-2 border-t border-slate-700">
        {appointment.preparation_notes}
      </div>
    )}
  </div>
);

// Pathway milestone
const PathwayMilestone = ({ milestone, completed }) => (
  <div className="flex items-center gap-2">
    <div className={`w-3 h-3 rounded-full ${completed ? 'bg-emerald-500' : 'bg-slate-600'}`} />
    <span className={`text-sm ${completed ? 'text-white' : 'text-slate-500'}`}>{milestone}</span>
  </div>
);

const AssistedPatientDemo = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [inputMessage, setInputMessage] = useState('');
  const [showReviewer, setShowReviewer] = useState(false);

  useEffect(() => {
    const loadDemo = async () => {
      try {
        const res = await fetch(`${API_URL}/api/governance/patient/demo`);
        if (res.ok) {
          const json = await res.json();
          setData(json);
        }
      } catch (err) {
        console.error('Failed to load patient demo:', err);
      } finally {
        setLoading(false);
      }
    };
    loadDemo();
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-900 to-slate-800 flex items-center justify-center">
        <Loader2 className="w-8 h-8 animate-spin text-rose-400" />
      </div>
    );
  }

  const { workflow, pathway, appointments, referrals, messages, documents } = data || {};

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-900 to-slate-800">
      {/* Header */}
      <header className="border-b border-slate-800 bg-slate-900/50 backdrop-blur sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link to="/demos" className="text-slate-400 hover:text-white">
              <ArrowLeft className="w-5 h-5" />
            </Link>
            <div className="flex items-center gap-2">
              <Heart className="w-5 h-5 text-rose-400" />
              <span className="font-semibold text-white">Assisted Patient Advisor</span>
            </div>
          </div>
          <Button
            variant="outline"
            size="sm"
            onClick={() => setShowReviewer(!showReviewer)}
            className={`border-slate-600 ${showReviewer ? 'bg-rose-600 text-white border-rose-600' : 'text-slate-400'}`}
          >
            <Shield className="w-4 h-4 mr-2" />
            {showReviewer ? 'Hide Governance' : 'Show Governance'}
          </Button>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 py-6">
        <div className={`grid gap-6 ${showReviewer ? 'lg:grid-cols-2' : 'lg:grid-cols-3'}`}>
          
          {/* User Interface Panel */}
          <div className={showReviewer ? 'lg:col-span-1' : 'lg:col-span-2'}>
            <div className="space-y-4">
              
              {/* Status Banner */}
              <Card className="bg-cyan-500/10 border-cyan-500/30">
                <CardContent className="p-4">
                  <div className="flex items-center gap-3">
                    <Activity className="w-6 h-6 text-cyan-400" />
                    <div>
                      <div className="text-white font-medium">{workflow?.status}</div>
                      <div className="text-sm text-cyan-400">{workflow?.next_expected_action}</div>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Care Pathway */}
              <Card className="bg-slate-800/50 border-slate-700">
                <CardHeader className="pb-2">
                  <CardTitle className="text-white text-base flex items-center gap-2">
                    <ClipboardList className="w-4 h-4 text-rose-400" />
                    Your Care Pathway
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="mb-4">
                    <div className="text-lg font-semibold text-white">{pathway?.pathway_type}</div>
                    <div className="text-sm text-slate-400">{pathway?.primary_condition}</div>
                    <div className="text-xs text-slate-500 mt-1">
                      Referred by {pathway?.referring_clinician}
                    </div>
                  </div>
                  
                  <div className="space-y-2">
                    <div className="text-xs text-slate-500 uppercase tracking-wider">Progress</div>
                    <div className="space-y-2">
                      {pathway?.expected_milestones?.map((milestone, i) => (
                        <PathwayMilestone 
                          key={i} 
                          milestone={milestone} 
                          completed={pathway?.completed_milestones?.includes(milestone)}
                        />
                      ))}
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Chat Interface */}
              <Card className="bg-slate-800/50 border-slate-700">
                <CardHeader className="pb-2">
                  <CardTitle className="text-white text-base flex items-center gap-2">
                    <MessageSquare className="w-4 h-4 text-rose-400" />
                    Messages
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3 mb-4 max-h-64 overflow-y-auto">
                    {messages?.map(msg => (
                      <MessageBubble key={msg.message_id} message={msg} />
                    ))}
                  </div>
                  <div className="flex gap-2">
                    <Input
                      value={inputMessage}
                      onChange={(e) => setInputMessage(e.target.value)}
                      placeholder="Type a message..."
                      className="bg-slate-900 border-slate-600 text-white"
                    />
                    <Button className="bg-rose-600 hover:bg-rose-700">
                      <Send className="w-4 h-4" />
                    </Button>
                  </div>
                </CardContent>
              </Card>

              {/* What's Been Shared */}
              <Card className="bg-slate-800/30 border-slate-700">
                <CardContent className="p-4">
                  <div className="flex items-start gap-3">
                    <Eye className="w-5 h-5 text-slate-400 mt-0.5" />
                    <div>
                      <div className="text-sm font-medium text-white mb-1">What's been shared</div>
                      <div className="text-sm text-slate-400">{workflow?.shared_with_summary}</div>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          </div>

          {/* Side Panel - Appointments & Documents OR Reviewer */}
          {showReviewer ? (
            <div className="lg:col-span-1">
              <Card className="bg-slate-800/50 border-slate-700 sticky top-20">
                <CardContent className="p-4">
                  <ReviewerPanel workflow={workflow} title="Governance: Patient Pathway" />
                </CardContent>
              </Card>
            </div>
          ) : (
            <div className="space-y-4">
              {/* Appointments */}
              <Card className="bg-slate-800/50 border-slate-700">
                <CardHeader className="pb-2">
                  <CardTitle className="text-white text-base flex items-center gap-2">
                    <Calendar className="w-4 h-4 text-rose-400" />
                    Appointments
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-2">
                    {appointments?.map(apt => (
                      <AppointmentCard key={apt.appointment_id} appointment={apt} />
                    ))}
                  </div>
                </CardContent>
              </Card>

              {/* Documents */}
              <Card className="bg-slate-800/50 border-slate-700">
                <CardHeader className="pb-2">
                  <CardTitle className="text-white text-base flex items-center gap-2">
                    <FileText className="w-4 h-4 text-rose-400" />
                    Documents
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-2">
                    {documents?.map(doc => (
                      <DocumentCard key={doc.document_id} doc={doc} />
                    ))}
                  </div>
                </CardContent>
              </Card>

              {/* Referral Info */}
              {referrals?.length > 0 && (
                <Card className="bg-slate-800/50 border-slate-700">
                  <CardHeader className="pb-2">
                    <CardTitle className="text-white text-base flex items-center gap-2">
                      <Stethoscope className="w-4 h-4 text-rose-400" />
                      Referral
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    {referrals.map(ref => (
                      <div key={ref.referral_id} className="space-y-2">
                        <div className="flex items-center gap-2">
                          <span className="text-sm text-slate-400">{ref.from_clinician}</span>
                          <ArrowRight className="w-4 h-4 text-slate-600" />
                          <span className="text-sm text-white">{ref.to_clinician}</span>
                        </div>
                        <div className="text-xs text-slate-500">{ref.reason}</div>
                        <Badge variant="outline" className="text-xs border-amber-500/50 text-amber-400">
                          {ref.urgency}
                        </Badge>
                      </div>
                    ))}
                  </CardContent>
                </Card>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default AssistedPatientDemo;
