# Observability (Stage 7, ADR-0090)

## What runs

The API and every worker install an OpenTelemetry tracer and meter provider when
`TELEMETRY_ENABLED=true` (the dev stack's default). Traces go to Jaeger over OTLP/HTTP
(`http://jaeger:4318/v1/traces`); metrics go to Prometheus's OTLP receiver
(`http://prometheus:9090/api/v1/otlp/v1/metrics`). Both containers belong to the `observability`
compose profile, which `python3 -m scripts.dev dev` starts unless given `--lean`.

| UI | URL |
| --- | --- |
| Jaeger (traces) | http://localhost:16686 |
| Prometheus (metrics, alerts) | http://localhost:9090 (alerts at `/alerts`) |

## Finding one chat request as one trace

1. Send a chat message from the web app or the API.
2. In Jaeger choose service `floatchat-api`, operation `POST /v1/chat/messages`, Find Traces.
3. The trace shows the FastAPI span, the PostgreSQL statements (psycopg instrumentation), the
   model call (httpx) and, when the message creates a job, the `job.process` span of
   `floatchat-jobs` and the `ingestion.acquire` / `ingestion.process` spans of the Stage 1
   workers, because the job and the run store the request's `traceparent`.

Every log line carries `trace=<trace id>` so a log search and a trace search meet.

## Metrics

Instrument names use OpenTelemetry's dotted form and arrive in Prometheus with underscores and
suffixes (`floatchat.http.requests` becomes `floatchat_http_requests_total`). The series:

- `floatchat_http_requests_total{route_class,status}`, `floatchat_http_request_duration_seconds`
- `floatchat_quota_rejections_total{dimension}`
- `floatchat_queue_depth{queue}`, `floatchat_queue_oldest_age_seconds{queue}`
- `floatchat_jobs_finished_total{kind,state}`, `floatchat_job_duration_seconds`,
  `floatchat_exports_total{status}`
- `floatchat_llm_calls_total{provider,model,status}`, `floatchat_llm_tokens_total{direction}`,
  `floatchat_llm_structured_failures_total`
- `floatchat_plan_validation_failures_total{source}`, `floatchat_query_route_total{route}`
- `floatchat_ingestion_last_success_seconds`, `floatchat_ingestion_profiles_total`

## Alerts

`infra/observability/alerts.yml`: `IngestionStale` (no completed daily run for 26 h),
`QueueAgeHigh` (oldest queued job above 10 min for 5 min), `JobFailureSpike` (more than a
quarter of the jobs finished in 15 min failed, at least 4 jobs), `LlmStructuredOutputFailures`
(more than a fifth of the model calls in 15 min failed validation, at least 5 calls). They show
on the Prometheus alerts page; routing to a channel is Stage 8.

## Turning it off

`TELEMETRY_ENABLED=false` in the configuration env, or `python3 -m scripts.dev dev --lean` to
leave Jaeger and Prometheus out (the exporters then fail quietly and nothing else changes).
