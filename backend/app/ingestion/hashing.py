from __future__ import annotations

import hashlib
import json
from typing import Any


def canonical_payload(normalized: dict[str, Any]) -> str:
    """Hash normalized searchable content, not source provenance fields."""
    payload = {
        "title": normalized.get("title"),
        "document_type": normalized.get("document_type"),
        "case_number": normalized.get("case_number"),
        "citation": normalized.get("citation"),
        "court": normalized.get("court"),
        "document_text": normalized.get("document_text"),
        "date_of_judgment": str(normalized.get("date_of_judgment") or ""),
        "date_of_order": str(normalized.get("date_of_order") or ""),
    }
    return json.dumps(payload, sort_keys=True, ensure_ascii=False)


def content_hash(normalized: dict[str, Any]) -> str:
    digest = hashlib.sha256(canonical_payload(normalized).encode("utf-8"))
    return digest.hexdigest()
