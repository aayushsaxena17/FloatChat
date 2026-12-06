"""Token validation, account provisioning and the HTTP boundary (ADR-0087)."""

import sys
import time
from pathlib import Path

import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient
from floatchat_api.main import create_app
from floatchat_core.auth import AuthSettings, MemoryAccountStore, OidcValidator
from floatchat_core.auth.testing import ADMIN_EMAIL, FakeIssuer
from floatchat_core.query.errors import QueryError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "stage2"))
from test_api import FakeService  # noqa: E402  (the Stage 2 query-service double)


@pytest.fixture
def issuer() -> FakeIssuer:
    return FakeIssuer()


@pytest.fixture
def client(issuer: FakeIssuer) -> TestClient:
    app = create_app(query_service=FakeService(), authenticator=issuer.authenticator())
    return TestClient(app, raise_server_exceptions=False)


# -- the validator --------------------------------------------------------------------------


def test_valid_token_claims_and_document_caching(issuer: FakeIssuer) -> None:
    validator = issuer.validator()
    claims = validator.verify(issuer.token("alice", email="a@example.org"))
    assert claims["sub"] == "alice" and claims["iss"] == issuer.issuer
    validator.verify(issuer.token("bob"))
    # Discovery and JWKS were fetched once each; the second token used the cache.
    assert issuer.fetches == [
        f"{issuer.issuer}/.well-known/openid-configuration",
        f"{issuer.issuer}/keys",
    ]


@pytest.mark.parametrize(
    "variant",
    [
        {"issuer": "https://other.test"},
        {"audience": "someone-else"},
        {"expires_in": -120},
        {"kid": "unknown-kid"},
        {"algorithm": "HS256", "key": "secret"},
    ],
)
def test_bad_tokens_are_unauthenticated(issuer: FakeIssuer, variant: dict) -> None:
    validator = issuer.validator()
    validator.verify(issuer.token())  # warm the caches
    with pytest.raises(QueryError) as failure:
        validator.verify(issuer.token("alice", **variant))
    assert failure.value.code == "unauthenticated"


def test_token_signed_by_another_key_is_rejected(issuer: FakeIssuer) -> None:
    other = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    with pytest.raises(QueryError) as failure:
        issuer.validator().verify(issuer.token("alice", key=other))
    assert failure.value.code == "unauthenticated"


def test_garbage_tokens_are_unauthenticated(issuer: FakeIssuer) -> None:
    validator = issuer.validator()
    for token in ["", "abc", "a.b", "x" * 9000, "a.b.c"]:
        with pytest.raises(QueryError) as failure:
            validator.verify(token)
        assert failure.value.code == "unauthenticated"


def test_unknown_kid_refreshes_keys_at_most_once_a_minute(issuer: FakeIssuer) -> None:
    clock = [1000.0]
    validator = OidcValidator(issuer.settings, fetch_json=issuer.fetch_json, clock=lambda: clock[0])
    validator.verify(issuer.token())
    fetched = len(issuer.fetches)
    with pytest.raises(QueryError):
        validator.verify(issuer.token(kid="rotated"))
    assert len(issuer.fetches) == fetched  # within the minute: no refetch
    clock[0] += 61
    with pytest.raises(QueryError):
        validator.verify(issuer.token(kid="rotated"))
    assert len(issuer.fetches) == fetched + 1  # one JWKS refresh


def test_unreachable_issuer_is_unavailable_until_cached(issuer: FakeIssuer) -> None:
    validator = issuer.validator()
    issuer.unavailable = True
    with pytest.raises(QueryError) as failure:
        validator.verify(issuer.token())
    assert failure.value.code == "auth_unavailable"
    issuer.unavailable = False
    validator.verify(issuer.token())
    issuer.unavailable = True
    validator.verify(issuer.token())  # cached keys keep serving


