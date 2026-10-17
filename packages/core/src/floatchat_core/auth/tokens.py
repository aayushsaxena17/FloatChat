"""OIDC access-token validation (ADR-0087).

The validator resolves the issuer's discovery document and JWKS lazily, caches both, refreshes
the keys on an unknown ``kid`` at most once per ``auth_jwks_refresh_seconds``, and verifies
signature, issuer, audience, expiry and subject with PyJWT. A token that fails is 401
``unauthenticated``; an issuer that cannot be reached while nothing is cached is 503
``auth_unavailable``, never a pass. Fetching is injectable so tests sign with their own key and
never open a socket.
"""

import logging
import threading
import time
from collections.abc import Callable
from typing import Any

import httpx
import jwt

from ..query.errors import QueryError
from .principal import BEARER_MAX_CHARS
from .settings import AuthSettings

log = logging.getLogger("floatchat.auth")

ALGORITHMS = ("RS256", "ES256")
FetchJson = Callable[[str, dict[str, str] | None], dict[str, Any]]


def http_fetch_json(timeout: float) -> FetchJson:
    def fetch(url: str, headers: dict[str, str] | None = None) -> dict[str, Any]:
        with httpx.Client(timeout=timeout, follow_redirects=False) as client:
            response = client.get(url, headers=headers or {})
            response.raise_for_status()
            body = response.json()
        if not isinstance(body, dict):
            raise ValueError("JSON object expected")
        return body

    return fetch


class OidcValidator:
    def __init__(
        self,
        settings: AuthSettings,
        *,
        fetch_json: FetchJson | None = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.settings = settings
        self._fetch = fetch_json or http_fetch_json(settings.auth_http_timeout_seconds)
        self._clock = clock
        self._lock = threading.RLock()
        self._discovery: dict[str, Any] | None = None
        self._discovery_at = 0.0
        self._keys: dict[str, jwt.PyJWK] = {}
        self._keys_at: float | None = None

    @property
    def configured(self) -> bool:
        return self.settings.configured

    # -- provider documents -------------------------------------------------------------

    def discovery(self) -> dict[str, Any]:
        with self._lock:
            fresh = (
                self._discovery is not None
                and self._clock() - self._discovery_at < self.settings.auth_discovery_ttl_seconds
            )
            if fresh:
                assert self._discovery is not None
                return self._discovery
            issuer = self._require_issuer()
            url = self.settings.rewrite(issuer.rstrip("/") + "/.well-known/openid-configuration")
            try:
                document = self._fetch(url, None)
            except Exception as error:
                if self._discovery is not None:
                    return self._discovery
                log.warning("OIDC discovery failed: %s", type(error).__name__)
                raise QueryError("auth_unavailable") from None
            if document.get("issuer") != issuer:
                log.warning("OIDC discovery issuer mismatch")
                raise QueryError("auth_unavailable")
            self._discovery = document
            self._discovery_at = self._clock()
            return document

    def _require_issuer(self) -> str:
        if not self.settings.configured:
            raise QueryError("auth_unavailable")
        assert self.settings.oidc_issuer is not None
        return self.settings.oidc_issuer

    def _refresh_keys(self) -> None:
        url = self.discovery().get("jwks_uri")
        if not isinstance(url, str):
            raise QueryError("auth_unavailable")
        try:
            document = self._fetch(self.settings.rewrite(url), None)
            keys = jwt.PyJWKSet.from_dict(document).keys
        except Exception as error:
            if self._keys:
                return
            log.warning("JWKS fetch failed: %s", type(error).__name__)
            raise QueryError("auth_unavailable") from None
        self._keys = {key.key_id: key for key in keys if key.key_id}
        self._keys_at = self._clock()

    def key(self, kid: str | None) -> jwt.PyJWK | None:
        with self._lock:
            if self._keys_at is None:
                self._refresh_keys()
            if kid is not None and kid in self._keys:
                return self._keys[kid]
            assert self._keys_at is not None
            if self._clock() - self._keys_at >= self.settings.auth_jwks_refresh_seconds:
                self._refresh_keys()
            if kid is None:
                return next(iter(self._keys.values()), None) if len(self._keys) == 1 else None
            return self._keys.get(kid)

    # -- verification -------------------------------------------------------------------

    def verify(self, token: str) -> dict[str, Any]:
        """The verified claims of ``token``, or ``unauthenticated``."""
        if not token or len(token) > BEARER_MAX_CHARS or token.count(".") != 2:
            raise QueryError("unauthenticated")
        issuer = self._require_issuer()
        try:
            header = jwt.get_unverified_header(token)
        except jwt.PyJWTError:
            raise QueryError("unauthenticated") from None
        if header.get("alg") not in ALGORITHMS:
            raise QueryError("unauthenticated")
        kid = header.get("kid")
        key = self.key(kid if isinstance(kid, str) else None)
        if key is None:
            raise QueryError("unauthenticated")
        try:
            claims: dict[str, Any] = jwt.decode(
                token,
                key=key.key,
                algorithms=list(ALGORITHMS),
                audience=self.settings.oidc_audience,
                issuer=issuer,
                leeway=self.settings.auth_leeway_seconds,
                options={"require": ["exp", "sub"], "verify_iat": True, "verify_nbf": True},
            )
        except jwt.PyJWTError:
            raise QueryError("unauthenticated") from None
        subject = claims.get("sub")
        if not isinstance(subject, str) or not subject.strip():
            raise QueryError("unauthenticated")
        return claims

    def userinfo(self, token: str) -> dict[str, Any] | None:
        """The provider's profile for ``token``, or None when the provider has none to give."""
        try:
            url = self.discovery().get("userinfo_endpoint")
        except QueryError:
            return None
        if not isinstance(url, str):
            return None
        try:
            return self._fetch(self.settings.rewrite(url), {"Authorization": f"Bearer {token}"})
        except Exception as error:
            log.info("userinfo unavailable: %s", type(error).__name__)
            return None
