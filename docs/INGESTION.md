# Ingestion

Phase 2 ingestion engine. The pipeline does **not** know whether a source is JSON, HTML, or an API. Adapters isolate source-specific behavior. **No live court or India Code network access.**

```text
SourceRegistry
      ↓
LegalSourceAdapter (discover / fetch / parse / source-map)
      ↓
DISCOVER → FETCH → PARSE → NORMALIZE → VALIDATE → DEDUPLICATE → PERSIST → INDEX → REPORT
      ↓
SQLite legal_documents + raw_documents + document_versions
      ↓
search/ FTS5
```

Seed creates schema and then **calls** ingestion. Ingestion does not import the seed command.

## Status

| Result | When |
|---|---|
| SUCCESS | no document failures |
| PARTIAL | some documents persisted/skipped and some failed |
| FAILED | discover failed, source NOT CONNECTED, or every document failed |

Unchanged re-ingestion increments **skipped**, not a new row.

Cross-source identical `content_hash` still inserts a second row with `duplicate_of_id`.

## Hashing

SHA-256 of canonical UTF-8 JSON: title, document_type, case_number, citation, court, document_text, dates.

## Validation

Required: `source_id`, `source_document_id`, `title`, `document_text`, `document_type`, `source_url`, `content_hash`. Sample source records must have `is_sample=true`. Failures are stored in `ingestion_errors` with a `stage`.

## Run locally

```bash
cd backend
..\.venv\Scripts\python.exe -m app.seed --reset
..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Then `POST /api/ingestion/source/sample`. A second POST should skip all 42 records.

## Adding an adapter

1. Implement `LegalSourceAdapter` (no database writes).
2. Register in `SourceRegistry` / `ADAPTERS`.
3. Keep status `NOT CONNECTED` until access is verified.
4. Do not scrape, log in, or bypass CAPTCHA.

## Versioning

`document_versions` stores prior `content_hash` + text when the same source identity changes. Future work may add a full version UI; Phase 2 only needs safe updates.
