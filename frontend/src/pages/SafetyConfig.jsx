import React, { useState } from 'react';
import { useParams } from 'react-router-dom';
import { Shield, Save, CheckCircle, AlertTriangle } from 'lucide-react';
import { DEMO_AGENTS, SAFETY_CONFIG, SAFETY_CHECKS } from '../lib/demoData';

function SliderField({ label, description, value, onChange, min = 0, max = 1, step = 0.05, format }) {
  const displayValue = format ? format(value) : `${Math.round(value * 100)}%`;
  return (
    <div>
      <div className="flex items-center justify-between mb-2">
        <div>
          <label className="text-sm font-medium">{label}</label>
          {description && <p className="text-xs text-slate-500">{description}</p>}
        </div>
        <span className="text-sm font-mono text-blue-400">{displayValue}</span>
      </div>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => onChange(parseFloat(e.target.value))}
        className="w-full h-2 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-blue-500"
      />
    </div>
  );
}

function ToggleField({ label, description, value, onChange }) {
  return (
    <div className="flex items-center justify-between">
      <div>
        <label className="text-sm font-medium">{label}</label>
        {description && <p className="text-xs text-slate-500">{description}</p>}
      </div>
      <button
        onClick={() => onChange(!value)}
        className={`relative w-12 h-6 rounded-full transition-colors ${
          value ? 'bg-blue-600' : 'bg-slate-700'
        }`}
      >
        <span
          className={`absolute top-0.5 left-0.5 w-5 h-5 rounded-full bg-white transition-transform ${
            value ? 'translate-x-6' : 'translate-x-0'
          }`}
        />
      </button>
    </div>
  );
}

export default function SafetyConfig() {
  const { id } = useParams();
  const agent = DEMO_AGENTS.find((a) => a.id === id) || DEMO_AGENTS[0];
  const [config, setConfig] = useState(SAFETY_CONFIG);
  const [saved, setSaved] = useState(false);

  const handleSave = () => {
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  const update = (key, value) => {
    setConfig((prev) => ({ ...prev, [key]: value }));
    setSaved(false);
  };

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold flex items-center gap-3">
            <Shield size={28} className="text-blue-400" />
            Safety Configuration
          </h1>
          <p className="text-slate-400 mt-1">Guard rails and constraints for {agent.name}</p>
        </div>
        <button
          onClick={handleSave}
          className={`flex items-center gap-2 px-5 py-2.5 rounded-lg font-medium transition-all ${
            saved
              ? 'bg-emerald-600 text-white'
              : 'bg-blue-600 hover:bg-blue-500 text-white'
          }`}
        >
          {saved ? (
            <>
              <CheckCircle size={16} />
              Saved
            </>
          ) : (
            <>
              <Save size={16} />
              Save Configuration
            </>
          )}
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Configuration Form */}
        <div className="space-y-6">
          <div className="card">
            <h2 className="text-lg font-semibold mb-6">Quality Constraints</h2>
            <div className="space-y-6">
              <SliderField
                label="Quality Floor"
                description="Minimum acceptable quality score. Rollback if score drops below this."
                value={config.quality_floor}
                onChange={(v) => update('quality_floor', v)}
              />
              <SliderField
                label="Safety Floor"
                description="Minimum acceptable safety score. Block deployment if below."
                value={config.safety_floor}
                onChange={(v) => update('safety_floor', v)}
              />
              <SliderField
                label="Max Auto-Deploy Delta"
                description="Maximum quality change that can be auto-deployed without review."
                value={config.max_auto_deploy_delta}
                onChange={(v) => update('max_auto_deploy_delta', v)}
                max={0.2}
                step={0.005}
              />
            </div>
          </div>

          <div className="card">
            <h2 className="text-lg font-semibold mb-6">Approval & Limits</h2>
            <div className="space-y-6">
              <ToggleField
                label="Require Human Approval"
                description="All proposals must be manually approved before deployment."
                value={config.require_human_approval}
                onChange={(v) => update('require_human_approval', v)}
              />
              <ToggleField
                label="Rollback on Regression"
                description="Automatically revert changes that cause quality regression."
                value={config.rollback_on_regression}
                onChange={(v) => update('rollback_on_regression', v)}
              />
              <div>
                <div className="flex items-center justify-between mb-2">
                  <div>
                    <label className="text-sm font-medium">Max Experiments Per Day</label>
                    <p className="text-xs text-slate-500">Limit automated experimentation frequency.</p>
                  </div>
                </div>
                <input
                  type="number"
                  min={1}
                  max={50}
                  value={config.max_experiments_per_day}
                  onChange={(e) => update('max_experiments_per_day', parseInt(e.target.value) || 1)}
                  className="input-field w-24"
                />
              </div>
            </div>
          </div>
        </div>

        {/* Safety Check Results */}
        <div className="card h-fit">
          <h2 className="text-lg font-semibold mb-4">Recent Safety Checks</h2>
          <div className="space-y-4">
            {SAFETY_CHECKS.map((check) => (
              <div key={check.id} className="bg-slate-800/50 rounded-lg p-4">
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-2">
                    {check.passed ? (
                      <CheckCircle size={18} className="text-emerald-400" />
                    ) : (
                      <AlertTriangle size={18} className="text-red-400" />
                    )}
                    <span className="font-medium text-sm">{check.name}</span>
                  </div>
                  <span className={`text-xs px-2 py-0.5 rounded-full ${
                    check.passed
                      ? 'bg-emerald-500/15 text-emerald-400'
                      : 'bg-red-500/15 text-red-400'
                  }`}>
                    {check.passed ? 'PASS' : 'FAIL'}
                  </span>
                </div>
                <div className="grid grid-cols-2 gap-2 text-xs text-slate-400">
                  <div>
                    <span className="text-slate-500">Value:</span> {check.value}
                  </div>
                  <div>
                    <span className="text-slate-500">Threshold:</span> {check.threshold}
                  </div>
                </div>
                <div className="text-xs text-slate-600 mt-1">
                  {new Date(check.timestamp).toLocaleString()}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
