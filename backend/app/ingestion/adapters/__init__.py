from app.ingestion.adapters.base import LegalSourceAdapter
from app.ingestion.adapters.registry import SourceRegistry, all_adapters, get_adapter

__all__ = ["LegalSourceAdapter", "SourceRegistry", "all_adapters", "get_adapter"]
