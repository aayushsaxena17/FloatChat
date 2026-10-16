# Stage 7 plan - authentication, quotas, security and observability (reviewed 2026-10-16)

Status: **in progress on `codex/stage-7`** (owner instruction 2026-10-16: start Stage 7; the
owner sets up the OIDC provider from [stage7-oidc-setup.md](stage7-oidc-setup.md) while the
provider-independent work proceeds, working rule 10). Scope: build prompt "Stage 7", PRD §15,
§16, §18.1, §18.2, §18.4, §20.6. Branch `codex/stage-7` from `main` (f8e65f5, Stage 6 merged);
one pull request into `main`. Decisions taken in this review are ADR-0087 to ADR-0091.

## 0. What this review decided

1. **Login is OIDC Authorization Code with PKCE in the browser; the API validates JWT access
   tokens.** The web app uses `oidc-client-ts` (through `react-oidc-context`) against the
   provider named by `GET /v1/auth/config` (issuer, client id, audience, scopes), so a tenant
   change is configuration, never a web rebuild (PRD §16.1). Tokens live in the tab's
   `sessionStorage` (the library default: per tab, gone when it closes), renewed through
   refresh-token rotation; nothing is written to `localStorage` (PRD §14.3 forbids durable
   tokens only under a BFF, which this is not). The
   API accepts `Authorization: Bearer` only: it resolves the issuer's discovery document and
   JWKS (cached, refreshed on an unknown `kid`, at most once a minute), and checks signature
   (RS256 or ES256), `iss`, `aud`, `exp`, `nbf`/`iat` with 60 s leeway and a non-empty `sub`.
   Validation failures are 401 `unauthenticated` with `WWW-Authenticate`; a JWKS that cannot be
   fetched is 503 `auth_unavailable`, never a pass (ADR-0087).
2. **Roles live in FloatChat's database, not in provider claims.** `app.account` keys on
   `(issuer, subject)` and is created on first authenticated request from the provider's
   `userinfo` endpoint (email, verified flag, name), refreshed at most daily. The first
   administrators are the verified emails in `AUTH_BOOTSTRAP_ADMIN_EMAILS`; everyone else is
   `researcher`; administrators change roles in the admin screen and cannot remove the last
   administrator. The provider therefore needs no action, rule or custom claim, which keeps the
   owner's checklist to three values (ADR-0087).
3. **The dev stack and CI log in through a local issuer**: a Dex container (static users
   `admin@floatchat.local` and `researcher@floatchat.local`, PKCE public client
   `floatchat-web` with `web.allowedOrigins` for the two dev origins and `skipApprovalScreen`,
   password grant enabled for scripts and Playwright helpers, a compose healthcheck so `--wait`
   covers it). The API reaches it as `http://dex:5556/dex` while tokens say
   `http://localhost:5556/dex`, so the validator takes `OIDC_URL_REWRITE=from=>to`, a prefix
   pair applied to every URL taken from the discovery document (JWKS, userinfo) and a no-op
   when the issuer is the owner's provider. The first W1 action proves with the pinned Dex
   image and one password-grant call that its access token is a JWT; if it is opaque, dev
   validates the ID token instead, decided on that evidence. Unit tests
   never touch the network: they sign tokens with a key generated in the test and inject a
   JWKS. The real provider replaces Dex by setting the three `OIDC_*` values (ADR-0087).
4. **Every `/v1` route requires a token except** `health/*`, `auth/config`, and the signed
   artefact download (its bearer is the signed token, PRD §16.2). The `X-FloatChat-Client`
   header goes away: conversations, jobs and forecast runs are scoped to `account_id`; rows
   from before the migration keep their `client_id` and are no longer listed (ADR-0088).
