from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from app.models.document import LegalDocument
from app.repositories.documents import DocumentRepository


class DedupeAction(str, Enum):
    INSERT = "insert"
    SKIP_UNCHANGED = "skip"
    UPDATE = "update"
    INSERT_CROSS_DUPLICATE = "cross_duplicate"


@dataclass
class DedupeResult:
    action: DedupeAction
    existing: LegalDocument | None = None
    duplicate_of: LegalDocument | None = None


class DeduplicationService:
    """Level 1: source_id + source_document_id. Level 2: content_hash."""

    def __init__(self, documents: DocumentRepository) -> None:
        self.documents = documents

    def decide(self, source_id: str, source_document_id: str, digest: str) -> DedupeResult:
        existing = self.documents.get_by_source_identity(source_id, source_document_id)
        if existing is not None:
            if existing.content_hash == digest:
                return DedupeResult(DedupeAction.SKIP_UNCHANGED, existing=existing)
            return DedupeResult(DedupeAction.UPDATE, existing=existing)
        cross = self.documents.find_by_content_hash(digest)
        if cross is not None:
            return DedupeResult(DedupeAction.INSERT_CROSS_DUPLICATE, duplicate_of=cross)
        return DedupeResult(DedupeAction.INSERT)
