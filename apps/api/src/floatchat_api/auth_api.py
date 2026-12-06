"""Identity at the HTTP boundary (ADR-0087).

Every ``/v1`` route needs ``Authorization: Bearer`` except the health probes, the public login
configuration and the signed artefact download. The middleware authenticates once per request
and leaves the principal on ``request.state``; routes read it with :func:`principal` and
administrators are checked with :func:`require_administrator`. ``GET /v1/auth/config`` tells
the browser which provider to log in with, so a tenant change is configuration, not a build.
"""

import logging
from collections.abc import Callable
from threading import RLock
from typing import Any

from fastapi import APIRouter, FastAPI, Request, Response
from fastapi.responses import JSONResponse
from floatchat_core.auth import (
    Authenticator,
    AuthSettings,
    OidcValidator,
    PostgresAccountStore,
    Principal,
)
from floatchat_core.chat.store import app_engine_from_url
from floatchat_core.config import Settings
from floatchat_core.query.errors import QueryError
from pydantic import BaseModel

from floatchat_api.correlation import CORRELATION_HEADER, correlation_id

log = logging.getLogger("floatchat.auth")

PUBLIC_PATHS = frozenset({"/v1/health/live", "/v1/health/ready", "/v1/auth/config"})
DOWNLOAD_PREFIX, DOWNLOAD_SUFFIX = "/v1/artefacts/", "/download"


def is_public(path: str) -> bool:
    if not path.startswith("/v1/"):
        return True
    if path in PUBLIC_PATHS:
        return True
    return path.startswith(DOWNLOAD_PREFIX) and path.endswith(DOWNLOAD_SUFFIX)


class AuthRuntime:
    """Settings, validator and account store built on first use; nothing at import time."""

    def __init__(
        self,
        authenticator: Authenticator | None = None,
        settings_factory: Callable[[], AuthSettings] = AuthSettings,
        database_settings_factory: Callable[[], Settings] = Settings,
    ) -> None:
        self._authenticator = authenticator
        self._settings_factory = settings_factory
        self._database_settings_factory = database_settings_factory
        self._settings: AuthSettings | None = None
        self._lock = RLock()

    def settings(self) -> AuthSettings:
        with self._lock:
            if self._authenticator is not None:
                return self._authenticator.settings
            if self._settings is None:
                self._settings = self._settings_factory()
            return self._settings

    def configured(self) -> bool:
        try:
            return self.settings().configured
        except Exception:
            return False

    def authenticator(self) -> Authenticator:
        with self._lock:
            if self._authenticator is None:
                settings = self.settings()
                if not settings.configured:
                    raise QueryError("auth_unavailable")
                try:
                    database = self._database_settings_factory()
                except Exception:
                    raise QueryError("auth_unavailable") from None
                store = PostgresAccountStore(
                    app_engine_from_url(database.database_url.get_secret_value())
                )
                self._authenticator = Authenticator(OidcValidator(settings), store, settings)
            return self._authenticator

    def config(self) -> dict[str, Any]:
        settings = self.settings()
        if not settings.configured:
            return {"configured": False}
        config: dict[str, Any] = {
            "configured": True,
            "issuer": settings.oidc_issuer,
            "client_id": settings.oidc_client_id,
            "audience": settings.oidc_audience,
            "scopes": settings.scopes,
        }
        if settings.oidc_connection:
            config["connection"] = settings.oidc_connection
        return config

    async def check(self) -> None:
        """Readiness: the provider values are present (the issuer itself is not probed)."""
        if not self.configured():
            raise RuntimeError("login provider not configured")


def principal(request: Request) -> Principal:
    value = getattr(request.state, "principal", None)
    if not isinstance(value, Principal):
        raise QueryError("unauthenticated")
    return value


def require_administrator(request: Request) -> Principal:
    caller = principal(request)
    if not caller.administrator:
        raise QueryError("forbidden")
    return caller


class AuthConfig(BaseModel):
    configured: bool
    issuer: str | None = None
    client_id: str | None = None
    audience: str | None = None
    scopes: list[str] | None = None
    connection: str | None = None


class Me(BaseModel):
    account_id: str
    subject: str
    role: str
    email: str | None = None
    email_verified: bool = False
    display_name: str | None = None


def _rejection(request: Request, error: QueryError) -> JSONResponse:
    identifier = getattr(request.state, "correlation_id", None) or correlation_id(request)
    headers = {CORRELATION_HEADER: identifier, "Cache-Control": "no-store"}
    if error.code == "unauthenticated":
        headers["WWW-Authenticate"] = 'Bearer realm="floatchat", error="invalid_token"'
    return JSONResponse(error.as_dict(identifier), status_code=error.status, headers=headers)


def install_auth(app: FastAPI, runtime: AuthRuntime) -> None:
    @app.middleware("http")
    async def authenticate(request: Request, call_next: Any) -> Response:
        if request.method == "OPTIONS" or is_public(request.url.path):
            return await call_next(request)  # type: ignore[no-any-return]
        try:
            authenticator = runtime.authenticator()
            request.state.principal = authenticator.authenticate(
                request.headers.get("authorization")
            )
        except QueryError as error:
            return _rejection(request, error)
        except Exception:
            log.exception("authentication failed unexpectedly")
            return _rejection(request, QueryError("auth_unavailable"))
        response: Response = await call_next(request)
        response.headers.setdefault("Cache-Control", "no-store")
        return response

    router = APIRouter(prefix="/v1/auth")

    @router.get("/config", response_model=AuthConfig, response_model_exclude_unset=True)
    async def auth_config() -> Any:
        return runtime.config()

    @router.get("/me", response_model=Me)
    async def me(request: Request) -> Any:
        return principal(request).as_dict()

    app.include_router(router)


def secure_openapi(app: FastAPI) -> None:
    """Declare bearer security on every operation except the public ones.

    Installed last: it wraps whatever generator the other modules left on ``app.openapi`` and
    amends the schema that generator produces.
    """
    previous = app.openapi

    def openapi() -> dict[str, Any]:
        schema = previous()
        if "securitySchemes" in schema.get("components", {}):
            return schema
        components = schema.setdefault("components", {})
        components.setdefault("securitySchemes", {})["bearerAuth"] = {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
        }
        schema["security"] = [{"bearerAuth": []}]
        for path, operations in schema.get("paths", {}).items():
            if is_public(path.replace("{artefact_id}", "x")):
                for operation in operations.values():
                    if isinstance(operation, dict):
                        operation["security"] = []
        app.openapi_schema = schema
        return schema

    app.openapi = openapi  # type: ignore[method-assign]
