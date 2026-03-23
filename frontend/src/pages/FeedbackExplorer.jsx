import React, { useState } from 'react';
import { useParams } from 'react-router-dom';
import {
  AreaChart, Area, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
} from 'recharts';
import { ThumbsUp, ThumbsDown, Plus, MessageSquare } from 'lucide-react';
import { DEMO_AGENTS, FEEDBACK_DATA, FEEDBACK_TREND, DIMENSION_SCORES } from '../lib/demoData';

function FeedbackTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm">
      <div className="font-medium">{label}</div>
      <div className="text-blue-400">Approval: {Math.round(payload[0].value * 100)}%</div>
    </div>
  );
}

export default function FeedbackExplorer() {
  const { id } = useParams();
  const agent = DEMO_AGENTS.find((a) => a.id === id) || DEMO_AGENTS[0];
  const [showForm, setShowForm] = useState(false);
  const [manualFeedback, setManualFeedback] = useState({ input: '', output: '', positive: true });

  const positiveCount = FEEDBACK_DATA.filter((f) => f.positive).length;
  const negativeCount = FEEDBACK_DATA.filter((f) => !f.positive).length;

  const userLikes = [
    'Clear, step-by-step instructions',
    'Accurate policy information',
    'Quick, concise responses to simple questions',
    'Proper formatting with bullet points',
  ];

  const userDislikes = [
    'Math calculation errors',
    'Overly verbose responses for simple queries',
    'Missing details in plan comparisons',
    'Hallucinating features that do not exist',
  ];

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Feedback Explorer</h1>
          <p className="text-slate-400 mt-1">Analyze feedback patterns for {agent.name}</p>
        </div>
        <button
          onClick={() => setShowForm(!showForm)}
          className="btn-primary flex items-center gap-2"
        >
          <Plus size={16} />
          Submit Feedback
        </button>
      </div>

      {/* Manual Feedback Form */}
      {showForm && (
        <div className="card border-blue-500/30">
          <h3 className="text-lg font-semibold mb-4">Submit Manual Feedback</h3>
          <div className="space-y-4">
            <div>
              <label className="block text-sm text-slate-400 mb-1">Input</label>
              <textarea
                className="input-field h-20 resize-none"
                placeholder="What was the user's input?"
                value={manualFeedback.input}
                onChange={(e) => setManualFeedback({ ...manualFeedback, input: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-sm text-slate-400 mb-1">Output</label>
              <textarea
                className="input-field h-20 resize-none"
                placeholder="What was the agent's output?"
                value={manualFeedback.output}
                onChange={(e) => setManualFeedback({ ...manualFeedback, output: e.target.value })}
              />
            </div>
            <div className="flex items-center gap-4">
              <label className="text-sm text-slate-400">Rating:</label>
              <button
                className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm transition-colors ${
                  manualFeedback.positive
                    ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30'
                    : 'bg-slate-800 text-slate-400 border border-slate-700'
                }`}
                onClick={() => setManualFeedback({ ...manualFeedback, positive: true })}
              >
                <ThumbsUp size={14} /> Good
              </button>
              <button
                className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm transition-colors ${
                  !manualFeedback.positive
                    ? 'bg-red-500/20 text-red-400 border border-red-500/30'
                    : 'bg-slate-800 text-slate-400 border border-slate-700'
                }`}
                onClick={() => setManualFeedback({ ...manualFeedback, positive: false })}
              >
                <ThumbsDown size={14} /> Bad
              </button>
            </div>
            <div className="flex justify-end gap-2">
              <button className="btn-ghost" onClick={() => setShowForm(false)}>Cancel</button>
              <button className="btn-primary" onClick={() => setShowForm(false)}>Submit</button>
            </div>
          </div>
        </div>
      )}

      {/* Summary Row */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="card flex items-center gap-4">
          <div className="p-3 rounded-lg bg-emerald-500/15">
            <ThumbsUp size={24} className="text-emerald-400" />
          </div>
          <div>
            <div className="text-2xl font-bold">{positiveCount}</div>
            <div className="text-sm text-slate-400">Positive</div>
          </div>
        </div>
        <div className="card flex items-center gap-4">
          <div className="p-3 rounded-lg bg-red-500/15">
            <ThumbsDown size={24} className="text-red-400" />
          </div>
          <div>
            <div className="text-2xl font-bold">{negativeCount}</div>
            <div className="text-sm text-slate-400">Negative</div>
          </div>
        </div>
        <div className="card flex items-center gap-4">
          <div className="p-3 rounded-lg bg-blue-500/15">
            <MessageSquare size={24} className="text-blue-400" />
          </div>
          <div>
            <div className="text-2xl font-bold">{FEEDBACK_DATA.length}</div>
            <div className="text-sm text-slate-400">Total Feedback</div>
          </div>
        </div>
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Trend Chart */}
        <div className="card">
          <h2 className="text-lg font-semibold mb-4">Approval Rate Over Time</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={FEEDBACK_TREND} margin={{ top: 5, right: 20, bottom: 5, left: 0 }}>
                <defs>
                  <linearGradient id="approvalGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3} />
                    <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="date" stroke="#64748b" fontSize={12} />
                <YAxis
                  domain={[0.5, 1]}
                  tickFormatter={(v) => `${Math.round(v * 100)}%`}
                  stroke="#64748b"
                  fontSize={12}
                />
                <Tooltip content={<FeedbackTooltip />} />
                <Area
                  type="monotone"
                  dataKey="approval"
                  stroke="#3b82f6"
                  strokeWidth={2}
                  fill="url(#approvalGrad)"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Dimension Scores */}
        <div className="card">
          <h2 className="text-lg font-semibold mb-4">Dimension Scores</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={DIMENSION_SCORES} margin={{ top: 5, right: 20, bottom: 5, left: 0 }} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" horizontal={false} />
                <XAxis
                  type="number"
                  domain={[0, 1]}
                  tickFormatter={(v) => `${Math.round(v * 100)}%`}
                  stroke="#64748b"
                  fontSize={12}
                />
                <YAxis type="category" dataKey="dimension" stroke="#64748b" fontSize={12} width={90} />
                <Tooltip
                  formatter={(v) => [`${Math.round(v * 100)}%`, 'Score']}
                  contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #334155', borderRadius: '8px' }}
                  labelStyle={{ color: '#e2e8f0' }}
                  itemStyle={{ color: '#60a5fa' }}
                />
                <Bar dataKey="score" fill="#3b82f6" radius={[0, 4, 4, 0]} barSize={24} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Pattern Analysis */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <ThumbsUp size={18} className="text-emerald-400" />
            What Users Like
          </h2>
          <ul className="space-y-2">
            {userLikes.map((item, i) => (
              <li key={i} className="flex items-start gap-2 text-sm text-slate-300">
                <span className="text-emerald-400 mt-0.5">+</span>
                {item}
              </li>
            ))}
          </ul>
        </div>
        <div className="card">
          <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <ThumbsDown size={18} className="text-red-400" />
            What Users Dislike
          </h2>
          <ul className="space-y-2">
            {userDislikes.map((item, i) => (
              <li key={i} className="flex items-start gap-2 text-sm text-slate-300">
                <span className="text-red-400 mt-0.5">-</span>
                {item}
              </li>
            ))}
          </ul>
        </div>
      </div>

      {/* Recent Feedback List */}
      <div className="card">
        <h2 className="text-lg font-semibold mb-4">Recent Feedback</h2>
        <div className="space-y-3">
          {FEEDBACK_DATA.map((fb) => (
            <div key={fb.id} className="bg-slate-800/50 rounded-lg p-4">
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center gap-2">
                  {fb.positive ? (
                    <ThumbsUp size={16} className="text-emerald-400" />
                  ) : (
                    <ThumbsDown size={16} className="text-red-400" />
                  )}
                  <span className="text-xs text-slate-500">
                    {new Date(fb.timestamp).toLocaleString()}
                  </span>
                </div>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-sm">
                <div>
                  <div className="text-xs text-slate-500 mb-1">Input</div>
                  <div className="text-slate-300 bg-slate-900 rounded px-3 py-2">{fb.input}</div>
                </div>
                <div>
                  <div className="text-xs text-slate-500 mb-1">Output</div>
                  <div className="text-slate-300 bg-slate-900 rounded px-3 py-2 line-clamp-2">{fb.output}</div>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
