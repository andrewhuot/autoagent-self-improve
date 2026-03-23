import React, { useState } from 'react';
import { Routes, Route, NavLink, useNavigate, useLocation } from 'react-router-dom';
import {
  BarChart3, Settings, ChevronRight, Activity, FlaskConical, MessageSquare,
  GitBranch, Shield, Zap, Menu, X,
} from 'lucide-react';
import Dashboard from './pages/Dashboard';
import AgentDashboard from './pages/AgentDashboard';
import FeedbackExplorer from './pages/FeedbackExplorer';
import Experiments from './pages/Experiments';
import Proposals from './pages/Proposals';
import SafetyConfig from './pages/SafetyConfig';
import SetupWizard from './pages/SetupWizard';
import QualityBadge from './components/QualityBadge';
import { DEMO_AGENTS } from './lib/demoData';

function SidebarLink({ to, icon: Icon, children, end }) {
  return (
    <NavLink
      to={to}
      end={end}
      className={({ isActive }) =>
        `flex items-center gap-2.5 px-3 py-2 rounded-lg text-sm transition-colors ${
          isActive
            ? 'bg-blue-600/15 text-blue-400 font-medium'
            : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800'
        }`
      }
    >
      <Icon size={16} />
      {children}
    </NavLink>
  );
}

function AgentSubNav({ agentId }) {
  return (
    <div className="ml-3 pl-3 border-l border-slate-800 space-y-0.5">
      <SidebarLink to={`/agents/${agentId}`} icon={BarChart3} end>
        Dashboard
      </SidebarLink>
      <SidebarLink to={`/agents/${agentId}/feedback`} icon={MessageSquare}>
        Feedback
      </SidebarLink>
      <SidebarLink to={`/agents/${agentId}/experiments`} icon={FlaskConical}>
        Experiments
      </SidebarLink>
      <SidebarLink to={`/agents/${agentId}/proposals`} icon={GitBranch}>
        Proposals
      </SidebarLink>
      <SidebarLink to={`/agents/${agentId}/safety`} icon={Shield}>
        Safety
      </SidebarLink>
    </div>
  );
}

export default function App() {
  const location = useLocation();
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  // Determine active agent from URL
  const agentMatch = location.pathname.match(/\/agents\/(agent-\d+)/);
  const activeAgentId = agentMatch ? agentMatch[1] : null;

  return (
    <div className="flex h-screen overflow-hidden">
      {/* Mobile menu button */}
      <button
        onClick={() => setSidebarOpen(!sidebarOpen)}
        className="lg:hidden fixed top-4 left-4 z-50 p-2 bg-slate-800 rounded-lg text-slate-400"
      >
        {sidebarOpen ? <X size={20} /> : <Menu size={20} />}
      </button>

      {/* Overlay */}
      {sidebarOpen && (
        <div
          className="lg:hidden fixed inset-0 bg-black/50 z-30"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside className={`fixed lg:static inset-y-0 left-0 z-40 w-64 bg-slate-900 border-r border-slate-800 flex flex-col transform transition-transform lg:translate-x-0 ${
        sidebarOpen ? 'translate-x-0' : '-translate-x-full'
      }`}>
        {/* Logo */}
        <div className="px-5 py-5 border-b border-slate-800">
          <button onClick={() => { navigate('/'); setSidebarOpen(false); }} className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-blue-600 flex items-center justify-center">
              <Zap size={18} className="text-white" />
            </div>
            <div>
              <span className="font-bold text-lg">AutoAgent</span>
              <span className="text-xs text-slate-500 block -mt-0.5">Self-Improving</span>
            </div>
          </button>
        </div>

        {/* Nav */}
        <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-6">
          <div>
            <SidebarLink to="/" icon={BarChart3} end>
              Overview
            </SidebarLink>
          </div>

          <div>
            <div className="text-xs font-medium text-slate-600 uppercase tracking-wider px-3 mb-2">
              Agents
            </div>
            <div className="space-y-1">
              {DEMO_AGENTS.map((agent) => (
                <div key={agent.id}>
                  <button
                    onClick={() => { navigate(`/agents/${agent.id}`); setSidebarOpen(false); }}
                    className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-sm transition-colors ${
                      activeAgentId === agent.id
                        ? 'bg-slate-800 text-white'
                        : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/50'
                    }`}
                  >
                    <div className="flex items-center gap-2 min-w-0">
                      <Activity size={14} className="shrink-0" />
                      <span className="truncate">{agent.name}</span>
                    </div>
                    <div className="flex items-center gap-1.5 shrink-0">
                      <QualityBadge score={agent.quality_score} size="sm" />
                      <ChevronRight size={12} className="text-slate-600" />
                    </div>
                  </button>
                  {activeAgentId === agent.id && (
                    <AgentSubNav agentId={agent.id} />
                  )}
                </div>
              ))}
            </div>
          </div>
        </nav>

        {/* Bottom */}
        <div className="px-3 py-4 border-t border-slate-800">
          <SidebarLink to="/setup" icon={Settings}>
            Setup Wizard
          </SidebarLink>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 overflow-y-auto">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/agents/:id" element={<AgentDashboard />} />
            <Route path="/agents/:id/feedback" element={<FeedbackExplorer />} />
            <Route path="/agents/:id/experiments" element={<Experiments />} />
            <Route path="/agents/:id/proposals" element={<Proposals />} />
            <Route path="/agents/:id/safety" element={<SafetyConfig />} />
            <Route path="/setup" element={<SetupWizard />} />
          </Routes>
        </div>
      </main>
    </div>
  );
}