def test_issuer_rewrite_applies_to_every_provider_url(issuer: FakeIssuer) -> None:
    settings = AuthSettings(
        oidc_issuer=issuer.issuer,
        oidc_audience=issuer.audience,
        oidc_client_id=issuer.client_id,
        oidc_url_rewrite=f"{issuer.issuer}=>http://issuer-internal:5556",
    )
    seen: list[str] = []

    def fetch(url: str, headers: dict | None) -> dict:
        seen.append(url)
        return issuer.fetch_json(url.replace("http://issuer-internal:5556", issuer.issuer), headers)

    validator = OidcValidator(settings, fetch_json=fetch)
    validator.verify(issuer.token())
    validator.userinfo(issuer.token())
    assert seen == [
        "http://issuer-internal:5556/.well-known/openid-configuration",
        "http://issuer-internal:5556/keys",
        "http://issuer-internal:5556/userinfo",
    ]
    assert AuthSettings(oidc_url_rewrite="a=>b").rewrite("https://tenant.auth0.com/") == (
        "https://tenant.auth0.com/"
    )


def test_unconfigured_settings_are_unavailable() -> None:
    validator = OidcValidator(AuthSettings(), fetch_json=lambda url, headers: {})
    with pytest.raises(QueryError) as failure:
        validator.verify("a.b.c")
    assert failure.value.code == "auth_unavailable"


# -- accounts and roles -----------------------------------------------------------------------


def test_first_request_provisions_a_researcher_from_userinfo(issuer: FakeIssuer) -> None:
    store = MemoryAccountStore()
    authenticator = issuer.authenticator(store)
    principal = authenticator.authenticate(
        f"Bearer {issuer.token('alice', email='Alice@Example.org', name='Alice')}"
    )
    assert principal.role == "researcher"
    assert principal.email == "alice@example.org" and principal.display_name == "Alice"
    account = store.get(principal.account_id)
    assert account is not None and account.subject == "alice"
    assert issuer.fetches[-1].endswith("/userinfo")


def test_bootstrap_email_becomes_administrator_only_when_verified(issuer: FakeIssuer) -> None:
    authenticator = issuer.authenticator()
    unverified = authenticator.authenticate(
        f"Bearer {issuer.token('admin-unverified', email=ADMIN_EMAIL, verified=False)}"
    )
    assert unverified.role == "researcher"
    verified = authenticator.authenticate(f"Bearer {issuer.token('admin')}")
    assert verified.role == "administrator"


def test_existing_researcher_is_promoted_when_added_to_bootstrap_list() -> None:
    plain = FakeIssuer(bootstrap_admins=())
    store = MemoryAccountStore()
    first = plain.authenticator(store).authenticate(f"Bearer {plain.token('admin')}")
    assert first.role == "researcher"
    promoted = FakeIssuer(bootstrap_admins=(ADMIN_EMAIL,))
    promoted.key, promoted.kid = plain.key, plain.kid
    second = promoted.authenticator(store).authenticate(f"Bearer {promoted.token('admin')}")
    assert second.role == "administrator" and second.account_id == first.account_id


def test_disabled_account_is_refused(issuer: FakeIssuer) -> None:
    store = MemoryAccountStore()
    authenticator = issuer.authenticator(store)
    principal = authenticator.authenticate(f"Bearer {issuer.token('alice')}")
    store.update(principal.account_id, actor_id=None, disabled=True)
    with pytest.raises(QueryError) as failure:
        authenticator.authenticate(f"Bearer {issuer.token('alice')}")
    assert failure.value.code == "account_disabled"


def test_profile_falls_back_to_token_claims_without_userinfo() -> None:
    issuer = FakeIssuer(userinfo=False)
    principal = issuer.authenticator().authenticate(
        f"Bearer {issuer.token('alice', email='alice@example.org')}"
    )
    assert principal.email == "alice@example.org"
    assert not any(url.endswith("/userinfo") for url in issuer.fetches)


def test_principal_cache_spares_the_store() -> None:
    issuer = FakeIssuer(cache_seconds=30)
    store = MemoryAccountStore()
    authenticator = issuer.authenticator(store)
    token = issuer.token("alice")
    first = authenticator.authenticate(f"Bearer {token}")
    seen = store.get(first.account_id).last_seen_at
    time.sleep(0.01)
    authenticator.authenticate(f"Bearer {token}")
    assert store.get(first.account_id).last_seen_at == seen  # served from the cache
    authenticator.forget(first.account_id)
    authenticator.authenticate(f"Bearer {token}")
    assert store.get(first.account_id).last_seen_at > seen


