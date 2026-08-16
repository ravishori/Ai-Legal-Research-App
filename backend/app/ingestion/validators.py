from __future__ import annotations

from datetime import date
from typing import Any


class ValidationError(ValueError):
    pass


def _parse_date(value: Any) -> date | None:
    if value in (None, ""):
        return None
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value)[:10])


def validate_document(normalized: dict[str, Any]) -> dict[str, Any]:
    if not normalized.get("source_document_id"):
        raise ValidationError("source_document_id is required")
    if not normalized.get("title"):
        raise ValidationError("title is required")
    if not (normalized.get("document_text") or "").strip():
        raise ValidationError("document_text is required")
    if not normalized.get("document_type"):
        raise ValidationError("document_type is required")

    data = dict(normalized)
    data["date_of_judgment"] = _parse_date(data.get("date_of_judgment"))
    data["date_of_order"] = _parse_date(data.get("date_of_order"))
    return data
