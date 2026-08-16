from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.db.base import utcnow
from app.models.ingestion import IngestionError, IngestionRun
from app.models.source import Source


class IngestionRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def start_run(self, source_id: str) -> IngestionRun:
        run = IngestionRun(source_id=source_id, status="RUNNING")
        self.db.add(run)
        self.db.flush()
        return run

    def finish_run(self, run: IngestionRun, status: str, message: str | None = None) -> IngestionRun:
        run.status = status
        run.message = message
        run.finished_at = utcnow()
        source = self.db.get(Source, run.source_id)
        if source is not None:
            source.last_ingestion_at = run.finished_at
            if status in {"SUCCESS", "PARTIAL"}:
                source.last_successful_sync = run.finished_at
        self.db.flush()
        return run

    def add_error(
        self,
        run: IngestionRun,
        *,
        source_id: str,
        document_id: str | None,
        error_type: str,
        error_message: str,
        stage: str | None = None,
    ) -> IngestionError:
        error = IngestionError(
            run_id=run.id,
            source_id=source_id,
            document_id=document_id,
            stage=stage or error_type.upper(),
            error_type=error_type,
            error_message=error_message[:4000],
        )
        self.db.add(error)
        run.failed += 1
        self.db.flush()
        return error

    def get(self, run_id: str) -> IngestionRun | None:
        return self.db.scalar(
            select(IngestionRun)
            .options(selectinload(IngestionRun.errors))
            .where(IngestionRun.id == run_id)
        )

    def list_runs(self, limit: int = 50) -> list[IngestionRun]:
        return list(
            self.db.scalars(
                select(IngestionRun).order_by(IngestionRun.started_at.desc()).limit(limit)
            ).all()
        )

    def stats(self) -> dict:
        successful = int(
            self.db.scalar(
                select(func.count()).select_from(IngestionRun).where(IngestionRun.status == "SUCCESS")
            )
            or 0
        )
        failed = int(
            self.db.scalar(
                select(func.count()).select_from(IngestionRun).where(IngestionRun.status == "FAILED")
            )
            or 0
        )
        duplicates = int(
            self.db.scalar(select(func.coalesce(func.sum(IngestionRun.duplicates), 0))) or 0
        )
        errors = int(self.db.scalar(select(func.count()).select_from(IngestionError)) or 0)
        last = self.db.scalar(select(func.max(IngestionRun.finished_at)))
        return {
            "successful_runs": successful,
            "failed_runs": failed,
            "duplicates": duplicates,
            "errors": errors,
            "last_ingestion_at": last,
        }
