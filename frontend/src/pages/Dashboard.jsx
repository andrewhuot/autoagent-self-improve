import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Activity, BarChart3, Zap, Users } from 'lucide-react';
import QualityBadge from '../components/QualityBadge';
import TrendArrow from '../components/TrendArrow';
import { DEMO_AGENTS } from '../lib/demoData';

function StatCard({ icon: Icon, label, value, color }) {
  return (
    <div className="card flex items-center gap-4">
      <div className={`p-3 rounded-lg ${color}`}>
        <Icon size={24} />
      </div>
      <div>
        <div className="text-2xl font-bold">{value}</div>
        <div className="text-sm text-slate-400">{label}</div>
      </div>
    </div>
  );
}

export default function Dashboard() {
  const navigate = useNavigate();
  const agents = DEMO_AGENTS;

  const totalAgents = agents.length;
  const avgQuality = agents.reduce((sum, a) => sum + a.quality_score, 0) / agents.length;
  const totalDeployed = agents.reduce((sum, a) => sum + a.improvements_deployed, 0);
  const activeLoops = agents.filter((a) => a.active_experiments > 0).length;

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold">Dashboard</h1>
        <p className="text-slate-400 mt-1">Overview of all agent optimization systems</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard icon={Users} label="Total Agents" value={totalAgents} color="bg-blue-500/15 text-blue-400" />
        <StatCard icon={BarChart3} label="Avg Quality" value={`${Math.round(avgQuality * 100)}%`} color="bg-emerald-500/15 text-emerald-400" />
        <StatCard icon={Zap} label="Improvements Deployed" value={totalDeployed} color="bg-purple-500/15 text-purple-400" />
        <StatCard icon={Activity} label="Active Optimization Loops" value={activeLoops} color="bg-amber-500/15 text-amber-400" />
      </div>

      <div>
        <h2 className="text-xl font-semibold mb-4">Agents</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {agents.map((agent) => (
            <button
              key={agent.id}
              onClick={() => navigate(`/agents/${agent.id}`)}
              className="card text-left hover:border-blue-500/50 hover:bg-slate-800/50 transition-all group cursor-pointer"
            >
              <div className="flex items-start justify-between mb-3">
                <div>
                  <h3 className="text-lg font-semibold group-hover:text-blue-400 transition-colors">
                    {agent.name}
                  </h3>
                  <span className="text-xs text-slate-500 uppercase tracking-wider">{agent.type}</span>
                </div>
                <QualityBadge score={agent.quality_score} />
              </div>
              <p className="text-sm text-slate-400 mb-4">{agent.description}</p>
              <div className="flex items-center justify-between text-sm">
                <div className="flex items-center gap-4">
                  <span className="text-slate-500">
                    {agent.feedback_count} feedback
                  </span>
                  <span className="text-slate-500">
                    {agent.active_experiments} experiments
                  </span>
                  <span className="text-slate-500">
                    {agent.improvements_deployed} deployed
                  </span>
                </div>
                <TrendArrow value={agent.trend} />
              </div>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
