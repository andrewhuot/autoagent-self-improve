const API_BASE = '/api';

async function request(method, path, body = null) {
  const opts = {
    method,
    headers: { 'Content-Type': 'application/json' },
  };
  if (body) {
    opts.body = JSON.stringify(body);
  }
  const res = await fetch(`${API_BASE}${path}`, opts);
  if (!res.ok) {
    const errData = await res.json().catch(() => ({}));
    throw new Error(errData.detail || `Request failed: ${res.status}`);
  }
  return res.json();
}

export const api = {
  // Agents
  listAgents: () => request('GET', '/agents'),
  getAgent: (id) => request('GET', `/agents/${id}`),
  createAgent: (data) => request('POST', '/agents', data),
  updateAgent: (id, data) => request('PUT', `/agents/${id}`, data),

  // Quality
  getQualityHistory: (id) => request('GET', `/agents/${id}/quality`),

  // Feedback
  getFeedback: (id, params = '') => request('GET', `/agents/${id}/feedback${params}`),
  submitFeedback: (id, data) => request('POST', `/agents/${id}/feedback`, data),

  // Experiments
  getExperiments: (id) => request('GET', `/agents/${id}/experiments`),
  getExperiment: (id, expId) => request('GET', `/agents/${id}/experiments/${expId}`),

  // Proposals
  getProposals: (id) => request('GET', `/agents/${id}/proposals`),
  reviewProposal: (id, propId, action) =>
    request('POST', `/agents/${id}/proposals/${propId}/${action}`),

  // Safety
  getSafetyConfig: (id) => request('GET', `/agents/${id}/safety`),
  updateSafetyConfig: (id, data) => request('PUT', `/agents/${id}/safety`, data),

  // Optimization
  startOptimization: (id) => request('POST', `/agents/${id}/optimize`),

  // Setup
  setupAgent: (data) => request('POST', '/setup', data),
};
