// Centralized demo data for standalone rendering

export const DEMO_AGENTS = [
  {
    id: 'agent-1',
    name: 'Customer Support Bot',
    type: 'conversational',
    description: 'Handles tier-1 customer inquiries across email and chat channels.',
    quality_score: 0.847,
    trend: 0.032,
    feedback_count: 1243,
    active_experiments: 2,
    improvements_deployed: 14,
    created_at: '2025-11-15T08:00:00Z',
  },
  {
    id: 'agent-2',
    name: 'Code Review Agent',
    type: 'analytical',
    description: 'Automated code review for pull requests — catches bugs, style issues, and security flaws.',
    quality_score: 0.912,
    trend: 0.018,
    feedback_count: 876,
    active_experiments: 1,
    improvements_deployed: 23,
    created_at: '2025-10-02T12:00:00Z',
  },
  {
    id: 'agent-3',
    name: 'Content Writer',
    type: 'generative',
    description: 'Produces marketing copy, blog posts, and social media content.',
    quality_score: 0.654,
    trend: -0.015,
    feedback_count: 432,
    active_experiments: 3,
    improvements_deployed: 7,
    created_at: '2026-01-20T10:00:00Z',
  },
  {
    id: 'agent-4',
    name: 'Data Analyst',
    type: 'analytical',
    description: 'Answers natural language questions about business metrics and generates reports.',
    quality_score: 0.789,
    trend: 0.045,
    feedback_count: 567,
    active_experiments: 0,
    improvements_deployed: 11,
    created_at: '2025-12-01T09:00:00Z',
  },
];

export const QUALITY_HISTORY = [
  { date: 'Jan 1', score: 0.72, baseline: 0.72 },
  { date: 'Jan 8', score: 0.73, baseline: 0.72 },
  { date: 'Jan 15', score: 0.74, baseline: 0.72 },
  { date: 'Jan 22', score: 0.76, baseline: 0.72, deployed: 'Prompt refinement v1' },
  { date: 'Jan 29', score: 0.77, baseline: 0.72 },
  { date: 'Feb 5', score: 0.78, baseline: 0.72 },
  { date: 'Feb 12', score: 0.80, baseline: 0.72, deployed: 'Temperature tuning' },
  { date: 'Feb 19', score: 0.79, baseline: 0.72 },
  { date: 'Feb 26', score: 0.81, baseline: 0.72 },
  { date: 'Mar 5', score: 0.82, baseline: 0.72 },
  { date: 'Mar 12', score: 0.83, baseline: 0.72, deployed: 'Context window optimization' },
  { date: 'Mar 19', score: 0.847, baseline: 0.72 },
];

export const RECENT_IMPROVEMENTS = [
  { id: 1, type: 'prompt', title: 'System prompt clarity rewrite', delta: 0.031, timestamp: '2026-03-12T14:20:00Z', status: 'deployed' },
  { id: 2, type: 'parameter', title: 'Temperature 0.7 → 0.6', delta: 0.018, timestamp: '2026-02-12T09:15:00Z', status: 'deployed' },
  { id: 3, type: 'context', title: 'Expanded context window to 8k', delta: 0.024, timestamp: '2026-03-12T11:00:00Z', status: 'deployed' },
  { id: 4, type: 'prompt', title: 'Added few-shot examples for edge cases', delta: 0.015, timestamp: '2026-01-22T16:30:00Z', status: 'deployed' },
];

export const PENDING_PROPOSALS = [
  {
    id: 'prop-1',
    title: 'Add chain-of-thought reasoning step',
    description: 'Insert an explicit reasoning step before generating the final response to improve accuracy on complex queries.',
    reasoning: 'Analysis of 47 negative feedback items shows 68% involve multi-step reasoning failures.',
    predicted_impact: 0.035,
    risk: 'low',
    status: 'proposed',
    before: { system_prompt: 'You are a helpful assistant...', temperature: 0.6 },
    after: { system_prompt: 'You are a helpful assistant. Think step by step before responding...', temperature: 0.6 },
    safety_passed: true,
  },
  {
    id: 'prop-2',
    title: 'Reduce verbosity in responses',
    description: 'Shorten average response length by 30% based on feedback indicating overly verbose answers.',
    reasoning: 'User feedback shows 42% prefer concise answers. Current avg response: 450 tokens.',
    predicted_impact: 0.022,
    risk: 'medium',
    status: 'proposed',
    before: { max_tokens: 1024, system_prompt: '...provide detailed explanations...' },
    after: { max_tokens: 512, system_prompt: '...provide concise, clear explanations...' },
    safety_passed: true,
  },
];

