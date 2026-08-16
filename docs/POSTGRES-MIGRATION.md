# PostgreSQL migration (future)

Do not implement PostgreSQL in Phase 1.

When needed:

1. Keep repositories and Pydantic schemas unchanged.
2. Point `LEGAL_SEARCH_DATABASE_URL` at PostgreSQL.
3. Replace `app/search/` FTS5 with PostgreSQL `tsvector` / `websearch_to_tsquery` (or a later hybrid engine).
4. Run Alembic against PostgreSQL using `001_initial` as a starting point (review types: Boolean, DateTime timezone).
5. Reindex from `legal_documents`.

```text
SQLite  →  PostgreSQL
FTS5    →  PostgreSQL full-text search
```

Vector search remains a separate later decision.
