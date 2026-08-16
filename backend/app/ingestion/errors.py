from __future__ import annotations


class PipelineError(Exception):
    """Structured failure for one document at a named pipeline stage."""

    def __init__(self, stage: str, message: str, document_id: str | None = None) -> None:
        super().__init__(message)
        self.stage = stage
        self.document_id = document_id
