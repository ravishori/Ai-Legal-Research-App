from __future__ import annotations

from typing import Any

from app.core.security import sanitize_plain_text


def join_list(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, list):
        text = "; ".join(str(item) for item in value if item)
        return sanitize_plain_text(text, 4000)
    return sanitize_plain_text(str(value), 4000)


def normalize_document(parsed: dict[str, Any], *, adapter_name: str, adapter_version: str) -> dict[str, Any]:
    """Map parsed source fields onto the common legal document model.

    Missing source fields remain null. Values are not invented.
    """
    title = sanitize_plain_text(parsed.get("title"), 1000) or "Untitled document"
    text = sanitize_plain_text(parsed.get("document_text"), 200_000) or ""
    return {
        "source_document_id": str(parsed.get("source_document_id") or parsed.get("id") or "").strip(),
        "document_type": sanitize_plain_text(parsed.get("document_type"), 64) or "unknown",
        "title": title,
        "case_number": sanitize_plain_text(parsed.get("case_number"), 255),
        "citation": sanitize_plain_text(parsed.get("citation"), 255),
        "court": sanitize_plain_text(parsed.get("court"), 255),
        "bench": sanitize_plain_text(parsed.get("bench"), 255),
        "judges": join_list(parsed.get("judges")),
        "date_of_judgment": parsed.get("date_of_judgment") or None,
        "date_of_order": parsed.get("date_of_order") or None,
        "petitioner": sanitize_plain_text(parsed.get("petitioner"), 500),
        "respondent": sanitize_plain_text(parsed.get("respondent"), 500),
        "acts": join_list(parsed.get("acts")),
        "sections": join_list(parsed.get("sections")),
        "legal_provisions": join_list(parsed.get("legal_provisions")),
        "keywords": join_list(parsed.get("keywords")),
        "summary": sanitize_plain_text(parsed.get("summary"), 20_000),
        "headnote": sanitize_plain_text(parsed.get("headnote"), 20_000),
        "document_text": text,
        "language": sanitize_plain_text(parsed.get("language"), 32) or "en",
        "source_url": sanitize_plain_text(parsed.get("source_url"), 1000),
        "original_document_url": sanitize_plain_text(parsed.get("original_document_url"), 1000),
        "is_sample": bool(parsed.get("is_sample", False)),
        "adapter_name": adapter_name,
        "adapter_version": adapter_version,
    }
