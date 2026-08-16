from sqlalchemy.orm import Session

from app.ingestion.adapters.registry import all_adapters
from app.models.source import Source
from app.repositories.documents import SourceRepository


def sync_source_catalog(db: Session) -> list[Source]:
    repo = SourceRepository(db)
    sources = []
    for adapter in all_adapters():
        source = Source(
            id=adapter.source_id(),
            name=adapter.source_name(),
            source_type=adapter.source_type(),
            status=adapter.status(),
            adapter_name=adapter.__class__.__name__,
            adapter_version=adapter.adapter_version,
            access_method=adapter.access_method(),
            base_url=adapter.base_url(),
            enabled=adapter.enabled(),
            automated_access=adapter.automated_access(),
            notes=adapter.notes(),
        )
        sources.append(repo.upsert(source))
    db.commit()
    return sources
