from __future__ import annotations

import json
from typing import Any

from sqlalchemy.orm import Session

from app.ingestion.adapters.base import LegalSourceAdapter
from app.ingestion.adapters.stub import NotConnectedAdapterError
from app.ingestion.hashing import content_hash
from app.ingestion.normalizers import normalize_document
from app.ingestion.parsers import parse_raw_document
from app.ingestion.validators import ValidationError, validate_document
from app.models.document import DocumentVersion, LegalDocument, RawDocument
from app.models.ingestion import IngestionRun
from app.repositories.documents import DocumentRepository, SourceRepository
from app.repositories.ingestion import IngestionRepository
from app.search.fts import index_document


class IngestionService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.documents = DocumentRepository(db)
        self.sources = SourceRepository(db)
        self.runs = IngestionRepository(db)

    def ingest_source(self, adapter: LegalSourceAdapter, query: str | None = None) -> IngestionRun:
        run = self.runs.start_run(adapter.source_id())
        try:
            references = list(adapter.discover(query))
        except NotConnectedAdapterError as exc:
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
            )
            self.runs.finish_run(run, "FAILED", f"Discover failed: {exc}")
            self.db.commit()
            return run

        run.discovered = len(references)
        for reference in references:
            run.processed += 1
            source_document_id = str(reference.get("source_document_id") or reference.get("id") or "")
            try:
                self._ingest_one(adapter, run, reference)
            except ValidationError as exc:
                self.runs.add_error(
                    run,
                    source_id=adapter.source_id(),
                    document_id=source_document_id or None,
                    error_type="validation",
                    error_message=str(exc),
                )
            except Exception as exc:  # noqa: BLE001
                self.runs.add_error(
                    run,
                    source_id=adapter.source_id(),
                    document_id=source_document_id or None,
                    error_type="ingest",
                    error_message=str(exc),
                )

        status = "SUCCESS" if run.failed == 0 else ("PARTIAL" if run.inserted or run.updated else "FAILED")
        self.sources.refresh_document_count(adapter.source_id())
        self.runs.finish_run(run, status)
        self.db.commit()
        return run

    def _ingest_one(
        self,
        adapter: LegalSourceAdapter,
        run: IngestionRun,
        reference: dict[str, Any],
    ) -> None:
        raw = adapter.fetch(reference)
        parsed = parse_raw_document(adapter.parse(raw))
        normalized = normalize_document(
            adapter.normalize(parsed),
            adapter_name=adapter.__class__.__name__,
            adapter_version=adapter.adapter_version,
        )
        validated = validate_document(normalized)
        digest = content_hash(validated)

        raw_row = RawDocument(
            source_id=adapter.source_id(),
            source_document_id=validated["source_document_id"],
            payload_json=json.dumps(raw, ensure_ascii=False, default=str),
        )
        self.db.add(raw_row)

        existing = self.documents.get_by_source_identity(
            adapter.source_id(), validated["source_document_id"]
        )
        if existing is not None:
            if existing.content_hash == digest:
                run.duplicates += 1
                raw_row.legal_document_id = existing.id
                return
            self._apply_fields(existing, validated, adapter, digest)
            existing.versions.append(
                DocumentVersion(content_hash=digest, document_text=validated["document_text"])
            )
            raw_row.legal_document_id = existing.id
            index_document(self.db, existing)
            run.updated += 1
            return

        cross = self.documents.find_by_content_hash(digest)
        document = LegalDocument(
            source_id=adapter.source_id(),
            source_name=adapter.source_name(),
            content_hash=digest,
            duplicate_of_id=cross.id if cross else None,
            **{
                key: validated[key]
                for key in (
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
            },
        )
        self.documents.add(document)
        document.versions.append(
            DocumentVersion(content_hash=digest, document_text=validated["document_text"])
        )
        raw_row.legal_document_id = document.id
        index_document(self.db, document)
        run.inserted += 1
        if cross is not None:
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
        for key in (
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
        ):
            setattr(document, key, validated.get(key))
