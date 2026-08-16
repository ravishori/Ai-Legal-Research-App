from app.ingestion.adapters.base import LegalSourceAdapter
from app.ingestion.adapters.external import (
    GovernmentGazetteAdapter,
    HighCourtsAdapter,
    IndiaCodeAdapter,
    SupremeCourtAdapter,
)
from app.ingestion.adapters.sample import SampleLocalAdapter

ADAPTERS: dict[str, type[LegalSourceAdapter]] = {
    "sample": SampleLocalAdapter,
    "sci": SupremeCourtAdapter,
    "high-courts": HighCourtsAdapter,
    "india-code": IndiaCodeAdapter,
    "gazette": GovernmentGazetteAdapter,
}


def get_adapter(source_id: str) -> LegalSourceAdapter:
    try:
        cls = ADAPTERS[source_id]
    except KeyError as exc:
        raise KeyError(f"Unknown source: {source_id}") from exc
    return cls()


def all_adapters() -> list[LegalSourceAdapter]:
    return [cls() for cls in ADAPTERS.values()]
