import pytest

from app.ingestion.hashing import content_hash
from app.ingestion.normalizers import normalize_document
from app.ingestion.parsers import parse_raw_document
from app.ingestion.validators import ValidationError, validate_document
from app.search.query import build_fts_match


def test_build_fts_keyword():
    assert "498A" in build_fts_match("498A")


def test_build_fts_phrase():
    match = build_fts_match('"live in relationship"')
    assert match is not None
    assert '"live in relationship"' in match or '"live in relationship"' == match


def test_build_fts_section_query():
    match = build_fts_match("Section 498A")
    assert "Section" in match
    assert "498A" in match
    assert "AND" in match


def test_build_fts_rejects_empty():
    assert build_fts_match("   ") is None


def test_parse_and_normalize_lists():
    raw = {
        "source_document_id": "x",
        "document_type": "judgment",
        "title": "Test",
        "document_text": "Body",
        "acts": ["IPC", "CrPC"],
        "date_of_judgment": "2020-01-01",
    }
    parsed = parse_raw_document(raw)
    normalized = normalize_document(parsed, adapter_name="Test", adapter_version="0.1.0")
    assert "IPC" in normalized["acts"]
    from app.ingestion.hashing import content_hash as digest

    normalized["source_id"] = "sample"
    normalized["source_url"] = "https://example.invalid/x"
    normalized["is_sample"] = True
    normalized["content_hash"] = digest(normalized)
    validated = validate_document(normalized)
    assert validated["date_of_judgment"].isoformat() == "2020-01-01"


def test_validate_requires_text():
    with pytest.raises(ValidationError):
        validate_document(
            {
                "source_id": "sample",
                "source_document_id": "x",
                "document_type": "judgment",
                "title": "T",
                "document_text": "  ",
                "source_url": "https://example.invalid/x",
                "content_hash": "abc",
                "is_sample": True,
            }
        )


def test_content_hash_stable():
    doc = {
        "title": "A",
        "document_type": "judgment",
        "case_number": None,
        "citation": None,
        "court": "Supreme Court of India",
        "document_text": "hello",
        "date_of_judgment": None,
        "date_of_order": None,
    }
    assert content_hash(doc) == content_hash(dict(doc))
    other = dict(doc)
    other["document_text"] = "hello!"
    assert content_hash(doc) != content_hash(other)


def test_search_result_schema_does_not_shadow_date_type():
    """Regression: a field named `date` used to make `date | None` evaluate as None | None."""
    from datetime import date as DateType

    from app.schemas.legal import SearchResultItem

    item = SearchResultItem(
        id="sample-id",
        title="[SAMPLE / TEST DATA] Regression",
        result_date=DateType(2024, 1, 18),
        document_type="judgment",
        source_name="Sample/Test Dataset",
        is_sample=True,
        relevance=1.25,
    )
    payload = item.model_dump(by_alias=True)
    assert payload["date"] == DateType(2024, 1, 18)
    assert "result_date" not in payload
    json_payload = item.model_dump(mode="json", by_alias=True)
    assert json_payload["date"] == "2024-01-18"

