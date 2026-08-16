export type SearchResult = {
  id: string;
  title: string;
  court: string | null;
  date: string | null;
  citation: string | null;
  document_type: string;
  snippet: string | null;
  source_name: string;
  is_sample: boolean;
  relevance: number;
};

export type SearchResponse = {
  query: string;
  total: number;
  page: number;
  page_size: number;
  results: SearchResult[];
};

export type DocumentDetail = {
  id: string;
  source_id: string;
  source_name: string;
  source_document_id: string;
  adapter_name: string;
  adapter_version: string;
  document_type: string;
  title: string;
  case_number: string | null;
  citation: string | null;
  court: string | null;
  bench: string | null;
  judges: string | null;
  date_of_judgment: string | null;
  date_of_order: string | null;
  petitioner: string | null;
  respondent: string | null;
  acts: string | null;
  sections: string | null;
  legal_provisions: string | null;
  keywords: string | null;
  summary: string | null;
  headnote: string | null;
  document_text: string;
  language: string | null;
  source_url: string | null;
  original_document_url: string | null;
  content_hash: string;
  is_sample: boolean;
  retrieved_at: string;
};

export type SourceItem = {
  id: string;
  name: string;
  source_type: string;
  status: string;
  adapter_name: string;
  adapter_version: string;
  access_method: string;
  notes: string | null;
  last_ingestion_at: string | null;
  document_count: number;
};

export type IngestionRun = {
  id: string;
  source_id: string;
  status: string;
  discovered: number;
  processed: number;
  inserted: number;
  updated: number;
  skipped: number;
  duplicates: number;
  failed: number;
  message: string | null;
  started_at: string;
  finished_at: string | null;
};

export type DashboardStats = {
  total_documents: number;
  documents_by_source: Record<string, number>;
  last_ingestion_at: string | null;
  successful_runs: number;
  failed_runs: number;
  duplicates: number;
  errors: number;
};

export type SearchParams = {
  q: string;
  court?: string;
  source?: string;
  document_type?: string;
  from_date?: string;
  to_date?: string;
  act?: string;
  section?: string;
};
