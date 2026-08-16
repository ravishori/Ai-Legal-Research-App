# Indian Legal Research — Phase 1 MVP

Local multi-source legal **data aggregation and search** proof of concept.

This phase answers one question: can documents from multiple sources be normalized, de-duplicated, stored with provenance, and searched through a web UI?

It is **not** a production legal AI platform. There is **no** LLM, RAG, embeddings, or chatbot.

All loaded records are **SAMPLE / TEST DATA** unless a future phase connects a verified official source.

## Prerequisites

- Python 3.11 or 3.12
- Node.js 20+
- Git

## Install

```bash
git clone https://github.com/ravishori/Ai-Legal-Research-App.git
cd Ai-Legal-Research-App
git checkout feature/legal-search-mvp

python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate

pip install -r backend/requirements.txt
cd frontend
npm install
cd ..
```

Copy `.env.example` to `.env` only if you need to override ports or CORS.

## Initialize SQLite and seed sample data

From the `backend` directory:

```bash
cd backend
python -m app.seed --reset
```

This deletes `data/legal_search.db` if present, creates schema + FTS5, and loads 42 labeled sample documents.

Equivalent reset command:

```bash
python -m app.seed --reset
```

The database file is local and gitignored:

```text
data/legal_search.db
```

## Run backend

```bash
cd backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

OpenAPI: http://127.0.0.1:8000/docs

## Run frontend

```bash
cd frontend
npm run dev
```

UI: http://localhost:5173

## Run tests

```bash
cd backend
pytest
```

## Reset sample database

```bash
cd backend
python -m app.seed --reset
```

Then search again. The source of truth is schema + seed JSON + seed script, not the `.db` file.

## Add a new source adapter

1. Implement `LegalSourceAdapter` in `backend/app/ingestion/adapters/`.
2. Register it in `backend/app/ingestion/adapters/registry.py`.
3. Document access method and status in `docs/DATA-SOURCE-MATRIX.md`.
4. Mark status `NOT CONNECTED` until access is verified as legitimate.
5. Add tests. Do not fabricate ingestion success.

## Acceptance checks

1. Seed → start API + UI → search `498A` → open a document → see SAMPLE provenance.
2. Delete `data/legal_search.db` → seed again → search still works.
3. Run sample ingestion a second time → duplicates reported, no extra copies.

## What is not in Phase 1

PostgreSQL, vector search, Elasticsearch, OpenAI/Gemini/Claude, RAG, authentication, SCC Online, Manupatra.
