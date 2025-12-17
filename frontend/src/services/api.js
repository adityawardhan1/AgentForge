import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Request interceptor for logging (development)
api.interceptors.request.use(
    (config) => {
        if (import.meta.env.DEV) {
            console.log(`[API] ${config.method?.toUpperCase()} ${config.url}`);
        }
        return config;
    },
    (error) => {
        return Promise.reject(error);
    }
);

// Response interceptor for error handling
api.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response) {
            console.error(`[API Error] ${error.response.status}: ${error.response.data?.error || error.message}`);
        } else if (error.request) {
            console.error('[API Error] No response received:', error.message);
        } else {
            console.error('[API Error]', error.message);
        }
        return Promise.reject(error);
    }
);

// ============ Agents API ============

export const getAgents = () => api.get('/agents/');

export const getAgent = (id) => api.get(`/agents/${id}/`);

export const createAgent = (data) => api.post('/agents/', data);

export const updateAgent = (id, data) => api.put(`/agents/${id}/`, data);

export const deleteAgent = (id) => api.delete(`/agents/${id}/`);

export const getAgentStats = (id) => api.get(`/agents/${id}/stats/`);

// ============ Chat API ============

export const sendMessage = (data) => api.post('/conversations/chat/', data);

// ============ Conversations API ============

export const getConversations = () => api.get('/conversations/');

export const getConversation = (id) => api.get(`/conversations/${id}/`);

export const endConversation = (id, status = 'resolved') =>
    api.post(`/conversations/${id}/end/`, { status });

export const rateConversation = (id, rating) =>
    api.post(`/conversations/${id}/rate/`, { rating });

// ============ Analytics API ============

export const getDashboardAnalytics = (days = 7) =>
    api.get(`/analytics/dashboard/?days=${days}`);

export const getAgentAnalytics = (agentId, days = 7) =>
    api.get(`/analytics/agent/${agentId}/?days=${days}`);

// ============ Knowledge Base API ============

export const getKnowledgeBases = (agentId = null) => {
    const url = agentId ? `/knowledge/?agent=${agentId}` : '/knowledge/';
    return api.get(url);
};

export const uploadKnowledgeBase = (agentId, title, file) => {
    const formData = new FormData();
    formData.append('agent', agentId);
    formData.append('title', title);
    formData.append('file', file);

    return api.post('/knowledge/', formData, {
        headers: {
            'Content-Type': 'multipart/form-data',
        },
    });
};

export const deleteKnowledgeBase = (id) => api.delete(`/knowledge/${id}/`);

export default api;
