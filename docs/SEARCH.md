# Search

SQLite FTS5 is isolated in `backend/app/search/`.

Indexed fields: title, citation, court, judges, acts, sections, keywords, summary, headnote, document_text.

Ranking: SQLite `bm25()`. The API returns a higher-is-better score (`-bm25`).

Snippets: FTS5 `snippet()` on `document_text`.

Query construction (`search/query.py`) supports:

- keywords (`498A`)
- phrases (`"live in relationship"`)
- provision-style queries (`Section 498A`)

HTTP filters: `q`, `court`, `source`, `document_type`, `from_date`, `to_date`, `act`, `section`, `page`, `page_size`.

FTS MATCH strings are built from alphanumeric tokens only so user input cannot inject arbitrary SQL.
