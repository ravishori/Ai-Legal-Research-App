from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Iterable


class LegalSourceAdapter(ABC):
    """Source-specific access only. Persistence and FTS stay in the ingestion pipeline."""

    adapter_version = "0.1.0"

    @abstractmethod
    def source_id(self) -> str:
        raise NotImplementedError

    @abstractmethod
    def source_name(self) -> str:
        raise NotImplementedError

    @abstractmethod
    def source_type(self) -> str:
        raise NotImplementedError

    @abstractmethod
    def status(self) -> str:
        """CONNECTED | NOT CONNECTED | DISABLED | ERROR"""
        raise NotImplementedError

    @abstractmethod
    def access_method(self) -> str:
        raise NotImplementedError

    def base_url(self) -> str | None:
        return None

    def enabled(self) -> bool:
        return self.status() == "CONNECTED"

    def notes(self) -> str:
        return ""

    def automated_access(self) -> bool:
        return self.status() == "CONNECTED"

    @abstractmethod
    def discover(self, query: str | None = None) -> Iterable[dict[str, Any]]:
        """Return source-native references. Must not write to the database."""
        raise NotImplementedError

    @abstractmethod
    def fetch(self, reference: dict[str, Any]) -> dict[str, Any]:
        """Return raw payload for one reference. Must not write to the database."""
        raise NotImplementedError

    @abstractmethod
    def parse(self, raw_document: dict[str, Any]) -> dict[str, Any]:
        """Coerce source-native structure into a dict the pipeline can normalize."""
        raise NotImplementedError

    @abstractmethod
    def normalize(self, parsed_document: dict[str, Any]) -> dict[str, Any]:
        """Apply source-specific field mapping only. Shared cleanup lives in normalizers."""
        raise NotImplementedError
