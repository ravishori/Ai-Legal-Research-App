# Source adapters

Interface: `LegalSourceAdapter` in `backend/app/ingestion/adapters/base.py`.

Methods: `source_name` / `source_id`, `discover`, `fetch`, `parse`, `normalize`.

| Adapter | Status |
|---|---|
| `SampleLocalAdapter` | CONNECTED (local JSON) |
| `SupremeCourtAdapter` | NOT CONNECTED |
| `HighCourtsAdapter` | NOT CONNECTED |
| `IndiaCodeAdapter` | NOT CONNECTED |
| `GovernmentGazetteAdapter` | NOT CONNECTED |

Stubs raise `NotConnectedAdapterError`. They do not pretend to download documents.

Do not scrape paid databases (SCC Online, Manupatra). Do not bypass CAPTCHA, login, robots, or rate limits.
