import React, { useState } from 'react';
import { useParams } from 'react-router-dom';
import { FlaskConical, ChevronDown, ChevronUp } from 'lucide-react';
import StatusBadge from '../components/StatusBadge';
import { DEMO_AGENTS, EXPERIMENTS } from '../lib/demoData';

const TYPE_FILTERS = ['all', 'prompt', 'parameter', 'model', 'architecture'];
const STATUS_FILTERS = ['all', 'completed', 'running', 'failed', 'rejected'];

export default function Experiments() {
  const { id } = useParams();
  const agent = DEMO_AGENTS.find((a) => a.id === id) || DEMO_AGENTS[0];
  const [typeFilter, setTypeFilter] = useState('all');
  const [statusFilter, setStatusFilter] = useState('all');
  const [expandedId, setExpandedId] = useState(null);

  const filtered = EXPERIMENTS.filter((exp) => {
    if (typeFilter !== 'all' && exp.type !== typeFilter) return false;
    if (statusFilter !== 'all' && exp.status !== statusFilter) return false;
    return true;
  });

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold flex items-center gap-3">
          <FlaskConical size={28} className="text-blue-400" />
          Experiments
        </h1>
        <p className="text-slate-400 mt-1">Experiment history for {agent.name}</p>
      </div>

      {/* Filters */}
      <div className="flex flex-wrap items-center gap-3">
        <div className="flex items-center gap-2">
          <span className="text-sm text-slate-500">Type:</span>
          {TYPE_FILTERS.map((f) => (
            <button
              key={f}
              onClick={() => setTypeFilter(f)}
              className={`text-xs px-3 py-1.5 rounded-lg capitalize transition-colors ${
                typeFilter === f
                  ? 'bg-blue-600 text-white'
                  : 'bg-slate-800 text-slate-400 hover:bg-slate-700'
              }`}
            >
              {f}
            </button>
          ))}
        </div>
        <div className="w-px h-6 bg-slate-800" />
        <div className="flex items-center gap-2">
          <span className="text-sm text-slate-500">Status:</span>
          {STATUS_FILTERS.map((f) => (
            <button
              key={f}
              onClick={() => setStatusFilter(f)}
              className={`text-xs px-3 py-1.5 rounded-lg capitalize transition-colors ${
                statusFilter === f
                  ? 'bg-blue-600 text-white'
                  : 'bg-slate-800 text-slate-400 hover:bg-slate-700'
              }`}
            >
              {f}
            </button>
          ))}
        </div>
      </div>

      {/* Table */}
      <div className="card p-0 overflow-hidden">
        <table className="w-full text-sm">
          <thead>
            <tr className="text-slate-500 text-left border-b border-slate-800">
              <th className="px-6 py-3 font-medium">Experiment</th>
              <th className="px-6 py-3 font-medium">Type</th>
              <th className="px-6 py-3 font-medium">Status</th>
              <th className="px-6 py-3 font-medium">Delta</th>
              <th className="px-6 py-3 font-medium">Source</th>
              <th className="px-6 py-3 font-medium">Date</th>
              <th className="px-6 py-3 font-medium w-10"></th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((exp) => (
              <React.Fragment key={exp.id}>
                <tr
                  className="border-b border-slate-800/50 hover:bg-slate-800/30 cursor-pointer transition-colors"
                  onClick={() => setExpandedId(expandedId === exp.id ? null : exp.id)}
                >
                  <td className="px-6 py-4 font-medium">{exp.title}</td>
                  <td className="px-6 py-4">
                    <span className="text-xs bg-slate-800 text-slate-400 px-2 py-0.5 rounded-full uppercase tracking-wider">
                      {exp.type}
                    </span>
                  </td>
                  <td className="px-6 py-4">
                    <StatusBadge status={exp.status} />
                  </td>
                  <td className="px-6 py-4">
                    {exp.delta != null ? (
                      <span className={exp.delta >= 0 ? 'text-emerald-400 font-medium' : 'text-red-400 font-medium'}>
                        {exp.delta >= 0 ? '+' : ''}{(exp.delta * 100).toFixed(1)}%
                      </span>
                    ) : (
                      <span className="text-slate-600">--</span>
                    )}
                  </td>
                  <td className="px-6 py-4 text-slate-400 capitalize">{exp.source}</td>
                  <td className="px-6 py-4 text-slate-500">
                    {new Date(exp.created_at).toLocaleDateString()}
                  </td>
                  <td className="px-6 py-4 text-slate-500">
                    {expandedId === exp.id ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
                  </td>
                </tr>
                {expandedId === exp.id && (
                  <tr>
                    <td colSpan={7} className="px-6 py-4 bg-slate-800/20">
                      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
                        <div>
                          <div className="text-slate-500 text-xs mb-1">Quality Before</div>
                          <div className="font-medium">
                            {exp.quality_before != null
                              ? `${(exp.quality_before * 100).toFixed(1)}%`
                              : '--'}
                          </div>
                        </div>
                        <div>
                          <div className="text-slate-500 text-xs mb-1">Quality After</div>
                          <div className="font-medium">
                            {exp.quality_after != null
                              ? `${(exp.quality_after * 100).toFixed(1)}%`
                              : '--'}
                          </div>
                        </div>
                        <div>
                          <div className="text-slate-500 text-xs mb-1">Net Change</div>
                          <div className="font-medium">
                            {exp.delta != null ? (
                              <span className={exp.delta >= 0 ? 'text-emerald-400' : 'text-red-400'}>
                                {exp.delta >= 0 ? '+' : ''}{(exp.delta * 100).toFixed(1)}%
                              </span>
                            ) : '--'}
                          </div>
                        </div>
                      </div>
                    </td>
                  </tr>
                )}
              </React.Fragment>
            ))}
          </tbody>
        </table>
        {filtered.length === 0 && (
          <div className="py-12 text-center text-slate-500">
            No experiments match the selected filters.
          </div>
        )}
      </div>
    </div>
  );
}
