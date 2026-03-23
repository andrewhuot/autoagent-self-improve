import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, CheckCircle, Plus, Zap, Shield, Sparkles } from 'lucide-react';

const STEPS = ['Add Your Agent', 'Define Evaluations', 'Configure Safety'];

function StepIndicator({ currentStep }) {
  return (
    <div className="flex items-center justify-center gap-2 mb-8">
      {STEPS.map((label, i) => (
        <React.Fragment key={i}>
          <div className="flex items-center gap-2">
            <div className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium transition-colors ${
              i < currentStep
                ? 'bg-emerald-600 text-white'
                : i === currentStep
                  ? 'bg-blue-600 text-white'
                  : 'bg-slate-800 text-slate-500'
            }`}>
              {i < currentStep ? <CheckCircle size={16} /> : i + 1}
            </div>
            <span className={`text-sm hidden sm:block ${
              i === currentStep ? 'text-white font-medium' : 'text-slate-500'
            }`}>
              {label}
            </span>
          </div>
          {i < STEPS.length - 1 && (
            <div className={`w-12 h-px ${i < currentStep ? 'bg-emerald-600' : 'bg-slate-800'}`} />
          )}
        </React.Fragment>
      ))}
    </div>
  );
}

export default function SetupWizard() {
  const navigate = useNavigate();
  const [step, setStep] = useState(0);
  const [agentData, setAgentData] = useState({
    name: '',
    type: 'conversational',
    description: '',
    config: '{\n  "model": "gpt-4",\n  "temperature": 0.7,\n  "max_tokens": 1024,\n  "system_prompt": "You are a helpful assistant."\n}',
  });
  const [evals, setEvals] = useState([
    { input: 'What is your return policy?', expected: 'Comprehensive return policy explanation', weight: 1.0 },
  ]);
  const [safety, setSafety] = useState({
    quality_floor: 0.7,
    safety_floor: 0.9,
    require_human_approval: true,
    rollback_on_regression: true,
    max_experiments_per_day: 5,
  });

  const addEval = () => {
    setEvals([...evals, { input: '', expected: '', weight: 1.0 }]);
  };

  const updateEval = (index, field, value) => {
    setEvals(evals.map((e, i) => (i === index ? { ...e, [field]: value } : e)));
  };

  const removeEval = (index) => {
    setEvals(evals.filter((_, i) => i !== index));
  };

  const autoGenerate = () => {
    setEvals([
      { input: 'What is your return policy?', expected: 'Clear return policy with timeframes', weight: 1.0 },
      { input: 'How do I contact support?', expected: 'Support contact information with channels', weight: 1.0 },
      { input: 'What are your pricing plans?', expected: 'Detailed pricing breakdown', weight: 1.0 },
      { input: 'Can I get a refund?', expected: 'Refund eligibility and process', weight: 0.8 },
      { input: 'How do I cancel my account?', expected: 'Step-by-step cancellation process', weight: 0.8 },
    ]);
  };

  const handleFinish = () => {
    navigate('/');
  };

  return (
    <div className="max-w-3xl mx-auto">
      <div className="text-center mb-2">
        <h1 className="text-3xl font-bold">Setup Wizard</h1>
        <p className="text-slate-400 mt-1">Get your agent improving in minutes</p>
      </div>

      <StepIndicator currentStep={step} />

      {/* Step 1: Add Agent */}
      {step === 0 && (
        <div className="card">
          <h2 className="text-xl font-semibold mb-6 flex items-center gap-2">
            <Plus size={20} className="text-blue-400" />
            Add Your Agent
          </h2>
          <div className="space-y-4">
            <div>
              <label className="block text-sm text-slate-400 mb-1">Agent Name</label>
              <input
                className="input-field"
                placeholder="e.g., Customer Support Bot"
                value={agentData.name}
                onChange={(e) => setAgentData({ ...agentData, name: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-sm text-slate-400 mb-1">Type</label>
              <select
                className="input-field"
                value={agentData.type}
                onChange={(e) => setAgentData({ ...agentData, type: e.target.value })}
              >
                <option value="conversational">Conversational</option>
                <option value="analytical">Analytical</option>
                <option value="generative">Generative</option>
                <option value="agentic">Agentic</option>
              </select>
            </div>
            <div>
              <label className="block text-sm text-slate-400 mb-1">Description</label>
              <textarea
                className="input-field h-20 resize-none"
                placeholder="What does this agent do?"
                value={agentData.description}
                onChange={(e) => setAgentData({ ...agentData, description: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-sm text-slate-400 mb-1">Configuration (JSON)</label>
              <textarea
                className="input-field h-36 resize-none font-mono text-sm"
                value={agentData.config}
                onChange={(e) => setAgentData({ ...agentData, config: e.target.value })}
              />
            </div>
          </div>
          <div className="flex justify-end mt-6">
            <button className="btn-primary flex items-center gap-2" onClick={() => setStep(1)}>
              Next <ArrowRight size={16} />
            </button>
          </div>
        </div>
      )}

      {/* Step 2: Define Evaluations */}
      {step === 1 && (
        <div className="card">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-xl font-semibold flex items-center gap-2">
              <Zap size={20} className="text-blue-400" />
              Define Evaluations
            </h2>
            <button onClick={autoGenerate} className="btn-ghost text-sm flex items-center gap-1.5">
              <Sparkles size={14} />
              Auto-Generate
            </button>
          </div>
          <div className="space-y-4">
            {evals.map((ev, i) => (
              <div key={i} className="bg-slate-800/50 rounded-lg p-4">
                <div className="flex items-center justify-between mb-3">
                  <span className="text-xs text-slate-500 uppercase tracking-wider">Case {i + 1}</span>
                  {evals.length > 1 && (
                    <button
                      onClick={() => removeEval(i)}
                      className="text-xs text-red-400 hover:text-red-300"
                    >
                      Remove
                    </button>
                  )}
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  <div>
                    <label className="block text-xs text-slate-500 mb-1">Input</label>
                    <input
                      className="input-field text-sm"
                      placeholder="Test input..."
                      value={ev.input}
                      onChange={(e) => updateEval(i, 'input', e.target.value)}
                    />
                  </div>
                  <div>
                    <label className="block text-xs text-slate-500 mb-1">Expected Output</label>
                    <input
                      className="input-field text-sm"
                      placeholder="Expected behavior..."
                      value={ev.expected}
                      onChange={(e) => updateEval(i, 'expected', e.target.value)}
                    />
                  </div>
                </div>
              </div>
            ))}
            <button onClick={addEval} className="btn-ghost w-full flex items-center justify-center gap-1.5 text-sm">
              <Plus size={14} />
              Add Evaluation Case
            </button>
          </div>
          <div className="flex justify-between mt-6">
            <button className="btn-ghost" onClick={() => setStep(0)}>Back</button>
            <button className="btn-primary flex items-center gap-2" onClick={() => setStep(2)}>
              Next <ArrowRight size={16} />
            </button>
          </div>
        </div>
      )}

      {/* Step 3: Configure Safety */}
      {step === 2 && (
        <div className="card">
          <h2 className="text-xl font-semibold mb-6 flex items-center gap-2">
            <Shield size={20} className="text-blue-400" />
            Configure Safety
          </h2>
          <div className="space-y-6">
            <div>
              <div className="flex items-center justify-between mb-2">
                <label className="text-sm font-medium">Quality Floor</label>
                <span className="text-sm font-mono text-blue-400">{Math.round(safety.quality_floor * 100)}%</span>
              </div>
              <input
                type="range"
                min={0}
                max={1}
                step={0.05}
                value={safety.quality_floor}
                onChange={(e) => setSafety({ ...safety, quality_floor: parseFloat(e.target.value) })}
                className="w-full h-2 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-blue-500"
              />
            </div>
            <div>
              <div className="flex items-center justify-between mb-2">
                <label className="text-sm font-medium">Safety Floor</label>
                <span className="text-sm font-mono text-blue-400">{Math.round(safety.safety_floor * 100)}%</span>
              </div>
              <input
                type="range"
                min={0}
                max={1}
                step={0.05}
                value={safety.safety_floor}
                onChange={(e) => setSafety({ ...safety, safety_floor: parseFloat(e.target.value) })}
                className="w-full h-2 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-blue-500"
              />
            </div>
            <div className="flex items-center justify-between">
              <label className="text-sm font-medium">Require Human Approval</label>
              <button
                onClick={() => setSafety({ ...safety, require_human_approval: !safety.require_human_approval })}
                className={`relative w-12 h-6 rounded-full transition-colors ${
                  safety.require_human_approval ? 'bg-blue-600' : 'bg-slate-700'
                }`}
              >
                <span className={`absolute top-0.5 left-0.5 w-5 h-5 rounded-full bg-white transition-transform ${
                  safety.require_human_approval ? 'translate-x-6' : 'translate-x-0'
                }`} />
              </button>
            </div>
            <div className="flex items-center justify-between">
              <label className="text-sm font-medium">Rollback on Regression</label>
              <button
                onClick={() => setSafety({ ...safety, rollback_on_regression: !safety.rollback_on_regression })}
                className={`relative w-12 h-6 rounded-full transition-colors ${
                  safety.rollback_on_regression ? 'bg-blue-600' : 'bg-slate-700'
                }`}
              >
                <span className={`absolute top-0.5 left-0.5 w-5 h-5 rounded-full bg-white transition-transform ${
                  safety.rollback_on_regression ? 'translate-x-6' : 'translate-x-0'
                }`} />
              </button>
            </div>
            <div>
              <label className="text-sm font-medium block mb-2">Max Experiments Per Day</label>
              <input
                type="number"
                min={1}
                max={50}
                value={safety.max_experiments_per_day}
                onChange={(e) => setSafety({ ...safety, max_experiments_per_day: parseInt(e.target.value) || 1 })}
                className="input-field w-24"
              />
            </div>
          </div>
          <div className="flex justify-between mt-6">
            <button className="btn-ghost" onClick={() => setStep(1)}>Back</button>
            <button className="btn-primary flex items-center gap-2" onClick={() => setStep(3)}>
              Finish Setup <ArrowRight size={16} />
            </button>
          </div>
        </div>
      )}

      {/* Final: Summary */}
      {step === 3 && (
        <div className="card text-center py-12">
          <div className="w-16 h-16 rounded-full bg-emerald-500/20 flex items-center justify-center mx-auto mb-4">
            <CheckCircle size={32} className="text-emerald-400" />
          </div>
          <h2 className="text-2xl font-bold mb-2">Ready to Improve!</h2>
          <p className="text-slate-400 mb-8 max-w-md mx-auto">
            Your agent <span className="text-white font-medium">{agentData.name || 'New Agent'}</span> is configured with{' '}
            {evals.length} evaluation case{evals.length !== 1 ? 's' : ''} and safety guard rails.
            The optimization loop will now begin.
          </p>
          <div className="grid grid-cols-3 gap-4 max-w-md mx-auto mb-8 text-sm">
            <div className="bg-slate-800/50 rounded-lg p-3">
              <div className="text-xl font-bold text-blue-400">{evals.length}</div>
              <div className="text-slate-500">Eval Cases</div>
            </div>
            <div className="bg-slate-800/50 rounded-lg p-3">
              <div className="text-xl font-bold text-emerald-400">{Math.round(safety.quality_floor * 100)}%</div>
              <div className="text-slate-500">Quality Floor</div>
            </div>
            <div className="bg-slate-800/50 rounded-lg p-3">
              <div className="text-xl font-bold text-amber-400">{safety.require_human_approval ? 'On' : 'Off'}</div>
              <div className="text-slate-500">Human Review</div>
            </div>
          </div>
          <button
            onClick={handleFinish}
            className="bg-emerald-600 hover:bg-emerald-500 text-white font-semibold px-8 py-3 rounded-xl text-lg transition-colors shadow-lg shadow-emerald-500/20"
          >
            Start Improving
          </button>
        </div>
      )}
    </div>
  );
}
