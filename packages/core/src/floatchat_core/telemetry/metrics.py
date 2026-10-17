"""The metric instruments of PRD section 18 that Stage 7 emits (ADR-0090).

Names follow the OpenTelemetry convention (dots, no ``_total``); Prometheus's OTLP receiver
renders ``floatchat.http.requests`` as ``floatchat_http_requests_total``. Instruments are
created on first use against whichever meter provider is installed, so an uninstrumented
process (tests) pays nothing.
"""

import threading
from collections.abc import Callable
from typing import Any

from opentelemetry import metrics


class Meters:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._instruments: dict[str, Any] = {}

    def _meter(self) -> metrics.Meter:
        return metrics.get_meter("floatchat")

    def counter(self, name: str, unit: str = "1", description: str = "") -> metrics.Counter:
        with self._lock:
            if name not in self._instruments:
                self._instruments[name] = self._meter().create_counter(name, unit, description)
            return self._instruments[name]  # type: ignore[no-any-return]

    def histogram(self, name: str, unit: str = "s", description: str = "") -> metrics.Histogram:
        with self._lock:
            if name not in self._instruments:
                self._instruments[name] = self._meter().create_histogram(name, unit, description)
            return self._instruments[name]  # type: ignore[no-any-return]

    def gauge(self, name: str, unit: str = "1", description: str = "") -> Any:
        with self._lock:
            if name not in self._instruments:
                self._instruments[name] = self._meter().create_gauge(name, unit, description)
            return self._instruments[name]

    def observable_gauge(
        self, name: str, callback: Callable[[], list[tuple[float, dict[str, str]]]], unit: str = "1"
    ) -> None:
        """Register once; ``callback`` returns (value, attributes) pairs at each export."""
        from opentelemetry.metrics import Observation

        def observe(_options: Any) -> list[Observation]:
            try:
                return [Observation(value, attrs) for value, attrs in callback()]
            except Exception:
                return []

        with self._lock:
            if name in self._instruments:
                return
            self._instruments[name] = self._meter().create_observable_gauge(
                name, callbacks=[observe], unit=unit
            )

    # -- the named instruments ----------------------------------------------------------

    def http_request(self, route_class: str, status: int, seconds: float) -> None:
        attrs = {"route_class": route_class, "status": str(status)}
        self.counter("floatchat.http.requests", description="API requests").add(1, attrs)
        self.histogram("floatchat.http.request.duration", "s", "API request latency").record(
            seconds, attrs
        )

    def quota_rejection(self, dimension: str) -> None:
        self.counter("floatchat.quota.rejections", description="429 answers").add(
            1, {"dimension": dimension}
        )

    def job_finished(self, kind: str, state: str, seconds: float | None) -> None:
        attrs = {"kind": kind, "state": state}
        self.counter("floatchat.jobs.finished", description="jobs reaching a final state").add(
            1, attrs
        )
        if seconds is not None:
            self.histogram("floatchat.job.duration", "s", "job wall time").record(seconds, attrs)

    def llm_call(
        self, provider: str, model: str, status: str, tokens_in: int, tokens_out: int
    ) -> None:
        attrs = {"provider": provider, "model": model, "status": status}
        self.counter("floatchat.llm.calls", description="model calls").add(1, attrs)
        self.counter("floatchat.llm.tokens", description="tokens by direction").add(
            tokens_in, {"direction": "input", "provider": provider, "model": model}
        )
        self.counter("floatchat.llm.tokens", description="tokens by direction").add(
            tokens_out, {"direction": "output", "provider": provider, "model": model}
        )

    def llm_structured_failure(self, provider: str, model: str) -> None:
        self.counter(
            "floatchat.llm.structured_failures", description="structured outputs rejected"
        ).add(1, {"provider": provider, "model": model})

    def plan_validation_failure(self, source: str) -> None:
        self.counter(
            "floatchat.plan.validation_failures", description="plans the validator refused"
        ).add(1, {"source": source})

    def query_route(self, route: str) -> None:
        self.counter("floatchat.query.route", description="query execution route").add(
            1, {"route": route}
        )

    def export_finished(self, status: str) -> None:
        self.counter("floatchat.exports", description="exports by outcome").add(
            1, {"status": status}
        )

    def ingestion_last_success(self, timestamp: float, environment: str) -> None:
        self.gauge(
            "floatchat.ingestion.last_success", "s", "unix time of the last completed run"
        ).set(timestamp, {"environment": environment})

    def ingestion_profiles(self, count: int, environment: str) -> None:
        self.counter("floatchat.ingestion.profiles", description="profiles ingested").add(
            count, {"environment": environment}
        )

    def sse_connections(self, delta: int, stream: str) -> None:
        self.counter("floatchat.sse.connections", description="streams opened").add(
            max(delta, 0), {"stream": stream}
        )


meters = Meters()
