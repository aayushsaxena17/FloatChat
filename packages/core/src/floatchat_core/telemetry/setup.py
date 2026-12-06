"""Provider setup, propagation helpers and the log correlation filter (ADR-0090)."""

import logging
import threading
from typing import Any

from opentelemetry import context as otel_context
from opentelemetry import metrics, trace
from opentelemetry.propagate import extract, inject
from opentelemetry.trace import Tracer
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

log = logging.getLogger("floatchat.telemetry")
_lock = threading.Lock()
_configured: dict[str, Any] = {}


class TelemetrySettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=None, extra="ignore")

    telemetry_enabled: bool = False
    otel_service_name: str = "floatchat"
    otel_exporter_otlp_traces_endpoint: str = "http://jaeger:4318/v1/traces"
    otel_exporter_otlp_metrics_endpoint: str = "http://prometheus:9090/api/v1/otlp/v1/metrics"
    otel_metric_export_interval_ms: int = Field(default=15_000, ge=1000)
    telemetry_instrument_libraries: bool = True


class TraceContextFilter(logging.Filter):
    """Adds ``trace_id`` and ``span_id`` to every record (empty when no span is active)."""

    def filter(self, record: logging.LogRecord) -> bool:
        span = trace.get_current_span().get_span_context()
        record.trace_id = f"{span.trace_id:032x}" if span.is_valid else "-"
        record.span_id = f"{span.span_id:016x}" if span.is_valid else "-"
        return True


LOG_FORMAT = "%(asctime)s %(name)s %(levelname)s trace=%(trace_id)s %(message)s"


def install_log_correlation() -> None:
    root = logging.getLogger()
    if not any(isinstance(f, TraceContextFilter) for f in root.filters):
        root.addFilter(TraceContextFilter())
    for handler in root.handlers:
        if not any(isinstance(f, TraceContextFilter) for f in handler.filters):
            handler.addFilter(TraceContextFilter())
        handler.setFormatter(logging.Formatter(LOG_FORMAT))


def configure(service: str, settings: TelemetrySettings | None = None) -> bool:
    """Install the providers once per process; returns whether exporting is on."""
    settings = settings or TelemetrySettings()
    with _lock:
        if _configured:
            return bool(_configured.get("enabled"))
        if not settings.telemetry_enabled:
            _configured["enabled"] = False
            return False
        from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
        from opentelemetry.sdk.metrics import MeterProvider
        from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
        from opentelemetry.sdk.resources import SERVICE_NAME, Resource
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor

        resource = Resource.create({SERVICE_NAME: service or settings.otel_service_name})
        tracer_provider = TracerProvider(resource=resource)
        tracer_provider.add_span_processor(
            BatchSpanProcessor(
                OTLPSpanExporter(endpoint=settings.otel_exporter_otlp_traces_endpoint, timeout=5)
            )
        )
        trace.set_tracer_provider(tracer_provider)
        reader = PeriodicExportingMetricReader(
            OTLPMetricExporter(endpoint=settings.otel_exporter_otlp_metrics_endpoint, timeout=5),
            export_interval_millis=settings.otel_metric_export_interval_ms,
        )
        meter_provider = MeterProvider(resource=resource, metric_readers=[reader])
        metrics.set_meter_provider(meter_provider)
        _configured.update(enabled=True, tracer=tracer_provider, meter=meter_provider)
        if settings.telemetry_instrument_libraries:
            _instrument_libraries()
        install_log_correlation()
        log.info("telemetry on: service=%s", service)
        return True


def _instrument_libraries() -> None:
    # Each instrumentation is optional: a missing one costs a span kind, not the process.
    for module, name in (
        ("opentelemetry.instrumentation.psycopg", "PsycopgInstrumentor"),
        ("opentelemetry.instrumentation.redis", "RedisInstrumentor"),
        ("opentelemetry.instrumentation.httpx", "HTTPXClientInstrumentor"),
        ("opentelemetry.instrumentation.botocore", "BotocoreInstrumentor"),
    ):
        try:
            instrumentor = getattr(__import__(module, fromlist=[name]), name)()
            instrumentor.instrument()
        except Exception as error:  # pragma: no cover - depends on the installed extras
            log.info("instrumentation %s skipped: %s", name, type(error).__name__)


def instrument_fastapi(app: Any) -> None:
    if not _configured.get("enabled"):
        return
    try:
        from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

        FastAPIInstrumentor.instrument_app(app, excluded_urls="/v1/health/live,/v1/health/ready")
    except Exception as error:  # pragma: no cover
        log.info("FastAPI instrumentation skipped: %s", type(error).__name__)


def shutdown() -> None:
    with _lock:
        for key in ("tracer", "meter"):
            provider = _configured.get(key)
            if provider is not None:
                try:
                    provider.shutdown()
                except Exception:
                    pass


def tracer(name: str = "floatchat") -> Tracer:
    return trace.get_tracer(name)


def current_traceparent() -> str | None:
    """The active span as a W3C ``traceparent`` (and ``tracestate``) string, or None."""
    carrier: dict[str, str] = {}
    inject(carrier)
    parent = carrier.get("traceparent")
    if not parent:
        return None
    state = carrier.get("tracestate")
    return f"{parent} {state}" if state else parent


def context_from(stored: str | None) -> otel_context.Context | None:
    """The context a stored ``traceparent`` string names, or None without one."""
    if not stored:
        return None
    parent, _, state = stored.partition(" ")
    carrier = {"traceparent": parent}
    if state:
        carrier["tracestate"] = state
    return extract(carrier)
