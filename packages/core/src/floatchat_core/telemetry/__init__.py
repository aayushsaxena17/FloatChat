"""OpenTelemetry for the API and the workers (Stage 7, ADR-0090).

``configure(service)`` installs a tracer and a meter provider that export over OTLP/HTTP when
``TELEMETRY_ENABLED`` is true (the dev stack sends traces to Jaeger and metrics to Prometheus's
OTLP receiver); otherwise the no-op providers stay and every call here is free. The trace
context crosses the PostgreSQL queues as a W3C ``traceparent`` string stored on the job and the
ingestion run (:func:`current_traceparent`, :func:`context_from`). Log records carry
``trace_id`` and ``span_id``.
"""

from .metrics import Meters, meters
from .setup import (
    TelemetrySettings,
    configure,
    context_from,
    current_traceparent,
    instrument_fastapi,
    shutdown,
    tracer,
)

__all__ = [
    "Meters",
    "TelemetrySettings",
    "configure",
    "context_from",
    "current_traceparent",
    "instrument_fastapi",
    "meters",
    "shutdown",
    "tracer",
]
