from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Iterable


class LegalSourceAdapter(ABC):
    """Isolate every external or local source behind one adapter contract."""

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

    def notes(self) -> str:
        return ""

    def automated_access(self) -> bool:
        return self.status() == "CONNECTED"

    @abstractmethod
    def discover(self, query: str | None = None) -> Iterable[dict[str, Any]]:
        raise NotImplementedError

    @abstractmethod
    def fetch(self, reference: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def parse(self, raw_document: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def normalize(self, parsed_document: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError
