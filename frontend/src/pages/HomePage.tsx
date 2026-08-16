import { SearchForm } from "../components/SearchForm";

export function HomePage() {
  return (
    <section className="hero">
      <h1>Indian Legal Research</h1>
      <p>Search judgments, legislation and legal documents from a combined local corpus.</p>
      <SearchForm />
      <p className="hint">
        Phase 1 uses SAMPLE / TEST DATA. External court and India Code adapters are not connected.
      </p>
    </section>
  );
}
