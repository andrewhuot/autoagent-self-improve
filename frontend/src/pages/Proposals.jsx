import React, { useState } from 'react';
import { useParams } from 'react-router-dom';
import { GitBranch, CheckCircle, XCircle, Shield } from 'lucide-react';
import ConfigDiff from '../components/ConfigDiff';
import { DEMO_AGENTS, PENDING_PROPOSALS } from '../lib/demoData';

export default function Proposals() {
  const { id } = useParams();
  const agent = DEMO_AGENTS.find((a) => a.id === id) || DEMO_AGENTS[0];
  const [proposals, setProposals] = useState(PENDING_PROPOSALS);

  const handleAction = (propId, action) => {
    setProposals((prev) =>
      prev.map((p) =>
        p.id === propId ? { ...p, status: action === 'approve' ? 'approved' : 'rejected' } : p
      )
    );
  };

  const pending = proposals.filter((p) => p.status === 'proposed');
  const resolved = proposals.filter((p) => p.status !== 'proposed');

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold flex items-center gap-3">
          <GitBranch size={28} className="text-blue-400" />
          Proposal Review
        </h1>
        <p className="text-slate-400 mt-1">
          {pending.length} pending proposal{pending.length !== 1 ? 's' : ''} for {agent.name}
        </p>
      </div>

      {/* Pending */}
      {pending.length === 0 ? (
        <div className="card text-center py-12">
          <CheckCircle size={48} className="mx-auto text-emerald-400 mb-3" />
          <p className="text-lg font-semibold">All caught up</p>
          <p className="text-slate-400 text-sm mt-1">No proposals waiting for review</p>
        </div>
      ) : (
        <div className="space-y-6">
          {pending.map((proposal) => (
            <div key={proposal.id} className="card">
              <div className="flex items-start justify-between mb-4">
                <div className="flex-1">
                  <h3 className="text-xl font-semibold">{proposal.title}</h3>
                  <p className="text-slate-400 mt-1">{proposal.description}</p>
                </div>
                <span className={`ml-4 text-xs px-3 py-1 rounded-full font-medium ${
                  proposal.risk === 'low'
                    ? 'bg-emerald-500/15 text-emerald-400 border border-emerald-500/30'
                    : proposal.risk === 'medium'
                      ? 'bg-yellow-500/15 text-yellow-400 border border-yellow-500/30'
                      : 'bg-red-500/15 text-red-400 border border-red-500/30'
                }`}>
                  {proposal.risk} risk
                </span>
              </div>

              {/* Reasoning */}
              <div className="bg-slate-800/50 rounded-lg p-4 mb-4">
                <div className="text-xs text-slate-500 uppercase tracking-wider mb-1">Reasoning</div>
                <p className="text-sm text-slate-300">{proposal.reasoning}</p>
              </div>

              {/* Predicted Impact */}
              <div className="flex items-center gap-6 mb-4">
                <div>
                  <div className="text-xs text-slate-500 mb-0.5">Predicted Impact</div>
                  <div className="text-emerald-400 font-semibold text-lg">
                    +{(proposal.predicted_impact * 100).toFixed(1)}%
                  </div>
                </div>
                <div className="flex items-center gap-1.5">
                  <Shield size={14} className={proposal.safety_passed ? 'text-emerald-400' : 'text-red-400'} />
                  <span className={`text-sm ${proposal.safety_passed ? 'text-emerald-400' : 'text-red-400'}`}>
                    Safety check {proposal.safety_passed ? 'passed' : 'failed'}
                  </span>
                </div>
              </div>

              {/* Config Diff */}
              <div className="mb-6">
                <div className="text-xs text-slate-500 uppercase tracking-wider mb-2">Configuration Changes</div>
                <ConfigDiff before={proposal.before} after={proposal.after} />
              </div>

              {/* Actions */}
              <div className="flex items-center gap-3 pt-4 border-t border-slate-800">
                <button
                  onClick={() => handleAction(proposal.id, 'approve')}
                  className="btn-success flex items-center gap-2"
                >
                  <CheckCircle size={16} />
                  Approve & Deploy
                </button>
                <button
                  onClick={() => handleAction(proposal.id, 'reject')}
                  className="btn-danger flex items-center gap-2"
                >
                  <XCircle size={16} />
                  Reject
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Resolved */}
      {resolved.length > 0 && (
        <div>
          <h2 className="text-lg font-semibold mb-4 text-slate-400">Recently Resolved</h2>
          <div className="space-y-3">
            {resolved.map((proposal) => (
              <div key={proposal.id} className="card opacity-60">
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="font-medium">{proposal.title}</h3>
                    <p className="text-sm text-slate-500">{proposal.description}</p>
                  </div>
                  <span className={`text-sm font-medium ${
                    proposal.status === 'approved' ? 'text-emerald-400' : 'text-red-400'
                  }`}>
                    {proposal.status === 'approved' ? 'Approved' : 'Rejected'}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
