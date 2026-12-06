"""Broken object-level authorisation, role escalation, traversal, replay and SSRF (PRD §20.6)."""

import pytest
from floatchat_core.ingestion.numeric import Rejection
from floatchat_core.ingestion.transport import validate_endpoint

EXPORT = {
    "time_range": {"start": "2015-04-01T00:00:00Z", "end": "2025-04-01T00:00:00Z"},
    "geography": {"kind": "named_region", "value": "Arabian Sea"},
    "depth_dbar": {"min": 0, "max": 2000},
    "format": "parquet",
}
FORECAST = {
    "variable": "temperature",
    "geography": {"kind": "named_region", "value": "Arabian Sea"},
    "depth_dbar": {"min": 0, "max": 100},
    "horizon": 3,
}


def test_another_account_cannot_see_or_change_my_resources(world) -> None:
    client, alice, bob = world.client, world.alice, world.bob
    job = client.post("/v1/exports", json=EXPORT, headers=alice).json()["job"]
    forecast = client.post("/v1/forecasts", json=FORECAST, headers=alice).json()
    chat = client.post("/v1/chat/messages", json={"text": "hello"}, headers=alice).json()
    conversation = chat["conversation_id"]
    # Reads answer 404, never 403: existence is not leaked.
    assert client.get(f"/v1/jobs/{job['id']}", headers=bob).status_code == 404
    assert client.get(f"/v1/jobs/{job['id']}/events", headers=bob).status_code == 404
    assert client.get(f"/v1/chat/conversations/{conversation}", headers=bob).status_code == 404
    assert client.get("/v1/jobs", headers=bob).json()["jobs"] == []
    assert client.get("/v1/forecasts", headers=bob).json()["forecasts"] == []
    assert client.get("/v1/chat/conversations", headers=bob).json()["conversations"] == []
    # Writes too: a cancel and a follow-up message in someone else's conversation.
    assert client.post(f"/v1/jobs/{job['id']}/cancel", headers=bob).status_code == 404
    reply = client.post(
        "/v1/chat/messages",
        json={"text": "and salinity?", "conversation_id": conversation},
        headers=bob,
    )
    assert reply.status_code == 404
    assert forecast["job"]["id"] != job["id"]
    # The owner still sees everything.
    assert client.get(f"/v1/jobs/{job['id']}", headers=alice).status_code == 200


def test_role_escalation_is_refused(world) -> None:
    client, alice, admin = world.client, world.alice, world.admin
    me = client.get("/v1/auth/me", headers=alice).json()
    assert me["role"] == "researcher"
    for method, path in [
        ("GET", "/v1/admin/accounts"),
        ("GET", "/v1/admin/usage"),
        ("GET", "/v1/admin/ingestion/runs"),
        ("PATCH", f"/v1/admin/accounts/{me['account_id']}"),
    ]:
        response = client.request(method, path, headers=alice, json={"role": "administrator"})
        assert response.status_code == 403, path
        assert response.json()["error"]["code"] == "forbidden"
    # Claims in the token do not grant a role: a token that says "admin" is still a researcher.
    forged = world.issuer.headers(
        "alice", extra={"role": "administrator", "permissions": ["admin"]}
    )
    assert client.get("/v1/admin/accounts", headers=forged).status_code == 403
    assert client.get("/v1/auth/me", headers=forged).json()["role"] == "researcher"
    # Only an administrator changes roles, and never the last one away.
    admin_me = client.get("/v1/auth/me", headers=admin).json()
    assert (
        client.patch(
            f"/v1/admin/accounts/{admin_me['account_id']}",
            json={"role": "researcher"},
            headers=admin,
        ).status_code
        == 403
    )


@pytest.mark.parametrize(
    "artefact_id",
    ["../../etc/passwd", "..%2F..%2Fetc%2Fpasswd", "x/../../y", "%00", "a" * 300, "..;/", "."],
)
def test_object_key_traversal_in_artefact_downloads(world, artefact_id: str) -> None:
    response = world.client.get(f"/v1/artefacts/{artefact_id}/download", params={"token": "x"})
    # A traversal never reaches storage: the id is rejected, the signed token is invalid, or
    # the route is simply not the download route (and then needs a token of its own).
    assert response.status_code in (400, 401, 403, 404, 410)


def test_idempotency_replay_returns_the_same_job_and_never_a_second_one(world) -> None:
    client, alice = world.client, world.alice
    first = client.post("/v1/exports", json=EXPORT, headers={**alice, "Idempotency-Key": "k1"})
    again = client.post("/v1/exports", json=EXPORT, headers={**alice, "Idempotency-Key": "k1"})
    assert first.status_code == again.status_code == 202
    assert first.json()["job"]["id"] == again.json()["job"]["id"]
    assert again.json()["created"] is False
    # Another account replaying the same key gets its own job, not the first account's.
    other = client.post("/v1/exports", json=EXPORT, headers={**world.bob, "Idempotency-Key": "k1"})
    assert other.status_code == 202 and other.json()["job"]["id"] != first.json()["job"]["id"]
    assert len(client.get("/v1/jobs", headers=alice).json()["jobs"]) == 1


@pytest.mark.parametrize(
    "url",
    [
        "http://argovis-api.colorado.edu/argo",
        "https://evil.example/argo",
        "https://argovis-api.colorado.edu:8443/argo",
        "https://user:pass@argovis-api.colorado.edu/argo",
        "https://argovis-api.colorado.edu/argo?x=1",
        "https://argovis-api.colorado.edu/../argo",
        "https://169.254.169.254/latest/meta-data",
        "file:///etc/passwd",
    ],
)
def test_the_upstream_adapter_refuses_every_other_destination(url: str) -> None:
    with pytest.raises(Rejection):
        validate_endpoint(url)
    assert validate_endpoint("https://argovis-api.colorado.edu/argo") == "/argo"
