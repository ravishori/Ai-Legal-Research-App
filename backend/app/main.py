import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.core.config import get_settings
from app.db.init_db import init_database
from app.db.session import get_engine, get_session_factory
from app.services.catalog import sync_source_catalog


@asynccontextmanager
async def lifespan(_application: FastAPI):
    engine = get_engine()
    init_database(engine)
    db = get_session_factory()()
    try:
        sync_source_catalog(db)
    finally:
        db.close()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    application = FastAPI(
        title="Indian Legal Research — Phase 1 Search API",
        description=(
            "Multi-source legal document aggregation and SQLite FTS5 search. "
            "This is a data + search proof of concept. No AI/RAG is included."
        ),
        version="0.2.0",
        lifespan=lifespan,
    )
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s %(message)s")
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
    )
    application.include_router(router, prefix="/api")
    return application


app = create_app()
