"""Identity (Stage 7, ADR-0087): OIDC token validation, accounts and roles.

The browser logs in with Authorization Code + PKCE at the provider named by ``AuthSettings``;
the API validates the JWT access token it receives (signature through the issuer's JWKS,
issuer, audience, expiry, subject) and maps the provider subject to an ``app.account`` row
that carries the role. Roles never come from provider claims.
"""

from .accounts import Account, AccountStore, MemoryAccountStore, PostgresAccountStore, Profile
from .principal import ROLES, Principal
from .service import Authenticator
from .settings import AuthSettings
from .tokens import OidcValidator

__all__ = [
    "ROLES",
    "Account",
    "AccountStore",
    "AuthSettings",
    "Authenticator",
    "MemoryAccountStore",
    "OidcValidator",
    "PostgresAccountStore",
    "Principal",
    "Profile",
]
