import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { getDocument } from "../services/api";
import type { DocumentDetail } from "../types/legal";

function Field({ label, value }: { label: string; value?: string | null }) {
  return (
    <p>
      <span className="label">{label}</span>
      {value || "Not provided by source"}
    </p>
  );
}

export function DocumentPage() {
  const { id } = useParams();
  const [doc, setDoc] = useState<DocumentDetail | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;
    getDocument(id).then(setDoc).catch((err: Error) => setError(err.message));
  }, [id]);

  if (error) return <p className="error">{error}</p>;
  if (!doc) return <p>Loading…</p>;

  return (
    <article className="document">
      <p>
        <Link to="/search">Back to results</Link>
      </p>
      {doc.is_sample && <p className="banner">SAMPLE / TEST DATA — not a real judgment or official statute text.</p>}
      <h1>{doc.title}</h1>
      <section>
        <h2>Basic Information</h2>
        <Field label="Citation" value={doc.citation} />
        <Field label="Court" value={doc.court} />
        <Field label="Date of judgment" value={doc.date_of_judgment} />
        <Field label="Date of order" value={doc.date_of_order} />
        <Field label="Document type" value={doc.document_type} />
        <Field label="Case number" value={doc.case_number} />
      </section>
      <section>
        <h2>Parties</h2>
        <Field label="Petitioner" value={doc.petitioner} />
        <Field label="Respondent" value={doc.respondent} />
      </section>
      <section>
        <h2>Judicial Information</h2>
        <Field label="Judges" value={doc.judges} />
        <Field label="Bench" value={doc.bench} />
      </section>
      <section>
        <h2>Legal Information</h2>
        <Field label="Acts" value={doc.acts} />
        <Field label="Sections" value={doc.sections} />
        <Field label="Legal provisions" value={doc.legal_provisions} />
        <Field label="Keywords" value={doc.keywords} />
        <Field label="Headnote" value={doc.headnote} />
      </section>
      <section>
        <h2>Document</h2>
        <p className="summary">{doc.summary}</p>
        <pre className="full-text">{doc.document_text}</pre>
      </section>
      <section>
        <h2>Provenance</h2>
        <Field label="Source" value={doc.is_sample ? "Sample/Test Dataset" : doc.source_name} />
        <Field label="Adapter" value={`${doc.adapter_name} ${doc.adapter_version}`} />
        <p>
          <span className="label">Original source</span>
          {doc.source_url ? (
            <a href={doc.source_url} rel="noreferrer">
              {doc.source_url}
            </a>
          ) : (
            "Not provided by source"
          )}
        </p>
        <Field label="Original document URL" value={doc.original_document_url} />
        <Field label="Retrieved" value={doc.retrieved_at} />
        <Field label="Content hash (SHA-256)" value={doc.content_hash} />
        <Field label="Source document ID" value={doc.source_document_id} />
      </section>
    </article>
  );
}
