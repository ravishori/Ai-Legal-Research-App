from __future__ import annotations

import json
from pathlib import Path

from sqlalchemy import func, select

from app.ingestion.adapters.registry import SourceRegistry
from app.ingestion.adapters.sample import SampleLegalAdapter
from app.ingestion.deduplication import DedupeAction, DeduplicationService
from app.ingestion.hashing import content_hash
from app.ingestion.normalizers import normalize_court, normalize_document, normalize_document_type
from app.ingestion.pipeline import IngestionService
from app.ingestion.validators import ValidationError, validate_document
from app.models.document import LegalDocument
from app.repositories.documents import DocumentRepository
from app.search.fts import fts_row_count
from app.search.service import SearchService


def _write_fixture(tmp_path: Path, cases: list[dict]) -> SampleLegalAdapter:
    (tmp_path / "sample_cases.json").write_text(json.dumps(cases), encoding="utf-8")
    (tmp_path / "sample_orders.json").write_text("[]", encoding="utf-8")
    (tmp_path / "sample_legislation.json").write_text("[]", encoding="utf-8")
    return SampleLegalAdapter(seed_dir=tmp_path)


def _valid_record(**overrides) -> dict:
    record = {
        "source_document_id": "SAMPLE-FIX-001",
        "document_type": "judgment",
        "title": "[SAMPLE / TEST DATA] Fixture Case",
        "court": "Supreme Court",
        "date_of_judgment": "2024-01-18",
        "document_text": "SAMPLE / TEST DATA. Section 498A appears in this fixture.",
        "source_url": "https://example.invalid/sample/fixture-001",
        "is_sample": True,
        "acts": ["Indian Penal Code, 1860"],
        "sections": ["498A"],
    }
    record.update(overrides)
    return record


def test_registry_resolves_sample_and_stubs():
    sample = SourceRegistry.get("sample")
    assert isinstance(sample, SampleLegalAdapter)
    assert sample.status() == "CONNECTED"
    for source_id in ("sci", "high-courts", "india-code", "gazette"):
        assert SourceRegistry.get(source_id).status() == "NOT CONNECTED"


def test_normalize_court_and_type():
    assert normalize_court("supreme court") == "Supreme Court of India"
    assert normalize_document_type("Judgement") == "judgment"


def test_validate_missing_title():
    normalized = normalize_document(
        _valid_record(title=""),
        adapter_name="SampleLegalAdapter",
        adapter_version="0.2.0",
    )
    normalized["source_id"] = "sample"
    normalized["content_hash"] = content_hash(normalized)
    try:
        validate_document(normalized)
        raise AssertionError("expected validation failure")
    except ValidationError as exc:
        assert "title" in str(exc)
        assert exc.stage == "VALIDATE"


def test_validate_missing_source_id():
    normalized = normalize_document(
        _valid_record(),
        adapter_name="SampleLegalAdapter",
        adapter_version="0.2.0",
    )
    normalized["source_id"] = None
    normalized["content_hash"] = content_hash(normalized)
    try:
        validate_document(normalized)
        raise AssertionError("expected validation failure")
    except ValidationError as exc:
        assert "source_id" in str(exc)


def test_hash_changes_when_text_changes():
    first = normalize_document(_valid_record(), adapter_name="A", adapter_version="1")
    second = normalize_document(_valid_record(document_text="changed"), adapter_name="A", adapter_version="1")
    assert content_hash(first) != content_hash(second)
    assert content_hash(first) == content_hash(dict(first))


def test_dedupe_same_source_identity(db_session, tmp_path):
    adapter = _write_fixture(tmp_path, [_valid_record()])
    service = IngestionService(db_session)
    service.ingest_source(adapter)
    repo = DocumentRepository(db_session)
    decision = DeduplicationService(repo).decide("sample", "SAMPLE-FIX-001", repo.get_by_source_identity("sample", "SAMPLE-FIX-001").content_hash)
    assert decision.action == DedupeAction.SKIP_UNCHANGED


