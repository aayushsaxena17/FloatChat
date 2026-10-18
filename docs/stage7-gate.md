# Stage 7 gate report - authentication, quotas, security and observability

- Stage 7 - **complete** in software and tests; the owner's Auth0 tenant still needs the API
  registration (see "Needs from Aayush") before a real-provider login succeeds. The local
  issuer path is verified end to end in the browser.
- Branch `codex/stage-7` from `main` (f8e65f5); one pull request into `main`. Plan:
  [docs/stage7-plan.md](stage7-plan.md); decisions ADR-0087 to ADR-0091 with the 2026-10-17
  amendments; the owner's provider checklist [docs/stage7-oidc-setup.md](stage7-oidc-setup.md).

## What was built

- **Identity** (ADR-0087). `packages/core/src/floatchat_core/auth/`: `settings.py` (the three
  `OIDC_*` values, `OIDC_URL_REWRITE`, `AUTH_BOOTSTRAP_ADMIN_EMAILS`), `tokens.py`
  (`OidcValidator`: discovery and JWKS caching, refresh on an unknown `kid` at most once a
  minute, RS256/ES256, issuer, audience, expiry, subject; 401 `unauthenticated`, 503
  `auth_unavailable`), `accounts.py` (`app.account` keyed by issuer and subject, audited
  updates), `service.py` (`Authenticator`: provisioning from `userinfo`, the bootstrap
  administrators, disabled accounts, a 30 s principal cache), `testing.py` (`FakeIssuer`
  for tests, no network). `apps/api/src/floatchat_api/auth_api.py`: the bearer middleware,
  `GET /v1/auth/config`, `GET /v1/auth/me`, the OpenAPI security scheme. Migration
  `0021_accounts_quotas`: `app.account`, `app.audit_event`, `app.usage_daily`,
  `app.llm_call.account_id`, `trace_context` on jobs and ingestion runs. The dev stack's Dex
  issuer (`infra/dex/config.yaml`, pinned image, healthcheck) and `scripts/dev_token.py`.
- **Web** (`apps/web/src/auth/`): `AuthProvider` over `oidc-client-ts` (PKCE, the tab's
  `sessionStorage`, refresh-token rotation, the callback read before the index route
  navigates), `LoginPage`, `RequireAuth` and `RequireAdministrator`, `UserMenu`, bearer on
  every client, 401 handling, the Playwright sign-in helper (`e2e/auth.ts`) used by every spec.
- **Quotas** (ADR-0088). `packages/core/src/floatchat_core/quota/`: `policy.py` (role defaults
  from `QUOTA_*`, validated per-account overrides), `limiter.py` (Redis sorted-set window in
  one Lua script, in-process fallback, `TRUSTED_PROXY_HOPS`), `usage.py` (batched daily
  counts). `apps/api/src/floatchat_api/quota_api.py`: route classes, 429 `quota_exceeded`
  with `Retry-After` and `X-RateLimit-*`, usage accounting. Concurrency at job admission
  (`JobStore.create(max_active=)`), the per-account token day in the LLM router
  (`CallContext.token_cap`), `QueryLimits.area_deg2` and the bounding-box rule.
- **Security** (ADR-0089). `apps/api/src/floatchat_api/security_api.py` (body cap, CORS
  allow-list, response headers); `tests/stage7/security/` (injection, access, boundary,
  images); `.github/workflows/security.yml` `dependency-audit` (pip-audit, pnpm audit);
  `ci.yml` docker job (Trivy scans of both images, CycloneDX SBOM artefacts);
  `.trivyignore.yaml`; `scripts/security/sbom.sh` and `make sbom`.
- **Observability** (ADR-0090). `packages/core/src/floatchat_core/telemetry/` (providers,
  propagation, log correlation, the instruments); spans and metrics in the API middleware, the
  job runner, the ingestion tickets, the LLM router and the query service; Jaeger and
  Prometheus in the `observability` compose profile (`--lean` leaves them out);
  `infra/observability/prometheus.yml` and `alerts.yml`; `docs/observability.md`.
- **Admin** (ADR-0091). `packages/core/src/floatchat_core/admin/store.py`,
  `apps/api/src/floatchat_api/admin_api.py` (`/v1/admin/accounts`, `PATCH .../{id}`,
  `/v1/admin/usage`, `/v1/admin/ingestion/runs[/{id}]`); web `apps/web/src/admin/`
  (`/admin/usage`, `/admin/ingestion`).
- OpenAPI 0.6.0 and the regenerated TypeScript schema; `README.md` Stage 7 section.

## How to run and see it

```bash
python3 -m scripts.dev dev             # stack with Dex, Jaeger and Prometheus
open http://127.0.0.1:5173             # Sign in: admin@floatchat.local / floatchat-admin
curl -i http://127.0.0.1:8000/v1/catalog/parameters        # 401 without a token
uv run python scripts/dev_token.py     # a researcher token for scripts
open http://localhost:16686            # Jaeger: service floatchat-api, POST /v1/chat/messages
uv run python scripts/stage7_report.py # the evidence below
```

