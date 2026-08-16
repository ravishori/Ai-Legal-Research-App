from __future__ import annotations

from datetime import date, datetime
from typing import Any


def parse_date(value: Any) -> date | None:
    if value in (None, ""):
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    text = str(value)[:10]
    return date.fromisoformat(text)


def parse_raw_document(raw: dict[str, Any]) -> dict[str, Any]:
    """Independent parse stage: coerce types without inventing metadata."""
    parsed = dict(raw)
    for field in ("date_of_judgment", "date_of_order"):
        if field in parsed and parsed[field]:
            parsed[field] = parse_date(parsed[field]).isoformat() if parse_date(parsed[field]) else None
    for field in ("judges", "acts", "sections", "keywords", "legal_provisions"):
        value = parsed.get(field)
        if isinstance(value, list):
            parsed[field] = "; ".join(str(item) for item in value if item)
    return parsed
