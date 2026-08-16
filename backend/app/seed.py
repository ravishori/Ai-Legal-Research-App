from __future__ import annotations

import argparse
import sys
from pathlib import Path

from app.core.config import DEFAULT_DB_PATH, get_settings
from app.db.init_db import init_database
from app.db.session import get_engine, get_session_factory, reset_engine
from app.ingestion.adapters.registry import get_adapter
from app.ingestion.pipeline import IngestionService
from app.services.catalog import sync_source_catalog


def reset_database(db_path: Path) -> None:
    reset_engine()
    if db_path.exists():
        db_path.unlink()
    for suffix in ("-wal", "-shm"):
        extra = Path(str(db_path) + suffix)
        if extra.exists():
            extra.unlink()


def seed(*, reset: bool = False) -> None:
    settings = get_settings()
    db_path = settings.sqlite_path
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if reset:
        reset_database(db_path)
    engine = get_engine()
    init_database(engine)
    db = get_session_factory()()
    try:
        sync_source_catalog(db)
        adapter = get_adapter("sample")
        run = IngestionService(db).ingest_source(adapter)
        print(
            "Ingestion run\n"
            f"  Source: {adapter.source_name()}\n"
            f"  Discovered: {run.discovered}\n"
            f"  Processed: {run.processed}\n"
            f"  Inserted: {run.inserted}\n"
            f"  Updated: {run.updated}\n"
            f"  Skipped: {run.skipped}\n"
            f"  Duplicates: {run.duplicates}\n"
            f"  Failed: {run.failed}\n"
            f"  Status: {run.status}\n"
            f"  Database: {db_path}"
        )
    finally:
        db.close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create SQLite database and load sample data")
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Delete legal_search.db and recreate schema + sample data",
    )
    args = parser.parse_args(argv)
    seed(reset=args.reset)
    return 0


if __name__ == "__main__":
    sys.exit(main())
