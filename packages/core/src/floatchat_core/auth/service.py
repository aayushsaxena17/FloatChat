"""The authenticator (ADR-0087): bearer header in, principal out.

Verifies the token, finds or provisions the account (profile from the provider's userinfo
endpoint, falling back to the token's own claims), applies the bootstrap-administrator list,
refuses disabled accounts, and keeps a short in-process cache so a busy client costs one
account write per ``auth_principal_cache_seconds`` rather than one per request.
"""

import threading
import time
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Any

from ..query.errors import QueryError
from .accounts import Account, AccountStore, Profile
from .principal import BEARER_MAX_CHARS, Principal
from .settings import AuthSettings
from .tokens import OidcValidator

CACHE_MAX_ENTRIES = 10_000


def bearer_token(authorization: str | None) -> str:
    if not authorization or len(authorization) > BEARER_MAX_CHARS + 16:
        raise QueryError("unauthenticated")
    scheme, _, token = authorization.strip().partition(" ")
    if scheme.lower() != "bearer" or not token.strip():
        raise QueryError("unauthenticated")
    return token.strip()


class Authenticator:
    def __init__(
        self,
        validator: OidcValidator,
        store: AccountStore,
        settings: AuthSettings | None = None,
        *,
        clock: Callable[[], float] = time.monotonic,
        now: Callable[[], datetime] = lambda: datetime.now(UTC),
    ) -> None:
        self.validator = validator
        self.store = store
        self.settings = settings or validator.settings
        self._clock = clock
        self._now = now
        self._cache: dict[tuple[str, str], tuple[float, Principal]] = {}
        self._lock = threading.Lock()

    @property
    def configured(self) -> bool:
        return self.settings.configured

    def authenticate(self, authorization: str | None) -> Principal:
        token = bearer_token(authorization)
        claims = self.validator.verify(token)
        issuer, subject = str(claims["iss"]), str(claims["sub"])
        cached = self._cached((issuer, subject))
        if cached is not None:
            return cached
        account = self.store.find(issuer, subject)
        if account is None:
            profile = self._profile(token, claims)
            account = self.store.create(issuer, subject, profile, self._role_for(profile))
        else:
            account = self._refresh(account, token, claims)
        if account.disabled:
            raise QueryError("account_disabled")
        principal = Principal(
            account.id,
            issuer,
            subject,
            account.role,
            account.email,
            account.email_verified,
            account.display_name,
            dict(account.quota_overrides or {}),
        )
        self._remember((issuer, subject), principal)
        return principal

    def forget(self, account_id: str) -> None:
        """Drop cached principals of an account whose role or state changed."""
        with self._lock:
            for key, (_, principal) in list(self._cache.items()):
                if principal.account_id == account_id:
                    del self._cache[key]

    # -- internals ----------------------------------------------------------------------

    def _profile(self, token: str, claims: dict[str, Any]) -> Profile:
        info = self.validator.userinfo(token)
        if info and str(info.get("sub", claims.get("sub"))) == str(claims.get("sub")):
            profile = Profile.from_claims(info)
            if profile.email or profile.display_name:
                return profile
        return Profile.from_claims(claims)

    def _role_for(self, profile: Profile) -> str:
        if (
            profile.email
            and profile.email_verified
            and profile.email.lower() in self.settings.bootstrap_admins
        ):
            return "administrator"
        return "researcher"

    def _refresh(self, account: Account, token: str, claims: dict[str, Any]) -> Account:
        stale_after = timedelta(hours=self.settings.auth_profile_refresh_hours)
        refreshed = account.profile_refreshed_at
        if refreshed is not None and refreshed.tzinfo is None:
            refreshed = refreshed.replace(tzinfo=UTC)
        stale = refreshed is None or self._now() - refreshed >= stale_after
        profile = self._profile(token, claims) if stale else None
        current = profile or Profile(account.email, account.email_verified, account.display_name)
        promote = account.role != "administrator" and self._role_for(current) == "administrator"
        return self.store.touch(account.id, profile, "administrator" if promote else None)

    def _cached(self, key: tuple[str, str]) -> Principal | None:
        if self.settings.auth_principal_cache_seconds <= 0:
            return None
        with self._lock:
            entry = self._cache.get(key)
            if entry is None:
                return None
            expires, principal = entry
            if self._clock() >= expires:
                del self._cache[key]
                return None
            return principal

    def _remember(self, key: tuple[str, str], principal: Principal) -> None:
        if self.settings.auth_principal_cache_seconds <= 0:
            return
        with self._lock:
            if len(self._cache) >= CACHE_MAX_ENTRIES:
                self._cache.clear()
            self._cache[key] = (
                self._clock() + self.settings.auth_principal_cache_seconds,
                principal,
            )