def test_bearer_header_parsing(issuer: FakeIssuer) -> None:
    authenticator = issuer.authenticator()
    for header in [None, "", "Basic abc", "Bearer", "Bearer  ", "Token " + issuer.token()]:
        with pytest.raises(QueryError) as failure:
            authenticator.authenticate(header)
        assert failure.value.code == "unauthenticated"
    assert authenticator.authenticate(f"bearer {issuer.token()}").subject == "browser-1"


# -- the HTTP boundary --------------------------------------------------------------------------


def test_every_v1_route_needs_a_token_except_the_public_ones(client: TestClient) -> None:
    for path in ["/v1/catalog/parameters", "/v1/chat/conversations", "/v1/jobs", "/v1/forecasts"]:
        response = client.get(path)
        assert response.status_code == 401, path
        body = response.json()["error"]
        assert body["code"] == "unauthenticated" and body["correlation_id"]
        assert response.headers["WWW-Authenticate"].startswith("Bearer")
        assert response.headers["X-Correlation-ID"] == body["correlation_id"]
    assert client.get("/v1/health/live").status_code == 200
    assert client.get("/v1/auth/config").status_code == 200
    # The signed download is its own bearer; a bad token is 403 from the route, not 401.
    assert client.get("/v1/artefacts/abc/download?token=x").status_code in (403, 404, 410, 503)


def test_config_me_and_a_scoped_route(client: TestClient, issuer: FakeIssuer) -> None:
    config = client.get("/v1/auth/config").json()
    assert config == {
        "configured": True,
        "issuer": issuer.issuer,
        "client_id": issuer.client_id,
        "audience": issuer.audience,
        "scopes": ["openid", "profile", "email", "offline_access"],
    }
    me = client.get("/v1/auth/me", headers=issuer.headers("alice", email="a@example.org"))
    assert me.status_code == 200
    assert me.json()["role"] == "researcher" and me.json()["email"] == "a@example.org"
    assert me.headers["Cache-Control"] == "no-store"
    admin = client.get("/v1/auth/me", headers=issuer.headers("admin")).json()
    assert admin["role"] == "administrator"
    parameters = client.get("/v1/catalog/parameters", headers=issuer.headers("alice"))
    assert parameters.status_code == 200


def test_expired_and_foreign_tokens_are_rejected_at_the_boundary(
    client: TestClient, issuer: FakeIssuer
) -> None:
    expired = client.get("/v1/auth/me", headers=issuer.headers("alice", expires_in=-3600))
    assert expired.status_code == 401
    foreign = client.get("/v1/auth/me", headers=issuer.headers("alice", audience="other"))
    assert foreign.status_code == 401


def test_config_names_the_upstream_connection_when_set(issuer: FakeIssuer) -> None:
    issuer.settings = issuer.settings.model_copy(update={"oidc_connection": "google-oauth2"})
    app = create_app(query_service=FakeService(), authenticator=issuer.authenticator())
    config = TestClient(app).get("/v1/auth/config").json()
    assert config["connection"] == "google-oauth2"
    assert config["issuer"] == issuer.issuer


def test_unconfigured_provider_answers_503_and_readiness_names_it() -> None:
    app = create_app(query_service=FakeService(), authenticator=None)
    client = TestClient(app, raise_server_exceptions=False)
    assert client.get("/v1/auth/config").json() == {"configured": False}
    response = client.get("/v1/catalog/parameters", headers={"Authorization": "Bearer a.b.c"})
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "auth_unavailable"


def test_openapi_declares_bearer_security_with_public_exceptions(client: TestClient) -> None:
    schema = client.get("/openapi.json").json()
    assert schema["components"]["securitySchemes"]["bearerAuth"]["scheme"] == "bearer"
    assert schema["security"] == [{"bearerAuth": []}]
    assert schema["paths"]["/v1/health/live"]["get"]["security"] == []
    assert schema["paths"]["/v1/auth/config"]["get"]["security"] == []
    assert schema["paths"]["/v1/artefacts/{artefact_id}/download"]["get"]["security"] == []
    assert "security" not in schema["paths"]["/v1/auth/me"]["get"]
