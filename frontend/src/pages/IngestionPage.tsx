import { useEffect, useState } from "react";
import { getRuns, getStats, runAll, runSource } from "../services/api";
import type { DashboardStats, IngestionRun } from "../types/legal";

export function IngestionPage() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [runs, setRuns] = useState<IngestionRun[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function refresh() {
    const [nextStats, nextRuns] = await Promise.all([getStats(), getRuns()]);
    setStats(nextStats);
    setRuns(nextRuns);
  }

  useEffect(() => {
    refresh().catch((err: Error) => setError(err.message));
  }, []);

  async function handle(action: () => Promise<unknown>) {
    setBusy(true);
    setError(null);
    try {
      await action();
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Ingestion failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section>
      <h1>Ingestion</h1>
      {error && <p className="error">{error}</p>}
      {stats && (
        <div className="grid">
          <article className="card">
            <h2>Total documents</h2>
            <p className="stat">{stats.total_documents}</p>
          </article>
          <article className="card">
            <h2>Successful runs</h2>
            <p className="stat">{stats.successful_runs}</p>
          </article>
          <article className="card">
            <h2>Failed runs</h2>
            <p className="stat">{stats.failed_runs}</p>
          </article>
          <article className="card">
            <h2>Duplicates</h2>
            <p className="stat">{stats.duplicates}</p>
          </article>
          <article className="card">
            <h2>Errors</h2>
            <p className="stat">{stats.errors}</p>
          </article>
        </div>
      )}
      {stats && (
        <section>
          <h2>Documents by source</h2>
          <ul>
            {Object.entries(stats.documents_by_source).map(([name, count]) => (
              <li key={name}>
                {name}: {count}
              </li>
            ))}
          </ul>
          <p>Last ingestion: {stats.last_ingestion_at || "Never"}</p>
        </section>
      )}
      <div className="actions">
        <button disabled={busy} onClick={() => handle(() => runSource("sample"))}>
          Run Source (Sample Dataset)
        </button>
        <button disabled={busy} onClick={() => handle(() => runAll())}>
          Run All
        </button>
      </div>
      <p className="hint">Run All will mark unconnected sources as FAILED. It will not fabricate downloads.</p>
      <h2>Recent runs</h2>
      <ul className="results">
        {runs.map((run) => (
          <li key={run.id} className="card">
            <p>
              {run.source_id} · {run.status}
            </p>
            <p>
              Discovered {run.discovered} · Processed {run.processed} · Inserted {run.inserted} · Updated {run.updated} ·
              Duplicates {run.duplicates} · Skipped {run.skipped ?? 0} · Failed {run.failed}
            </p>
            {run.message && <p>{run.message}</p>}
          </li>
        ))}
      </ul>
    </section>
  );
}
