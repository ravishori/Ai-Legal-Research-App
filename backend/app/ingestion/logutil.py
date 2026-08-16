from __future__ import annotations

import logging

logger = logging.getLogger("app.ingestion")


def log_stage(
    *,
    run_id: str,
    source: str,
    stage: str,
    status: str,
    document_id: str | None = None,
    error: str | None = None,
    duration_ms: float | None = None,
) -> None:
    """Log ingestion progress. Never pass secrets, tokens, or credentials."""
    parts = [f"run={run_id}", f"source={source}", f"stage={stage}", f"status={status}"]
    if document_id:
        parts.append(f"document={document_id}")
    if duration_ms is not None:
        parts.append(f"duration_ms={duration_ms:.1f}")
    if error:
        parts.append(f"error={error[:500]}")
    logger.info(" ".join(parts))
