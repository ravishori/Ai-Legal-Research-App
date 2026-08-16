from __future__ import annotations

from typing import Any

from app.ingestion.errors import PipelineError
from app.ingestion.stages import VALIDATE


class ValidationError(PipelineError):
    def __init__(self, message: str, document_id: str | None = None) -> None:
        super().__init__(VALIDATE, message, document_id=document_id)


def validate_document(normalized: dict[str, Any]) -> dict[str, Any]:
    """Reject incomplete records. Does not invent missing metadata."""
    source_document_id = (normalized.get("source_document_id") or "").strip() or None
    if not normalized.get("source_id"):
        raise ValidationError("source_id is required", source_document_id)
    if not source_document_id:
        raise ValidationError("source_document_id is required")
    if not (normalized.get("title") or "").strip():
        raise ValidationError("title is required", source_document_id)
    if not (normalized.get("document_text") or "").strip():
        raise ValidationError("document_text is required", source_document_id)
    if not normalized.get("document_type"):
        raise ValidationError("document_type is required", source_document_id)
    if not normalized.get("source_url"):
        raise ValidationError("source_url is required for provenance", source_document_id)
    if not normalized.get("content_hash"):
        raise ValidationError("content_hash is required", source_document_id)
    if normalized.get("source_id") == "sample" and not normalized.get("is_sample"):
        raise ValidationError("sample source records must set is_sample=true", source_document_id)

    return dict(normalized)
