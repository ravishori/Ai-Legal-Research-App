import type {
  DashboardStats,
  DocumentDetail,
  IngestionRun,
  SearchParams,
  SearchResponse,
  SourceItem,
} from "../types/legal";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(path, init);
  if (!response.ok) {
    throw new Error(`Request failed (${response.status})`);
  }
  return response.json() as Promise<T>;
}

export function searchDocuments(params: SearchParams, page = 1): Promise<SearchResponse> {
  const query = new URLSearchParams();
  Object.entries({ ...params, page: String(page), page_size: "20" }).forEach(([key, value]) => {
    if (value) query.set(key, value);
  });
  return request(`/api/search?${query.toString()}`);
}

export function getDocument(id: string): Promise<DocumentDetail> {
  return request(`/api/documents/${encodeURIComponent(id)}`);
}

export function getSources(): Promise<SourceItem[]> {
  return request("/api/sources");
}

export function getStats(): Promise<DashboardStats> {
  return request("/api/ingestion/stats");
}

export function getRuns(): Promise<IngestionRun[]> {
  return request("/api/ingestion/runs");
}

export function runSource(sourceId: string): Promise<IngestionRun> {
  return request(`/api/ingestion/source/${encodeURIComponent(sourceId)}`, { method: "POST" });
}

export function runAll(): Promise<IngestionRun[]> {
  return request("/api/ingestion/all", { method: "POST" });
}
