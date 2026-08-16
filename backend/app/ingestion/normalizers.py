from __future__ import annotations

from typing import Any

from app.core.security import sanitize_plain_text
from app.ingestion.parsers import parse_date

COURT_ALIASES = {
    "supreme court": "Supreme Court of India",
    "sci": "Supreme Court of India",
    "supreme court of india": "Supreme Court of India",
}

DOCUMENT_TYPE_ALIASES = {
    "judgement": "judgment",
    "judgment": "judgment",
    "order": "order",
    "legislation": "legislation",
    "statute": "legislation",
    "act": "legislation",
}


def empty_to_none(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, str) and not value.strip():
        return None
    return value


def join_list(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, list):
        text = "; ".join(str(item).strip() for item in value if str(item).strip())
        return sanitize_plain_text(text, 4000)
    return empty_to_none(sanitize_plain_text(str(value), 4000))


def normalize_court(value: Any) -> str | None:
    text = empty_to_none(sanitize_plain_text(value, 255) if value is not None else None)
    if not text:
        return None
    return COURT_ALIASES.get(text.lower(), text)


def normalize_document_type(value: Any) -> str:
    text = (sanitize_plain_text(value, 64) or "").strip().lower()
    return DOCUMENT_TYPE_ALIASES.get(text, text or "unknown")


def normalize_document(parsed: dict[str, Any], *, adapter_name: str, adapter_version: str) -> dict[str, Any]:
    """Shared cleanup. Does not invent titles or legal conclusions."""
    title = empty_to_none(sanitize_plain_text(parsed.get("title"), 1000))
    text = sanitize_plain_text(parsed.get("document_text"), 200_000) or ""
    return {
        "source_id": empty_to_none(str(parsed.get("source_id") or "").strip()),
        "source_document_id": str(parsed.get("source_document_id") or parsed.get("id") or "").strip(),
        "document_type": normalize_document_type(parsed.get("document_type")),
        "title": title or "",
        "case_number": empty_to_none(sanitize_plain_text(parsed.get("case_number"), 255)),
        "citation": empty_to_none(sanitize_plain_text(parsed.get("citation"), 255)),
        "court": normalize_court(parsed.get("court")),
        "bench": empty_to_none(sanitize_plain_text(parsed.get("bench"), 255)),
        "judges": join_list(parsed.get("judges")),
        "date_of_judgment": parse_date(parsed.get("date_of_judgment")),
        "date_of_order": parse_date(parsed.get("date_of_order")),
        "petitioner": empty_to_none(sanitize_plain_text(parsed.get("petitioner"), 500)),
        "respondent": empty_to_none(sanitize_plain_text(parsed.get("respondent"), 500)),
        "acts": join_list(parsed.get("acts")),
        "sections": join_list(parsed.get("sections")),
        "legal_provisions": join_list(parsed.get("legal_provisions")),
        "keywords": join_list(parsed.get("keywords")),
        "summary": empty_to_none(sanitize_plain_text(parsed.get("summary"), 20_000)),
        "headnote": empty_to_none(sanitize_plain_text(parsed.get("headnote"), 20_000)),
        "document_text": text,
        "language": empty_to_none(sanitize_plain_text(parsed.get("language"), 32)) or "en",
        "source_url": empty_to_none(sanitize_plain_text(parsed.get("source_url"), 1000)),
        "original_document_url": empty_to_none(sanitize_plain_text(parsed.get("original_document_url"), 1000)),
        "is_sample": bool(parsed.get("is_sample", False)),
        "adapter_name": adapter_name,
        "adapter_version": adapter_version,
    }
