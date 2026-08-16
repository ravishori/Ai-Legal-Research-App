from __future__ import annotations

import hashlib
import json
import time
from typing import Any

from sqlalchemy.orm import Session

from app.ingestion.adapters.base import LegalSourceAdapter
from app.ingestion.adapters.registry import SourceRegistry
from app.ingestion.adapters.stub import NotConnectedAdapterError
from app.ingestion.deduplication import DedupeAction, DeduplicationService
from app.ingestion.errors import PipelineError
from app.ingestion.hashing import content_hash
from app.ingestion.logutil import log_stage
from app.ingestion.normalizers import normalize_document
from app.ingestion.parsers import parse_raw_document
from app.ingestion.stages import DISCOVER, FETCH, NORMALIZE, PARSE, PERSIST
from app.ingestion.validators import ValidationError, validate_document
from app.models.document import DocumentVersion, LegalDocument, RawDocument
from app.models.ingestion import IngestionRun
from app.repositories.documents import DocumentRepository, SourceRepository
from app.repositories.ingestion import IngestionRepository
from app.search.fts import index_document

_DOCUMENT_FIELDS = (
    "source_document_id",
    "document_type",
    "title",
    "case_number",
    "citation",
    "court",
    "bench",
    "judges",
    "date_of_judgment",
    "date_of_order",
    "petitioner",
    "respondent",
    "acts",
    "sections",
    "legal_provisions",
    "keywords",
    "summary",
    "headnote",
    "document_text",
    "language",
    "source_url",
    "original_document_url",
    "is_sample",
    "adapter_name",
    "adapter_version",
)


