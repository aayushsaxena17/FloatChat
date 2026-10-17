"""Quota policy, the sliding window, usage accounting and the 429 boundary (ADR-0088)."""

import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from floatchat_api.jobs_api import JobsRuntime
from floatchat_api.main import create_app
from floatchat_api.quota_api import QuotaRuntime, route_class
from floatchat_core.auth.testing import FakeIssuer
from floatchat_core.jobs.model import JobLimits
from floatchat_core.jobs.store import MemoryJobStore
from floatchat_core.llm.ledger import CallRecord, MemoryLedger
from floatchat_core.llm.policy import CallContext, seconds_to_midnight
from floatchat_core.query.errors import QueryError
from floatchat_core.query.limits import QueryLimits
from floatchat_core.query.plan import validate_plan
from floatchat_core.quota import (
    MemoryUsageSink,
    MemoryWindowStore,
    QuotaSettings,
    RateLimiter,
    UsageAggregator,
    resolve_policy,
    validate_overrides,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "stage2"))
from test_api import FakeService  # noqa: E402

NOW = datetime(2026, 10, 17, 12, tzinfo=UTC)
EXPORT: dict[str, Any] = {
    "time_range": {"start": "2015-04-01T00:00:00Z", "end": "2025-04-01T00:00:00Z"},
    "geography": {"kind": "named_region", "value": "Arabian Sea"},
    "depth_dbar": {"min": 0, "max": 2000},
    "format": "parquet",
}


# -- policy -----------------------------------------------------------------------------------


def test_role_defaults_and_overrides() -> None:
    settings = QuotaSettings()
    researcher = resolve_policy(settings, "researcher")
    administrator = resolve_policy(settings, "administrator")
    assert researcher.interactive_per_minute == 120 and administrator.interactive_per_minute == 600
    assert researcher.concurrent_jobs == 3 and researcher.llm_tokens_per_day == 200_000
    pinned = resolve_policy(settings, "researcher", {"concurrent_jobs": 8, "area_deg2": 9000})
    assert pinned.concurrent_jobs == 8 and pinned.area_deg2 == 9000.0
    assert pinned.chat_per_minute == researcher.chat_per_minute


@pytest.mark.parametrize(
    "overrides",
    [{"nope": 1}, {"concurrent_jobs": "3"}, {"concurrent_jobs": -1}, {"area_deg2": 1e9}],
)
def test_bad_overrides_are_refused(overrides: dict) -> None:
    with pytest.raises(ValueError):
        validate_overrides(overrides)


def test_route_classes() -> None:
    assert route_class("POST", "/v1/chat/messages") == "chat"
    assert route_class("GET", "/v1/chat/conversations") == "interactive"
    assert route_class("POST", "/v1/exports") == "jobs"
    assert route_class("POST", "/v1/forecasts") == "jobs"
    assert route_class("GET", "/v1/admin/accounts") == "admin"
    assert route_class("GET", "/v1/profiles") == "interactive"


# -- the window -------------------------------------------------------------------------------


def test_sliding_window_allows_then_blocks_with_a_retry_after() -> None:
    clock = [1000.0]
    limiter = RateLimiter(MemoryWindowStore(), clock=lambda: clock[0])
    verdicts = [limiter.check("k", 3, 60) for _ in range(4)]
    assert [v.allowed for v in verdicts] == [True, True, True, False]
    assert [v.remaining for v in verdicts] == [2, 1, 0, 0]
    assert verdicts[-1].retry_after == 60
    clock[0] += 30
    assert limiter.check("k", 3, 60).retry_after == 30
    clock[0] += 31
    assert limiter.check("k", 3, 60).allowed


class BrokenStore:
    def hit(self, key: str, limit: int, window: float, now: float) -> tuple[bool, int, int]:
        raise ConnectionError("redis down")


def test_window_falls_back_to_the_process_when_the_store_fails() -> None:
    limiter = RateLimiter(BrokenStore(), clock=lambda: 5.0)
    first = limiter.check("k", 1, 60)
    second = limiter.check("k", 1, 60)
    assert first.allowed and first.fallback
    assert not second.allowed and limiter.fallbacks == 2


