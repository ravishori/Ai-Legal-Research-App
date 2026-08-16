# Testing

```bash
cd backend
pytest
```

## Unit

Adapters (status), parsers, normalizers, validators, hashing, FTS query builder.

## Integration

Sample JSON → adapter → ingestion → SQLite → FTS5 → search.

Re-ingestion must report duplicates.

A document missing `document_text` fails that item only (`PARTIAL`).

## API

`/api/health`, `/api/sources`, `/api/search`, `/api/documents/{id}`, `/api/ingestion/source/sci` (expect FAILED / NOT CONNECTED).

## Search quality

`tests/test_search_quality.py` checks precision/recall-style thresholds on labeled sample queries:

- 498A
- "live in relationship"
- domestic violence
- Section 125
- maintenance
- bail

This is not machine-learned ranking.
