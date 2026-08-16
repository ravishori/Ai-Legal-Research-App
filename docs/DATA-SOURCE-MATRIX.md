# Data source matrix

Status values are factual. Nothing is marked CONNECTED unless it actually loads data in this repository.

| Source | Type | Access Method | Automated Access | Adapter Status | Notes |
|---|---|---|---|---|---|
| Sample Legal Dataset | Sample JSON | Local files `data/seed/*.json` | Yes (local) | CONNECTED | 42 synthetic records labeled SAMPLE / TEST DATA |
| Supreme Court of India | Court | Official public website (unverified) | No | NOT CONNECTED | Access, robots.txt, and ToS not verified. No scraper implemented. |
| Selected High Courts | Court | Official e-Courts / court sites (unverified) | No | NOT CONNECTED | Per-court portals differ. No live fetch. Sample HC records are synthetic. |
| India Code | Legislation | Official India Code portal (unverified) | No | NOT CONNECTED | No bulk dump integrated. Sample legislation is synthetic paraphrase, not official text. |
| Government / Gazette sources | Government | Official gazette (unverified) | No | NOT CONNECTED | No gazette download. One synthetic gazette-style sample exists in the local dataset. |
| SCC Online | Commercial | Licensed database | No | DISABLED / out of scope | Do not use without a lawful licence/API. |
| Manupatra | Commercial | Licensed database | No | DISABLED / out of scope | Do not use without a lawful licence/API. |

External CONNECTED claims require a successful, policy-compliant fetch recorded in an ingestion run.