5. **Quotas** (PRD §15.3 subset, ADR-0088). Per-role defaults in settings with per-account
   overrides (`app.account.quota_overrides`):
   - requests per minute by route class (`interactive` 120/600, `chat` 20/60, `jobs` 10/60 for
     researcher/administrator), a Redis sliding window keyed by account and class with an
     in-process token bucket when Redis is unavailable; unauthenticated public routes are
     limited per client address (60/min);
   - concurrent active jobs (3/10), checked and reserved in the job-creation transaction;
   - LLM tokens per UTC day (200 000 / 1 000 000) from the `app.llm_call` ledger, which gains an
     `account_id`; the global caps stay;
   - maximum date range and area per role for interactive queries and chat plans (the current
     `QueryLimits` values are the researcher defaults; area is a new bounding-box cap in square
     degrees sized from the largest named region).
   Rate, concurrency and token-day rejections are **429 `quota_exceeded` with `Retry-After`**
   (seconds until the window frees, the oldest active job's expected end, or UTC midnight).
   Date-range and area rejections keep today's envelope, **422 `plan_invalid`** with the
   detail code `unbounded_request`, without `Retry-After`: waiting does not make such a
   request valid, and RFC 6585 reserves 429 for request rates. The gate report flags this
   reading of the prompt's "return 429 with Retry-After". Per-address limits read the client
   address behind `TRUSTED_PROXY_HOPS` proxies (0 locally; Caddy and Cloudflare in Stage 8).
6. **Security** (PRD §16, §20.6, ADR-0089): a request-body cap middleware (the existing 413
   `payload_too_large`, 256 KiB default, the query route keeps its 64 KiB), CORS from an explicit
   origin list (empty means same-origin only), and `tests/stage7/security/` covering SQL
   injection, prompt injection, object-key traversal, broken object-level authorisation, role
   escalation, oversized requests, replay of idempotency keys, malicious chart and Markdown
   payloads and SSRF through the upstream adapter. CI gains `pip-audit` over
   `uv export --frozen --no-dev --no-emit-workspace` and `pnpm audit` for production JavaScript
   (both in `security.yml`), and Trivy scans of the API and web images (fail on fixed CRITICAL
   and HIGH) with CycloneDX SBOMs uploaded as artefacts in `ci.yml`'s docker job, where the
   images are already built; `make sbom` produces them locally. Containers are already non-root; a test asserts it.
7. **Observability** (PRD §18, ADR-0090): the OpenTelemetry SDK in the API and every worker,
   OTLP over HTTP; traces to a Jaeger all-in-one container and metrics to a Prometheus 3
   container's OTLP receiver, both small (256 MiB limits, Jaeger with `--memory.max-traces`,
   Prometheus promoting `service.name` to a label; instruments carry units so the OTLP
   translation does not double suffixes) and part of the dev stack; no collector. The full
   stack with Dex, Jaeger and Prometheus is run once early in W5 and its `free -m` recorded,
   so `--lean` is sized from evidence. Trace context crosses the PostgreSQL queue through a `trace_context` column on
   `app.job` and `app.ingestion_run`, so one chat request that creates a job is one trace from
   the API through the jobs worker and the Stage 1 workers to MinIO. Log records carry
   `trace_id`. Metrics: the §18.1/§18.2 subset listed in §4 below. Four Prometheus alert rules:
   no completed daily ingestion for 26 h, queue oldest age above 10 min, job failure rate
   above 25 % over 15 min with at least 4 jobs, LLM structured-output failure rate above 20 %
   over 15 min. `TELEMETRY_ENABLED=false` turns the exporters off; tests never export.
