from app.ingestion.adapters.registry import get_adapter
from app.ingestion.adapters.stub import NotConnectedAdapterError
from app.ingestion.pipeline import IngestionService


def test_sample_adapter_discovers_records():
    adapter = get_adapter("sample")
    records = list(adapter.discover())
    assert 30 <= len(records) <= 50
    assert adapter.status() == "CONNECTED"
    assert all(item.get("is_sample") or "SAMPLE" in str(item.get("title", "")).upper() for item in records)


def test_external_adapters_are_not_connected():
    for source_id in ("sci", "high-courts", "india-code", "gazette"):
        adapter = get_adapter(source_id)
        assert adapter.status() == "NOT CONNECTED"
        try:
            list(adapter.discover())
            raise AssertionError("expected NOT CONNECTED")
        except NotConnectedAdapterError as exc:
            assert "NOT CONNECTED" in str(exc)


def test_sample_ingestion_inserts_documents(db_session):
    run = IngestionService(db_session).ingest_source(get_adapter("sample"))
    assert run.status == "SUCCESS"
    assert run.failed == 0
    assert run.inserted == run.discovered
    assert run.inserted >= 30


def test_reingestion_detects_duplicates(db_session):
    service = IngestionService(db_session)
    adapter = get_adapter("sample")
    first = service.ingest_source(adapter)
    second = service.ingest_source(adapter)
    assert first.inserted >= 30
    assert second.skipped == first.inserted
    assert second.inserted == 0
    assert second.duplicates == 0


def test_bad_document_does_not_abort_run(db_session):
    adapter = get_adapter("sample")
    originals = list(adapter.discover())

    class BrokenDiscoverAdapter:
        adapter_version = "0.1.0"

        def source_id(self):
            return adapter.source_id()

        def source_name(self):
            return adapter.source_name()

        def status(self):
            return "CONNECTED"

        def discover(self, query=None):
            bad = dict(originals[0])
            bad["source_document_id"] = "SAMPLE-BAD-EMPTY"
            bad["document_text"] = ""
            return [bad, originals[1]]

        def fetch(self, reference):
            return adapter.fetch(reference)

        def parse(self, raw):
            return adapter.parse(raw)

        def normalize(self, parsed):
            return adapter.normalize(parsed)

    run = IngestionService(db_session).ingest_source(BrokenDiscoverAdapter())
    assert run.failed == 1
    assert run.inserted == 1
    assert run.status == "PARTIAL"
