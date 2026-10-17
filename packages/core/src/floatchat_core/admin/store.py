"""The read side of the admin screens (ADR-0091).

``PostgresAdminStore`` reads ``app.usage_daily`` and the Stage 1 run tables on the application
login; ``MemoryAdminStore`` serves the tests from the memory usage sink and injected runs.
"""

from dataclasses import asdict, dataclass, field
from datetime import UTC, date, datetime, timedelta
from typing import Any, Protocol

from sqlalchemy import text
from sqlalchemy.engine import Engine

from ..quota.usage import COUNTERS, MemoryUsageSink


@dataclass(frozen=True)
class UsageRow:
    day: date
    route_class: str
    requests: int = 0
    rejected: int = 0
    llm_tokens: int = 0
    jobs_created: int = 0

    def as_dict(self) -> dict[str, Any]:
        row = asdict(self)
        row["day"] = self.day.isoformat()
        return row


@dataclass(frozen=True)
class IngestionRunSummary:
    id: str
    environment_id: str
    mode: str
    state: str
    scheduled: bool
    requested_start: datetime
    requested_end: datetime
    created_at: datetime
    deadline: datetime
    closed: bool
    termination_reason: str | None
    accepted_profiles: int
    accepted_levels: int
    http_attempts: int
    chunk_counts: dict[str, int] = field(default_factory=dict)
    job_id: str | None = None
    trace_context: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "environment_id": self.environment_id,
            "mode": self.mode,
            "state": self.state,
            "scheduled": self.scheduled,
            "requested_start": _iso(self.requested_start),
            "requested_end": _iso(self.requested_end),
            "created_at": _iso(self.created_at),
            "deadline": _iso(self.deadline),
            "closed": self.closed,
            "termination_reason": self.termination_reason,
            "accepted_profiles": self.accepted_profiles,
            "accepted_levels": self.accepted_levels,
            "http_attempts": self.http_attempts,
            "chunk_counts": dict(self.chunk_counts),
            "job_id": self.job_id,
            "trace_id": _trace_id(self.trace_context),
        }


def _iso(value: datetime | None) -> str | None:
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=UTC)
    return value.astimezone(UTC).isoformat().replace("+00:00", "Z")


def _trace_id(stored: str | None) -> str | None:
    if not stored:
        return None
    parts = stored.split(" ")[0].split("-")
    return parts[1] if len(parts) == 4 else None


class AdminStore(Protocol):
    def usage_by_account(self, since: date) -> dict[str, dict[str, int]]: ...

    def usage_series(self, since: date) -> list[UsageRow]: ...

    def ingestion_runs(self, limit: int) -> list[IngestionRunSummary]: ...

    def ingestion_run(self, run_id: str) -> dict[str, Any] | None: ...


class MemoryAdminStore:
    def __init__(self, usage: MemoryUsageSink | None = None) -> None:
        self.usage = usage or MemoryUsageSink()
        self.runs: list[IngestionRunSummary] = []
        self.details: dict[str, dict[str, Any]] = {}

    def usage_by_account(self, since: date) -> dict[str, dict[str, int]]:
        totals: dict[str, dict[str, int]] = {}
        for (account, day, _), counts in self.usage.rows.items():
            if day < since:
                continue
            row = totals.setdefault(account, dict.fromkeys(COUNTERS, 0))
            for name in COUNTERS:
                row[name] += counts[name]
        return totals

    def usage_series(self, since: date) -> list[UsageRow]:
        merged: dict[tuple[date, str], dict[str, int]] = {}
        for (_, day, route_class), counts in self.usage.rows.items():
            if day < since:
                continue
            row = merged.setdefault((day, route_class), dict.fromkeys(COUNTERS, 0))
            for name in COUNTERS:
                row[name] += counts[name]
        return [
            UsageRow(day, route_class, **counts)
            for (day, route_class), counts in sorted(merged.items())
        ]

    def ingestion_runs(self, limit: int) -> list[IngestionRunSummary]:
        return sorted(self.runs, key=lambda r: r.created_at, reverse=True)[:limit]

    def ingestion_run(self, run_id: str) -> dict[str, Any] | None:
        summary = next((r for r in self.runs if r.id == run_id), None)
        if summary is None:
            return None
        return {"run": summary.as_dict(), **self.details.get(run_id, {"chunks": [], "events": []})}


RUN_COLUMNS = (
    "r.id, r.environment_id, r.mode, r.state, r.scheduled, r.requested_start, r.requested_end,"
    " r.created_at_actual_utc, r.deadline, r.closed, r.termination_reason, r.accepted_profiles,"
    " r.accepted_levels, r.http_attempts, r.trace_context,"
    " (SELECT i.descriptor->>'job_id' FROM app.ingestion_input i WHERE i.run_id = r.id)"
    " AS job_id"
)


