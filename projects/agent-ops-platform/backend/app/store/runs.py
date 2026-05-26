from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from functools import lru_cache
from threading import Lock
from typing import Any


@dataclass
class RunRecord:
    id: str
    workflow: str
    status: str
    input: str
    output: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)
    steps: list[dict[str, Any]] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class RunStore:
    """In-memory run history for demos; swap for Postgres in production."""

    def __init__(self) -> None:
        self._runs: dict[str, RunRecord] = {}
        self._lock = Lock()

    def create(self, record: RunRecord) -> None:
        with self._lock:
            self._runs[record.id] = record

    def update(
        self,
        run_id: str,
        *,
        status: str | None = None,
        output: str | None = None,
        steps: list[Any] | None = None,
    ) -> None:
        with self._lock:
            record = self._runs[run_id]
            if status:
                record.status = status
            if output is not None:
                record.output = output
            if steps is not None:
                record.steps = [
                    {
                        "step": s.step,
                        "agent": s.agent,
                        "output": s.output,
                        "metadata": s.metadata,
                    }
                    for s in steps
                ]

    def get(self, run_id: str) -> RunRecord | None:
        with self._lock:
            return self._runs.get(run_id)

    def list_recent(self, limit: int = 20) -> list[RunRecord]:
        with self._lock:
            items = sorted(self._runs.values(), key=lambda r: r.created_at, reverse=True)
        return items[:limit]


@lru_cache
def get_run_store() -> RunStore:
    return RunStore()
