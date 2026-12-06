"""The admin routes (ADR-0091): role gate, account edits with the last-administrator guard,
usage and ingestion runs over memory stores."""

import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from floatchat_api.main import create_app
from floatchat_api.quota_api import QuotaRuntime
from floatchat_core.admin import IngestionRunSummary, MemoryAdminStore
from floatchat_core.auth import MemoryAccountStore
from floatchat_core.auth.testing import FakeIssuer
from floatchat_core.quota import (
    MemoryUsageSink,
    MemoryWindowStore,
    QuotaSettings,
    RateLimiter,
    UsageAggregator,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "stage2"))
from test_api import FakeService  # noqa: E402

NOW = datetime(2026, 10, 17, 12, tzinfo=UTC)


@pytest.fixture
def world():
    issuer = FakeIssuer()
    accounts = MemoryAccountStore()
    sink = MemoryUsageSink()
    admin_store = MemoryAdminStore(sink)
    quotas = QuotaRuntime(
        QuotaSettings(),
        RateLimiter(MemoryWindowStore()),
        UsageAggregator(sink, flush_seconds=0, clock=lambda: NOW),
    )
    app = create_app(
        query_service=FakeService(),
        authenticator=issuer.authenticator(accounts),
        quota_runtime=quotas,
        admin_store=admin_store,
        admin_clock=lambda: NOW,
    )
    client = TestClient(app, raise_server_exceptions=False)
    # Provision the two accounts and some usage.
    client.get("/v1/auth/me", headers=issuer.headers("admin"))
    for _ in range(3):
        client.get("/v1/catalog/parameters", headers=issuer.headers("alice", email="a@x.org"))
    quotas.usage().flush()
    admin_store.runs.append(
        IngestionRunSummary(
            id="11111111-1111-4111-8111-111111111111",
            environment_id="22222222-2222-4222-8222-222222222222",
            mode="normal",
            state="complete",
            scheduled=False,
            requested_start=NOW - timedelta(days=30),
            requested_end=NOW,
            created_at=NOW - timedelta(hours=2),
            deadline=NOW + timedelta(hours=4),
            closed=True,
            termination_reason=None,
            accepted_profiles=120,
            accepted_levels=24000,
            http_attempts=14,
            chunk_counts={"published": 10},
            job_id="33333333-3333-4333-8333-333333333333",
            trace_context="00-0af7651916cd43dd8448eb211c80319c-b7ad6b7169203331-01",
        )
    )
    return issuer, accounts, client


def test_researchers_are_refused_everywhere_in_admin(world) -> None:
    issuer, _, client = world
    headers = issuer.headers("alice")
    for path in ["/v1/admin/accounts", "/v1/admin/usage", "/v1/admin/ingestion/runs"]:
        response = client.get(path, headers=headers)
        assert response.status_code == 403, path
        assert response.json()["error"]["code"] == "forbidden"
    assert client.get("/v1/admin/accounts").status_code == 401


def test_accounts_list_carries_usage_policy_and_defaults(world) -> None:
    issuer, _, client = world
    body = client.get("/v1/admin/accounts", headers=issuer.headers("admin")).json()
    assert body["roles"] == ["researcher", "administrator"]
    assert body["defaults"]["researcher"]["concurrent_jobs"] == 3
    alice = next(a for a in body["accounts"] if a["subject"] == "alice")
    assert alice["role"] == "researcher" and alice["email"] == "a@x.org"
    assert alice["usage_7d"]["requests"] == 3 and alice["usage_30d"]["requests"] == 3
    assert alice["policy"]["interactive_per_minute"] == 120
    found = client.get("/v1/admin/accounts?search=a@x", headers=issuer.headers("admin")).json()
    assert [a["subject"] for a in found["accounts"]] == ["alice"]


def test_role_and_override_changes_take_effect_and_are_audited(world) -> None:
    issuer, accounts, client = world
    admin = issuer.headers("admin")
    alice_id = next(
        a["id"]
        for a in client.get("/v1/admin/accounts", headers=admin).json()["accounts"]
        if a["subject"] == "alice"
    )
    patched = client.patch(
        f"/v1/admin/accounts/{alice_id}",
        json={"role": "administrator", "quota_overrides": {"concurrent_jobs": 7}},
        headers=admin,
    )
    assert patched.status_code == 200, patched.text
    assert patched.json()["role"] == "administrator"
    assert patched.json()["policy"]["concurrent_jobs"] == 7
    # The cached principal was dropped: alice is an administrator on her next request.
    assert client.get("/v1/admin/usage", headers=issuer.headers("alice")).status_code == 200
    assert accounts.audit[-1]["after"] == {
        "role": "administrator",
        "disabled": False,
        "quota_overrides": {"concurrent_jobs": 7},
    }
    bad = client.patch(f"/v1/admin/accounts/{alice_id}", json={"role": "god"}, headers=admin)
    assert bad.status_code == 400
    bad = client.patch(
        f"/v1/admin/accounts/{alice_id}", json={"quota_overrides": {"nope": 1}}, headers=admin
    )
    assert (
        bad.status_code == 400 and bad.json()["error"]["details"][0]["field"] == "quota_overrides"
    )
    missing = client.patch(
        "/v1/admin/accounts/00000000-0000-4000-8000-000000000000",
        json={"disabled": True},
        headers=admin,
    )
    assert missing.status_code == 404


def test_the_last_administrator_cannot_be_demoted_or_disabled(world) -> None:
    issuer, _, client = world
    admin = issuer.headers("admin")
    me = client.get("/v1/auth/me", headers=admin).json()["account_id"]
    for body in [{"role": "researcher"}, {"disabled": True}]:
        response = client.patch(f"/v1/admin/accounts/{me}", json=body, headers=admin)
        assert response.status_code == 403
        assert "last administrator" in response.json()["error"]["message"]


def test_disabling_an_account_locks_it_out(world) -> None:
    issuer, _, client = world
    admin = issuer.headers("admin")
    alice_id = next(
        a["id"]
        for a in client.get("/v1/admin/accounts", headers=admin).json()["accounts"]
        if a["subject"] == "alice"
    )
    assert (
        client.patch(
            f"/v1/admin/accounts/{alice_id}", json={"disabled": True}, headers=admin
        ).status_code
        == 200
    )
    refused = client.get("/v1/catalog/parameters", headers=issuer.headers("alice"))
    assert refused.status_code == 403 and refused.json()["error"]["code"] == "account_disabled"


def test_usage_and_ingestion_runs(world) -> None:
    issuer, _, client = world
    admin = issuer.headers("admin")
    usage = client.get("/v1/admin/usage?days=7", headers=admin).json()
    assert usage["days"] == 7 and usage["totals"]["requests"] >= 4
    assert {row["route_class"] for row in usage["series"]} >= {"interactive"}
    runs = client.get("/v1/admin/ingestion/runs", headers=admin).json()["runs"]
    assert runs[0]["state"] == "complete" and runs[0]["accepted_profiles"] == 120
    assert runs[0]["trace_id"] == "0af7651916cd43dd8448eb211c80319c"
    detail = client.get(f"/v1/admin/ingestion/runs/{runs[0]['id']}", headers=admin).json()
    assert detail["run"]["id"] == runs[0]["id"] and detail["chunks"] == []
    assert client.get("/v1/admin/ingestion/runs/nope", headers=admin).status_code == 404
