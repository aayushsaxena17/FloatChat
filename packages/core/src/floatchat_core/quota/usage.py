"""Daily usage accounting (ADR-0088): counted in the process, flushed in batches."""

import threading
import time
from collections import defaultdict
from collections.abc import Callable
from datetime import UTC, date, datetime
from typing import Any, Protocol

from sqlalchemy import text
from sqlalchemy.engine import Engine

COUNTERS = ("requests", "rejected", "llm_tokens", "jobs_created")


class UsageSink(Protocol):
    def add(self, rows: dict[tuple[str, date, str], dict[str, int]]) -> None: ...


class MemoryUsageSink:
    def __init__(self) -> None:
        self.rows: dict[tuple[str, date, str], dict[str, int]] = defaultdict(
            lambda: dict.fromkeys(COUNTERS, 0)
        )

    def add(self, rows: dict[tuple[str, date, str], dict[str, int]]) -> None:
        for key, counts in rows.items():
            for name, value in counts.items():
                self.rows[key][name] += value


class PostgresUsageSink:
    def __init__(self, engine: Engine) -> None:
        self.engine = engine

    def add(self, rows: dict[tuple[str, date, str], dict[str, int]]) -> None:
        if not rows:
            return
        statement = text(
            "INSERT INTO app.usage_daily(account_id, day, route_class, requests, rejected,"
            " llm_tokens, jobs_created) VALUES (CAST(:account AS uuid), :day, :route_class,"
            " :requests, :rejected, :llm_tokens, :jobs_created)"
            " ON CONFLICT (account_id, day, route_class) DO UPDATE SET"
            " requests = app.usage_daily.requests + EXCLUDED.requests,"
            " rejected = app.usage_daily.rejected + EXCLUDED.rejected,"
            " llm_tokens = app.usage_daily.llm_tokens + EXCLUDED.llm_tokens,"
            " jobs_created = app.usage_daily.jobs_created + EXCLUDED.jobs_created"
        )
        with self.engine.begin() as connection:
            for (account, day, route_class), counts in rows.items():
                connection.execute(
                    statement,
                    {"account": account, "day": day, "route_class": route_class, **counts},
                )


class UsageAggregator:
    """Counts per (account, UTC day, route class); a background thread flushes them."""

    def __init__(
        self,
        sink: UsageSink,
        *,
        flush_seconds: float = 10.0,
        clock: Callable[[], datetime] = lambda: datetime.now(UTC),
    ) -> None:
        self.sink = sink
        self.flush_seconds = flush_seconds
        self.clock = clock
        self._pending: dict[tuple[str, date, str], dict[str, int]] = {}
        self._lock = threading.Lock()
        self._thread: threading.Thread | None = None
        self._stop = threading.Event()

    def count(self, account_id: str, route_class: str, **counters: int) -> None:
        unknown = set(counters) - set(COUNTERS)
        if unknown:
            raise ValueError(f"unknown usage counters {sorted(unknown)}")
        key = (account_id, self.clock().astimezone(UTC).date(), route_class)
        with self._lock:
            row = self._pending.setdefault(key, dict.fromkeys(COUNTERS, 0))
            for name, value in counters.items():
                row[name] += int(value)
        self._ensure_thread()

    def flush(self) -> int:
        with self._lock:
            rows, self._pending = self._pending, {}
        if not rows:
            return 0
        try:
            self.sink.add(rows)
        except Exception:
            # Keep the counts for the next flush rather than lose them.
            with self._lock:
                for key, counts in rows.items():
                    row = self._pending.setdefault(key, dict.fromkeys(COUNTERS, 0))
                    for name, value in counts.items():
                        row[name] += value
            raise
        return len(rows)

    def close(self) -> None:
        self._stop.set()
        try:
            self.flush()
        except Exception:
            pass

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return {f"{a}/{d.isoformat()}/{c}": dict(v) for (a, d, c), v in self._pending.items()}

    def _ensure_thread(self) -> None:
        if self._thread is not None and self._thread.is_alive():
            return
        if self.flush_seconds <= 0:
            return

        def loop() -> None:
            while not self._stop.wait(self.flush_seconds):
                try:
                    self.flush()
                except Exception:
                    time.sleep(0)

        self._thread = threading.Thread(target=loop, name="floatchat-usage", daemon=True)
        self._thread.start()
