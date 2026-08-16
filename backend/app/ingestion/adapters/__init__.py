from app.ingestion.adapters.base import LegalSourceAdapter
from app.ingestion.adapters.registry import all_adapters, get_adapter

__all__ = ["LegalSourceAdapter", "all_adapters", "get_adapter"]