# -- usage ------------------------------------------------------------------------------------


def test_usage_counts_are_batched_per_account_day_and_class() -> None:
    sink = MemoryUsageSink()
    usage = UsageAggregator(sink, flush_seconds=0, clock=lambda: NOW)
    usage.count("a", "chat", requests=1)
    usage.count("a", "chat", requests=1, llm_tokens=120)
    usage.count("a", "jobs", requests=1, jobs_created=1)
    assert usage.flush() == 2
    assert sink.rows[("a", NOW.date(), "chat")] == {
        "requests": 2,
        "rejected": 0,
        "llm_tokens": 120,
        "jobs_created": 0,
    }
    assert usage.flush() == 0
    with pytest.raises(ValueError):
        usage.count("a", "chat", bogus=1)


# -- the shape quotas -----------------------------------------------------------------------------


def test_bounding_box_area_is_bounded_and_named_regions_are_not() -> None:
    plan = {
        "time_range": {"start": "2025-01-01T00:00:00Z", "end": "2025-02-01T00:00:00Z"},
        "geography": {"kind": "bbox", "south": -40, "north": 30, "west": 20, "east": 120},
        "variables": ["temperature"],
        "operation": {"kind": "profiles", "limit": 10},
    }
    with pytest.raises(QueryError) as failure:
        validate_plan(plan, QueryLimits())
    assert failure.value.code == "plan_invalid"
    assert [d.code for d in failure.value.details] == ["unbounded_request"]
    validate_plan(plan, QueryLimits(area_deg2=10_000))
    small = {**plan, "geography": {"kind": "bbox", "south": 0, "north": 10, "west": 60, "east": 70}}
    validate_plan(small, QueryLimits())


# -- the token-day quota -----------------------------------------------------------------------


def test_per_account_token_cap_answers_429_with_retry_after_to_midnight() -> None:
    from floatchat_core.llm.config import LlmSettings
    from floatchat_core.llm.offline import OfflineProvider
    from floatchat_core.llm.policy import ResilientProvider

    ledger = MemoryLedger()
    ledger.clock = lambda: NOW
    ledger.record(
        CallRecord(
            feature="plan",
            provider="offline",
            model="m",
            prompt_version="v",
            input_tokens=150,
            output_tokens=60,
            thinking_tokens=0,
            estimated_usd=0.0,
            pricing_version="test",
            priced_as_default=False,
            latency_ms=1,
            status="ok",
            account_id="acct-1",
        )
    )
    provider = ResilientProvider(
        OfflineProvider(), LlmSettings(provider="offline"), ledger, clock=lambda: NOW
    )
    provider._check_caps(CallContext(account_id="acct-2", token_cap=200))  # another account
    with pytest.raises(QueryError) as failure:
        provider._check_caps(CallContext(account_id="acct-1", token_cap=200))
    assert failure.value.code == "quota_exceeded"
    assert failure.value.headers["Retry-After"] == str(seconds_to_midnight(NOW)) == "43200"


# -- the boundary -------------------------------------------------------------------------------


@pytest.fixture
def issuer() -> FakeIssuer:
    return FakeIssuer()


class ValidatingService(FakeService):
    """The Stage 2 double plus the validator, so the per-role limits reach a plan."""

    def query(self, payload: Any, limits: Any = None) -> dict[str, Any]:
        validate_plan(payload, limits or QueryLimits())
        return super().query(payload, limits)


def make_client(issuer: FakeIssuer, settings: QuotaSettings, store: MemoryJobStore) -> TestClient:
    quotas = QuotaRuntime(
        settings,
        RateLimiter(MemoryWindowStore()),
        UsageAggregator(MemoryUsageSink(), flush_seconds=0),
    )
    runtime = JobsRuntime(store=store, limits=JobLimits(), signing_key="k" * 32)
    app = create_app(
        query_service=ValidatingService(),
        jobs_runtime=runtime,
        authenticator=issuer.authenticator(),
        quota_runtime=quotas,
    )
    return TestClient(app, raise_server_exceptions=False)


