from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable

from app.core.config import SEED_DIR
from app.ingestion.adapters.base import LegalSourceAdapter


class SampleLocalAdapter(LegalSourceAdapter):
    """Fully functional Phase-1 source: local SAMPLE / TEST DATA JSON files."""

    adapter_version = "0.1.0"

    def __init__(self, seed_dir: Path | None = None) -> None:
        self.seed_dir = seed_dir or SEED_DIR

    def source_id(self) -> str:
        return "sample"

    def source_name(self) -> str:
        return "Sample/Test Dataset"

    def source_type(self) -> str:
        return "sample"

    def status(self) -> str:
        return "CONNECTED"

    def access_method(self) -> str:
        return "local JSON seed files"

    def notes(self) -> str:
        return "Synthetic SAMPLE / TEST DATA only. Not real court judgments."

    def discover(self, query: str | None = None) -> Iterable[dict[str, Any]]:
        records = []
        for name in ("sample_cases.json", "sample_orders.json", "sample_legislation.json"):
            path = self.seed_dir / name
            payload = json.loads(path.read_text(encoding="utf-8"))
            for item in payload:
                if query:
                    blob = json.dumps(item).lower()
                    if query.lower() not in blob:
                        continue
                records.append(item)
        return records

    def fetch(self, reference: dict[str, Any]) -> dict[str, Any]:
        return dict(reference)

    def parse(self, raw_document: dict[str, Any]) -> dict[str, Any]:
        return dict(raw_document)

    def normalize(self, parsed_document: dict[str, Any]) -> dict[str, Any]:
        data = dict(parsed_document)
        data.setdefault("source_id", self.source_id())
        data.setdefault("source_name", self.source_name())
        data.setdefault("is_sample", True)
        data.setdefault("adapter_name", self.__class__.__name__)
        data.setdefault("adapter_version", self.adapter_version)
        title = data.get("title") or "Untitled sample document"
        if "SAMPLE / TEST DATA" not in title.upper() and "SAMPLE" not in title.upper():
            data["title"] = f"[SAMPLE / TEST DATA] {title}"
        return data
