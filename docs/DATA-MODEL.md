# Data model

Normalized `legal_documents` fields (nullable when the source does not provide them):

- identity: `id`, `source_id`, `source_name`, `source_document_id`
- adapter: `adapter_name`, `adapter_version`
- document: `document_type`, `title`, `document_text`, `language`
- case: `case_number`, `citation`, `court`, `bench`, `judges`
- dates: `date_of_judgment`, `date_of_order`
- parties: `petitioner`, `respondent`
- law: `acts`, `sections`, `legal_provisions`, `keywords`
- editorial: `summary`, `headnote`
- provenance: `source_url`, `original_document_url`, `content_hash`, `retrieved_at`
- flags: `is_sample`, `duplicate_of_id`
- timestamps: `created_at`, `updated_at`

Metadata is never invented. Missing source fields stay null.

Sample records must remain labeled **SAMPLE / TEST DATA**.