With the owner's provider values in the configuration env the same stack logs in through
Auth0; the Dex container keeps running unused.

## Tests and CI

- Python: 2090 passed, 1 skipped (offline suite, `tests/test_refetch.py` left out as the known
  intermittent on this host; `tests/test_security.py` runs in the security workflow).
  Stage 7 adds `tests/stage7/` (auth, quotas, telemetry, admin) and
  `tests/stage7/security/` (38 tests). Ruff, format and mypy strict clean.
- Web: 93 vitest tests, lint, typecheck, format and production build clean.
- CI: the `python` job runs the security suite as its own step; `security.yml` gains
  `dependency-audit`; the `docker` job scans both images and uploads the SBOMs.
- Browser: `e2e/scaffold.spec.ts` (sign in through Dex, 401 without a token) passed against
  the running stack with the API pointed at Dex; the other specs sign in the same way and run
  in the integration job.

## Measured results

From [reports/stage7_2026-10-18.md](../reports/stage7_2026-10-18.md):

- An API call without a token: HTTP 401 `unauthenticated` with
  `WWW-Authenticate: Bearer realm="floatchat", error="invalid_token"`; with a token from the
  issuer: HTTP 200, role `researcher`.
- Security suite: 38 passed, 0 failed.
- Rate limit: 119 requests to `GET /v1/auth/me` in 3.5 s; 118 answered 200 and the first 429
  came after 118 requests (the script's own earlier calls count towards the 120 per minute)
  with `Retry-After: 21`, `X-RateLimit-Limit: 120`, code `quota_exceeded`.
- One chat request as one trace: `POST /v1/chat/messages` answered 200 (an answer); Jaeger
  trace `fcd10fa2b412721d98625e9e1c081b79`, 42 spans in `floatchat-api` (the HTTP span, the
  PostgreSQL statements, the Redis window script, the model call).
- One export request across services: job `3c9b2762-e110-4fc6-a3a7-5a94485b8174` completed;
  Jaeger trace `dcc1a071c48b8a89cb1c27cec43568b7` crosses `floatchat-api` and
  `floatchat-jobs` (`POST /v1/exports`, `job.process`, the statements, `S3.PutObject`).
- Prometheus holds 15 `floatchat_*` series and the four alert rules (`IngestionStale`,
  `QueueAgeHigh`, `JobFailureSpike`, `LlmStructuredOutputFailures`).
- Browser: the Dex sign-in and the 401 check (`e2e/scaffold.spec.ts`) passed against the
  rebuilt stack on 2026-10-18.
- Memory with Dex, Jaeger and Prometheus running beside the stack and the suites: about
  1.1 GB available of 3.7 GB; `--lean` leaves the two observability containers out.

## Deviations from the PRD and the build prompt

- Date-range and area quotas answer 422 `plan_invalid` (detail `unbounded_request`), not 429:
  waiting does not make such a request valid, and RFC 6585 defines 429 for request rates
  (ADR-0088). Rate, concurrency and token-day limits answer 429 with `Retry-After`.
- Roles live in FloatChat's database rather than in provider claims (ADR-0087): the provider
  needs no action or custom claim, and §15.2 puts role management in FloatChat.
- The `client_id` columns of Stages 4-6 now hold the account id instead of new columns
  (ADR-0088 amendment); rows from before the migration are no longer listed.
- `power_researcher`, `data_curator` and `service` roles, the remaining §15.3 quota
  dimensions, Alertmanager routing and a cookie/BFF session mode stay out (plan §7).

## Known issues and risks

- The rate limiter falls back to a per-process window when Redis is unreachable (a cost
  control, not an authorisation control); the fallback count is a metric.
- The usage aggregator flushes every 10 s; a crash loses at most that window.
- Dex has no `end_session_endpoint`: sign-out in the dev stack clears the tab's session only.
- The body cap buffers chunked bodies up to 256 KiB per request.
- Jaeger's in-memory store is for development; Stage 8 decides retention.

## Needs from Aayush

- Auth0: register the API (Applications → APIs → Create API, identifier
  `https://api.floatchat.app`, RS256). The tenant currently answers
  "Client ... is not authorized to access resource server https://api.floatchat.app", so the
  login redirect bounces back with that error (shown on the login page). Everything else in
  the tenant checks out: discovery, JWKS, callback URLs.
- Gate check once that is done: sign in with your account, confirm the admin links appear
  (your email is the bootstrap administrator), call the API without a token (401), and find
  one chat request in Jaeger.

## Proposed plan for Stage 8

Deployment, release and write-up per the build prompt: `infra/` production Compose with
Caddy, the VM bootstrap, staging and production, GHCR images and promotion by tag, Cloudflare
Pages and R2 with lifecycle rules, nightly backups with a weekly restore test, runbooks,
the README with screenshots, the technical report and the demo script. Needs the VM, the
domain and the Cloudflare credentials.
