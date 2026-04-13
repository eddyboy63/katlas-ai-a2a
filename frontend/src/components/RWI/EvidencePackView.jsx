import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Badge } from '../ui/badge';
import {
  Shield, ArrowLeft, Loader2, FileCheck,
  CheckCircle2, XCircle, Lock, Users,
} from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL || '';

const EvidencePackView = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const res = await fetch(`${API_URL}/api/resilience/evidence`);
        if (res.ok) setData(await res.json());
      } catch (err) {
        console.error('Failed to fetch evidence pack:', err);
      }
      setLoading(false);
    };
    fetchData();
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen bg-[#f8f9fb] flex items-center justify-center">
        <Loader2 className="w-6 h-6 animate-spin text-[#1e3a5f]" />
      </div>
    );
  }

  if (!data) {
    return (
      <div className="min-h-screen bg-[#f8f9fb] flex items-center justify-center">
        <div className="text-sm text-red-600">Failed to load evidence pack</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#f8f9fb]" data-testid="evidence-pack-page">
      {/* Header */}
      <header className="bg-white border-b border-slate-200">
        <div className="max-w-4xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Link to="/scenario" className="text-slate-400 hover:text-slate-600" data-testid="evidence-back-btn">
              <ArrowLeft className="w-4 h-4" />
            </Link>
            <div className="flex items-center gap-2">
              <FileCheck className="w-4 h-4 text-[#1e3a5f]" />
              <span className="text-sm font-semibold text-slate-900">Evidence Pack</span>
            </div>
          </div>
          <code className="text-[10px] text-slate-400">{data.pack_id}</code>
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-6 py-8 space-y-6">
        {/* Summary card */}
        <div className="bg-white border border-slate-200 rounded-lg p-6">
          <h1 className="text-xl font-bold text-slate-900 mb-1">{data.scenario_name}</h1>
          <p className="text-sm text-slate-500 mb-4">{data.summary}</p>

          <div className="grid grid-cols-2 md:grid-cols-5 gap-4 py-4 border-t border-slate-100">
            <div className="text-center">
              <div className="text-xl font-bold text-[#1e3a5f]">{data.total_governance_gates}</div>
              <div className="text-[11px] text-slate-400">Governance Gates</div>
            </div>
            <div className="text-center">
              <div className="text-xl font-bold text-[#1e3a5f]">{data.total_handoffs}</div>
              <div className="text-[11px] text-slate-400">Bounded Handoffs</div>
            </div>
            <div className="text-center">
              <div className="text-xl font-bold text-[#1e3a5f]">{data.total_actions}</div>
              <div className="text-[11px] text-slate-400">Tracked Actions</div>
            </div>
            <div className="text-center">
              <div className="text-xl font-bold text-[#1e3a5f]">{data.roles_involved?.length}</div>
              <div className="text-[11px] text-slate-400">Roles Involved</div>
            </div>
            <div className="text-center">
              <div className="text-xl font-bold text-[#1e3a5f]">{data.entries?.length}</div>
              <div className="text-[11px] text-slate-400">Evidence Entries</div>
            </div>
          </div>

          <div className="flex flex-wrap gap-2 mt-4">
            {data.roles_involved?.map((role) => (
              <Badge key={role} variant="outline" className="text-[10px] border-slate-300 text-slate-500 flex items-center gap-1">
                <Users className="w-3 h-3" /> {role}
              </Badge>
            ))}
          </div>
        </div>

        {/* Governance Principles Reminder */}
        <div className="bg-[#1e3a5f]/5 border border-[#1e3a5f]/10 rounded-lg p-4">
          <div className="flex items-center gap-2 mb-2">
            <Shield className="w-4 h-4 text-[#1e3a5f]" />
            <span className="text-sm font-semibold text-[#1e3a5f]">KATLAS CAR Evidence Standard</span>
          </div>
          <div className="grid grid-cols-3 gap-4 text-xs text-slate-600">
            <div className="flex items-start gap-1.5">
              <Lock className="w-3.5 h-3.5 text-[#1e3a5f] mt-0.5 shrink-0" />
              <div><span className="font-medium">Custody</span> — every entry records who held data and why disclosure occurred</div>
            </div>
            <div className="flex items-start gap-1.5">
              <Shield className="w-3.5 h-3.5 text-[#1e3a5f] mt-0.5 shrink-0" />
              <div><span className="font-medium">Authority</span> — every entry records the statutory or policy basis for the action</div>
            </div>
            <div className="flex items-start gap-1.5">
              <FileCheck className="w-3.5 h-3.5 text-[#1e3a5f] mt-0.5 shrink-0" />
              <div><span className="font-medium">Receipts</span> — every entry has a cryptographic receipt hash for verification</div>
            </div>
          </div>
        </div>

        {/* Evidence Entries */}
        <div>
          <h2 className="text-sm font-semibold text-slate-900 mb-4">
            Complete Evidence Trail ({data.entries?.length} entries)
          </h2>
          <div className="space-y-3">
            {data.entries?.map((entry, i) => (
              <div key={entry.entry_id} className="bg-white border border-slate-200 rounded-lg p-4">
                <div className="flex items-start justify-between mb-2">
                  <div>
                    <div className="text-sm font-medium text-slate-900">{entry.action}</div>
                    <div className="text-xs text-slate-400 mt-0.5">{entry.actor}</div>
                  </div>
                  <Badge variant="outline" className="text-[10px] border-slate-300 text-slate-500 shrink-0">
                    {entry.actor_role?.replace(/_/g, ' ')}
                  </Badge>
                </div>

                <div className="text-xs text-slate-500 mb-3">{entry.purpose}</div>

                <div className="grid grid-cols-2 gap-4 mb-3">
                  <div>
                    <div className="text-[10px] text-slate-400 uppercase tracking-wider mb-1">Data involved</div>
                    {entry.data_involved?.map((d, j) => (
                      <div key={j} className="text-xs text-green-600 flex items-start gap-1 mb-0.5">
                        <CheckCircle2 className="w-3 h-3 mt-0.5 shrink-0" /> {d}
                      </div>
                    ))}
                  </div>
                  <div>
                    <div className="text-[10px] text-slate-400 uppercase tracking-wider mb-1">Data withheld</div>
                    {entry.data_withheld?.length > 0 ? entry.data_withheld.map((w, j) => (
                      <div key={j} className="text-xs text-slate-400 flex items-start gap-1 mb-0.5">
                        <XCircle className="w-3 h-3 mt-0.5 shrink-0" /> {w}
                      </div>
                    )) : <div className="text-xs text-slate-300">None</div>}
                  </div>
                </div>

                <div className="flex items-center justify-between pt-2 border-t border-slate-100">
                  <div className="text-[10px] text-slate-400">
                    Authority: {entry.authority_basis}
                  </div>
                  <code className="text-[10px] text-[#1e3a5f]/60">{entry.receipt_hash}</code>
                </div>
              </div>
            ))}
          </div>
        </div>
      </main>
    </div>
  );
};

export default EvidencePackView;
