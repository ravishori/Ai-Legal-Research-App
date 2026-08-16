from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.init_db import init_database
from app.db.session import get_engine, get_session_factory, reset_engine
from app.ingestion.adapters.registry import get_adapter
from app.ingestion.pipeline import IngestionService
from app.main import create_app
from app.services.catalog import sync_source_catalog


@pytest.fixture()
def db_session(tmp_path, monkeypatch) -> Session:
    db_file = tmp_path / "legal_search.db"
    monkeypatch.setenv("LEGAL_SEARCH_DATABASE_URL", f"sqlite:///{db_file.as_posix()}")
    get_settings.cache_clear()
    reset_engine()
    engine = get_engine()
    init_database(engine)
    session = get_session_factory()()
    sync_source_catalog(session)
    try:
        yield session
    finally:
        session.close()
        reset_engine()
        get_settings.cache_clear()


@pytest.fixture()
def seeded_db(db_session: Session) -> Session:
    IngestionService(db_session).ingest_source(get_adapter("sample"))
    return db_session


@pytest.fixture()
def client(seeded_db: Session) -> TestClient:
    app = create_app()
    with TestClient(app) as test_client:
        yield test_client
