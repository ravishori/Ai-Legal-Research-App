# Provenance

Every stored document keeps:

- `source_name`
- `source_document_id`
- `source_url`
- `retrieved_at`
- `adapter_name` / `adapter_version`
- `content_hash`

The document viewer shows Source, Original URL, retrieved time, hash, and a SAMPLE / TEST DATA banner when `is_sample` is true.

Raw JSON is stored in `raw_documents` so normalization does not destroy source payload.

Sample UI label: **Source: Sample/Test Dataset**.
