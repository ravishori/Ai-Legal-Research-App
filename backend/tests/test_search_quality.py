"""Small retrieval benchmark against the labeled sample corpus."""

from sqlalchemy import select

from app.models.document import LegalDocument
from app.search.service import SearchService

BENCHMARKS = {
    "498A": {
        "must_include_any": ["498A"],
        "min_recall_hits": 5,
    },
    '"live in relationship"': {
        "must_include_any": ["live in relationship"],
        "min_recall_hits": 3,
    },
    "domestic violence": {
        "must_include_any": ["domestic violence"],
        "min_recall_hits": 4,
    },
    "Section 125": {
        "must_include_any": ["125"],
        "min_recall_hits": 4,
    },
    "maintenance": {
        "must_include_any": ["maintenance"],
        "min_recall_hits": 5,
    },
    "bail": {
        "must_include_any": ["bail"],
        "min_recall_hits": 5,
    },
}


def _blob(document: LegalDocument) -> str:
    return " ".join(
        part or ""
        for part in (
            document.title,
            document.sections,
            document.keywords,
            document.legal_provisions,
            document.summary,
            document.document_text,
        )
    ).lower()


def _relevant_ids(documents: list[LegalDocument], needles: list[str]) -> set[str]:
    ids = set()
    for document in documents:
        blob = _blob(document)
        if any(needle.lower() in blob for needle in needles):
            ids.add(document.id)
    return ids


def test_search_quality_precision_recall(seeded_db):
    documents = list(seeded_db.scalars(select(LegalDocument)).all())
    service = SearchService(seeded_db)
    report = []
    for query, spec in BENCHMARKS.items():
        relevant = _relevant_ids(documents, spec["must_include_any"])
        total, hits = service.search(q=query, page=1, page_size=10)
        retrieved = [hit.document.id for hit in hits]
        retrieved_set = set(retrieved)
        true_pos = retrieved_set & relevant
        precision = len(true_pos) / len(retrieved_set) if retrieved_set else 0
        recall = len(true_pos) / len(relevant) if relevant else 0
        report.append((query, precision, recall, total, len(relevant)))
        assert relevant, f"No labeled relevant docs for {query}"
        assert total >= spec["min_recall_hits"], f"{query} returned {total}"
        assert precision >= 0.5, f"{query} precision {precision:.2f} report={report}"
        assert recall >= 0.3, f"{query} recall {recall:.2f} report={report}"
        # Ranking: first result should be relevant.
        assert retrieved[0] in relevant, f"{query} top hit not relevant"