def test_first_and_repeat_ingestion_counts(db_session):
    service = IngestionService(db_session)
    first = service.run("sample")
    assert first.discovered == 42
    assert first.inserted == 42
    assert first.failed == 0
    assert first.status == "SUCCESS"
    docs = db_session.scalar(select(func.count()).select_from(LegalDocument))
    fts = fts_row_count(db_session)
    assert docs == 42
    assert fts == 42
    second = service.run("sample")
    assert second.discovered == 42
    assert second.inserted == 0
    assert second.skipped == 42
    assert second.updated == 0
    assert db_session.scalar(select(func.count()).select_from(LegalDocument)) == 42
    assert fts_row_count(db_session) == 42


def test_changed_document_updates_hash_and_fts(db_session, tmp_path):
    adapter = _write_fixture(tmp_path, [_valid_record()])
    service = IngestionService(db_session)
    first = service.ingest_source(adapter)
    assert first.inserted == 1
    adapter = _write_fixture(
        tmp_path,
        [_valid_record(document_text="SAMPLE / TEST DATA. Updated body mentions maintenance.")],
    )
    second = service.ingest_source(adapter)
    assert second.updated == 1
    assert second.inserted == 0
    document = DocumentRepository(db_session).get_by_source_identity("sample", "SAMPLE-FIX-001")
    assert "maintenance" in document.document_text
    assert len(document.versions) == 2
    total, hits = SearchService(db_session).search(q="maintenance")
    assert total >= 1
    assert any(hit.document.id == document.id for hit in hits)


def test_invalid_document_is_partial_and_not_persisted(db_session, tmp_path):
    adapter = _write_fixture(
        tmp_path,
        [
            _valid_record(source_document_id="SAMPLE-OK"),
            _valid_record(source_document_id="SAMPLE-BAD", title=""),
        ],
    )
    run = IngestionService(db_session).ingest_source(adapter)
    assert run.status == "PARTIAL"
    assert run.inserted == 1
    assert run.failed == 1
    assert db_session.scalar(select(func.count()).select_from(LegalDocument)) == 1
    assert DocumentRepository(db_session).get_by_source_identity("sample", "SAMPLE-BAD") is None
    errors = IngestionService(db_session).runs.get(run.id).errors
    assert errors[0].stage == "VALIDATE"


def test_complete_failure_status(db_session, tmp_path):
    adapter = _write_fixture(tmp_path, [_valid_record(title=""), _valid_record(source_document_id="B", title="")])
    run = IngestionService(db_session).ingest_source(adapter)
    assert run.status == "FAILED"
    assert run.inserted == 0
    assert run.failed == 2


def test_cross_source_hash_keeps_both_rows(db_session, tmp_path):
    adapter = _write_fixture(tmp_path, [_valid_record()])
    IngestionService(db_session).ingest_source(adapter)
    existing = DocumentRepository(db_session).get_by_source_identity("sample", "SAMPLE-FIX-001")
    digest = existing.content_hash
    decision = DeduplicationService(DocumentRepository(db_session)).decide("sci", "OTHER-1", digest)
    assert decision.action == DedupeAction.INSERT_CROSS_DUPLICATE
    assert decision.duplicate_of.id == existing.id


def test_search_regression_after_ingestion(client):
    response = client.get("/api/search", params={"q": "498A"})
    body = response.json()
    assert body["total"] >= 1
    assert "date" in body["results"][0]
    assert body["results"][0]["is_sample"] is True
    assert body["results"][0].get("snippet") is not None


def test_ingestion_api_run_and_history(client):
    first = client.post("/api/ingestion/source/sample")
    assert first.status_code == 200
    body = first.json()
    assert body["status"] == "SUCCESS"
    assert body["discovered"] == 42
    assert body["skipped"] == 42
    assert body["inserted"] == 0
    history = client.get("/api/ingestion/runs")
    assert history.status_code == 200
    assert len(history.json()) >= 1
    detail = client.get(f"/api/ingestion/runs/{body['id']}")
    assert detail.status_code == 200
    assert detail.json()["id"] == body["id"]
