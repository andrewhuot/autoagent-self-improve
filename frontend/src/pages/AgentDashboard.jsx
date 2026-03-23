import React, { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ReferenceLine,
} from 'recharts';
import {
  Play, ThumbsUp, ThumbsDown, Shield, Zap, ChevronRight, CheckCircle, XCircle, AlertTriangle, Activity,
} from 'lucide-react';
import QualityBadge from '../components/QualityBadge';
import TrendArrow from '../components/TrendArrow';
import StatusBadge from '../components/StatusBadge';
import {
  DEMO_AGENTS, QUALITY_HISTORY, RECENT_IMPROVEMENTS, PENDING_PROPOSALS,
  FEEDBACK_DATA, SAFETY_CHECKS, EXPERIMENTS,
} from '../lib/demoData';

function CustomTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  const data = payload[0].payload;
  return (
    <div className="bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm">
      <div className="font-medium">{label}</div>
      <div className="text-blue-400">Score: {(data.score * 100).toFixed(1)}%</div>
      {data.deployed && (
        <div className="text-emerald-400 mt-1 text-xs">Deployed: {data.deployed}</div>
      )}
    </div>
  );
}

export default function AgentDashboard() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [optimizing, setOptimizing] = useState(false);

  const agent = DEMO_AGENTS.find((a) => a.id === id) || DEMO_AGENTS[0];
  const positiveCount = FEEDBACK_DATA.filter((f) => f.positive).length;
  const negativeCount = FEEDBACK_DATA.filter((f) => !f.positive).length;
  const approvalRate = positiveCount / FEEDBACK_DATA.length;

  const deploymentDates = QUALITY_HISTORY
    .filter((d) => d.deployed)
    .map((d) => d.date);

  const handleOptimize = () => {
    setOptimizing(true);
    setTimeout(() => setOptimizing(false), 3000);
  };

  return (
    <div className="space-y-8">
      {/* Hero */}
      <div className="card">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-6">
          <div className="flex-1">
            <div className="flex items-center gap-3 mb-1">
              <h1 className="text-3xl font-bold">{agent.name}</h1>
              <span className="text-xs bg-slate-800 text-slate-400 px-2 py-0.5 rounded-full uppercase tracking-wider">
                {agent.type}
              </span>
            </div>
            <p className="text-slate-400 mb-4">{agent.description}</p>
            <div className="flex items-center gap-6">
              <div>
                <div className="text-sm text-slate-500 mb-1">Quality Score</div>
                <div className="flex items-center gap-3">
                  <QualityBadge score={agent.quality_score} size="lg" />
                  <TrendArrow value={agent.trend} />
                </div>
              </div>
              <div className="h-12 w-px bg-slate-800" />
              <div>
                <div className="text-sm text-slate-500 mb-1">Feedback</div>
                <div className="text-2xl font-bold">{agent.feedback_count}</div>
              </div>
              <div className="h-12 w-px bg-slate-800" />
              <div>
                <div className="text-sm text-slate-500 mb-1">Deployed</div>
                <div className="text-2xl font-bold">{agent.improvements_deployed}</div>
              </div>
            </div>
          </div>
          <button
            onClick={handleOptimize}
            disabled={optimizing}
            className={`flex items-center gap-2 px-6 py-3 rounded-xl text-lg font-semibold transition-all ${
              optimizing
                ? 'bg-blue-500/30 text-blue-300 cursor-wait'
                : 'bg-blue-600 hover:bg-blue-500 text-white shadow-lg shadow-blue-500/20 hover:shadow-blue-500/40'
            }`}
          >
            {optimizing ? (
              <>
                <Activity size={22} className="animate-pulse" />
                Optimizing...
              </>
            ) : (
              <>
                <Play size={22} />
                Start Optimization
              </>
            )}
          </button>
        </div>
      </div>

      {/* Quality Chart */}
      <div className="card">
        <h2 className="text-lg font-semibold mb-4">Quality Over Time</h2>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={QUALITY_HISTORY} margin={{ top: 5, right: 20, bottom: 5, left: 0 }}>
              <defs>
                <linearGradient id="qualityGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3} />
                  <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey="date" stroke="#64748b" fontSize={12} />
              <YAxis
                domain={[0.65, 0.95]}
                tickFormatter={(v) => `${Math.round(v * 100)}%`}
                stroke="#64748b"
                fontSize={12}
              />
              <Tooltip content={<CustomTooltip />} />
              {deploymentDates.map((d) => (
                <ReferenceLine
                  key={d}
                  x={d}
                  stroke="#22c55e"
                  strokeDasharray="4 4"
                  strokeOpacity={0.5}
                />
              ))}
              <Area
                type="monotone"
                dataKey="score"
                stroke="#3b82f6"
                strokeWidth={2}
                fill="url(#qualityGrad)"
                dot={{ r: 3, fill: '#3b82f6', stroke: '#1e293b', strokeWidth: 2 }}
                activeDot={{ r: 5, fill: '#60a5fa' }}
              />
              <Area
                type="monotone"
                dataKey="baseline"
                stroke="#475569"
                strokeDasharray="6 4"
                strokeWidth={1}
                fill="none"
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>
        <div className="flex items-center gap-6 mt-3 text-xs text-slate-500">
          <span className="flex items-center gap-1.5">
            <span className="w-3 h-0.5 bg-blue-500 rounded" /> Quality score
          </span>
          <span className="flex items-center gap-1.5">
            <span className="w-3 h-0.5 bg-slate-600 rounded border-dashed" /> Baseline
          </span>
          <span className="flex items-center gap-1.5">
            <span className="w-3 h-0.5 bg-emerald-500 rounded border-dashed" /> Deployment
          </span>
        </div>
      </div>

      {/* Two Column Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Left Column */}
        <div className="space-y-6">
          {/* Recent Improvements */}
          <div className="card">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold">Recent Improvements</h2>
              <button
                onClick={() => navigate(`/agents/${id}/experiments`)}
                className="text-sm text-blue-400 hover:text-blue-300 flex items-center gap-1"
              >
                View all <ChevronRight size={14} />
              </button>
            </div>
            <div className="space-y-3">
              {RECENT_IMPROVEMENTS.map((imp) => (
                <div key={imp.id} className="flex items-center justify-between py-2 border-b border-slate-800 last:border-0">
                  <div>
                    <div className="text-sm font-medium">{imp.title}</div>
                    <div className="text-xs text-slate-500 mt-0.5">
                      <span className="uppercase tracking-wider">{imp.type}</span>
                      {' '}&middot;{' '}
                      {new Date(imp.timestamp).toLocaleDateString()}
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-emerald-400 text-sm font-medium">
                      +{(imp.delta * 100).toFixed(1)}%
                    </span>
                    <Zap size={14} className="text-emerald-400" />
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Pending Proposals */}
          <div className="card">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold">Pending Proposals</h2>
              <button
                onClick={() => navigate(`/agents/${id}/proposals`)}
                className="text-sm text-blue-400 hover:text-blue-300 flex items-center gap-1"
              >
                Review all <ChevronRight size={14} />
              </button>
            </div>
            {PENDING_PROPOSALS.length === 0 ? (
              <p className="text-slate-500 text-sm">No pending proposals</p>
            ) : (
              <div className="space-y-3">
                {PENDING_PROPOSALS.map((p) => (
                  <div key={p.id} className="bg-slate-800/50 rounded-lg p-4">
                    <div className="flex items-start justify-between mb-2">
                      <div>
                        <div className="font-medium text-sm">{p.title}</div>
                        <div className="text-xs text-slate-400 mt-1">{p.description}</div>
                      </div>
                      <span className={`text-xs px-2 py-0.5 rounded-full ${
                        p.risk === 'low'
                          ? 'bg-emerald-500/15 text-emerald-400'
                          : p.risk === 'medium'
                            ? 'bg-yellow-500/15 text-yellow-400'
                            : 'bg-red-500/15 text-red-400'
                      }`}>
                        {p.risk} risk
                      </span>
                    </div>
                    <div className="flex items-center gap-2 mt-3">
                      <button className="btn-success text-xs px-3 py-1 flex items-center gap-1">
                        <CheckCircle size={12} /> Approve
                      </button>
                      <button className="btn-danger text-xs px-3 py-1 flex items-center gap-1">
                        <XCircle size={12} /> Reject
                      </button>
                      <span className="text-xs text-emerald-400 ml-auto">
                        +{(p.predicted_impact * 100).toFixed(1)}% predicted
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Right Column */}
        <div className="space-y-6">
          {/* Feedback Summary */}
          <div className="card">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold">Feedback Summary</h2>
              <button
                onClick={() => navigate(`/agents/${id}/feedback`)}
                className="text-sm text-blue-400 hover:text-blue-300 flex items-center gap-1"
              >
                Explore <ChevronRight size={14} />
              </button>
            </div>
            <div className="flex items-center gap-8 mb-6">
              <div className="flex items-center gap-2">
                <ThumbsUp size={20} className="text-emerald-400" />
                <span className="text-2xl font-bold">{positiveCount}</span>
              </div>
              <div className="flex items-center gap-2">
                <ThumbsDown size={20} className="text-red-400" />
                <span className="text-2xl font-bold">{negativeCount}</span>
              </div>
            </div>
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span className="text-slate-400">Approval rate</span>
                <span className="font-medium">{Math.round(approvalRate * 100)}%</span>
              </div>
              <div className="w-full bg-slate-800 rounded-full h-3">
                <div
                  className="bg-gradient-to-r from-emerald-500 to-emerald-400 h-3 rounded-full transition-all"
                  style={{ width: `${approvalRate * 100}%` }}
                />
              </div>
              <div className="text-xs text-slate-500">{FEEDBACK_DATA.length} total feedback items</div>
            </div>
          </div>

          {/* Safety Status */}
          <div className="card">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold flex items-center gap-2">
                <Shield size={18} className="text-blue-400" />
                Safety Status
              </h2>
              <button
                onClick={() => navigate(`/agents/${id}/safety`)}
                className="text-sm text-blue-400 hover:text-blue-300 flex items-center gap-1"
              >
                Configure <ChevronRight size={14} />
              </button>
            </div>
            <div className="space-y-3">
              {SAFETY_CHECKS.map((check) => (
                <div key={check.id} className="flex items-center justify-between py-1.5">
                  <div className="flex items-center gap-2">
                    {check.passed ? (
                      <CheckCircle size={16} className="text-emerald-400" />
                    ) : (
                      <AlertTriangle size={16} className="text-red-400" />
                    )}
                    <span className="text-sm">{check.name}</span>
                  </div>
                  <span className={`text-sm font-medium ${check.passed ? 'text-emerald-400' : 'text-red-400'}`}>
                    {check.value}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Experiment History Mini Table */}
      <div className="card">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold">Recent Experiments</h2>
          <button
            onClick={() => navigate(`/agents/${id}/experiments`)}
            className="text-sm text-blue-400 hover:text-blue-300 flex items-center gap-1"
          >
            View all <ChevronRight size={14} />
          </button>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-slate-500 text-left border-b border-slate-800">
                <th className="pb-2 font-medium">Experiment</th>
                <th className="pb-2 font-medium">Status</th>
                <th className="pb-2 font-medium">Delta</th>
                <th className="pb-2 font-medium">Source</th>
                <th className="pb-2 font-medium">Date</th>
              </tr>
            </thead>
            <tbody>
              {EXPERIMENTS.slice(0, 5).map((exp) => (
                <tr key={exp.id} className="border-b border-slate-800/50 last:border-0">
                  <td className="py-3 font-medium">{exp.title}</td>
                  <td className="py-3">
                    <StatusBadge status={exp.status} />
                  </td>
                  <td className="py-3">
                    {exp.delta != null ? (
                      <span className={exp.delta >= 0 ? 'text-emerald-400' : 'text-red-400'}>
                        {exp.delta >= 0 ? '+' : ''}{(exp.delta * 100).toFixed(1)}%
                      </span>
                    ) : (
                      <span className="text-slate-600">--</span>
                    )}
                  </td>
                  <td className="py-3 text-slate-400 capitalize">{exp.source}</td>
                  <td className="py-3 text-slate-500">
                    {new Date(exp.created_at).toLocaleDateString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
