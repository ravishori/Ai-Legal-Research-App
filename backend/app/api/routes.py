from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import OperationalError
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db.session import get_engine
from app.ingestion.adapters.registry import all_adapters, get_adapter
from app.ingestion.adapters.stub import NotConnectedAdapterError
from app.ingestion.pipeline import IngestionService
from app.repositories.documents import DocumentRepository, SourceRepository
from app.repositories.ingestion import IngestionRepository
from app.schemas.legal import (
    DashboardStats,
    DocumentListItem,
    DocumentOut,
    HealthOut,
    IngestionRunDetail,
    IngestionRunOut,
    SearchResponse,
    SearchResultItem,
    SourceOut,
    SuggestionResponse,
)
from app.search.fts import fts_available
from app.search.service import SearchService
from app.services.catalog import sync_source_catalog

router = APIRouter()


@router.get("/health", response_model=HealthOut)
def health(db: Session = Depends(get_db)) -> HealthOut:
    engine = get_engine()
    db.execute(text("SELECT 1"))
    return HealthOut(
        status="ok",
        database="sqlite",
        fts="available" if fts_available(engine) else "missing",
    )


@router.get("/sources", response_model=list[SourceOut])
def list_sources(db: Session = Depends(get_db)) -> list[SourceOut]:
    sync_source_catalog(db)
    sources = SourceRepository(db).list_all()
    return [SourceOut.model_validate(source) for source in sources]


@router.get("/documents", response_model=list[DocumentListItem])
def list_documents(
    source: str | None = None,
    document_type: str | None = None,
    court: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> list[DocumentListItem]:
    _, rows = DocumentRepository(db).list_documents(
        source_id=source,
        document_type=document_type,
        court=court,
        limit=page_size,
        offset=(page - 1) * page_size,
    )
    return [
        DocumentListItem(
            id=row.id,
            title=row.title,
            court=row.court,
            citation=row.citation,
            document_type=row.document_type,
            date_of_judgment=row.date_of_judgment,
            date_of_order=row.date_of_order,
            source_name=row.source_name,
            is_sample=row.is_sample,
        )
        for row in rows
    ]


@router.get("/documents/{document_id}", response_model=DocumentOut)
def get_document(document_id: str, db: Session = Depends(get_db) ) -> DocumentOut:
    document = DocumentRepository(db).get(document_id)
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return DocumentOut.model_validate(document)


@router.get("/search", response_model=SearchResponse)
def search(
    q: str = "",
    court: str | None = None,
    source: str | None = None,
    document_type: str | None = None,
    from_date: date | None = None,
    to_date: date | None = None,
    act: str | None = None,
    section: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> SearchResponse:
    try:
        total, hits = SearchService(db).search(
            q=q,
            court=court,
            source=source,
            document_type=document_type,
            from_date=from_date,
            to_date=to_date,
            act=act,
            section=section,
            page=page,
            page_size=page_size,
        )
    except OperationalError as exc:
        raise HTTPException(status_code=400, detail="Invalid search query") from exc
    results = [
        SearchResultItem(
            id=hit.document.id,
            title=hit.document.title,
            court=hit.document.court,
            result_date=hit.document.date_of_judgment or hit.document.date_of_order,
            citation=hit.document.citation,
            document_type=hit.document.document_type,
            snippet=hit.snippet or (hit.document.summary or "")[:240],
            source_name=hit.document.source_name,
            is_sample=hit.document.is_sample,
            relevance=round(hit.relevance, 4),
        )
        for hit in hits
    ]
    return SearchResponse(query=q, total=total, page=page, page_size=page_size, results=results)


@router.get("/search/suggestions", response_model=SuggestionResponse)
def suggestions(q: str = "", db: Session = Depends(get_db)) -> SuggestionResponse:
    return SuggestionResponse(query=q, suggestions=SearchService(db).suggestions(q))


@router.post("/ingestion/source/{source_id}", response_model=IngestionRunOut)
def ingest_source(source_id: str, db: Session = Depends(get_db)) -> IngestionRunOut:
    sync_source_catalog(db)
    try:
        adapter = get_adapter(source_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    if adapter.status() != "CONNECTED":
        run = IngestionService(db).ingest_source(adapter)
        return IngestionRunOut.model_validate(run)
    run = IngestionService(db).ingest_source(adapter)
    return IngestionRunOut.model_validate(run)


@router.post("/ingestion/all", response_model=list[IngestionRunOut])
def ingest_all(db: Session = Depends(get_db)) -> list[IngestionRunOut]:
    sync_source_catalog(db)
    service = IngestionService(db)
    runs = []
    for adapter in all_adapters():
        try:
            runs.append(service.ingest_source(adapter))
        except NotConnectedAdapterError:
            runs.append(service.ingest_source(adapter))
    return [IngestionRunOut.model_validate(run) for run in runs]


@router.get("/ingestion/runs", response_model=list[IngestionRunOut])
def list_runs(db: Session = Depends(get_db)) -> list[IngestionRunOut]:
    return [IngestionRunOut.model_validate(run) for run in IngestionRepository(db).list_runs()]


@router.get("/ingestion/runs/{run_id}", response_model=IngestionRunDetail)
def get_run(run_id: str, db: Session = Depends(get_db)) -> IngestionRunDetail:
    run = IngestionRepository(db).get(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Ingestion run not found")
    return IngestionRunDetail.model_validate(run)


@router.get("/ingestion/stats", response_model=DashboardStats)
def ingestion_stats(db: Session = Depends(get_db)) -> DashboardStats:
    docs = DocumentRepository(db)
    extra = IngestionRepository(db).stats()
    return DashboardStats(
        total_documents=docs.count_all(),
        documents_by_source=docs.counts_by_source(),
        last_ingestion_at=extra["last_ingestion_at"],
        successful_runs=extra["successful_runs"],
        failed_runs=extra["failed_runs"],
        duplicates=extra["duplicates"],
        errors=extra["errors"],
    )
