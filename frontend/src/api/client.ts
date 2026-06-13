const API_BASE = import.meta.env.VITE_API_BASE ?? 'http://127.0.0.1:8000';

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, init);
  if (!response.ok) {
    throw new Error(`${response.status} ${response.statusText}`);
  }
  return response.json() as Promise<T>;
}

export const api = {
  dashboard: () => request('/api/dashboard'),
  filters: () => request('/api/filters'),
  forecast: (params: URLSearchParams) => request(`/api/forecast?${params.toString()}`),
  inventory: (params: URLSearchParams) => request(`/api/inventory/recommendation?${params.toString()}`),
  insights: () => request('/api/insights'),
  productExplorer: (params: URLSearchParams) => request(`/api/product-explorer?${params.toString()}`),
  modelMetrics: () => request('/api/model-metrics'),
  retrain: () => request('/api/retrain', { method: 'POST' }),
  upload: (file: File) => {
    const body = new FormData();
    body.append('file', file);
    return request('/api/upload-dataset', { method: 'POST', body });
  },
};

