import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { SearchForm } from "../components/SearchForm";
import { searchDocuments } from "../services/api";
import type { SearchResponse } from "../types/legal";

export function SearchPage() {
  const [params] = useSearchParams();
  const [data, setData] = useState<SearchResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const initial = {
    q: params.get("q") ?? "",
    court: params.get("court") ?? "",
    source: params.get("source") ?? "",
    document_type: params.get("document_type") ?? "",
    from_date: params.get("from_date") ?? "",
    to_date: params.get("to_date") ?? "",
    act: params.get("act") ?? "",
    section: params.get("section") ?? "",
  };

  useEffect(() => {
    setError(null);
    searchDocuments(initial)
      .then(setData)
      .catch((err: Error) => setError(err.message));
  }, [params.toString()]);

  return (
    <section>
      <SearchForm initial={initial} />
      {error && <p className="error">{error}</p>}
      {data && (
        <>
          <header className="results-head">
            <h1>Search Results</h1>
            <p>
              Query: <strong>{data.query || "(filters only)"}</strong>
            </p>
            <p>Total Results: {data.total}</p>
          </header>
          <ul className="results">
            {data.results.map((item) => (
              <li key={item.id} className="card">
                <h2>{item.title}</h2>
                <p>
                  {item.court || "Court not specified"} · {item.date || "Date not specified"}
                </p>
                <p>Citation: {item.citation || "—"}</p>
                <p>Document type: {item.document_type}</p>
                <p className="snippet">Matched: {item.snippet || "—"}</p>
                <p>
                  Source: {item.source_name}
                  {item.is_sample ? " · SAMPLE / TEST DATA" : ""}
                </p>
                <p>Relevance score: {item.relevance.toFixed(3)}</p>
                <Link to={`/document/${item.id}`}>View Document</Link>
              </li>
            ))}
          </ul>
        </>
      )}
    </section>
  );
}
