"""SQLite FTS5 search — isolated so PostgreSQL FTS can replace this module later."""

from sqlalchemy import select, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from app.models.document import LegalDocument

FTS_TABLE = "legal_documents_fts"

CREATE_FTS_SQL = f"""
CREATE VIRTUAL TABLE IF NOT EXISTS {FTS_TABLE} USING fts5(
    document_id UNINDEXED,
    title,
    citation,
    court,
    judges,
    acts,
    sections,
    keywords,
    summary,
    headnote,
    document_text,
    tokenize = 'unicode61 remove_diacritics 2'
);
"""


def ensure_fts(engine: Engine) -> None:
    with engine.begin() as conn:
        conn.execute(text(CREATE_FTS_SQL))


def fts_available(engine: Engine) -> bool:
    with engine.connect() as conn:
        row = conn.execute(
            text("SELECT name FROM sqlite_master WHERE type='table' AND name=:name"),
            {"name": FTS_TABLE},
        ).fetchone()
        return row is not None


def index_document(db: Session, document: LegalDocument) -> None:
    remove_document(db, document.id)
    db.execute(
        text(
            f"""
            INSERT INTO {FTS_TABLE} (
                document_id, title, citation, court, judges, acts, sections,
                keywords, summary, headnote, document_text
            ) VALUES (
                :document_id, :title, :citation, :court, :judges, :acts, :sections,
                :keywords, :summary, :headnote, :document_text
            )
            """
        ),
        {
            "document_id": document.id,
            "title": document.title or "",
            "citation": document.citation or "",
            "court": document.court or "",
            "judges": document.judges or "",
            "acts": document.acts or "",
            "sections": document.sections or "",
            "keywords": document.keywords or "",
            "summary": document.summary or "",
            "headnote": document.headnote or "",
            "document_text": document.document_text or "",
        },
    )


def remove_document(db: Session, document_id: str) -> None:
    db.execute(text(f"DELETE FROM {FTS_TABLE} WHERE document_id = :id"), {"id": document_id})


def fts_row_count(db: Session) -> int:
    return int(db.execute(text(f"SELECT count(*) FROM {FTS_TABLE}")).scalar() or 0)


def rebuild_index(db: Session) -> int:
    db.execute(text(f"DELETE FROM {FTS_TABLE}"))
    documents = list(db.scalars(select(LegalDocument)).all())
    for document in documents:
        index_document(db, document)
    return len(documents)
