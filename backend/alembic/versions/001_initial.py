Revision ID: 001_initial
Revises:
Create Date: 2026-08-16
"""

from alembic import op
import sqlalchemy as sa

revision = "001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "sources",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("source_type", sa.String(64), nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("adapter_name", sa.String(128), nullable=False),
        sa.Column("adapter_version", sa.String(32), nullable=False),
        sa.Column("access_method", sa.String(128), nullable=False),
        sa.Column("automated_access", sa.Boolean(), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("last_ingestion_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("document_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "legal_documents",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("source_id", sa.String(64), sa.ForeignKey("sources.id"), nullable=False),
        sa.Column("source_name", sa.String(255), nullable=False),
        sa.Column("source_document_id", sa.String(255), nullable=False),
        sa.Column("adapter_name", sa.String(128), nullable=False),
        sa.Column("adapter_version", sa.String(32), nullable=False),
        sa.Column("document_type", sa.String(64), nullable=False),
        sa.Column("title", sa.String(1000), nullable=False),
        sa.Column("case_number", sa.String(255), nullable=True),
        sa.Column("citation", sa.String(255), nullable=True),
        sa.Column("court", sa.String(255), nullable=True),
        sa.Column("bench", sa.String(255), nullable=True),
        sa.Column("judges", sa.Text(), nullable=True),
        sa.Column("date_of_judgment", sa.Date(), nullable=True),
        sa.Column("date_of_order", sa.Date(), nullable=True),
        sa.Column("petitioner", sa.String(500), nullable=True),
        sa.Column("respondent", sa.String(500), nullable=True),
        sa.Column("acts", sa.Text(), nullable=True),
        sa.Column("sections", sa.Text(), nullable=True),
        sa.Column("legal_provisions", sa.Text(), nullable=True),
        sa.Column("keywords", sa.Text(), nullable=True),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("headnote", sa.Text(), nullable=True),
        sa.Column("document_text", sa.Text(), nullable=False),
        sa.Column("language", sa.String(32), nullable=True),
        sa.Column("source_url", sa.String(1000), nullable=True),
        sa.Column("original_document_url", sa.String(1000), nullable=True),
        sa.Column("content_hash", sa.String(64), nullable=False),
        sa.Column("is_sample", sa.Boolean(), nullable=False),
        sa.Column("duplicate_of_id", sa.String(36), sa.ForeignKey("legal_documents.id"), nullable=True),
        sa.Column("retrieved_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("source_id", "source_document_id", name="uq_legal_documents_source_doc"),
    )
    op.create_table(
        "raw_documents",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("legal_document_id", sa.String(36), sa.ForeignKey("legal_documents.id"), nullable=True),
        sa.Column("source_id", sa.String(64), sa.ForeignKey("sources.id"), nullable=False),
        sa.Column("source_document_id", sa.String(255), nullable=False),
        sa.Column("payload_json", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "document_versions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("legal_document_id", sa.String(36), sa.ForeignKey("legal_documents.id"), nullable=False),
        sa.Column("content_hash", sa.String(64), nullable=False),
        sa.Column("document_text", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "ingestion_runs",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("source_id", sa.String(64), sa.ForeignKey("sources.id"), nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("discovered", sa.Integer(), nullable=False),
        sa.Column("processed", sa.Integer(), nullable=False),
        sa.Column("inserted", sa.Integer(), nullable=False),
        sa.Column("updated", sa.Integer(), nullable=False),
        sa.Column("duplicates", sa.Integer(), nullable=False),
        sa.Column("failed", sa.Integer(), nullable=False),
        sa.Column("message", sa.Text(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_table(
        "ingestion_errors",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("run_id", sa.String(36), sa.ForeignKey("ingestion_runs.id"), nullable=False),
        sa.Column("source_id", sa.String(64), sa.ForeignKey("sources.id"), nullable=False),
        sa.Column("document_id", sa.String(255), nullable=True),
        sa.Column("error_type", sa.String(64), nullable=False),
        sa.Column("error_message", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("ingestion_errors")
    op.drop_table("ingestion_runs")
    op.drop_table("document_versions")
    op.drop_table("raw_documents")
    op.drop_table("legal_documents")
    op.drop_table("sources")
