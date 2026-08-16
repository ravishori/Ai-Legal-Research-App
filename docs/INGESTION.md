# Ingestion

Pipeline (each stage is independently testable):

```text
DISCOVER → FETCH → PARSE → NORMALIZE → VALIDATE → DEDUPLICATE → STORE → INDEX
```

One bad document records an `ingestion_errors` row and does not abort the run.

## Identity and duplicates

- Source identity: `(source_id, source_document_id)` unique.
- Content identity: SHA-256 of canonical normalized content.
- Same source + same id + same hash → counted as duplicate, not re-inserted.
- Same hash from another source → still stored (provenance preserved) with `duplicate_of_id`.

## Runs

`ingestion_runs` stores discovered / processed / inserted / updated / duplicates / failed / status.

Seed:

```bash
python -m app.seed --reset
```

API:

- `POST /api/ingestion/source/{source_id}`
- `POST /api/ingestion/all`
