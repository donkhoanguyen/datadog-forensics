import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const createDecision = async (loanInput, policyVersion = 'loan_policy_v3.2', promptVersion = 'v3.2') => {
  const response = await api.post('/api/decisions', loanInput, {
    params: { policy_version: policyVersion, prompt_version: promptVersion },
  });
  return response.data;
};

export const getDecisions = async (filters = {}) => {
  const response = await api.get('/api/decisions', { params: filters });
  return response.data;
};

export const getDecision = async (decisionId) => {
  const response = await api.get(`/api/decisions/${decisionId}`);
  return response.data;
};

export const replayDecision = async (decisionId, promptVersion) => {
  const response = await api.post(`/api/decisions/${decisionId}/replay`, null, {
    params: { prompt_version: promptVersion },
  });
  return response.data;
};

export const getDrift = async (days = 30) => {
  const response = await api.get('/api/drift', { params: { days } });
  return response.data;
};

