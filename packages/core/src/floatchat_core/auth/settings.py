"""Identity configuration (ADR-0087): the three provider values and the bootstrap administrators.

None of these is a secret: the issuer and client id are visible in the browser. The URL rewrite
exists for the dev stack, where the API reaches the local issuer by its service name while the
tokens carry the browser-facing issuer; it is a no-op for any other issuer.
"""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AuthSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=None, extra="ignore")

    oidc_issuer: str | None = None
    oidc_audience: str | None = None
    oidc_client_id: str | None = None
    oidc_scopes: str = "openid profile email offline_access"
    # The provider's own sign-in page is skipped when this names one upstream login: the web
    # app sends it as Auth0's ``connection`` authorize parameter ("google-oauth2" goes straight
    # to Google's account chooser). Unset, the provider shows its page (Dex in dev and CI).
    oidc_connection: str | None = None
    # "from=>to": a prefix replaced in the discovery URL and in every URL the discovery
    # document names (JWKS, userinfo). The dev stack sets
    # "http://localhost:5556/dex=>http://dex:5556/dex".
    oidc_url_rewrite: str | None = None
    # Comma-separated verified emails that become administrators when first seen (and are
    # promoted when already present as researchers).
    auth_bootstrap_admin_emails: str = ""
    auth_leeway_seconds: int = Field(default=60, ge=0, le=300)
    auth_jwks_refresh_seconds: float = Field(default=60.0, ge=1, le=3600)
    auth_discovery_ttl_seconds: float = Field(default=86400.0, ge=60)
    auth_profile_refresh_hours: int = Field(default=24, ge=1, le=24 * 30)
    auth_principal_cache_seconds: float = Field(default=30.0, ge=0, le=600)
    auth_http_timeout_seconds: float = Field(default=5.0, gt=0, le=30)

    @property
    def configured(self) -> bool:
        return bool(self.oidc_issuer and self.oidc_audience and self.oidc_client_id)

    @property
    def bootstrap_admins(self) -> frozenset[str]:
        return frozenset(
            part.strip().lower()
            for part in self.auth_bootstrap_admin_emails.split(",")
            if part.strip()
        )

    @property
    def scopes(self) -> list[str]:
        return [scope for scope in self.oidc_scopes.split() if scope]

    def rewrite(self, url: str) -> str:
        """Apply the configured prefix rewrite to a provider URL."""
        if not self.oidc_url_rewrite or "=>" not in self.oidc_url_rewrite:
            return url
        source, _, target = self.oidc_url_rewrite.partition("=>")
        source, target = source.strip(), target.strip()
        if source and url.startswith(source):
            return target + url[len(source) :]
        return url
