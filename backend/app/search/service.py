from dataclasses import dataclass
from datetime import date

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.models.document import LegalDocument
from app.search.fts import FTS_TABLE
from app.search.query import build_fts_match, extract_suggestion_tokens


@dataclass
class SearchHit:
    document: LegalDocument
    relevance: float
    snippet: str | None


class SearchService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def search(
        self,
        *,
        q: str = "",
        court: str | None = None,
        source: str | None = None,
        document_type: str | None = None,
        from_date: date | None = None,
        to_date: date | None = None,
        act: str | None = None,
        section: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[int, list[SearchHit]]:
        page = max(page, 1)
        page_size = min(max(page_size, 1), 100)
        offset = (page - 1) * page_size

        match = build_fts_match(" ".join(part for part in [q, act or "", section or ""] if part))
        if match:
            return self._fts_search(
                match=match,
                court=court,
                source=source,
                document_type=document_type,
                from_date=from_date,
                to_date=to_date,
                act=act,
                section=section,
                limit=page_size,
                offset=offset,
            )
        return self._filtered_list(
            court=court,
            source=source,
            document_type=document_type,
            from_date=from_date,
            to_date=to_date,
            act=act,
            section=section,
            limit=page_size,
            offset=offset,
        )

    def suggestions(self, q: str, limit: int = 8) -> list[str]:
        token = extract_suggestion_tokens(q)
        if not token:
            return []
        like = f"%{token}%"
        rows = self.db.execute(
            text(
                """
                SELECT DISTINCT title FROM legal_documents
                WHERE title LIKE :like
                   OR keywords LIKE :like
                   OR acts LIKE :like
                   OR sections LIKE :like
                LIMIT :limit
                """
            ),
            {"like": like, "limit": limit},
        ).fetchall()
        return [row[0] for row in rows]

    def _apply_filters_sql(self) -> str:
        return """
            AND (:court IS NULL OR LOWER(d.court) LIKE '%' || LOWER(:court) || '%')
            AND (
                :source IS NULL
                OR LOWER(d.source_id) = LOWER(:source)
                OR LOWER(d.source_name) LIKE '%' || LOWER(:source) || '%'
            )
            AND (:document_type IS NULL OR LOWER(d.document_type) = LOWER(:document_type))
            AND (:from_date IS NULL OR COALESCE(d.date_of_judgment, d.date_of_order) >= :from_date)
            AND (:to_date IS NULL OR COALESCE(d.date_of_judgment, d.date_of_order) <= :to_date)
            AND (:act IS NULL OR LOWER(COALESCE(d.acts, '')) LIKE '%' || LOWER(:act) || '%')
            AND (
                :section IS NULL
                OR LOWER(COALESCE(d.sections, '')) LIKE '%' || LOWER(:section) || '%'
                OR LOWER(COALESCE(d.legal_provisions, '')) LIKE '%' || LOWER(:section) || '%'
            )
        """

    def _fts_search(
        self,
        *,
        match: str,
        court: str | None,
        source: str | None,
        document_type: str | None,
        from_date: date | None,
        to_date: date | None,
        act: str | None,
        section: str | None,
        limit: int,
        offset: int,
    ) -> tuple[int, list[SearchHit]]:
        filters = self._apply_filters_sql()
        params = {
            "match": match,
            "court": court,
            "source": source,
            "document_type": document_type,
            "from_date": from_date.isoformat() if from_date else None,
            "to_date": to_date.isoformat() if to_date else None,
            "act": act,
            "section": section,
            "limit": limit,
            "offset": offset,
        }
        total_row = self.db.execute(
            text(
                f"""
                SELECT COUNT(*)
                FROM {FTS_TABLE} f
                JOIN legal_documents d ON d.id = f.document_id
                WHERE {FTS_TABLE} MATCH :match
                {filters}
                """
            ),
            params,
        ).scalar()
        total = int(total_row or 0)
        rows = self.db.execute(
            text(
                f"""
                SELECT d.id,
                       bm25({FTS_TABLE}) AS rank,
                       snippet({FTS_TABLE}, 10, '', '', '…', 16) AS snippet
                FROM {FTS_TABLE} f
                JOIN legal_documents d ON d.id = f.document_id
                WHERE {FTS_TABLE} MATCH :match
                {filters}
                ORDER BY rank
                LIMIT :limit OFFSET :offset
                """
            ),
            params,
        ).fetchall()
        return total, self._hydrate(rows)

    def _filtered_list(
        self,
        *,
        court: str | None,
        source: str | None,
        document_type: str | None,
        from_date: date | None,
        to_date: date | None,
        act: str | None,
        section: str | None,
        limit: int,
        offset: int,
    ) -> tuple[int, list[SearchHit]]:
        filters = self._apply_filters_sql()
        params = {
            "court": court,
            "source": source,
            "document_type": document_type,
            "from_date": from_date.isoformat() if from_date else None,
            "to_date": to_date.isoformat() if to_date else None,
            "act": act,
            "section": section,
            "limit": limit,
            "offset": offset,
        }
        total = int(
            self.db.execute(
                text(f"SELECT COUNT(*) FROM legal_documents d WHERE 1=1 {filters}"),
                params,
            ).scalar()
            or 0
        )
        rows = self.db.execute(
            text(
                f"""
                SELECT d.id, 0 AS rank, NULL AS snippet
                FROM legal_documents d
                WHERE 1=1
                {filters}
                ORDER BY COALESCE(d.date_of_judgment, d.date_of_order) DESC
                LIMIT :limit OFFSET :offset
                """
            ),
            params,
        ).fetchall()
        return total, self._hydrate(rows)

    def _hydrate(self, rows) -> list[SearchHit]:
        hits: list[SearchHit] = []
        for document_id, rank, snippet in rows:
            document = self.db.get(LegalDocument, document_id)
            if document is None:
                continue
            hits.append(
                SearchHit(
                    document=document,
                    # SQLite bm25() is lower/more-negative for better matches.
                    relevance=float(-(rank if rank is not None else 0)),
                    snippet=snippet,
                )
            )
        return hits
