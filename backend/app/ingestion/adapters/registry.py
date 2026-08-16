from __future__ import annotations

from app.ingestion.adapters.base import LegalSourceAdapter
from app.ingestion.adapters.external import (
    GovernmentGazetteAdapter,
    HighCourtsAdapter,
    IndiaCodeAdapter,
    SupremeCourtAdapter,
)
from app.ingestion.adapters.sample import SampleLegalAdapter, SampleLocalAdapter

ADAPTERS: dict[str, type[LegalSourceAdapter]] = {
    "sample": SampleLegalAdapter,
    "sci": SupremeCourtAdapter,
    "high-courts": HighCourtsAdapter,
    "india-code": IndiaCodeAdapter,
    "gazette": GovernmentGazetteAdapter,
}


class SourceRegistry:
    """Resolve source_id → adapter. API routes must not branch on source names."""

    @staticmethod
    def ids() -> list[str]:
        return list(ADAPTERS.keys())

    @staticmethod
    def get(source_id: str) -> LegalSourceAdapter:
        try:
            cls = ADAPTERS[source_id]
        except KeyError as exc:
            raise KeyError(f"Unknown source: {source_id}") from exc
        return cls()

    @staticmethod
    def all() -> list[LegalSourceAdapter]:
        return [cls() for cls in ADAPTERS.values()]


def get_adapter(source_id: str) -> LegalSourceAdapter:
    return SourceRegistry.get(source_id)


def all_adapters() -> list[LegalSourceAdapter]:
    return SourceRegistry.all()


__all__ = [
    "ADAPTERS",
    "SampleLegalAdapter",
    "SampleLocalAdapter",
    "SourceRegistry",
    "all_adapters",
    "get_adapter",
]
