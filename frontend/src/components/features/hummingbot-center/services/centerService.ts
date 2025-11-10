/**
 * Service for interacting with Hummingbot Center API
 */

const API_BASE = '/api/hummingbot';

export const centerService = {
  // Metrics
  async getMetrics(params?: {
    conversation_id?: string;
    time_range?: string;
    start_time?: string;
    end_time?: string;
  }) {
    const queryParams = new URLSearchParams();
    if (params?.conversation_id) queryParams.set('conversation_id', params.conversation_id);
    if (params?.time_range) queryParams.set('time_range', params.time_range);
    if (params?.start_time) queryParams.set('start_time', params.start_time);
    if (params?.end_time) queryParams.set('end_time', params.end_time);

    const response = await fetch(`${API_BASE}/metrics?${queryParams}`);
    return response.json();
  },

  async getSnapshot(params?: {
    conversation_id?: string;
    start_time?: string;
    end_time?: string;
  }) {
    const queryParams = new URLSearchParams();
    if (params?.conversation_id) queryParams.set('conversation_id', params.conversation_id);
    if (params?.start_time) queryParams.set('start_time', params.start_time);
    if (params?.end_time) queryParams.set('end_time', params.end_time);

    const response = await fetch(`${API_BASE}/metrics/snapshot?${queryParams}`);
    return response.json();
  },

  // Debug
  async getEvents(params?: {
    conversation_id?: string;
    event_type?: string;
    limit?: number;
  }) {
    const queryParams = new URLSearchParams();
    if (params?.conversation_id) queryParams.set('conversation_id', params.conversation_id);
    if (params?.event_type) queryParams.set('event_type', params.event_type);
    if (params?.limit) queryParams.set('limit', params.limit.toString());

    const response = await fetch(`${API_BASE}/debug/events?${queryParams}`);
    return response.json();
  },

  async getTraces(conversationId?: string) {
    const queryParams = conversationId
      ? `?conversation_id=${conversationId}`
      : '';
    const response = await fetch(`${API_BASE}/debug/traces${queryParams}`);
    return response.json();
  },

  async getPromptLogs(params?: { conversation_id?: string; limit?: number }) {
    const queryParams = new URLSearchParams();
    if (params?.conversation_id) queryParams.set('conversation_id', params.conversation_id);
    if (params?.limit) queryParams.set('limit', params.limit.toString());

    const response = await fetch(`${API_BASE}/debug/prompts?${queryParams}`);
    return response.json();
  },

  // Research
  async listExperiments() {
    const response = await fetch(`${API_BASE}/research/experiments`);
    return response.json();
  },

  async getExperiment(experimentId: string) {
    const response = await fetch(
      `${API_BASE}/research/experiments/${experimentId}`
    );
    return response.json();
  },

  async createExperiment(data: any) {
    const response = await fetch(`${API_BASE}/research/experiments`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    return response.json();
  },

  async getResults(experimentId: string) {
    const response = await fetch(
      `${API_BASE}/research/results/${experimentId}`
    );
    return response.json();
  },

  async listDatasets() {
    const response = await fetch(`${API_BASE}/research/datasets`);
    return response.json();
  },

  // Scripting
  async listScripts(tag?: string) {
    const queryParams = tag ? `?tag=${tag}` : '';
    const response = await fetch(`${API_BASE}/scripts/scripts${queryParams}`);
    return response.json();
  },

  async getScript(scriptId: string) {
    const response = await fetch(`${API_BASE}/scripts/scripts/${scriptId}`);
    return response.json();
  },

  async createScript(data: any) {
    const response = await fetch(`${API_BASE}/scripts/scripts`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    return response.json();
  },

  async executeScript(scriptId: string, parameters?: any) {
    const response = await fetch(`${API_BASE}/scripts/execute`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ script_id: scriptId, parameters }),
    });
    return response.json();
  },

  async listExecutions(scriptId?: string, limit?: number) {
    const queryParams = new URLSearchParams();
    if (scriptId) queryParams.set('script_id', scriptId);
    if (limit) queryParams.set('limit', limit.toString());

    const response = await fetch(`${API_BASE}/scripts/executions?${queryParams}`);
    return response.json();
  },

  async listScheduledTasks(enabledOnly?: boolean) {
    const queryParams = enabledOnly ? '?enabled_only=true' : '';
    const response = await fetch(`${API_BASE}/scripts/scheduled${queryParams}`);
    return response.json();
  },
};
