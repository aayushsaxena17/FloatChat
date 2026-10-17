"""A signing issuer for tests (ADR-0087): tokens from a key generated here, no network.

    issuer = FakeIssuer()
    app = create_app(authenticator=issuer.authenticator())
    client = TestClient(app, headers=issuer.headers("browser-1"))

``headers("admin")`` signs for the bootstrap administrator; any other subject is a researcher.
"""

import base64
import json
import time
import uuid
from typing import Any

import jwt
from cryptography.hazmat.primitives.asymmetric import rsa

from .accounts import AccountStore, MemoryAccountStore
from .service import Authenticator
from .settings import AuthSettings
from .tokens import OidcValidator

ADMIN_EMAIL = "admin@test.local"


class FakeIssuer:
    issuer = "https://issuer.test"
    audience = "floatchat-test"
    client_id = "floatchat-test"
    kid = "test-key-1"

    def __init__(
        self,
        *,
        bootstrap_admins: tuple[str, ...] = (ADMIN_EMAIL,),
        userinfo: bool = True,
        cache_seconds: float = 0.0,
    ) -> None:
        self.key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        self.settings = AuthSettings(
            oidc_issuer=self.issuer,
            oidc_audience=self.audience,
            oidc_client_id=self.client_id,
            auth_bootstrap_admin_emails=",".join(bootstrap_admins),
            auth_principal_cache_seconds=cache_seconds,
        )
        self.serve_userinfo = userinfo
        self.fetches: list[str] = []
        self.unavailable = False

    # -- documents ------------------------------------------------------------------------

    def jwks(self) -> dict[str, Any]:
        public = self.key.public_key().public_numbers()
        return {
            "keys": [
                {
                    "kty": "RSA",
                    "use": "sig",
                    "alg": "RS256",
                    "kid": self.kid,
                    "n": _b64(public.n),
                    "e": _b64(public.e),
                }
            ]
        }

    def discovery(self) -> dict[str, Any]:
        return {
            "issuer": self.issuer,
            "jwks_uri": f"{self.issuer}/keys",
            "userinfo_endpoint": f"{self.issuer}/userinfo" if self.serve_userinfo else None,
            "token_endpoint": f"{self.issuer}/token",
            "authorization_endpoint": f"{self.issuer}/auth",
        }

    def fetch_json(self, url: str, headers: dict[str, str] | None) -> dict[str, Any]:
        self.fetches.append(url)
        if self.unavailable:
            raise ConnectionError("issuer down")
        if url.endswith("/.well-known/openid-configuration"):
            return self.discovery()
        if url.endswith("/keys"):
            return self.jwks()
        if url.endswith("/userinfo"):
            token = (headers or {}).get("Authorization", "").removeprefix("Bearer ")
            claims = jwt.decode(token, options={"verify_signature": False})
            profile = {"sub": claims["sub"]}
            for name in ("email", "email_verified", "name"):
                if name in claims:
                    profile[name] = claims[name]
            return profile
        raise LookupError(url)

    # -- tokens -------------------------------------------------------------------------

    def token(
        self,
        subject: str = "browser-1",
        *,
        email: str | None = None,
        name: str | None = None,
        verified: bool = True,
        expires_in: int = 3600,
        issuer: str | None = None,
        audience: str | list[str] | None = None,
        kid: str | None = None,
        algorithm: str = "RS256",
        key: Any = None,
        extra: dict[str, Any] | None = None,
    ) -> str:
        now = int(time.time())
        if subject == "admin" and email is None:
            email = ADMIN_EMAIL
        claims: dict[str, Any] = {
            "iss": issuer or self.issuer,
            "sub": subject,
            "aud": audience or self.audience,
            "iat": now,
            "exp": now + expires_in,
            "jti": str(uuid.uuid4()),
        }
        if email is not None:
            claims["email"] = email
            claims["email_verified"] = verified
        if name is not None:
            claims["name"] = name
        claims.update(extra or {})
        return jwt.encode(
            claims, key or self.key, algorithm=algorithm, headers={"kid": kid or self.kid}
        )

    def headers(self, subject: str = "browser-1", **kwargs: Any) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.token(subject, **kwargs)}"}

    # -- the authenticator ------------------------------------------------------------------

    def validator(self) -> OidcValidator:
        return OidcValidator(self.settings, fetch_json=self.fetch_json)

    def authenticator(self, store: AccountStore | None = None) -> Authenticator:
        return Authenticator(self.validator(), store or MemoryAccountStore(), self.settings)


def _b64(value: int) -> str:
    raw = value.to_bytes((value.bit_length() + 7) // 8, "big")
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def unverified_claims(token: str) -> dict[str, Any]:
    payload = token.split(".")[1]
    claims = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
    assert isinstance(claims, dict)
    return claims
