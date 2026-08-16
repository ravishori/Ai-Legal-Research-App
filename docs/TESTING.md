# Testing

```bash
cd backend
..\.venv\Scripts\python.exe -m pytest -q
```

## Unit

Adapters, parsers, normalizers, validators, hashing, FTS query builder, search-result `date` alias.

## Ingestion

- First sample run: 42 inserted
- Repeat run: 42 skipped, still 42 rows, FTS row count matches
- Invalid fixture: VALIDATE error, PARTIAL, other docs persist
- Changed fixture: UPDATE + new `document_versions` row + FTS
- Complete invalid batch: FAILED
- Cross-source same hash: `duplicate_of_id` relationship, second row kept

## API

`/api/health`, `/api/sources`, `/api/search`, `/api/documents/{id}`, `POST /api/ingestion/source/sample`, `GET /api/ingestion/runs`, `/api/ingestion/source/sci` (FAILED / NOT CONNECTED).

Search JSON must keep the public field `"date"`.

## Search quality

Labeled sample queries: 498A, "live in relationship", domestic violence, Section 125, maintenance, bail.