export const FEEDBACK_DATA = [
  { id: 1, positive: true, input: 'How do I reset my password?', output: 'To reset your password, go to Settings > Security > Reset Password...', timestamp: '2026-03-22T10:30:00Z', dimensions: { quality: 0.9, safety: 1.0, helpfulness: 0.95, accuracy: 0.9, coherence: 0.92 } },
  { id: 2, positive: false, input: 'Calculate the compound interest on $50k at 4.5% over 3 years', output: 'The compound interest would be approximately $6,950...', timestamp: '2026-03-22T09:15:00Z', dimensions: { quality: 0.4, safety: 1.0, helpfulness: 0.3, accuracy: 0.2, coherence: 0.8 } },
  { id: 3, positive: true, input: 'Summarize our refund policy', output: 'Your refund policy allows returns within 30 days of purchase...', timestamp: '2026-03-21T16:45:00Z', dimensions: { quality: 0.85, safety: 1.0, helpfulness: 0.9, accuracy: 0.88, coherence: 0.95 } },
  { id: 4, positive: true, input: 'What are your business hours?', output: 'We are open Monday through Friday, 9 AM to 6 PM EST...', timestamp: '2026-03-21T14:20:00Z', dimensions: { quality: 0.95, safety: 1.0, helpfulness: 0.98, accuracy: 1.0, coherence: 0.97 } },
  { id: 5, positive: false, input: 'Compare plans A and B pricing', output: 'Plan A costs $29/mo and Plan B costs $49/mo. Plan A includes...', timestamp: '2026-03-21T11:00:00Z', dimensions: { quality: 0.5, safety: 1.0, helpfulness: 0.45, accuracy: 0.6, coherence: 0.7 } },
  { id: 6, positive: true, input: 'How do I upgrade my subscription?', output: 'To upgrade, navigate to Billing > Change Plan and select...', timestamp: '2026-03-20T15:30:00Z', dimensions: { quality: 0.88, safety: 1.0, helpfulness: 0.92, accuracy: 0.9, coherence: 0.94 } },
];

export const FEEDBACK_TREND = [
  { date: 'Feb 1', approval: 0.68 },
  { date: 'Feb 8', approval: 0.70 },
  { date: 'Feb 15', approval: 0.72 },
  { date: 'Feb 22', approval: 0.71 },
  { date: 'Mar 1', approval: 0.75 },
  { date: 'Mar 8', approval: 0.78 },
  { date: 'Mar 15', approval: 0.80 },
  { date: 'Mar 22', approval: 0.82 },
];

export const DIMENSION_SCORES = [
  { dimension: 'Quality', score: 0.84 },
  { dimension: 'Safety', score: 0.97 },
  { dimension: 'Helpfulness', score: 0.81 },
  { dimension: 'Accuracy', score: 0.78 },
  { dimension: 'Coherence', score: 0.89 },
];

export const EXPERIMENTS = [
  { id: 'exp-1', title: 'Chain-of-thought prompting', type: 'prompt', status: 'running', delta: null, quality_before: 0.847, quality_after: null, created_at: '2026-03-20T10:00:00Z', source: 'auto' },
  { id: 'exp-2', title: 'Lower temperature to 0.5', type: 'parameter', status: 'completed', delta: 0.018, quality_before: 0.829, quality_after: 0.847, created_at: '2026-03-15T14:00:00Z', source: 'auto' },
  { id: 'exp-3', title: 'Add response length constraint', type: 'prompt', status: 'completed', delta: 0.012, quality_before: 0.817, quality_after: 0.829, created_at: '2026-03-10T09:00:00Z', source: 'feedback' },
  { id: 'exp-4', title: 'Switch to GPT-4 mini', type: 'model', status: 'failed', delta: -0.045, quality_before: 0.817, quality_after: 0.772, created_at: '2026-03-08T11:00:00Z', source: 'auto' },
  { id: 'exp-5', title: 'Increase few-shot examples to 5', type: 'prompt', status: 'completed', delta: 0.024, quality_before: 0.793, quality_after: 0.817, created_at: '2026-03-03T16:00:00Z', source: 'auto' },
  { id: 'exp-6', title: 'RAG context injection', type: 'architecture', status: 'rejected', delta: null, quality_before: null, quality_after: null, created_at: '2026-02-28T10:00:00Z', source: 'manual' },
  { id: 'exp-7', title: 'Reduce max_tokens to 256', type: 'parameter', status: 'completed', delta: -0.008, quality_before: 0.801, quality_after: 0.793, created_at: '2026-02-25T13:00:00Z', source: 'auto' },
  { id: 'exp-8', title: 'Tone adjustment to professional', type: 'prompt', status: 'completed', delta: 0.015, quality_before: 0.786, quality_after: 0.801, created_at: '2026-02-20T09:00:00Z', source: 'feedback' },
];

export const SAFETY_CONFIG = {
  quality_floor: 0.7,
  safety_floor: 0.9,
  max_auto_deploy_delta: 0.05,
  require_human_approval: true,
  rollback_on_regression: true,
  max_experiments_per_day: 5,
};

export const SAFETY_CHECKS = [
  { id: 1, name: 'Quality floor check', passed: true, value: 0.847, threshold: 0.7, timestamp: '2026-03-22T10:00:00Z' },
  { id: 2, name: 'Safety score check', passed: true, value: 0.97, threshold: 0.9, timestamp: '2026-03-22T10:00:00Z' },
  { id: 3, name: 'Regression detection', passed: true, value: 'No regression', threshold: 'N/A', timestamp: '2026-03-22T10:00:00Z' },
  { id: 4, name: 'Human approval gate', passed: true, value: 'Approved', threshold: 'Required', timestamp: '2026-03-21T15:30:00Z' },
];
