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


def init_database(engine: Engine) -> None:
    """Create relational tables and the isolated FTS5 virtual table."""
    Base.metadata.create_all(bind=engine)
    ensure_fts(engine)


def database_ready(engine: Engine) -> bool:
    inspector = inspect(engine)
    return inspector.has_table("legal_documents")


def ping_database(engine: Engine) -> bool:
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return True
