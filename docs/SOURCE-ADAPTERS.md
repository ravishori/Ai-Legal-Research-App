# Source adapters

Interface: `LegalSourceAdapter` in `backend/app/ingestion/adapters/base.py`.

The adapter **must not** write to SQLite. Registration is `SourceRegistry` (`ADAPTERS` map). API routes resolve `source_id` through the registry only.

Methods: `source_id`, `source_name`, `source_type`, `status`, `discover`, `fetch`, `parse`, `normalize`.

| Adapter | Status |
|---|---|
| `SampleLegalAdapter` | CONNECTED (local JSON under `data/seed/`) |
| `SupremeCourtAdapter` | NOT CONNECTED — no network |
| `HighCourtsAdapter` | NOT CONNECTED — no network |
| `IndiaCodeAdapter` | NOT CONNECTED — no network |
| `GovernmentGazetteAdapter` | NOT CONNECTED — no network |

Stubs raise `NotConnectedAdapterError`. They do not download or invent documents.

Do not scrape paid databases (SCC Online, Manupatra). Do not bypass CAPTCHA, login, robots, or rate limits.
