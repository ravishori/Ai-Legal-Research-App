from __future__ import annotations

from typing import Any


class NotConnectedAdapterError(RuntimeError):
    pass


class StubAdapter:
    """Mixin for sources that are designed but not connected."""

    def status(self) -> str:
        return "NOT CONNECTED"

    def automated_access(self) -> bool:
        return False

    def discover(self, query: str | None = None):  # noqa: ARG002
        raise NotConnectedAdapterError(
            f"{self.source_name()} is NOT CONNECTED. No documents were fetched."
        )

    def fetch(self, reference: dict[str, Any]) -> dict[str, Any]:
        raise NotConnectedAdapterError(
            f"{self.source_name()} is NOT CONNECTED. Fetch was not attempted."
        )

    def parse(self, raw_document: dict[str, Any]) -> dict[str, Any]:
        raise NotConnectedAdapterError("NOT CONNECTED")

    def normalize(self, parsed_document: dict[str, Any]) -> dict[str, Any]:
        raise NotConnectedAdapterError("NOT CONNECTED")
