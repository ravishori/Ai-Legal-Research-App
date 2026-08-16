import { useNavigate } from "react-router-dom";
import { useState, type FormEvent } from "react";
import type { SearchParams } from "../types/legal";

const empty: SearchParams = {
  q: "",
  court: "",
  source: "",
  document_type: "",
  from_date: "",
  to_date: "",
  act: "",
  section: "",
};

export function SearchForm({ initial }: { initial?: Partial<SearchParams> }) {
  const navigate = useNavigate();
  const [form, setForm] = useState<SearchParams>({ ...empty, ...initial });

  function update(key: keyof SearchParams, value: string) {
    setForm((current) => ({ ...current, [key]: value }));
  }

  function onSubmit(event: FormEvent) {
    event.preventDefault();
    const query = new URLSearchParams();
    Object.entries(form).forEach(([key, value]) => {
      if (value) query.set(key, value);
    });
    navigate(`/search?${query.toString()}`);
  }

  return (
    <form className="search-form" onSubmit={onSubmit}>
      <label className="hero-search">
        Search legal documents
        <input
          value={form.q}
          onChange={(event) => update("q", event.target.value)}
          placeholder='Keyword, phrase, or provision — e.g. 498A or "live in relationship"'
        />
      </label>
      <div className="filters">
        <label>
          Court
          <input value={form.court} onChange={(event) => update("court", event.target.value)} placeholder="Supreme Court" />
        </label>
        <label>
          Source
          <input value={form.source} onChange={(event) => update("source", event.target.value)} placeholder="Sample Dataset" />
        </label>
        <label>
          Document type
          <select value={form.document_type} onChange={(event) => update("document_type", event.target.value)}>
            <option value="">Any</option>
            <option value="judgment">Judgment</option>
            <option value="order">Order</option>
            <option value="legislation">Legislation</option>
          </select>
        </label>
        <label>
          From date
          <input type="date" value={form.from_date} onChange={(event) => update("from_date", event.target.value)} />
        </label>
        <label>
          To date
          <input type="date" value={form.to_date} onChange={(event) => update("to_date", event.target.value)} />
        </label>
        <label>
          Act
          <input value={form.act} onChange={(event) => update("act", event.target.value)} placeholder="Domestic Violence Act" />
        </label>
        <label>
          Section
          <input value={form.section} onChange={(event) => update("section", event.target.value)} placeholder="498A" />
        </label>
      </div>
      <button type="submit">Search</button>
    </form>
  );
}
