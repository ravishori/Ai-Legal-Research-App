from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.document import LegalDocument
from app.models.source import Source


class SourceRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_all(self) -> list[Source]:
        return list(self.db.scalars(select(Source).order_by(Source.name)).all())

    def get(self, source_id: str) -> Source | None:
        return self.db.get(Source, source_id)

    def upsert(self, source: Source) -> Source:
        existing = self.get(source.id)
        if existing is None:
            self.db.add(source)
            self.db.flush()
            return source
        existing.name = source.name
        existing.source_type = source.source_type
        existing.status = source.status
        existing.adapter_name = source.adapter_name
        existing.adapter_version = source.adapter_version
        existing.access_method = source.access_method
        existing.base_url = source.base_url
        existing.enabled = source.enabled
        existing.automated_access = source.automated_access
        existing.notes = source.notes
        self.db.flush()
        return existing

    def refresh_document_count(self, source_id: str) -> None:
        source = self.get(source_id)
        if source is None:
            return
        count = self.db.scalar(
            select(func.count()).select_from(LegalDocument).where(LegalDocument.source_id == source_id)
        )
        source.document_count = int(count or 0)


class DocumentRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, document_id: str) -> LegalDocument | None:
        return self.db.get(LegalDocument, document_id)

    def get_by_source_identity(self, source_id: str, source_document_id: str) -> LegalDocument | None:
        return self.db.scalar(
            select(LegalDocument).where(
                LegalDocument.source_id == source_id,
                LegalDocument.source_document_id == source_document_id,
            )
        )

    def find_by_content_hash(self, content_hash: str, exclude_id: str | None = None) -> LegalDocument | None:
        stmt = select(LegalDocument).where(LegalDocument.content_hash == content_hash)
        if exclude_id:
            stmt = stmt.where(LegalDocument.id != exclude_id)
        return self.db.scalar(stmt)

    def list_documents(
        self,
        *,
        source_id: str | None = None,
        document_type: str | None = None,
        court: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[int, list[LegalDocument]]:
        stmt = select(LegalDocument)
        count_stmt = select(func.count()).select_from(LegalDocument)
        if source_id:
            stmt = stmt.where(LegalDocument.source_id == source_id)
            count_stmt = count_stmt.where(LegalDocument.source_id == source_id)
        if document_type:
            stmt = stmt.where(LegalDocument.document_type == document_type)
            count_stmt = count_stmt.where(LegalDocument.document_type == document_type)
        if court:
            stmt = stmt.where(LegalDocument.court.ilike(f"%{court}%"))
            count_stmt = count_stmt.where(LegalDocument.court.ilike(f"%{court}%"))
        total = int(self.db.scalar(count_stmt) or 0)
        rows = list(
            self.db.scalars(
                stmt.order_by(LegalDocument.updated_at.desc()).offset(offset).limit(limit)
            ).all()
        )
        return total, rows

    def add(self, document: LegalDocument) -> LegalDocument:
        self.db.add(document)
        self.db.flush()
        return document

    def titles_for_suggestions(self, prefix: str, limit: int = 8) -> list[str]:
        rows = self.db.scalars(
            select(LegalDocument.title)
            .where(LegalDocument.title.ilike(f"%{prefix}%"))
            .limit(limit)
        ).all()
        return list(rows)

    def count_all(self) -> int:
        return int(self.db.scalar(select(func.count()).select_from(LegalDocument)) or 0)

    def counts_by_source(self) -> dict[str, int]:
        rows = self.db.execute(
            select(LegalDocument.source_name, func.count())
            .group_by(LegalDocument.source_name)
        ).all()
        return {name: int(count) for name, count in rows}

    def documents_for_date_filter(self, from_date: date | None, to_date: date | None):
        stmt = select(LegalDocument.id)
        if from_date:
            stmt = stmt.where(
                (LegalDocument.date_of_judgment >= from_date)
                | (LegalDocument.date_of_order >= from_date)
            )
        if to_date:
            stmt = stmt.where(
                (LegalDocument.date_of_judgment <= to_date)
                | (LegalDocument.date_of_order <= to_date)
            )
        return {row[0] for row in self.db.execute(stmt).all()}
