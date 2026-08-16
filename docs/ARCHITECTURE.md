# Architecture

Phase 1 is a local FastAPI + SQLite + React application.

```text
Multiple Sources
      ↓
Source Adapters
      ↓
Fetch / Import
      ↓
Parse → Normalize → Validate → Deduplicate
      ↓
SQLite (legal_documents, raw_documents, provenance)
      ↓
SQLite FTS5 (isolated in app/search)
      ↓
Search API
      ↓
React search UI / document viewer / dashboards
```

## Layers

| Layer | Location | Role |
|---|---|---|
| HTTP | `backend/app/api` | FastAPI routes, validation |
| Services | `backend/app/services`, `ingestion`, `search` | Use cases |
| Repositories | `backend/app/repositories` | Persistence without FTS SQL |
| Search | `backend/app/search` | SQLite FTS5 only |
| Adapters | `backend/app/ingestion/adapters` | Isolate each source |
| UI | `frontend/src` | Research prototype |

Business logic does not import SQLite FTS helpers except through `SearchService`.

## Database portability

Phase 1: Application → repository layer → SQLite → FTS5.

A later phase can replace the engine URL and the `search/` module with PostgreSQL FTS without rewriting adapters, schemas, or the React UI.

## Frontend routes

| Path | Page |
|---|---|
| `/` | Search |
| `/search` | Results |
| `/document/:id` | Document viewer |
| `/sources` | Source dashboard |
| `/ingestion` | Ingestion dashboard |
