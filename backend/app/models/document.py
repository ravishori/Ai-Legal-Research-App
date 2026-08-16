import uuid
from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, utcnow


def _uuid() -> str:
    return str(uuid.uuid4())


class LegalDocument(Base, TimestampMixin):
    __tablename__ = "legal_documents"
    __table_args__ = (
        UniqueConstraint("source_id", "source_document_id", name="uq_legal_documents_source_doc"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    source_id: Mapped[str] = mapped_column(ForeignKey("sources.id"), nullable=False, index=True)
    source_name: Mapped[str] = mapped_column(String(255), nullable=False)
    source_document_id: Mapped[str] = mapped_column(String(255), nullable=False)
    adapter_name: Mapped[str] = mapped_column(String(128), nullable=False)
    adapter_version: Mapped[str] = mapped_column(String(32), nullable=False)

    document_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(1000), nullable=False)

    case_number: Mapped[str | None] = mapped_column(String(255), nullable=True)
    citation: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    court: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    bench: Mapped[str | None] = mapped_column(String(255), nullable=True)
    judges: Mapped[str | None] = mapped_column(Text, nullable=True)

    date_of_judgment: Mapped[date | None] = mapped_column(Date, nullable=True, index=True)
    date_of_order: Mapped[date | None] = mapped_column(Date, nullable=True)

    petitioner: Mapped[str | None] = mapped_column(String(500), nullable=True)
    respondent: Mapped[str | None] = mapped_column(String(500), nullable=True)

    acts: Mapped[str | None] = mapped_column(Text, nullable=True)
    sections: Mapped[str | None] = mapped_column(Text, nullable=True)
    legal_provisions: Mapped[str | None] = mapped_column(Text, nullable=True)
    keywords: Mapped[str | None] = mapped_column(Text, nullable=True)

    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    headnote: Mapped[str | None] = mapped_column(Text, nullable=True)
    document_text: Mapped[str] = mapped_column(Text, nullable=False)
    language: Mapped[str | None] = mapped_column(String(32), nullable=True, default="en")

    source_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    original_document_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)

    content_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    is_sample: Mapped[bool] = mapped_column(default=False, index=True)
    duplicate_of_id: Mapped[str | None] = mapped_column(
        ForeignKey("legal_documents.id"), nullable=True
    )
    retrieved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    source: Mapped["Source"] = relationship(back_populates="documents")
    raw_documents: Mapped[list["RawDocument"]] = relationship(back_populates="legal_document")
    versions: Mapped[list["DocumentVersion"]] = relationship(back_populates="legal_document")


class RawDocument(Base):
    __tablename__ = "raw_documents"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    legal_document_id: Mapped[str | None] = mapped_column(
        ForeignKey("legal_documents.id"), nullable=True, index=True
    )
    source_id: Mapped[str] = mapped_column(ForeignKey("sources.id"), nullable=False)
    source_document_id: Mapped[str] = mapped_column(String(255), nullable=False)
    payload_json: Mapped[str] = mapped_column(Text, nullable=False)
    content_type: Mapped[str | None] = mapped_column(String(64), nullable=True, default="application/json")
    content_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    legal_document: Mapped[LegalDocument | None] = relationship(back_populates="raw_documents")


class DocumentVersion(Base):
    __tablename__ = "document_versions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    legal_document_id: Mapped[str] = mapped_column(
        ForeignKey("legal_documents.id"), nullable=False, index=True
    )
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    document_text: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    legal_document: Mapped[LegalDocument] = relationship(back_populates="versions")