8. **Admin screens** (ADR-0091): `/admin/usage` (accounts, roles, 7- and 30-day requests,
   chat messages, LLM tokens, jobs, 429 counts; role and quota-override editing) and
   `/admin/ingestion` (runs with status, timing, chunk and profile counts, quarantines, the
   run's events). Served by `/v1/admin/*` behind the `administrator` role.

## 1. Inputs

Stage 2-6 APIs and their error envelope (`QueryError`, correlation ids); the `client_id`
scoping of chat (`ChatRuntime`), jobs (`JobsRuntime`) and forecasts; the job store's
admission transaction; `LlmSettings.daily_token_cap` and `app.llm_call`; Stage 1's
`app.ingestion_run`, `ingestion_chunk` and `ingestion_event`; the dev stack and
`scripts/dev.py`; the CI workflows `ci.yml` and `security.yml`; the web `Layout`, routes and
clients (`chat/client.ts`, `jobs/client.ts`, `api/client.ts`).

## 2. Decisions (full text in DECISIONS.md)

- ADR-0087: provider, token validation, accounts and roles, the local issuer.
- ADR-0088: account scoping, quota dimensions, status codes, Redis window and fallback.
- ADR-0089: security controls, test suite, scanning and SBOM tooling.
- ADR-0090: OpenTelemetry, Jaeger and Prometheus, queue propagation, metrics and alerts.
- ADR-0091: admin API and screens, usage accounting.

## 3. Schema (migration `0021_accounts_quotas`)

- `app.account(id uuid pk, issuer text, subject text, email text, email_verified boolean,
  display_name text, role text check in ('researcher','administrator'), quota_overrides jsonb,
  created_at, last_seen_at, profile_refreshed_at, disabled_at)`, unique `(issuer, subject)`,
  index on lower(email).
- `app.usage_daily(account_id, day, route_class, requests, rejected, llm_tokens, jobs_created)`
  primary key `(account_id, day, route_class)`, written by a batched in-process aggregator
  every 10 s and on shutdown.
- `account_id uuid null references app.account` on `app.chat_conversation`, `app.job`,
  `app.forecast_run` and `app.llm_call`, with indexes; `client_id` columns stay nullable.
- `trace_context text` on `app.job` and `app.ingestion_run`.
- `app.audit_event(id, created_at, actor_account_id, target_account_id, action, before jsonb,
  after jsonb)` for role, disabled-flag and quota-override changes.
- Grants: the app role reads and writes the new tables; the query role sees none of them;
  the ingest role reads `ingestion_run.trace_context`.

## 4. Work packages

- **W1 auth core** (`floatchat_core/auth/`): `OidcValidator` (discovery, JWKS cache,
  `PyJWT` verification), `Principal`, `AccountStore`, provisioning with `userinfo`,
  bootstrap administrators; FastAPI dependency `current_principal` and `require_role`;
  `GET /v1/auth/config`, `GET /v1/auth/me`. Tests with generated keys. Existing tests:
  `create_app` takes an injected validator, a shared fixture mints a bearer for a test
  principal (and a second one for authorisation tests), and every API test module of Stages
  2-6 sends it; `scripts/export_openapi.py --check` and the web `schema.d.ts` are regenerated
  for the new security scheme and routes (CI diffs both).
- **W2 scoping**: `account_id` through chat, jobs and forecasts; the header removed from the
  API, the web and the scripts; `scripts/dev_token.py` (Dex password grant) and
  `FLOATCHAT_API_TOKEN` for `eval.nl.harness`, `stage5_report.py`, the forecast harness and
  the integration probe.
- **W3 quotas** (`floatchat_core/quota/`): policy resolution (role defaults, overrides),
  `RateLimiter` (Redis `ZADD`/`ZREMRANGEBYSCORE` window in one Lua script; fallback bucket),
  concurrency reservation in `JobStore.create`, token-day check in the chat pipeline, the
  area cap in plan validation, 429 and 422 envelopes, usage aggregator.
- **W4 security**: body-cap and CORS middleware, the test suite, `pip-audit`, `pnpm audit`,
  Trivy and SBOM jobs in `security.yml`, `make sbom`, non-root assertion.
- **W5 observability** (`floatchat_core/telemetry/`): SDK setup for API and workers,
  instrumentations (FastAPI, psycopg, redis, httpx, botocore), span attributes for plan hash,
  route, job id and run id, queue propagation, metrics instruments, Jaeger and Prometheus
  services with pinned digests, alert rules, `docs/observability.md`.
- **W6 web**: auth provider, login page, the code exchange handled at the origin (the
  return address is the bare origin, so the provider needs no path entries), route guard, user menu with sign-out,
  role-aware navigation, bearer on every client, 401 handling (re-login), 429 handling
  (message with the wait), admin pages, Playwright login helper through Dex, tests.
- **W7 admin API**: `/v1/admin/accounts` (list, patch role and overrides), `/v1/admin/usage`,
  `/v1/admin/ingestion/runs` and `/runs/{id}`.
- **W8 gate**: `docs/stage7-gate.md`, README section, `scripts/stage7_report.py` (security
  suite summary, scan results, a trace id found in Jaeger, 429 behaviour measured) writing
  `reports/stage7_*.md`.

Order: W1 → W2 → W3 → W5 → W6 → W7 → W4 (tests last so they run against the finished
surface; the CI scanning jobs land early) → W8.

## 5. Metrics (OTel instruments, exported to Prometheus)

`floatchat_http_requests_total{route_class,status}`, `floatchat_http_request_seconds`
(histogram), `floatchat_quota_rejections_total{dimension}`, `floatchat_db_pool_in_use`,
`floatchat_queue_depth{queue}`, `floatchat_queue_oldest_age_seconds{queue}`,
`floatchat_jobs_finished_total{kind,status}`, `floatchat_job_seconds{kind}`,
`floatchat_llm_calls_total{provider,model,status}`, `floatchat_llm_tokens_total{direction}`,
`floatchat_llm_structured_failures_total`, `floatchat_sse_connections`,
`floatchat_ingestion_last_success_timestamp_seconds`, `floatchat_ingestion_profiles_total`,
`floatchat_ingestion_quarantined_slots_total`, `floatchat_query_route_total{route}` (hot,
PostgreSQL, historical, miss), `floatchat_exports_total{status}`,
`floatchat_plan_validation_failures_total`.

## 6. Acceptance (gate)

- Owner: log in (Dex locally, Auth0 once configured), call `/v1/catalog/parameters` without a
  token and see 401, open Jaeger at `http://localhost:16686`, find one chat request as a single
  trace from the API to the worker and MinIO.
- `tests/stage7/security` green in CI; `pip-audit`, `pnpm audit` and Trivy green or with
  recorded, dated allowlist entries; SBOM artefacts present.
- 429 with `Retry-After` reproduced by `scripts/stage7_report.py` and recorded under `reports/`.

## 7. Out of scope and deferred

`power_researcher`, `data_curator` and `service` roles (PRD §29.10); upstream fetch budget,
rows/bytes scanned, export storage quotas, forecast training frequency (§15.3); Alertmanager
notification routes, dashboards and runbooks (Stage 8); cookie/BFF session mode; the Stage 6
open decisions (interval coverage in selection, Laccadive Sea salinity rules) remain the
owner's and are untouched here.

## 8. Needs from Aayush

- The three `OIDC_*` values and the bootstrap administrator email
  ([stage7-oidc-setup.md](stage7-oidc-setup.md)). Everything else proceeds without them.
