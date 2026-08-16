from datetime import date as Date
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class SourceOut(BaseModel):
    id: str
    name: str
    source_type: str
    status: str
    adapter_name: str
    adapter_version: str
    access_method: str
    automated_access: bool
    enabled: bool = False
    base_url: str | None = None
    notes: str | None = None
    last_ingestion_at: datetime | None = None
    last_successful_sync: datetime | None = None
    document_count: int = 0

    model_config = {"from_attributes": True}


class DocumentListItem(BaseModel):
    id: str
    title: str
    court: str | None = None
    citation: str | None = None
    document_type: str
    date_of_judgment: Date | None = None
    date_of_order: Date | None = None
    source_name: str
    is_sample: bool


class DocumentOut(BaseModel):
    id: str
    source_id: str
    source_name: str
    source_document_id: str
    adapter_name: str
    adapter_version: str
    document_type: str
    title: str
    case_number: str | None = None
    citation: str | None = None
    court: str | None = None
    bench: str | None = None
    judges: str | None = None
    date_of_judgment: Date | None = None
    date_of_order: Date | None = None
    petitioner: str | None = None
    respondent: str | None = None
    acts: str | None = None
    sections: str | None = None
    legal_provisions: str | None = None
    keywords: str | None = None
    summary: str | None = None
    headnote: str | None = None
    document_text: str
    language: str | None = None
    source_url: str | None = None
    original_document_url: str | None = None
    content_hash: str
    is_sample: bool
    duplicate_of_id: str | None = None
    created_at: datetime
    updated_at: datetime
    retrieved_at: datetime

    model_config = {"from_attributes": True}


class SearchResultItem(BaseModel):
    model_config = ConfigDict(populate_by_name=True, serialize_by_alias=True)

    id: str
    title: str
    court: str | None = None
    result_date: Date | None = Field(default=None, alias="date", serialization_alias="date")
    citation: str | None = None
    document_type: str
    snippet: str | None = None
    source_name: str
    is_sample: bool
    relevance: float = Field(description="BM25 rank (higher is better; derived from SQLite bm25)")


class SearchResponse(BaseModel):
    query: str
    total: int
    page: int
    page_size: int
    results: list[SearchResultItem]


class SuggestionResponse(BaseModel):
    query: str
    suggestions: list[str]


class IngestionRunOut(BaseModel):
    id: str
    source_id: str
    status: str
    discovered: int
    processed: int
    inserted: int
    updated: int
    skipped: int = 0
    duplicates: int
    failed: int
    message: str | None = None
    started_at: datetime
    finished_at: datetime | None = None

    model_config = {"from_attributes": True}


class IngestionErrorOut(BaseModel):
    id: str
    run_id: str
    source_id: str
    document_id: str | None = None
    stage: str | None = None
    error_type: str
    error_message: str
    created_at: datetime

    model_config = {"from_attributes": True}


class IngestionRunDetail(IngestionRunOut):
    errors: list[IngestionErrorOut] = []


class DashboardStats(BaseModel):
    total_documents: int
    documents_by_source: dict[str, int]
    last_ingestion_at: datetime | None = None
    successful_runs: int
    failed_runs: int
    duplicates: int
    errors: int


class HealthOut(BaseModel):
    status: str
    database: str
    fts: str
