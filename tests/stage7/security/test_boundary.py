"""Oversized requests, tokens at the boundary, response headers and the images (PRD §16.4-§16.5)."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def test_oversized_bodies_are_413_by_length_and_by_stream(world) -> None:
    client, headers = world.client, world.alice
    big = b'{"text": "' + b"x" * (300 * 1024) + b'"}'
    declared = client.post(
        "/v1/chat/messages", content=big, headers={**headers, "Content-Type": "application/json"}
    )
    assert declared.status_code == 413, declared.text
    assert declared.json()["error"]["code"] == "payload_too_large"

    def chunks():
        for start in range(0, len(big), 64 * 1024):
            yield big[start : start + 64 * 1024]

    streamed = client.post(
        "/v1/exports",
        content=chunks(),
        headers={**headers, "Content-Type": "application/json", "Transfer-Encoding": "chunked"},
    )
    assert streamed.status_code == 413
    # The query route keeps its own, tighter bound.
    query = client.post("/v1/query", content=b'{"a": "' + b"y" * 70_000 + b'"}', headers=headers)
    assert query.status_code == 413


def test_oversized_plan_fields_are_rejected_not_truncated(world) -> None:
    plan = {
        "time_range": {"start": "2025-01-01T00:00:00Z", "end": "2025-02-01T00:00:00Z"},
        "geography": {"kind": "named_region", "value": "A" * 5000},
        "variables": ["temperature"] * 500,
        "operation": {"kind": "profiles", "limit": 10**9},
    }
    response = world.client.post("/v1/query", json=plan, headers=world.alice)
    assert response.status_code == 422
    assert response.json()["error"]["details"], response.text


def test_responses_carry_conservative_headers(world) -> None:
    response = world.client.get("/v1/catalog/parameters", headers=world.alice)
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["Referrer-Policy"] == "no-referrer"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Cache-Control"] == "no-store"
    # CORS is off unless origins are configured: no wildcard leaks.
    preflight = world.client.options(
        "/v1/catalog/parameters",
        headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "GET"},
    )
    assert "access-control-allow-origin" not in {k.lower() for k in preflight.headers}


def test_tokens_and_secrets_never_appear_in_error_bodies(world) -> None:
    token = world.alice["Authorization"].split(" ", 1)[1]
    response = world.client.get("/v1/jobs/not-a-uuid", headers=world.alice)
    assert token not in response.text and "Bearer" not in response.text
    response = world.client.get(
        "/v1/auth/me", headers={"Authorization": "Bearer " + token[:-5] + "abcde"}
    )
    assert response.status_code == 401 and token[:20] not in response.text


def test_every_runtime_image_runs_as_a_non_root_user() -> None:
    for name in ["api.Dockerfile", "web.Dockerfile", "minio.Dockerfile"]:
        text = (ROOT / "infra/docker" / name).read_text()
        users = re.findall(r"^USER\s+(\S+)", text, flags=re.M)
        assert users, name
        assert users[-1] not in ("root", "0"), (name, users)
    # The PostgreSQL image prepares files as root in its build stage only; the runtime stage
    # is the official image, whose entrypoint drops to the postgres user before serving.
    postgres = (ROOT / "infra/docker/postgres.Dockerfile").read_text()
    runtime = postgres[postgres.rindex("FROM ") :]
    assert not re.search(r"^USER\s+(root|0)\s*$", runtime, flags=re.M)
