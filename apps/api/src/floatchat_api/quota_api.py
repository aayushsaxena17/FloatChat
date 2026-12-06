"""Quotas at the HTTP boundary (ADR-0088).

After authentication, every request is classified (``interactive``, ``chat``, ``jobs``,
``admin``; unauthenticated public routes count per client address), checked against the
caller's requests-per-minute allowance and counted for the usage screen. A rejection is
429 ``quota_exceeded`` with ``Retry-After`` and the rate-limit headers. Routes read the resolved
policy with :func:`policy_for` for the date-range, area, concurrency and token-day quotas.
"""

import logging
import time
from collections.abc import Callable
from threading import RLock
from typing import Any

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from floatchat_core.auth import Principal
from floatchat_core.chat.store import app_engine_from_url
from floatchat_core.config import Settings
from floatchat_core.query.errors import QueryError
from floatchat_core.quota import (
    MemoryUsageSink,
    PostgresUsageSink,
    QuotaPolicy,
    QuotaSettings,
    RateLimiter,
    RedisWindowStore,
    UsageAggregator,
    UsageSink,
    Verdict,
    resolve_policy,
)
from floatchat_core.telemetry import meters

from floatchat_api.auth_api import is_public
from floatchat_api.correlation import CORRELATION_HEADER, correlation_id

log = logging.getLogger("floatchat.quota")

CREATE_ROUTES = frozenset({"/v1/exports", "/v1/forecasts"})


def route_class(method: str, path: str) -> str:
    if path.startswith("/v1/admin"):
        return "admin"
    if method == "POST" and path == "/v1/chat/messages":
        return "chat"
    if method == "POST" and path in CREATE_ROUTES:
        return "jobs"
    return "interactive"


def client_address(request: Request, trusted_hops: int) -> str:
    peer = request.client.host if request.client else "unknown"
    if trusted_hops <= 0:
        return peer
    forwarded = [
        p.strip() for p in request.headers.get("x-forwarded-for", "").split(",") if p.strip()
    ]
    if len(forwarded) >= trusted_hops:
        return forwarded[-trusted_hops]
    return peer


class QuotaRuntime:
    """Settings, limiter and usage sink built on first use; injectable for tests."""

    def __init__(
        self,
        settings: QuotaSettings | None = None,
        limiter: RateLimiter | None = None,
        usage: UsageAggregator | None = None,
        *,
        settings_factory: Callable[[], QuotaSettings] = QuotaSettings,
        database_settings_factory: Callable[[], Settings] = Settings,
        redis_factory: Callable[[str], Any] | None = None,
    ) -> None:
        self._settings = settings
        self._limiter = limiter
        self._usage = usage
        self._settings_factory = settings_factory
        self._database_settings_factory = database_settings_factory
        self._redis_factory = redis_factory
        self._lock = RLock()

    def settings(self) -> QuotaSettings:
        with self._lock:
            if self._settings is None:
                self._settings = self._settings_factory()
            return self._settings

    def limiter(self) -> RateLimiter:
        with self._lock:
            if self._limiter is None:
                store = None
                try:
                    url = self._database_settings_factory().redis_url.get_secret_value()
                    client = (self._redis_factory or _redis_client)(url)
                    store = RedisWindowStore(client)
                except Exception as error:
                    log.warning("rate limiter without Redis: %s", type(error).__name__)
                self._limiter = RateLimiter(store)
            return self._limiter

    def usage(self) -> UsageAggregator:
        with self._lock:
            if self._usage is None:
                sink: UsageSink
                try:
                    settings = self._database_settings_factory()
                    sink = PostgresUsageSink(
                        app_engine_from_url(settings.database_url.get_secret_value())
                    )
                except Exception as error:
                    log.warning("usage accounting in memory only: %s", type(error).__name__)
                    sink = MemoryUsageSink()
                self._usage = UsageAggregator(
                    sink, flush_seconds=self.settings().usage_flush_seconds
                )
            return self._usage

    def policy(self, principal: Principal) -> QuotaPolicy:
        try:
            return resolve_policy(self.settings(), principal.role, dict(principal.quota_overrides))
        except ValueError:
            # A malformed override never locks an account out; the role defaults apply.
            return resolve_policy(self.settings(), principal.role)


def _redis_client(url: str) -> Any:
    from redis import Redis

    return Redis.from_url(url, socket_connect_timeout=0.5, socket_timeout=0.5)


def policy_for(request: Request, runtime: QuotaRuntime | None = None) -> QuotaPolicy:
    value = getattr(request.state, "quota_policy", None)
    if isinstance(value, QuotaPolicy):
        return value
    principal = getattr(request.state, "principal", None)
    if runtime is not None and isinstance(principal, Principal):
        return runtime.policy(principal)
    return resolve_policy(QuotaSettings(), "researcher")


def rate_limit_headers(verdict: Verdict) -> dict[str, str]:
    headers = {
        "X-RateLimit-Limit": str(verdict.limit),
        "X-RateLimit-Remaining": str(verdict.remaining),
    }
    if not verdict.allowed:
        headers["Retry-After"] = str(max(1, verdict.retry_after))
    return headers


def install_quotas(app: FastAPI, runtime: QuotaRuntime) -> None:
    @app.middleware("http")
    async def enforce(request: Request, call_next: Any) -> Response:
        path = request.url.path
        if request.method == "OPTIONS" or not path.startswith("/v1/"):
            return await call_next(request)  # type: ignore[no-any-return]
        principal = getattr(request.state, "principal", None)
        settings = runtime.settings()
        if isinstance(principal, Principal):
            policy = runtime.policy(principal)
            request.state.quota_policy = policy
            kind = route_class(request.method, path)
            key = f"rl:{principal.account_id}:{kind}"
            limit = policy.per_minute(kind)
            account: str | None = principal.account_id
        elif is_public(path):
            kind = "public"
            key = f"rl:ip:{client_address(request, settings.trusted_proxy_hops)}"
            limit = settings.public_per_minute
            account = None
        else:
            return await call_next(request)  # type: ignore[no-any-return]
        verdict = runtime.limiter().check(key, limit, settings.window_seconds)
        headers = rate_limit_headers(verdict)
        if not verdict.allowed:
            meters.quota_rejection("requests_per_minute")
            meters.http_request(kind, 429, 0.0)
            if account is not None:
                runtime.usage().count(account, kind, requests=1, rejected=1)
            identifier = getattr(request.state, "correlation_id", None) or correlation_id(request)
            error = QueryError(
                "quota_exceeded",
                message=f"You have made more than {limit} {kind} requests in a minute. "
                f"Try again in {headers['Retry-After']} seconds.",
            )
            return JSONResponse(
                error.as_dict(identifier),
                status_code=error.status,
                headers={CORRELATION_HEADER: identifier, **headers},
            )
        started = time.monotonic()
        response: Response = await call_next(request)
        meters.http_request(kind, response.status_code, time.monotonic() - started)
        if response.status_code == 429:
            meters.quota_rejection("route")
        if account is not None:
            rejected = 1 if response.status_code == 429 else 0
            runtime.usage().count(account, kind, requests=1, rejected=rejected)
        for name, value in headers.items():
            response.headers.setdefault(name, value)
        return response