class PostgresAdminStore:
    def __init__(self, engine: Engine) -> None:
        self.engine = engine

    def usage_by_account(self, since: date) -> dict[str, dict[str, int]]:
        statement = text(
            "SELECT account_id, sum(requests), sum(rejected), sum(llm_tokens), sum(jobs_created)"
            " FROM app.usage_daily WHERE day >= :since GROUP BY account_id"
        )
        with self.engine.connect() as connection:
            rows = connection.execute(statement, {"since": since}).all()
        return {
            str(account): {
                "requests": int(requests),
                "rejected": int(rejected),
                "llm_tokens": int(tokens),
                "jobs_created": int(jobs),
            }
            for account, requests, rejected, tokens, jobs in rows
        }

    def usage_series(self, since: date) -> list[UsageRow]:
        statement = text(
            "SELECT day, route_class, sum(requests), sum(rejected), sum(llm_tokens),"
            " sum(jobs_created) FROM app.usage_daily WHERE day >= :since"
            " GROUP BY day, route_class ORDER BY day, route_class"
        )
        with self.engine.connect() as connection:
            rows = connection.execute(statement, {"since": since}).all()
        return [
            UsageRow(day, route_class, int(a), int(b), int(c), int(d))
            for day, route_class, a, b, c, d in rows
        ]

    def ingestion_runs(self, limit: int) -> list[IngestionRunSummary]:
        statement = text(
            f"SELECT {RUN_COLUMNS} FROM app.ingestion_run r"
            " ORDER BY r.created_at_actual_utc DESC LIMIT :limit"
        )
        counts_statement = text(
            "SELECT run_id, state, count(*) FROM app.ingestion_chunk"
            " WHERE run_id = ANY(CAST(:ids AS uuid[])) AND leaf GROUP BY run_id, state"
        )
        with self.engine.connect() as connection:
            rows = connection.execute(statement, {"limit": min(limit, 500)}).all()
            ids = [str(row.id) for row in rows]
            counts: dict[str, dict[str, int]] = {}
            if ids:
                for run_id, state, count in connection.execute(
                    counts_statement, {"ids": ids}
                ).all():
                    counts.setdefault(str(run_id), {})[str(state)] = int(count)
        return [_summary(row, counts.get(str(row.id), {})) for row in rows]

    def ingestion_run(self, run_id: str) -> dict[str, Any] | None:
        with self.engine.connect() as connection:
            row = connection.execute(
                text(
                    f"SELECT {RUN_COLUMNS} FROM app.ingestion_run r WHERE r.id = CAST(:id AS uuid)"
                ),
                {"id": run_id},
            ).first()
            if row is None:
                return None
            chunks = connection.execute(
                text(
                    "SELECT id, logical_chunk_key, state, leaf, requested_start, requested_end,"
                    " processing_claims, publication_attempts, reason, completed_at"
                    " FROM app.ingestion_chunk WHERE run_id = CAST(:id AS uuid)"
                    " ORDER BY logical_chunk_key"
                ),
                {"id": run_id},
            ).all()
            events = connection.execute(
                text(
                    "SELECT sequence, chunk_id, occurred_at, old_state, new_state, reason"
                    " FROM app.ingestion_event WHERE run_id = CAST(:id AS uuid)"
                    " ORDER BY sequence DESC LIMIT 200"
                ),
                {"id": run_id},
            ).all()
        counts: dict[str, int] = {}
        for chunk in chunks:
            if chunk.leaf:
                counts[str(chunk.state)] = counts.get(str(chunk.state), 0) + 1
        return {
            "run": _summary(row, counts).as_dict(),
            "chunks": [
                {
                    "id": str(c.id),
                    "key": c.logical_chunk_key,
                    "state": c.state,
                    "leaf": bool(c.leaf),
                    "requested_start": _iso(c.requested_start),
                    "requested_end": _iso(c.requested_end),
                    "processing_claims": int(c.processing_claims),
                    "publication_attempts": int(c.publication_attempts),
                    "reason": c.reason,
                    "completed_at": _iso(c.completed_at),
                }
                for c in chunks
            ],
            "events": [
                {
                    "sequence": int(e.sequence),
                    "chunk_id": None if e.chunk_id is None else str(e.chunk_id),
                    "occurred_at": _iso(e.occurred_at),
                    "old_state": e.old_state,
                    "new_state": e.new_state,
                    "reason": e.reason,
                }
                for e in events
            ],
        }


def _summary(row: Any, counts: dict[str, int]) -> IngestionRunSummary:
    return IngestionRunSummary(
        id=str(row.id),
        environment_id=str(row.environment_id),
        mode=row.mode,
        state=row.state,
        scheduled=bool(row.scheduled),
        requested_start=row.requested_start,
        requested_end=row.requested_end,
        created_at=row.created_at_actual_utc,
        deadline=row.deadline,
        closed=bool(row.closed),
        termination_reason=row.termination_reason,
        accepted_profiles=int(row.accepted_profiles),
        accepted_levels=int(row.accepted_levels),
        http_attempts=int(row.http_attempts),
        chunk_counts=counts,
        job_id=row.job_id,
        trace_context=row.trace_context,
    )


def window_start(days: int, today: date | None = None) -> date:
    current = today or datetime.now(UTC).date()
    return current - timedelta(days=max(0, days - 1))
