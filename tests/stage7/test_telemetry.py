"""Trace context across the queue, the metric instruments and the log correlation (ADR-0090)."""

import logging
from datetime import UTC, datetime

from floatchat_core.jobs.store import MemoryJobStore
from floatchat_core.telemetry import TelemetrySettings, context_from, current_traceparent, meters
from floatchat_core.telemetry.setup import TraceContextFilter
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

NOW = datetime(2026, 10, 17, 12, tzinfo=UTC)

# One provider for the module: the global provider can be set once per process.
EXPORTER = InMemorySpanExporter()
PROVIDER = TracerProvider()
PROVIDER.add_span_processor(SimpleSpanProcessor(EXPORTER))
trace.set_tracer_provider(PROVIDER)
TRACER = trace.get_tracer("stage7-tests")


def test_traceparent_round_trip_through_a_stored_string() -> None:
    assert current_traceparent() is None
    assert context_from(None) is None
    with TRACER.start_as_current_span("request") as parent:
        stored = current_traceparent()
        assert stored is not None and stored.startswith("00-")
        trace_id = parent.get_span_context().trace_id
    with TRACER.start_as_current_span("worker", context=context_from(stored)) as child:
        assert child.get_span_context().trace_id == trace_id
        assert (
            child.parent is not None and child.parent.span_id == parent.get_span_context().span_id
        )


def test_a_job_remembers_the_trace_it_was_created_in() -> None:
    store = MemoryJobStore(clock=lambda: NOW)
    with TRACER.start_as_current_span("POST /v1/exports"):
        job, created, _ = store.create(
            client_id="acct",
            kind="export",
            queue="export",
            request={},
            request_sha256="0" * 64,
            plan={},
            idempotency_key=None,
            trace_context=current_traceparent(),
        )
    assert created and job.trace_context and job.trace_context.startswith("00-")
    assert store.queue_stats() == [("export", 1, 0.0)]


def test_instruments_are_created_once_and_record_without_a_provider() -> None:
    first = meters.counter("floatchat.test.counter")
    assert meters.counter("floatchat.test.counter") is first
    meters.http_request("interactive", 200, 0.01)
    meters.quota_rejection("requests_per_minute")
    meters.job_finished("export", "completed", 1.5)
    meters.llm_call("offline", "offline-rules-v1", "ok", 10, 5)
    meters.llm_structured_failure("offline", "offline-rules-v1")
    meters.plan_validation_failure("api")
    meters.query_route("postgresql")
    meters.ingestion_last_success(NOW.timestamp(), "env")
    meters.observable_gauge("floatchat.test.gauge", lambda: [(1.0, {"queue": "export"})])
    meters.observable_gauge("floatchat.test.gauge", lambda: [])  # registered once


def test_log_records_carry_the_trace_id() -> None:
    record = logging.LogRecord("floatchat", logging.INFO, __file__, 1, "hello", None, None)
    TraceContextFilter().filter(record)
    assert record.trace_id == "-"
    with TRACER.start_as_current_span("logged") as span:
        TraceContextFilter().filter(record)
        assert record.trace_id == f"{span.get_span_context().trace_id:032x}"


def test_telemetry_is_off_unless_asked() -> None:
    assert TelemetrySettings().telemetry_enabled is False
    settings = TelemetrySettings(telemetry_enabled=True, otel_service_name="x")
    assert settings.otel_exporter_otlp_metrics_endpoint.endswith("/api/v1/otlp/v1/metrics")
