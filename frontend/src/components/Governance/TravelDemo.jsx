import React, { useState, useEffect, useCallback } from 'react';
import { Link } from 'react-router-dom';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import { Badge } from '../ui/badge';
import { 
  Train,
  Send,
  MapPin,
  Clock,
  Ticket,
  FileText,
  CheckCircle2,
  XCircle,
  User,
  Users,
  MessageSquare,
  Shield,
  Eye,
  EyeOff,
  Loader2,
  ArrowLeft,
  AlertTriangle,
  Wallet,
  Share2,
  Lock,
  Receipt,
  ChevronRight,
  UserCheck,
  Package,
  Pill,
  Accessibility,
  ArrowRight,
  Download,
  Link as LinkIcon,
  Copy,
  ExternalLink,
  Building2
} from 'lucide-react';
import { ReviewerPanel } from './GovernanceViewer';

const API_URL = process.env.REACT_APP_BACKEND_URL;

// Provenance badge for journey credentials
const ProvenanceBadge = ({ level }) => {
  const config = {
    passenger_provided: { label: 'You Provided', color: 'bg-blue-500/20 text-blue-400 border-blue-500/30' },
    operator_issued: { label: 'Operator Issued', color: 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30' },
    station_confirmed: { label: 'Station Confirmed', color: 'bg-purple-500/20 text-purple-400 border-purple-500/30' },
    carer_linked: { label: 'Carer Linked', color: 'bg-amber-500/20 text-amber-400 border-amber-500/30' }
  };
  
  const { label, color } = config[level] || { label: level, color: 'bg-slate-500/20 text-slate-400' };
  
  return (
    <Badge variant="outline" className={`text-xs ${color}`}>
      {label}
    </Badge>
  );
};

// Sharing status badge
const SharingBadge = ({ status }) => {
  const config = {
    shared: { label: 'Shared', icon: Share2, color: 'bg-emerald-500/20 text-emerald-400' },
    withheld: { label: 'Private', icon: Lock, color: 'bg-slate-500/20 text-slate-400' },
    pending: { label: 'Pending', icon: Clock, color: 'bg-amber-500/20 text-amber-400' }
  };
  
  const { label, icon: Icon, color } = config[status] || config.withheld;
  
  return (
    <div className={`flex items-center gap-1 px-2 py-1 rounded text-xs ${color}`}>
      <Icon className="w-3 h-3" />
      {label}
    </div>
  );
};

// Wallet credential card
const WalletCredentialCard = ({ credential }) => (
  <div className={`p-4 rounded-lg border ${
    credential.sharing_status === 'shared' 
      ? 'bg-emerald-500/5 border-emerald-500/20' 
      : 'bg-slate-800/50 border-slate-700'
  }`}>
    <div className="flex items-start justify-between mb-2">
      <div className="flex items-center gap-2">
        <FileText className="w-4 h-4 text-slate-400" />
        <span className="font-medium text-white">{credential.title}</span>
      </div>
      <SharingBadge status={credential.sharing_status} />
    </div>
    
    <div className="text-sm text-slate-400 mb-2">{credential.summary}</div>
    <div className="text-xs text-slate-500 mb-3">{credential.custody_note}</div>
    
    <div className="flex items-center justify-between">
      <ProvenanceBadge level={credential.provenance_level} />
      <div className="text-xs text-slate-500">
        {credential.issued_by}
      </div>
    </div>
    
    {credential.shared_with?.length > 0 && (
      <div className="mt-3 pt-3 border-t border-slate-700/50">
        <div className="flex items-center gap-1 text-xs text-emerald-400">
          <Eye className="w-3 h-3" />
          Shared with: {credential.shared_with.join(', ')}
        </div>
      </div>
    )}
  </div>
);

// Actor access grant card
const ActorAccessCard = ({ grant }) => (
  <div className="p-4 rounded-lg border bg-slate-800/50 border-slate-700">
    <div className="flex items-center gap-2 mb-3">
      <UserCheck className="w-4 h-4 text-cyan-400" />
      <span className="font-medium text-white">{grant.actor_name}</span>
    </div>
    
    <div className="text-xs text-slate-500 mb-2">Purpose: {grant.purpose}</div>
    <div className="text-xs text-slate-600 mb-3">Granted by: {grant.granted_by}</div>
    
    <div className="space-y-2">
      <div>
        <div className="text-xs text-emerald-400 mb-1 flex items-center gap-1">
          <Eye className="w-3 h-3" /> May see:
        </div>
        <div className="flex flex-wrap gap-1">
          {grant.data_accessible?.map((item, i) => (
            <Badge key={`access-${i}`} variant="outline" className="text-xs border-emerald-500/30 text-emerald-400">
              {item}
            </Badge>
          ))}
        </div>
      </div>
      
      <div>
        <div className="text-xs text-rose-400 mb-1 flex items-center gap-1">
          <EyeOff className="w-3 h-3" /> Cannot see:
        </div>
        <div className="flex flex-wrap gap-1">
          {grant.data_excluded?.map((item, i) => (
            <Badge key={`excluded-${i}`} variant="outline" className="text-xs border-rose-500/30 text-rose-400">
              {item}
            </Badge>
          ))}
        </div>
      </div>
    </div>
  </div>
);

// Receipt pack entry
const ReceiptPackEntry = ({ entry, index }) => (
  <div className="flex gap-3 pb-4 border-b border-slate-700/50 last:border-0 last:pb-0">
    <div className="flex flex-col items-center">
      <div className="w-8 h-8 rounded-full bg-cyan-500/20 flex items-center justify-center text-cyan-400 text-sm font-medium">
        {index + 1}
      </div>
      {index < 6 && <div className="w-px h-full bg-slate-700 mt-2" />}
    </div>
    <div className="flex-1 pt-1">
      <div className="font-medium text-white mb-1">{entry.action}</div>
      <div className="text-sm text-slate-400 mb-2">
        {entry.actor} — {entry.outcome}
      </div>
      
      {entry.data_involved?.length > 0 && (
        <div className="mb-2">
          <div className="text-xs text-slate-500 mb-1">Shared:</div>
          <div className="flex flex-wrap gap-1">
            {entry.data_involved.map((item, i) => (
              <Badge key={`involved-${i}`} variant="outline" className="text-xs border-emerald-500/30 text-emerald-400">
                {item}
              </Badge>
            ))}
          </div>
        </div>
      )}
      
      {entry.data_withheld?.length > 0 && (
        <div className="mb-2">
          <div className="text-xs text-slate-500 mb-1">Withheld:</div>
          <div className="flex flex-wrap gap-1">
            {entry.data_withheld.map((item, i) => (
              <Badge key={`withheld-${i}`} variant="outline" className="text-xs border-slate-600 text-slate-500">
                {item}
              </Badge>
            ))}
          </div>
        </div>
      )}
      
      <div className="text-xs text-slate-600 font-mono">
        {entry.receipt_id} • {entry.journey_episode_ref}
      </div>
    </div>
  </div>
);

// Message bubble style helper
const getMessageBubbleStyle = (isUser, isDisruption) => {
  if (isUser) return 'bg-cyan-600 text-white rounded-br-sm';
  if (isDisruption) return 'bg-amber-500/20 text-amber-100 border border-amber-500/30 rounded-bl-sm';
  return 'bg-slate-800 text-white rounded-bl-sm';
};

// Message bubble
const MessageBubble = ({ message }) => {
  const isUser = message.is_user;
  const isDisruption = message.content?.includes('Platform change') || message.content?.includes('⚠️');

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div className={`max-w-[85%] ${isUser ? 'order-2' : 'order-1'}`}>
        <div className={`rounded-2xl px-4 py-3 ${getMessageBubbleStyle(isUser, isDisruption)}`}>
          {!isUser && (
            <div className={`text-xs mb-1 ${isDisruption ? 'text-amber-400' : 'text-slate-400'}`}>
              {message.sender}
            </div>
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

// Disruption alert banner
const DisruptionBanner = ({ notice }) => {
  if (!notice) return null;
  
  return (
    <Card className="bg-amber-500/10 border-amber-500/30">
      <CardContent className="p-4">
        <div className="flex items-start gap-3">
          <AlertTriangle className="w-6 h-6 text-amber-400 flex-shrink-0" />
          <div>
            <div className="text-white font-medium mb-1">{notice.disruption_type}</div>
            <div className="text-sm text-amber-200 mb-2">{notice.description}</div>
            <div className="flex items-center gap-4 text-xs">
              <span className="text-slate-400">
                Was: <span className="text-rose-400 line-through">{notice.original_value}</span>
              </span>
              <span className="text-slate-400">
                Now: <span className="text-emerald-400">{notice.revised_value}</span>
              </span>
            </div>
            <div className="text-xs text-amber-400/70 mt-2">
              Issued by {notice.issued_by}
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
};

// Receipt Pack Modal
const ReceiptPackModal = ({ isOpen, onClose, receiptPack }) => {
  if (!isOpen) return null;
  
  const sharedCount = receiptPack?.filter(r => r.data_involved?.length > 0).length || 0;
  const withheldCount = receiptPack?.filter(r => r.data_withheld?.length > 0).length || 0;
  
  return (
    <div className="fixed inset-0 bg-black/70 flex items-center justify-center z-50 p-4">
      <div className="bg-slate-900 border border-slate-700 rounded-xl max-w-2xl w-full max-h-[80vh] overflow-hidden">
        <div className="p-4 border-b border-slate-700 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Receipt className="w-5 h-5 text-cyan-400" />
            <span className="font-semibold text-white">Journey Receipt Pack</span>
          </div>
          <Button variant="ghost" size="sm" onClick={onClose} className="text-slate-400 hover:text-white">
            ✕
          </Button>
        </div>
        
        <div className="p-4 overflow-y-auto max-h-[calc(80vh-120px)]">
          <div className="mb-4 p-3 bg-slate-800/50 rounded-lg">
            <div className="text-sm text-slate-400 mb-2">
              This receipt pack documents each governance action in your journey. You may share this evidence with another party.
            </div>
            <div className="grid grid-cols-3 gap-2 text-xs">
              <div className="text-center p-2 bg-cyan-500/10 rounded">
                <div className="text-cyan-400 font-medium">{receiptPack?.length || 0}</div>
                <div className="text-slate-500">Total Actions</div>
              </div>
              <div className="text-center p-2 bg-emerald-500/10 rounded">
                <div className="text-emerald-400 font-medium">{sharedCount}</div>
                <div className="text-slate-500">With Shares</div>
              </div>
              <div className="text-center p-2 bg-slate-700 rounded">
                <div className="text-white font-medium">{withheldCount}</div>
                <div className="text-slate-500">With Withheld</div>
              </div>
            </div>
          </div>
          
          <div className="space-y-4">
            {receiptPack?.map((entry, i) => (
              <ReceiptPackEntry key={entry.receipt_id} entry={entry} index={i} />
            ))}
          </div>
        </div>
        
        <div className="p-4 border-t border-slate-700 bg-slate-800/30">
          <div className="text-xs text-slate-500 text-center">
            All actions recorded with evidence references. You may request a full audit trail at any time.
          </div>
        </div>
      </div>
    </div>
  );
};

// ==================== ESSENTIAL BAGGAGE COMPONENTS ====================

// Criticality badge for baggage items
const CriticalityBadge = ({ criticality }) => {
  const config = {
    high: { label: 'High', color: 'bg-rose-500' },
    medium: { label: 'Medium', color: 'bg-amber-500' },
    low: { label: 'Low', color: 'bg-slate-500' }
  };
  const { label, color } = config[criticality] || config.medium;
  return <Badge className={`${color} text-xs`}>{label}</Badge>;
};

// Status badge for baggage items
const BaggageStatusBadge = ({ status, routePath }) => {
  const config = {
    in_passenger_custody: { label: 'In Your Custody', color: 'bg-blue-500/20 text-blue-400' },
    origin_support_custody: { label: 'Origin Support Custody', color: 'bg-purple-500/20 text-purple-400' },
    handler_custody: { label: 'Handler Custody', color: 'bg-amber-500/20 text-amber-400' },
    destination_ready: { label: 'Ready for Collection', color: 'bg-emerald-500/20 text-emerald-400' },
    reunited: { label: 'Reunited', color: 'bg-emerald-500/20 text-emerald-400' },
    delayed: { label: 'Delayed - Rerouted', color: 'bg-rose-500/20 text-rose-400' }
  };
  const { label, color } = config[status] || { label: status, color: 'bg-slate-500/20 text-slate-400' };
  
  return (
    <div className={`flex items-center gap-1 px-2 py-1 rounded text-xs ${color}`}>
      {status === 'delayed' && <AlertTriangle className="w-3 h-3" />}
      {status === 'destination_ready' && <CheckCircle2 className="w-3 h-3" />}
      {label}
      {routePath === 'rerouted' && status !== 'delayed' && (
        <span className="text-amber-400 ml-1">(was rerouted)</span>
      )}
    </div>
  );
};

// Baggage item card
const BaggageItemCard = ({ item }) => {
  const getIcon = (type) => {
    if (type === 'Medical') return Pill;
    if (type === 'Mobility Equipment') return Accessibility;
    return Package;
  };
  const Icon = getIcon(item.item_type);
  
  return (
    <div className={`p-4 rounded-lg border ${
      item.status === 'delayed' 
        ? 'bg-rose-500/5 border-rose-500/20' 
        : item.status === 'destination_ready'
          ? 'bg-emerald-500/5 border-emerald-500/20'
          : 'bg-slate-800/50 border-slate-700'
    }`}>
      <div className="flex items-start justify-between mb-2">
        <div className="flex items-center gap-2">
          <Icon className={`w-4 h-4 ${item.item_type === 'Medical' ? 'text-rose-400' : 'text-cyan-400'}`} />
          <span className="font-medium text-white">{item.title}</span>
        </div>
        <CriticalityBadge criticality={item.criticality} />
      </div>
      
      <div className="text-xs text-slate-500 mb-2">{item.item_type}</div>
      
      <BaggageStatusBadge status={item.status} routePath={item.route_path} />
      
      <div className="mt-3 space-y-2 text-sm">
        <div className="flex justify-between">
          <span className="text-slate-500">Current Custodian</span>
          <span className="text-white">{item.current_custodian}</span>
        </div>
        <div className="flex justify-between">
          <span className="text-slate-500">Location</span>
          <span className="text-slate-300">{item.custody_location}</span>
        </div>
        {item.next_handoff && (
          <div className="flex justify-between">
            <span className="text-slate-500">Next</span>
            <span className="text-cyan-400">{item.next_handoff}</span>
          </div>
        )}
      </div>
      
      <div className="mt-3 pt-3 border-t border-slate-700/50">
        <div className="text-xs text-slate-500 mb-1">Handling Requirements:</div>
        <div className="flex flex-wrap gap-1">
          {item.handling_requirements?.map((req, i) => (
            <Badge key={`req-${i}`} variant="outline" className="text-xs border-slate-600 text-slate-400">
              {req}
            </Badge>
          ))}
        </div>
      </div>
      
      {item.passenger_notes && (
        <div className="mt-2 text-xs text-slate-400 italic">
          Note: {item.passenger_notes}
        </div>
      )}
    </div>
  );
};

// Custody chain visualization
const CustodyChainView = ({ custodyChain }) => (
  <div className="space-y-3">
    {custodyChain?.map((record, i) => (
      <div key={record.record_id} className="flex gap-3">
        <div className="flex flex-col items-center">
          <div className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium ${
            record.status === 'delayed' 
              ? 'bg-rose-500/20 text-rose-400'
              : record.status === 'destination_ready'
                ? 'bg-emerald-500/20 text-emerald-400'
                : 'bg-cyan-500/20 text-cyan-400'
          }`}>
            {i + 1}
          </div>
          {i < custodyChain.length - 1 && <div className="w-px h-full bg-slate-700 mt-2" />}
        </div>
        <div className="flex-1 pt-1 pb-3">
          <div className="font-medium text-white">{record.custody_location}</div>
          <div className="text-sm text-slate-400">{record.custodian}</div>
          <div className="text-xs text-slate-500 mt-1">{record.action}</div>
          {record.item_title !== 'All essential baggage' && (
            <Badge variant="outline" className="mt-2 text-xs border-amber-500/30 text-amber-400">
              {record.item_title}
            </Badge>
          )}
        </div>
      </div>
    ))}
  </div>
);

// Baggage actor access card
const BaggageActorCard = ({ access }) => (
  <div className="p-4 rounded-lg border bg-slate-800/50 border-slate-700">
    <div className="flex items-center gap-2 mb-3">
      <UserCheck className="w-4 h-4 text-cyan-400" />
      <span className="font-medium text-white">{access.actor_name}</span>
    </div>
    
    <div className="text-xs text-slate-500 mb-2">Purpose: {access.purpose}</div>
    
    <div className="space-y-2">
      <div>
        <div className="text-xs text-emerald-400 mb-1 flex items-center gap-1">
          <Eye className="w-3 h-3" /> May see:
        </div>
        <div className="flex flex-wrap gap-1">
          {access.details_visible?.map((item, i) => (
            <Badge key={`visible-${i}`} variant="outline" className="text-xs border-emerald-500/30 text-emerald-400">
              {item}
            </Badge>
          ))}
        </div>
      </div>
      
      {access.details_excluded?.length > 0 && (
        <div>
          <div className="text-xs text-rose-400 mb-1 flex items-center gap-1">
            <EyeOff className="w-3 h-3" /> Cannot see:
          </div>
          <div className="flex flex-wrap gap-1">
            {access.details_excluded.map((item, i) => (
              <Badge key={`excluded-${i}`} variant="outline" className="text-xs border-rose-500/30 text-rose-400">
                {item}
              </Badge>
            ))}
          </div>
        </div>
      )}
    </div>
  </div>
);

// Baggage receipt entry
const BaggageReceiptEntry = ({ entry, index }) => (
  <div className="flex gap-3 pb-4 border-b border-slate-700/50 last:border-0 last:pb-0">
    <div className="flex flex-col items-center">
      <div className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium ${
        entry.action.includes('Delay') ? 'bg-rose-500/20 text-rose-400' : 'bg-cyan-500/20 text-cyan-400'
      }`}>
        {index + 1}
      </div>
      {index < 5 && <div className="w-px h-full bg-slate-700 mt-2" />}
    </div>
    <div className="flex-1 pt-1">
      <div className="font-medium text-white mb-1">{entry.action}</div>
      <div className="text-sm text-slate-400 mb-2">{entry.actor} — {entry.outcome}</div>
      
      <div className="flex flex-wrap gap-1 mb-2">
        {entry.items_involved?.map((item, i) => (
          <Badge key={`item-${i}`} variant="outline" className="text-xs border-emerald-500/30 text-emerald-400">
            {item}
          </Badge>
        ))}
      </div>
      
      {entry.data_withheld?.length > 0 && (
        <div className="flex flex-wrap gap-1 mb-2">
          <span className="text-xs text-slate-500">Withheld:</span>
          {entry.data_withheld.map((item, i) => (
            <Badge key={`withheld-${i}`} variant="outline" className="text-xs border-slate-600 text-slate-500">
              {item}
            </Badge>
          ))}
        </div>
      )}
      
      <div className="text-xs text-slate-600 font-mono">
        {entry.receipt_id} • {entry.baggage_episode_ref}
      </div>
    </div>
  </div>
);

// Baggage delay banner
const BaggageDelayBanner = ({ notice }) => {
  if (!notice) return null;
  
  return (
    <Card className="bg-rose-500/10 border-rose-500/30">
      <CardContent className="p-4">
        <div className="flex items-start gap-3">
          <AlertTriangle className="w-6 h-6 text-rose-400 flex-shrink-0" />
          <div>
            <div className="text-white font-medium mb-1">{notice.delay_type}</div>
            <div className="text-sm text-rose-200 mb-2">{notice.description}</div>
            <div className="flex items-center gap-4 text-xs">
              <span className="text-slate-400">
                Original ETA: <span className="text-slate-300">{notice.original_eta}</span>
              </span>
              <ArrowRight className="w-3 h-3 text-slate-500" />
              <span className="text-slate-400">
                Revised ETA: <span className="text-emerald-400">{notice.revised_eta}</span>
              </span>
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
};

// Baggage Receipt Pack Modal
const BaggageReceiptModal = ({ isOpen, onClose, receipts }) => {
  if (!isOpen) return null;
  
  return (
    <div className="fixed inset-0 bg-black/70 flex items-center justify-center z-50 p-4">
      <div className="bg-slate-900 border border-slate-700 rounded-xl max-w-2xl w-full max-h-[80vh] overflow-hidden">
        <div className="p-4 border-b border-slate-700 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Package className="w-5 h-5 text-cyan-400" />
            <span className="font-semibold text-white">Baggage Evidence Pack</span>
          </div>
          <Button variant="ghost" size="sm" onClick={onClose} className="text-slate-400 hover:text-white">
            ✕
          </Button>
        </div>
        
        <div className="p-4 overflow-y-auto max-h-[calc(80vh-120px)]">
          <div className="mb-4 p-3 bg-slate-800/50 rounded-lg">
            <div className="text-sm text-slate-400 mb-2">
              This evidence pack documents each governed handoff for your essential baggage.
            </div>
            <div className="grid grid-cols-3 gap-2 text-xs">
              <div className="text-center p-2 bg-cyan-500/10 rounded">
                <div className="text-cyan-400 font-medium">{receipts?.length || 0}</div>
                <div className="text-slate-500">Handoffs</div>
              </div>
              <div className="text-center p-2 bg-emerald-500/10 rounded">
                <div className="text-emerald-400 font-medium">3</div>
                <div className="text-slate-500">Items</div>
              </div>
              <div className="text-center p-2 bg-rose-500/10 rounded">
                <div className="text-rose-400 font-medium">1</div>
                <div className="text-slate-500">Rerouted</div>
              </div>
            </div>
          </div>
          
          <div className="space-y-4">
            {receipts?.map((entry, i) => (
              <BaggageReceiptEntry key={entry.receipt_id} entry={entry} index={i} />
            ))}
          </div>
        </div>
        
        <div className="p-4 border-t border-slate-700 bg-slate-800/30">
          <div className="text-xs text-slate-500 text-center">
            All custody transfers recorded with baggage episode references.
          </div>
        </div>
      </div>
    </div>
  );
};

// Share Evidence Pack Modal
const ShareEvidencePackModal = ({ isOpen, onClose }) => {
  const [selectedAudience, setSelectedAudience] = useState('passenger');
  const [shareLink, setShareLink] = useState(null);
  const [evidencePack, setEvidencePack] = useState(null);
  const [loading, setLoading] = useState(false);
  const [copied, setCopied] = useState(false);
  const [activeTab, setActiveTab] = useState('preview');

  const audiences = [
    { 
      id: 'passenger', 
      label: 'Passenger (Full View)', 
      icon: User,
      description: 'Full visibility of your baggage, custody chain, and handling details'
    },
    { 
      id: 'insurer_support', 
      label: 'Insurer / Support', 
      icon: Building2,
      description: 'Claim-relevant info: status, delays, ETA changes. No handling specifics.'
    },
    { 
      id: 'operations', 
      label: 'Operations', 
      icon: Package,
      description: 'Handling requirements and logistics. No personal data.'
    }
  ];

  const loadPreview = useCallback(async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API_URL}/api/governance/travel/baggage/evidence-pack?audience=${selectedAudience}`);
      if (res.ok) {
        const data = await res.json();
        setEvidencePack(data);
      }
    } catch (err) {
      console.error('Failed to load evidence pack:', err);
    } finally {
      setLoading(false);
    }
  }, [selectedAudience]);

  useEffect(() => {
    if (isOpen) {
      loadPreview();
    }
  }, [isOpen, selectedAudience, loadPreview]);

  const createShareLink = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API_URL}/api/governance/travel/baggage/share?audience=${selectedAudience}&expiry_hours=48`, {
        method: 'POST'
      });
      if (res.ok) {
        const data = await res.json();
        setShareLink(data);
      }
    } catch (err) {
      console.error('Failed to create share link:', err);
    } finally {
      setLoading(false);
    }
  };

  const copyLink = () => {
    if (shareLink) {
      navigator.clipboard.writeText(`${window.location.origin}${shareLink.share_url_hint}?audience=${selectedAudience}`);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  const downloadPDF = async () => {
    // In production, this would generate a real PDF
    // For demo, we'll create a text-based summary
    try {
      const res = await fetch(`${API_URL}/api/governance/travel/baggage/evidence-pack/pdf-content?audience=${selectedAudience}`);
      if (res.ok) {
        const data = await res.json();
        const content = `
ESSENTIAL BAGGAGE EVIDENCE PACK
===============================
${data.subtitle}
Generated: ${new Date(data.generated).toLocaleString()}
Journey Reference: ${data.journey_ref}

SUMMARY
-------
Total Items: ${data.summary.total_items}
Delivered: ${data.summary.delivered}
Rerouted: ${data.summary.rerouted}
Custody Transfers: ${data.summary.custody_transfers}

ITEMS
-----
${data.items.map(item => `• ${item.title} (${item.type})
  Status: ${item.status}${item.rerouted ? ' [REROUTED]' : ''}
  ${item.criticality ? `Criticality: ${item.criticality}` : ''}
  ${item.handling ? `Handling: ${item.handling.join(', ')}` : ''}`).join('\n\n')}

CUSTODY CHAIN
-------------
${data.custody_chain.map(c => `${c.step}. ${c.location} - ${c.custodian}
   ${c.action}`).join('\n\n')}

DISCLOSURE NOTICE
-----------------
${data.disclosure_notice}

${data.visibility_note}

---
${data.footer}
        `;
        
        const blob = new Blob([content], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `baggage-evidence-${selectedAudience}-${Date.now()}.txt`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
      }
    } catch (err) {
      console.error('Failed to download evidence pack:', err);
    }
  };

  if (!isOpen) return null;

  const selectedAudienceInfo = audiences.find(a => a.id === selectedAudience);

  return (
    <div className="fixed inset-0 bg-black/70 flex items-center justify-center z-50 p-4">
      <div className="bg-slate-900 border border-slate-700 rounded-xl max-w-3xl w-full max-h-[85vh] overflow-hidden">
        {/* Header */}
        <div className="p-4 border-b border-slate-700 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Share2 className="w-5 h-5 text-cyan-400" />
            <span className="font-semibold text-white">Share Evidence Pack</span>
          </div>
          <Button variant="ghost" size="sm" onClick={onClose} className="text-slate-400 hover:text-white">
            ✕
          </Button>
        </div>

        {/* Audience Selection */}
        <div className="p-4 border-b border-slate-700 bg-slate-800/30">
          <div className="text-sm text-slate-400 mb-3">Select audience (bounded disclosure applies):</div>
          <div className="grid grid-cols-3 gap-2">
            {audiences.map(aud => (
              <button
                key={aud.id}
                onClick={() => { setSelectedAudience(aud.id); setShareLink(null); }}
                className={`p-3 rounded-lg border text-left transition-colors ${
                  selectedAudience === aud.id
                    ? 'bg-cyan-500/20 border-cyan-500/50 text-white'
                    : 'bg-slate-800/50 border-slate-700 text-slate-400 hover:border-slate-600'
                }`}
                data-testid={`audience-${aud.id}`}
              >
                <div className="flex items-center gap-2 mb-1">
                  <aud.icon className="w-4 h-4" />
                  <span className="font-medium text-sm">{aud.label}</span>
                </div>
                <div className="text-xs text-slate-500">{aud.description}</div>
              </button>
            ))}
          </div>
        </div>

        {/* Tabs */}
        <div className="flex border-b border-slate-700">
          <button
            onClick={() => setActiveTab('preview')}
            className={`flex-1 py-2 px-4 text-sm font-medium transition-colors ${
              activeTab === 'preview' ? 'text-cyan-400 border-b-2 border-cyan-400' : 'text-slate-400 hover:text-white'
            }`}
          >
            Preview
          </button>
          <button
            onClick={() => setActiveTab('share')}
            className={`flex-1 py-2 px-4 text-sm font-medium transition-colors ${
              activeTab === 'share' ? 'text-cyan-400 border-b-2 border-cyan-400' : 'text-slate-400 hover:text-white'
            }`}
          >
            Share Link
          </button>
        </div>

        {/* Content */}
        <div className="p-4 overflow-y-auto max-h-[calc(85vh-280px)]">
          {loading ? (
            <div className="flex items-center justify-center py-12">
              <Loader2 className="w-8 h-8 animate-spin text-cyan-400" />
            </div>
          ) : activeTab === 'preview' && evidencePack ? (
            <div className="space-y-4">
              {/* Visibility Notice */}
              <div className="p-3 bg-slate-800/50 rounded-lg border border-slate-700">
                <div className="flex items-start gap-2">
                  <Eye className="w-4 h-4 text-cyan-400 mt-0.5" />
                  <div>
                    <div className="text-sm font-medium text-white mb-1">{evidencePack.audience_label}</div>
                    <div className="text-xs text-slate-400">{evidencePack.visibility_note}</div>
                  </div>
                </div>
              </div>

              {/* Summary */}
              <div className="grid grid-cols-4 gap-2">
                <div className="text-center p-3 bg-slate-800/50 rounded-lg">
                  <div className="text-lg font-bold text-white">{evidencePack.summary.total_items}</div>
                  <div className="text-xs text-slate-500">Items</div>
                </div>
                <div className="text-center p-3 bg-emerald-500/10 rounded-lg">
                  <div className="text-lg font-bold text-emerald-400">{evidencePack.summary.items_delivered}</div>
                  <div className="text-xs text-slate-500">Delivered</div>
                </div>
                <div className="text-center p-3 bg-amber-500/10 rounded-lg">
                  <div className="text-lg font-bold text-amber-400">{evidencePack.summary.items_rerouted}</div>
                  <div className="text-xs text-slate-500">Rerouted</div>
                </div>
                <div className="text-center p-3 bg-cyan-500/10 rounded-lg">
                  <div className="text-lg font-bold text-cyan-400">{evidencePack.summary.custody_transfers}</div>
                  <div className="text-xs text-slate-500">Transfers</div>
                </div>
              </div>

              {/* Items */}
              <div>
                <div className="text-sm font-medium text-white mb-2">Items</div>
                <div className="space-y-2">
                  {evidencePack.items.map(item => (
                    <div key={item.item_id} className="p-3 bg-slate-800/50 rounded-lg border border-slate-700">
                      <div className="flex items-center justify-between mb-1">
                        <span className="font-medium text-white">{item.title}</span>
                        <Badge className={item.was_rerouted ? 'bg-amber-500' : 'bg-emerald-500'}>
                          {item.status_label}
                        </Badge>
                      </div>
                      <div className="text-xs text-slate-500">{item.item_type}</div>
                      {item.criticality && (
                        <div className="text-xs text-slate-400 mt-1">Criticality: {item.criticality}</div>
                      )}
                      {item.handling_requirements && (
                        <div className="flex flex-wrap gap-1 mt-2">
                          {item.handling_requirements.map((req) => (
                            <Badge key={`${item.item_id}-${req}`} variant="outline" className="text-xs border-slate-600 text-slate-400">
                              {req}
                            </Badge>
                          ))}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>

              {/* Custody Chain */}
              <div>
                <div className="text-sm font-medium text-white mb-2">Custody Chain</div>
                <div className="space-y-2">
                  {evidencePack.custody_chain.map(record => (
                    <div key={record.step} className="flex gap-3 items-start">
                      <div className="w-6 h-6 rounded-full bg-cyan-500/20 flex items-center justify-center text-cyan-400 text-xs font-medium flex-shrink-0">
                        {record.step}
                      </div>
                      <div className="flex-1">
                        <div className="text-sm text-white">{record.location}</div>
                        <div className="text-xs text-slate-500">{record.custodian} — {record.action}</div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Disclosure Notice */}
              <div className="p-3 bg-slate-800/30 rounded-lg border border-slate-700/50">
                <div className="text-xs text-slate-400">{evidencePack.disclosure_notice}</div>
              </div>
            </div>
          ) : activeTab === 'share' ? (
            <div className="space-y-4">
              {/* Share Link Section */}
              <div className="p-4 bg-slate-800/50 rounded-lg border border-slate-700">
                <div className="text-sm font-medium text-white mb-2">Create Expiring Share Link</div>
                <div className="text-xs text-slate-400 mb-4">
                  Generate a time-limited link for {selectedAudienceInfo?.label}. Link expires in 48 hours and allows up to 10 accesses.
                </div>
                
                {shareLink ? (
                  <div className="space-y-3">
                    <div className="flex items-center gap-2 p-2 bg-slate-900 rounded border border-slate-700">
                      <LinkIcon className="w-4 h-4 text-cyan-400" />
                      <code className="flex-1 text-xs text-cyan-400 truncate">
                        {window.location.origin}{shareLink.share_url_hint}
                      </code>
                      <Button size="sm" variant="ghost" onClick={copyLink} className="text-slate-400 hover:text-white">
                        {copied ? <CheckCircle2 className="w-4 h-4 text-emerald-400" /> : <Copy className="w-4 h-4" />}
                      </Button>
                    </div>
                    <div className="grid grid-cols-2 gap-2 text-xs">
                      <div className="text-slate-500">Share ID: <span className="text-slate-300">{shareLink.share_id}</span></div>
                      <div className="text-slate-500">Expires: <span className="text-amber-400">{new Date(shareLink.expires_at).toLocaleString()}</span></div>
                    </div>
                  </div>
                ) : (
                  <Button onClick={createShareLink} className="bg-cyan-600 hover:bg-cyan-700" data-testid="create-share-link-btn">
                    <LinkIcon className="w-4 h-4 mr-2" />
                    Create Share Link
                  </Button>
                )}
              </div>

              {/* Download Section */}
              <div className="p-4 bg-slate-800/50 rounded-lg border border-slate-700">
                <div className="text-sm font-medium text-white mb-2">Download Evidence Pack</div>
                <div className="text-xs text-slate-400 mb-4">
                  Download a copy of the evidence pack for {selectedAudienceInfo?.label}. Bounded disclosure is preserved.
                </div>
                <Button onClick={downloadPDF} variant="outline" className="border-slate-600 text-slate-300 hover:text-white" data-testid="download-evidence-btn">
                  <Download className="w-4 h-4 mr-2" />
                  Download Evidence Pack
                </Button>
              </div>
            </div>
          ) : null}
        </div>

        {/* Footer */}
        <div className="p-4 border-t border-slate-700 bg-slate-800/30">
          <div className="text-xs text-slate-500 text-center">
            Shared under KATLAS governance with bounded disclosure. Each audience sees only what you authorised.
          </div>
        </div>
      </div>
    </div>
  );
};

// Baggage message bubble
const BaggageMessageBubble = ({ message }) => {
  const isUser = message.is_user;
  const isAlert = message.content?.includes('⚠️') || message.content?.includes('rerouted');

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div className={`max-w-[85%] ${isUser ? 'order-2' : 'order-1'}`}>
        <div className={`rounded-2xl px-4 py-3 ${
          isUser 
            ? 'bg-cyan-600 text-white rounded-br-sm' 
            : isAlert
              ? 'bg-rose-500/20 text-rose-100 border border-rose-500/30 rounded-bl-sm'
              : 'bg-slate-800 text-white rounded-bl-sm'
        }`}>
          {!isUser && (
            <div className={`text-xs mb-1 ${isAlert ? 'text-rose-400' : 'text-slate-400'}`}>
              {message.sender}
            </div>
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

// ==================== END BAGGAGE COMPONENTS ====================

// Journey progress display
const JourneyProgress = ({ journey }) => {
  const hasDisruption = journey?.revised_platform;
  
  return (
    <div className="space-y-4">
      <div className="flex items-center gap-4">
        <div className="text-center">
          <div className="text-lg font-bold text-white">{journey?.origin?.split(' ')[0]}</div>
          <div className="text-xs text-slate-500">
            {journey?.departure_time ? new Date(journey.departure_time).toLocaleTimeString([], {hour: '2-digit', minute: '2-digit'}) : ''}
          </div>
          <div className={`text-xs mt-1 ${hasDisruption ? 'text-amber-400' : 'text-slate-500'}`}>
            {hasDisruption ? journey.revised_platform : journey?.original_platform}
          </div>
        </div>
        <div className="flex-1 flex items-center">
          <div className="flex-1 border-t border-dashed border-slate-600"></div>
          <Train className="w-4 h-4 text-cyan-400 mx-2" />
          <div className="flex-1 border-t border-dashed border-slate-600"></div>
        </div>
        <div className="text-center">
          <div className="text-lg font-bold text-white">{journey?.destination?.split(' ')[0]}</div>
          <div className={`text-xs ${hasDisruption ? 'text-amber-400' : 'text-slate-500'}`}>
            {hasDisruption 
              ? new Date(journey.revised_arrival_time).toLocaleTimeString([], {hour: '2-digit', minute: '2-digit'})
              : journey?.arrival_time ? new Date(journey.arrival_time).toLocaleTimeString([], {hour: '2-digit', minute: '2-digit'}) : ''
            }
            {hasDisruption && <span className="text-xs text-slate-500 line-through ml-1">
              ({new Date(journey.arrival_time).toLocaleTimeString([], {hour: '2-digit', minute: '2-digit'})})
            </span>}
          </div>
        </div>
      </div>
      <div className="flex items-center gap-2 text-sm text-slate-400">
        <Ticket className="w-4 h-4" />
        {journey?.service_type} · {journey?.ticket_reference}
      </div>
    </div>
  );
};

const AssistedTravelDemo = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [inputMessage, setInputMessage] = useState('');
  const [showReviewer, setShowReviewer] = useState(false);
  const [showReceiptPack, setShowReceiptPack] = useState(false);
  const [showBaggageReceiptPack, setShowBaggageReceiptPack] = useState(false);
  const [showShareModal, setShowShareModal] = useState(false);
  const [activeTab, setActiveTab] = useState('wallet');
  const [baggageSubTab, setBaggageSubTab] = useState('items');

  useEffect(() => {
    const loadDemo = async () => {
      try {
        const res = await fetch(`${API_URL}/api/governance/travel/demo`);
        if (res.ok) {
          const json = await res.json();
          setData(json);
        }
      } catch (err) {
        console.error('Failed to load travel demo:', err);
      } finally {
        setLoading(false);
      }
    };
    loadDemo();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []); // Intentionally empty - load once on mount

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-900 to-slate-800 flex items-center justify-center">
        <Loader2 className="w-8 h-8 animate-spin text-cyan-400" />
      </div>
    );
  }

  const { 
    workflow, journey, wallet_credentials, actor_access_grants, 
    disruption_notice, receipt_pack, messages,
    baggage_items, baggage_custody_chain, baggage_receipts,
    baggage_actor_access, baggage_delay_notice, baggage_messages
  } = data || {};

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-900 to-slate-800">
      {/* Header */}
      <header className="border-b border-slate-800 bg-slate-900/50 backdrop-blur sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link to="/demos" className="text-slate-400 hover:text-white" data-testid="back-to-demos">
              <ArrowLeft className="w-5 h-5" />
            </Link>
            <div className="flex items-center gap-2">
              <Train className="w-5 h-5 text-cyan-400" />
              <span className="font-semibold text-white">Assisted Travel Advisor</span>
            </div>
            <Badge variant="outline" className="border-cyan-500/50 text-cyan-400">
              Wallet-Centric
            </Badge>
          </div>
          <div className="flex items-center gap-2">
            <Button
              variant="outline"
              size="sm"
              onClick={() => setShowReceiptPack(true)}
              className="border-slate-600 text-slate-400 hover:text-white"
              data-testid="view-receipt-pack-btn"
            >
              <Receipt className="w-4 h-4 mr-2" />
              Receipt Pack
            </Button>
            <Button
              variant="outline"
              size="sm"
              onClick={() => setShowReviewer(!showReviewer)}
              className={`border-slate-600 ${showReviewer ? 'bg-cyan-600 text-white border-cyan-600' : 'text-slate-400'}`}
              data-testid="toggle-governance-btn"
            >
              <Shield className="w-4 h-4 mr-2" />
              {showReviewer ? 'Hide Governance' : 'Show Governance'}
            </Button>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 py-6">
        <div className={`grid gap-6 ${showReviewer ? 'lg:grid-cols-2' : 'lg:grid-cols-3'}`}>
          
          {/* Main Panel */}
          <div className={showReviewer ? 'lg:col-span-1' : 'lg:col-span-2'}>
            <div className="space-y-4">
              
              {/* Status Banner */}
              <Card className="bg-cyan-500/10 border-cyan-500/30">
                <CardContent className="p-4">
                  <div className="flex items-center gap-3">
                    <CheckCircle2 className="w-6 h-6 text-cyan-400" />
                    <div>
                      <div className="text-white font-medium">{workflow?.status}</div>
                      <div className="text-sm text-cyan-400">{workflow?.next_expected_action}</div>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Disruption Alert */}
              <DisruptionBanner notice={disruption_notice} />

              {/* Journey Summary */}
              <Card className="bg-slate-800/50 border-slate-700">
                <CardHeader className="pb-2">
                  <CardTitle className="text-white text-base flex items-center gap-2">
                    <MapPin className="w-4 h-4 text-cyan-400" />
                    Your Journey
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <JourneyProgress journey={journey} />
                </CardContent>
              </Card>

              {/* Tab Navigation */}
              <div className="flex gap-2 p-1 bg-slate-800/50 rounded-lg">
                {[
                  { id: 'wallet', label: 'My Wallet', icon: Wallet },
                  { id: 'access', label: 'Who Sees What', icon: Users },
                  { id: 'baggage', label: 'Essential Baggage', icon: Package },
                  { id: 'messages', label: 'Messages', icon: MessageSquare }
                ].map(tab => (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id)}
                    className={`flex-1 flex items-center justify-center gap-2 py-2 px-3 rounded-md text-sm transition-colors ${
                      activeTab === tab.id 
                        ? 'bg-cyan-600 text-white' 
                        : 'text-slate-400 hover:text-white hover:bg-slate-700'
                    }`}
                    data-testid={`tab-${tab.id}`}
                  >
                    <tab.icon className="w-4 h-4" />
                    {tab.label}
                  </button>
                ))}
              </div>

              {/* Wallet Tab */}
              {activeTab === 'wallet' && (
                <Card className="bg-slate-800/50 border-slate-700">
                  <CardHeader className="pb-2">
                    <CardTitle className="text-white text-base flex items-center gap-2">
                      <Wallet className="w-4 h-4 text-cyan-400" />
                      Your Journey Wallet
                      <Badge variant="outline" className="ml-auto border-slate-600 text-slate-400">
                        {wallet_credentials?.length || 0} credentials
                      </Badge>
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-sm text-slate-400 mb-4">
                      You hold these credentials. You decide what to share with whom.
                    </div>
                    <div className="space-y-3" data-testid="wallet-credentials">
                      {wallet_credentials?.map(cred => (
                        <WalletCredentialCard key={cred.credential_id} credential={cred} />
                      ))}
                    </div>
                  </CardContent>
                </Card>
              )}

              {/* Access Tab */}
              {activeTab === 'access' && (
                <Card className="bg-slate-800/50 border-slate-700">
                  <CardHeader className="pb-2">
                    <CardTitle className="text-white text-base flex items-center gap-2">
                      <Users className="w-4 h-4 text-cyan-400" />
                      Who Can See What
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-sm text-slate-400 mb-4">
                      Different actors see different information based on your authorisation.
                    </div>
                    <div className="space-y-3" data-testid="actor-access-grants">
                      {actor_access_grants?.map((grant, i) => (
                        <ActorAccessCard key={`grant-${i}`} grant={grant} />
                      ))}
                    </div>
                  </CardContent>
                </Card>
              )}

              {/* Essential Baggage Tab */}
              {activeTab === 'baggage' && (
                <div className="space-y-4" data-testid="baggage-tab-content">
                  {/* Baggage Delay Notice */}
                  <BaggageDelayBanner notice={baggage_delay_notice} />
                  
                  {/* Baggage Sub-tabs */}
                  <div className="flex gap-2 p-1 bg-slate-800/30 rounded-lg">
                    {[
                      { id: 'items', label: 'My Items', icon: Package },
                      { id: 'custody', label: 'Custody Chain', icon: ArrowRight },
                      { id: 'access', label: 'Who Sees What', icon: Users },
                      { id: 'messages', label: 'Baggage Messages', icon: MessageSquare }
                    ].map(tab => (
                      <button
                        key={tab.id}
                        onClick={() => setBaggageSubTab(tab.id)}
                        className={`flex-1 flex items-center justify-center gap-2 py-2 px-3 rounded-md text-xs transition-colors ${
                          baggageSubTab === tab.id 
                            ? 'bg-slate-700 text-white' 
                            : 'text-slate-500 hover:text-white hover:bg-slate-700/50'
                        }`}
                        data-testid={`baggage-subtab-${tab.id}`}
                      >
                        <tab.icon className="w-3 h-3" />
                        {tab.label}
                      </button>
                    ))}
                  </div>

                  {/* Baggage Items Sub-tab */}
                  {baggageSubTab === 'items' && (
                    <Card className="bg-slate-800/50 border-slate-700">
                      <CardHeader className="pb-2">
                        <CardTitle className="text-white text-base flex items-center gap-2">
                          <Package className="w-4 h-4 text-cyan-400" />
                          Your Essential Baggage
                          <Badge variant="outline" className="ml-auto border-slate-600 text-slate-400">
                            {baggage_items?.length || 0} items
                          </Badge>
                        </CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="text-sm text-slate-400 mb-4">
                          You declared these items and authorised their handling scope. Each custodian sees only what you permitted.
                        </div>
                        <div className="space-y-3" data-testid="baggage-items-list">
                          {baggage_items?.map(item => (
                            <BaggageItemCard key={item.item_id} item={item} />
                          ))}
                        </div>
                        <div className="mt-4 pt-4 border-t border-slate-700 flex gap-2">
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => setShowBaggageReceiptPack(true)}
                            className="flex-1 justify-center border-slate-600 text-slate-300 hover:text-white"
                            data-testid="view-baggage-receipts-btn"
                          >
                            <Receipt className="w-4 h-4 mr-2" />
                            View Evidence
                          </Button>
                          <Button
                            size="sm"
                            onClick={() => setShowShareModal(true)}
                            className="flex-1 justify-center bg-cyan-600 hover:bg-cyan-700"
                            data-testid="share-evidence-btn"
                          >
                            <Share2 className="w-4 h-4 mr-2" />
                            Share
                          </Button>
                        </div>
                      </CardContent>
                    </Card>
                  )}

                  {/* Custody Chain Sub-tab */}
                  {baggageSubTab === 'custody' && (
                    <Card className="bg-slate-800/50 border-slate-700">
                      <CardHeader className="pb-2">
                        <CardTitle className="text-white text-base flex items-center gap-2">
                          <Shield className="w-4 h-4 text-cyan-400" />
                          Custody Chain
                        </CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="text-sm text-slate-400 mb-4">
                          Each custody transfer is recorded with bounded disclosure. Handlers only see handling requirements—not medical details or your personal information.
                        </div>
                        <div data-testid="baggage-custody-chain">
                          <CustodyChainView custodyChain={baggage_custody_chain} />
                        </div>
                      </CardContent>
                    </Card>
                  )}

                  {/* Baggage Access Sub-tab */}
                  {baggageSubTab === 'access' && (
                    <Card className="bg-slate-800/50 border-slate-700">
                      <CardHeader className="pb-2">
                        <CardTitle className="text-white text-base flex items-center gap-2">
                          <Users className="w-4 h-4 text-cyan-400" />
                          Who Sees What (Baggage)
                        </CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="text-sm text-slate-400 mb-4">
                          Each actor involved in your baggage handling sees only what you authorised for their role.
                        </div>
                        <div className="space-y-3" data-testid="baggage-actor-access">
                          {baggage_actor_access?.map((access, i) => (
                            <BaggageActorCard key={`baggage-access-${i}`} access={access} />
                          ))}
                        </div>
                      </CardContent>
                    </Card>
                  )}

                  {/* Baggage Messages Sub-tab */}
                  {baggageSubTab === 'messages' && (
                    <Card className="bg-slate-800/50 border-slate-700">
                      <CardHeader className="pb-2">
                        <CardTitle className="text-white text-base flex items-center gap-2">
                          <MessageSquare className="w-4 h-4 text-cyan-400" />
                          Baggage Updates
                        </CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="space-y-3 max-h-96 overflow-y-auto" data-testid="baggage-messages-list">
                          {baggage_messages?.map(msg => (
                            <BaggageMessageBubble key={msg.message_id} message={msg} />
                          ))}
                        </div>
                      </CardContent>
                    </Card>
                  )}
                </div>
              )}

              {/* Messages Tab */}
              {activeTab === 'messages' && (
                <Card className="bg-slate-800/50 border-slate-700">
                  <CardHeader className="pb-2">
                    <CardTitle className="text-white text-base flex items-center gap-2">
                      <MessageSquare className="w-4 h-4 text-cyan-400" />
                      Messages
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3 mb-4 max-h-96 overflow-y-auto" data-testid="messages-list">
                      {messages?.map(msg => (
                        <MessageBubble key={msg.message_id} message={msg} />
                      ))}
                    </div>
                    <div className="flex gap-2">
                      <input
                        type="text"
                        value={inputMessage}
                        onChange={(e) => setInputMessage(e.target.value)}
                        placeholder="Type a message..."
                        className="flex-1 bg-slate-900 border border-slate-600 rounded-lg px-3 py-2 text-white text-sm placeholder:text-slate-500 focus:outline-none focus:border-cyan-500"
                        data-testid="message-input"
                      />
                      <Button className="bg-cyan-600 hover:bg-cyan-700" data-testid="send-message-btn">
                        <Send className="w-4 h-4" />
                      </Button>
                    </div>
                  </CardContent>
                </Card>
              )}

              {/* What's Been Shared Summary */}
              <Card className="bg-slate-800/30 border-slate-700">
                <CardContent className="p-4">
                  <div className="flex items-start gap-3">
                    <div className="p-2 bg-slate-700 rounded-lg">
                      <Eye className="w-4 h-4 text-slate-400" />
                    </div>
                    <div>
                      <div className="text-sm font-medium text-white mb-1">What you've shared</div>
                      <div className="text-sm text-slate-400">{workflow?.shared_with_summary}</div>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          </div>

          {/* Side Panel */}
          {showReviewer ? (
            <div className="lg:col-span-1">
              <Card className="bg-slate-800/50 border-slate-700 sticky top-20">
                <CardContent className="p-4">
                  <ReviewerPanel workflow={workflow} title="Governance: Travel Workflow" />
                </CardContent>
              </Card>
            </div>
          ) : (
            <div className="space-y-4">
              {/* Assistance Status */}
              <Card className="bg-slate-800/50 border-slate-700">
                <CardHeader className="pb-2">
                  <CardTitle className="text-white text-base flex items-center gap-2">
                    <User className="w-4 h-4 text-cyan-400" />
                    Assistance Status
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    <div className="p-3 rounded-lg bg-emerald-500/10 border border-emerald-500/30">
                      <div className="flex items-center justify-between mb-1">
                        <span className="text-sm font-medium text-white">Origin: Euston</span>
                        <Badge className="bg-emerald-500">Reconfirmed</Badge>
                      </div>
                      <div className="text-xs text-slate-400">Platform 12 team ready</div>
                    </div>
                    <div className="p-3 rounded-lg bg-emerald-500/10 border border-emerald-500/30">
                      <div className="flex items-center justify-between mb-1">
                        <span className="text-sm font-medium text-white">Destination: Birmingham</span>
                        <Badge className="bg-emerald-500">Reconfirmed</Badge>
                      </div>
                      <div className="text-xs text-slate-400">Assistance Point B, 11:45</div>
                    </div>
                    <div className="p-3 rounded-lg bg-cyan-500/10 border border-cyan-500/30">
                      <div className="flex items-center justify-between mb-1">
                        <span className="text-sm font-medium text-white">Carer: Margaret</span>
                        <Badge className="bg-cyan-500">Notified</Badge>
                      </div>
                      <div className="text-xs text-slate-400">ETA and meeting point only</div>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Quick Actions */}
              <Card className="bg-slate-800/50 border-slate-700">
                <CardHeader className="pb-2">
                  <CardTitle className="text-white text-base">Quick Actions</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-2">
                    <Button 
                      variant="outline" 
                      className="w-full justify-between border-slate-600 text-slate-300 hover:text-white"
                      onClick={() => setShowReceiptPack(true)}
                      data-testid="quick-receipt-pack-btn"
                    >
                      <span className="flex items-center gap-2">
                        <Receipt className="w-4 h-4" />
                        View Receipt Pack
                      </span>
                      <ChevronRight className="w-4 h-4" />
                    </Button>
                    <Button 
                      variant="outline" 
                      className="w-full justify-between border-slate-600 text-slate-300 hover:text-white"
                      onClick={() => setShowReviewer(true)}
                      data-testid="quick-governance-btn"
                    >
                      <span className="flex items-center gap-2">
                        <Shield className="w-4 h-4" />
                        View Governance Trail
                      </span>
                      <ChevronRight className="w-4 h-4" />
                    </Button>
                  </div>
                </CardContent>
              </Card>
            </div>
          )}
        </div>
      </div>

      {/* Receipt Pack Modal */}
      <ReceiptPackModal 
        isOpen={showReceiptPack} 
        onClose={() => setShowReceiptPack(false)} 
        receiptPack={receipt_pack}
      />

      {/* Baggage Receipt Modal */}
      <BaggageReceiptModal 
        isOpen={showBaggageReceiptPack} 
        onClose={() => setShowBaggageReceiptPack(false)} 
        receipts={baggage_receipts}
      />

      {/* Share Evidence Pack Modal */}
      <ShareEvidencePackModal
        isOpen={showShareModal}
        onClose={() => setShowShareModal(false)}
      />
    </div>
  );
};

export default AssistedTravelDemo;