def test_requests_per_minute_are_enforced_per_account_with_headers(issuer: FakeIssuer) -> None:
    settings = QuotaSettings(researcher_interactive_per_minute=2)
    client = make_client(issuer, settings, MemoryJobStore(clock=lambda: NOW))
    alice, bob = issuer.headers("alice"), issuer.headers("bob")
    first = client.get("/v1/catalog/parameters", headers=alice)
    assert first.status_code == 200
    assert (
        first.headers["X-RateLimit-Limit"] == "2" and first.headers["X-RateLimit-Remaining"] == "1"
    )
    assert client.get("/v1/catalog/parameters", headers=alice).status_code == 200
    third = client.get("/v1/catalog/parameters", headers=alice)
    assert third.status_code == 429
    body = third.json()["error"]
    assert body["code"] == "quota_exceeded" and "Try again in" in body["message"]
    assert 1 <= int(third.headers["Retry-After"]) <= 60
    assert third.headers["X-RateLimit-Remaining"] == "0"
    assert third.headers["X-Correlation-ID"] == body["correlation_id"]
    # Another account and the administrator allowance are separate windows.
    assert client.get("/v1/catalog/parameters", headers=bob).status_code == 200
    assert client.get("/v1/catalog/parameters", headers=issuer.headers("admin")).status_code == 200


def test_public_routes_are_limited_per_address(issuer: FakeIssuer) -> None:
    client = make_client(issuer, QuotaSettings(public_per_minute=1), MemoryJobStore())
    assert client.get("/v1/auth/config").status_code == 200
    blocked = client.get("/v1/auth/config")
    assert blocked.status_code == 429 and blocked.headers["Retry-After"]
    # Health probes answer regardless? No: they share the public window by design, but an
    # unauthenticated protected route is still 401, never counted.
    assert client.get("/v1/catalog/parameters").status_code == 401


def test_concurrent_jobs_are_capped_per_account(issuer: FakeIssuer) -> None:
    store = MemoryJobStore(clock=lambda: NOW)
    client = make_client(issuer, QuotaSettings(researcher_concurrent_jobs=1), store)
    headers = issuer.headers("alice")
    assert client.post("/v1/exports", json=EXPORT, headers=headers).status_code == 202
    blocked = client.post("/v1/exports", json={**EXPORT, "format": "csv"}, headers=headers)
    assert blocked.status_code == 429
    assert blocked.json()["error"]["code"] == "quota_exceeded"
    assert blocked.headers["Retry-After"] == "60"
    # The same request attaches to the running job instead of counting as a new one.
    again = client.post("/v1/exports", json=EXPORT, headers=headers)
    assert again.status_code == 202 and again.json()["attached"] is True
    # The administrator allowance is larger.
    assert (
        client.post("/v1/exports", json=EXPORT, headers=issuer.headers("admin")).status_code == 202
    )


def test_date_range_and_area_quotas_keep_the_plan_invalid_envelope(issuer: FakeIssuer) -> None:
    client = make_client(issuer, QuotaSettings(researcher_area_deg2=50), MemoryJobStore())
    plan = {
        "time_range": {"start": "2025-01-01T00:00:00Z", "end": "2025-02-01T00:00:00Z"},
        "geography": {"kind": "bbox", "south": 0, "north": 10, "west": 60, "east": 70},
        "variables": ["temperature"],
        "operation": {"kind": "profiles", "limit": 10},
    }
    response = client.post("/v1/query", json=plan, headers=issuer.headers("alice"))
    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "plan_invalid" and error["details"][0]["code"] == "unbounded_request"
    assert "Retry-After" not in response.headers
    # The administrator's default box allowance is 10 000 square degrees.
    assert client.post("/v1/query", json=plan, headers=issuer.headers("admin")).status_code == 200
