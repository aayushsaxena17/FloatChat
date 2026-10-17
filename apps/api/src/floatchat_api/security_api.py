"""Request hygiene at the boundary (ADR-0089): a body cap, CORS from an explicit list, and
conservative response headers. The cap answers the existing 413 ``payload_too_large`` envelope,
first from ``Content-Length`` and then while the body streams, so a client that lies about the
length still stops at the bound."""

from typing import Any

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from floatchat_core.query.errors import QueryError
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from starlette.middleware.cors import CORSMiddleware
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from floatchat_api.correlation import CORRELATION_HEADER, correlation_id


class SecuritySettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=None, extra="ignore")

    request_body_bytes: int = Field(default=256 * 1024, ge=1024, le=64 * 1024 * 1024)
    # Comma-separated origins allowed to call the API from a browser; empty means same-origin
    # only (the dev stack proxies /v1 through Vite). Stage 8 adds the Pages origin.
    cors_allowed_origins: str = ""

    @property
    def origins(self) -> list[str]:
        return [part.strip() for part in self.cors_allowed_origins.split(",") if part.strip()]


SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "X-Frame-Options": "DENY",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
}


class BodyCap:
    """Pure ASGI: rejects a declared or streamed body above the bound with the 413 envelope."""

    def __init__(self, app: ASGIApp, limit: int) -> None:
        self.app = app
        self.limit = limit

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or not scope["path"].startswith("/v1/"):
            await self.app(scope, receive, send)
            return
        headers = {k.decode().lower(): v.decode() for k, v in scope.get("headers", [])}
        declared = headers.get("content-length")
        if declared is not None and declared.isdigit() and int(declared) > self.limit:
            await self._reject(scope, send)
            return
        if declared is not None and declared.isdigit():
            # The declared length is within the bound; the server enforces it while reading.
            await self.app(scope, receive, send)
            return
        # No usable length (chunked transfer): buffer up to the bound, then replay. An
        # exception raised from inside receive() would surface as a 500 through the
        # middleware stack, so the decision is taken here, before the app sees the body.
        chunks: list[bytes] = []
        received = 0
        while True:
            message = await receive()
            if message["type"] != "http.request":
                await self.app(scope, _replay([], message, receive), send)
                return
            chunk = message.get("body", b"")
            received += len(chunk)
            if received > self.limit:
                await self._reject(scope, send)
                return
            chunks.append(chunk)
            if not message.get("more_body", False):
                break
        await self.app(scope, _replay(chunks, None, receive), send)

    async def _reject(self, scope: Scope, send: Send) -> None:
        request = Request(scope)
        identifier = correlation_id(request)
        error = QueryError("payload_too_large")
        response = JSONResponse(
            error.as_dict(identifier),
            status_code=error.status,
            headers={CORRELATION_HEADER: identifier, "Connection": "close"},
        )
        await response(scope, _drain, send)


async def _drain() -> Message:
    return {"type": "http.request", "body": b"", "more_body": False}


def _replay(chunks: list[bytes], final: Message | None, upstream: Receive) -> Receive:
    """A receive that hands the buffered body to the app once, then defers to the server
    (so a streaming response still learns about a real disconnect)."""
    queue: list[Message] = []
    if chunks or final is None:
        queue.append({"type": "http.request", "body": b"".join(chunks), "more_body": False})
    if final is not None:
        queue.append(final)

    async def receive() -> Message:
        if queue:
            return queue.pop(0)
        return await upstream()

    return receive


def install_security(app: FastAPI, settings: SecuritySettings | None = None) -> None:
    settings = settings or SecuritySettings()

    @app.middleware("http")
    async def harden(request: Request, call_next: Any) -> Response:
        response: Response = await call_next(request)
        for name, value in SECURITY_HEADERS.items():
            response.headers.setdefault(name, value)
        return response

    if settings.origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.origins,
            allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
            allow_headers=[
                "Authorization",
                "Content-Type",
                "Accept",
                "Idempotency-Key",
                CORRELATION_HEADER,
                "Last-Event-ID",
            ],
            expose_headers=[
                CORRELATION_HEADER,
                "Retry-After",
                "X-RateLimit-Limit",
                "X-RateLimit-Remaining",
            ],
            max_age=600,
        )
    app.add_middleware(BodyCap, limit=settings.request_body_bytes)