class IngestionService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.documents = DocumentRepository(db)
        self.sources = SourceRepository(db)
        self.runs = IngestionRepository(db)
        self.dedupe = DeduplicationService(self.documents)

    def run(self, source_id: str, query: str | None = None) -> IngestionRun:
        adapter = SourceRegistry.get(source_id)
        return self.ingest_source(adapter, query)

    def ingest_source(self, adapter: LegalSourceAdapter, query: str | None = None) -> IngestionRun:
        run = self.runs.start_run(adapter.source_id())
        log_stage(run_id=run.id, source=adapter.source_id(), stage=DISCOVER, status="started")
        try:
            references = list(adapter.discover(query))
        except NotConnectedAdapterError as exc:
            log_stage(run_id=run.id, source=adapter.source_id(), stage=DISCOVER, status="failed", error=str(exc))
            self.runs.finish_run(run, "FAILED", str(exc))
            self.db.commit()
            return run
        except Exception as exc:  # noqa: BLE001
            self.runs.add_error(
                run,
                source_id=adapter.source_id(),
                document_id=None,
                error_type="discover",
                error_message=str(exc),
                stage=DISCOVER,
            )
            self.runs.finish_run(run, "FAILED", f"Discover failed: {exc}")
            self.db.commit()
            return run

        run.discovered = len(references)
        log_stage(run_id=run.id, source=adapter.source_id(), stage=DISCOVER, status="success")

        for reference in references:
            run.processed += 1
            source_document_id = str(reference.get("source_document_id") or reference.get("id") or "")
            started = time.perf_counter()
            try:
                nested = self.db.begin_nested()
                try:
                    self._ingest_one(adapter, run, reference)
                    nested.commit()
                except Exception:
                    nested.rollback()
                    raise
                log_stage(
                    run_id=run.id,
                    source=adapter.source_id(),
                    stage=PERSIST,
                    status="success",
                    document_id=source_document_id or None,
                    duration_ms=(time.perf_counter() - started) * 1000,
                )
            except PipelineError as exc:
                self.runs.add_error(
                    run,
                    source_id=adapter.source_id(),
                    document_id=exc.document_id or source_document_id or None,
                    error_type=exc.stage.lower(),
                    error_message=str(exc),
                    stage=exc.stage,
                )
                log_stage(
                    run_id=run.id,
                    source=adapter.source_id(),
                    stage=exc.stage,
                    status="failed",
                    document_id=exc.document_id or source_document_id or None,
                    error=str(exc),
                )
            except Exception as exc:  # noqa: BLE001
                self.runs.add_error(
                    run,
                    source_id=adapter.source_id(),
                    document_id=source_document_id or None,
                    error_type="ingest",
                    error_message=str(exc),
                    stage=PERSIST,
                )
                log_stage(
                    run_id=run.id,
                    source=adapter.source_id(),
                    stage=PERSIST,
                    status="failed",
                    document_id=source_document_id or None,
                    error=str(exc),
                )

        status = self._final_status(run)
        self.sources.refresh_document_count(adapter.source_id())
        self.runs.finish_run(run, status)
        self.db.commit()
        return run

    def _final_status(self, run: IngestionRun) -> str:
        succeeded = run.inserted + run.updated + run.skipped + run.duplicates
        if run.failed == 0:
            return "SUCCESS"
        if succeeded == 0:
            return "FAILED"
        return "PARTIAL"

    def _ingest_one(
        self,
        adapter: LegalSourceAdapter,
        run: IngestionRun,
        reference: dict[str, Any],
    ) -> None:
        try:
            raw = adapter.fetch(reference)
        except Exception as exc:  # noqa: BLE001
            raise PipelineError(FETCH, str(exc), str(reference.get("source_document_id") or "") or None) from exc
        try:
            parsed = parse_raw_document(adapter.parse(raw))
        except Exception as exc:  # noqa: BLE001
            raise PipelineError(PARSE, str(exc)) from exc
        try:
            mapped = adapter.normalize(parsed)
            normalized = normalize_document(
                mapped,
                adapter_name=adapter.__class__.__name__,
                adapter_version=adapter.adapter_version,
            )
        except Exception as exc:  # noqa: BLE001
            raise PipelineError(NORMALIZE, str(exc)) from exc

        digest = content_hash(normalized)
        normalized["content_hash"] = digest
        if not normalized.get("source_id"):
            normalized["source_id"] = adapter.source_id()
        validated = validate_document(normalized)

        decision = self.dedupe.decide(
            adapter.source_id(), validated["source_document_id"], digest
        )
        raw_hash = hashlib.sha256(
            json.dumps(raw, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")
        ).hexdigest()
        raw_row = RawDocument(
            source_id=adapter.source_id(),
            source_document_id=validated["source_document_id"],
            payload_json=json.dumps(raw, ensure_ascii=False, default=str),
            content_type="application/json",
            content_hash=raw_hash,
        )
        self.db.add(raw_row)

        if decision.action == DedupeAction.SKIP_UNCHANGED and decision.existing is not None:
            raw_row.legal_document_id = decision.existing.id
            run.skipped += 1
            return

        if decision.action == DedupeAction.UPDATE and decision.existing is not None:
            existing = decision.existing
            self._apply_fields(existing, validated, adapter, digest)
            existing.versions.append(
                DocumentVersion(content_hash=digest, document_text=validated["document_text"])
            )
            raw_row.legal_document_id = existing.id
            index_document(self.db, existing)
            run.updated += 1
            return

        document = LegalDocument(
            source_id=adapter.source_id(),
            source_name=adapter.source_name(),
            content_hash=digest,
            duplicate_of_id=decision.duplicate_of.id if decision.duplicate_of else None,
            **{key: validated[key] for key in _DOCUMENT_FIELDS},
        )
        self.documents.add(document)
        document.versions.append(
            DocumentVersion(content_hash=digest, document_text=validated["document_text"])
        )
        raw_row.legal_document_id = document.id
        index_document(self.db, document)
        run.inserted += 1
        if decision.action == DedupeAction.INSERT_CROSS_DUPLICATE:
            run.duplicates += 1

    def _apply_fields(
        self,
        document: LegalDocument,
        validated: dict[str, Any],
        adapter: LegalSourceAdapter,
        digest: str,
    ) -> None:
        document.source_name = adapter.source_name()
        document.content_hash = digest
        document.adapter_name = adapter.__class__.__name__
        document.adapter_version = adapter.adapter_version
        for key in _DOCUMENT_FIELDS:
            if key in {"adapter_name", "adapter_version", "source_document_id"}:
                continue
            setattr(document, key, validated.get(key))
