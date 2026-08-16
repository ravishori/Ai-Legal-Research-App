import { useEffect, useState } from "react";
import { getSources } from "../services/api";
import type { SourceItem } from "../types/legal";

export function SourcesPage() {
  const [sources, setSources] = useState<SourceItem[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getSources().then(setSources).catch((err: Error) => setError(err.message));
  }, []);

  return (
    <section>
      <h1>Sources</h1>
      <p>External sources remain NOT CONNECTED until access is verified. Sample data is local JSON only.</p>
      {error && <p className="error">{error}</p>}
      <div className="grid">
        {sources.map((source) => (
          <article key={source.id} className="card">
            <h2>{source.name}</h2>
            <p>Type: {source.source_type}</p>
            <p>
              Status: <strong>{source.status}</strong>
            </p>
            <p>
              Adapter: {source.adapter_name} ({source.adapter_version})
            </p>
            <p>Last ingestion: {source.last_ingestion_at || "Never"}</p>
            <p>Document count: {source.document_count}</p>
            <p className="hint">{source.notes}</p>
          </article>
        ))}
      </div>
    </section>
  );
}
