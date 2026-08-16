# Database

## File

`data/legal_search.db` is generated locally and is **not** stored in Git.

## Tables

- `sources` — catalog and adapter status
- `legal_documents` — normalized documents
- `raw_documents` — original JSON payload per ingest
- `document_versions` — content hash + text history
- `ingestion_runs` — per-run counts
- `ingestion_errors` — per-document failures

## FTS

Virtual table `legal_documents_fts` is created in `app/search/fts.py`, not in portable SQLAlchemy models.

## Rebuild

```bash
cd backend
python -m app.seed --reset
```

`create_all` plus `ensure_fts` is used at seed and API startup so a missing database is created. Alembic migration `001_initial` documents the relational schema for a future PostgreSQL move.

## Configuration

`LEGAL_SEARCH_DATABASE_URL` in `.env` overrides the default SQLite path. Default:

```text
sqlite:///<repo>/data/legal_search.db
```
