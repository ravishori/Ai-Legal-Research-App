# Roadmap

## Done in Phase 1

SQLite + FTS5, sample corpus, adapter stubs, search API, React UI, ingestion dashboard.

## Explicitly not started

- PostgreSQL
- Vector search / embeddings
- RAG / LLM / chatbot
- Citation graph
- Elasticsearch / OpenSearch
- Licensed databases (SCC Online, Manupatra)

## After Phase-1 approval

1. Verify **one** official public source (robots, ToS, no login wall).
2. Implement that adapter only if access is legitimate.
3. Re-evaluate whether PostgreSQL or a search engine is needed based on corpus size and query quality.

Suggested future stack if SQLite becomes the bottleneck:

```text
FastAPI → repository layer → PostgreSQL → PostgreSQL FTS
```

Do not add AI until data quality is measured on a real (non-sample) corpus.
