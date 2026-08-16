from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine

from app.db.base import Base
from app.models import (  # noqa: F401
    DocumentVersion,
    IngestionError,
    IngestionRun,
    LegalDocument,
    RawDocument,
    Source,
)
from app.search.fts import ensure_fts

_SQLITE_COLUMNS = (
    ("sources", "base_url", "VARCHAR(1000)"),
    ("sources", "enabled", "BOOLEAN DEFAULT 0"),
    ("sources", "last_successful_sync", "DATETIME"),
    ("ingestion_runs", "skipped", "INTEGER DEFAULT 0"),
    ("ingestion_errors", "stage", "VARCHAR(32)"),
    ("raw_documents", "content_type", "VARCHAR(64)"),
    ("raw_documents", "content_hash", "VARCHAR(64)"),
)


def _ensure_sqlite_columns(engine: Engine) -> None:
    inspector = inspect(engine)
    with engine.begin() as conn:
        for table, column, ddl in _SQLITE_COLUMNS:
            if not inspector.has_table(table):
                continue
            existing = {col["name"] for col in inspector.get_columns(table)}
            if column not in existing:
                conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} {ddl}"))


def init_database(engine: Engine) -> None:
    """Create relational tables and the isolated FTS5 virtual table."""
    Base.metadata.create_all(bind=engine)
    if engine.dialect.name == "sqlite":
        _ensure_sqlite_columns(engine)
    ensure_fts(engine)


def database_ready(engine: Engine) -> bool:
    inspector = inspect(engine)
    return inspector.has_table("legal_documents")


def ping_database(engine: Engine) -> bool:
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return True
