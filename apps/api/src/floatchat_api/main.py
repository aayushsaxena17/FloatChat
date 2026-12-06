import logging
import os
from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from floatchat_core import telemetry
from floatchat_core.admin import AdminStore
from floatchat_core.auth import Authenticator
from floatchat_core.chat.pipeline import ChatService
from floatchat_core.chat.store import ConversationStore
from floatchat_core.config import Settings
from floatchat_core.forecast.store import ForecastStore
from floatchat_core.jobs.store import JobStore
from floatchat_core.query.router import QueryService

from floatchat_api.admin_api import AdminRuntime, install_admin
from floatchat_api.auth_api import AuthRuntime, install_auth, secure_openapi
from floatchat_api.chat_api import ChatRuntime, install_chat
from floatchat_api.forecast_api import ForecastRuntime, install_forecasts
from floatchat_api.health import Check, dependency_checks, ready
from floatchat_api.jobs_api import JobsRuntime, install_jobs
from floatchat_api.query_api import QueryRuntime, install
from floatchat_api.quota_api import QuotaRuntime, install_quotas
from floatchat_api.security_api import SecuritySettings, install_security

API_VERSION = "0.6.0"


def create_app(
    checks: dict[str, Check] | None = None,
    timeout: float | None = None,
    query_service: QueryService | None = None,
    chat_service: ChatService | None = None,
    chat_store: ConversationStore | None = None,
    jobs_store: JobStore | None = None,
    jobs_runtime: JobsRuntime | None = None,
    forecast_store: ForecastStore | None = None,
    authenticator: Authenticator | None = None,
    auth_runtime: AuthRuntime | None = None,
    quota_runtime: QuotaRuntime | None = None,
    admin_store: AdminStore | None = None,
    admin_clock: Callable[[], datetime] | None = None,
    security: SecuritySettings | None = None,
) -> FastAPI:
    runtime = QueryRuntime(service=query_service)
    auth = auth_runtime or AuthRuntime(authenticator=authenticator)
    quotas = quota_runtime or QuotaRuntime()
    admin = (
        AdminRuntime(auth, quotas, admin_store, clock=admin_clock)
        if admin_clock is not None
        else AdminRuntime(auth, quotas, admin_store)
    )
    chat_runtime = ChatRuntime(runtime, service=chat_service, store=chat_store)
    jobs = jobs_runtime or JobsRuntime(store=jobs_store)
    forecasts = ForecastRuntime(
        jobs, store=forecast_store, reference_time=lambda: _reference_time(runtime)
    )

    @asynccontextmanager
    async def lifespan(_application: FastAPI) -> AsyncIterator[None]:
        # The part cache warms in a background thread; readiness and requests never wait on it.
        runtime.start_warmup()
        yield
        if quota_runtime is None or quotas._usage is not None:
            quotas.usage().close()

    app = FastAPI(
        title="FloatChat",
        version=API_VERSION,
        description="Argo ocean observations: catalogue, floats, profiles, validated query "
        "plans compiled to parameterised SQL or bounded DuckDB (Stage 2) and a conversational "
        "assistant whose plans pass the same validator (Stage 4), and durable export jobs "
        "over historical ingestion runs (Stage 5) and backtested statistical forecasts "
        "(Stage 6). Every route except the health probes, the login configuration and signed "
        "downloads needs a bearer token from the configured OpenID Connect provider (Stage 7).",
        lifespan=lifespan,
    )
    telemetry.configure(os.environ.get("OTEL_SERVICE_NAME", "floatchat-api"))
    install_quotas(app, quotas)
    install_auth(app, auth)
    install(app, runtime)
    install_chat(app, chat_runtime, quotas)
    install_jobs(app, jobs, quotas)
    install_forecasts(app, forecasts, quotas)
    install_admin(app, admin)
    secure_openapi(app)
    install_security(app, security)
    telemetry.instrument_fastapi(app)
    _configure_logging()

    @app.get("/v1/health/live")
    async def live() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/v1/health/ready")
    async def readiness() -> JSONResponse:
        try:
            settings = Settings() if checks is None else None
            probes = dependency_checks(settings) if settings is not None else checks
            if settings is not None and probes is not None:
                probes = {**probes, "auth": auth.check}
            budget = (
                timeout
                if timeout is not None
                else (settings.readiness_timeout_seconds if settings is not None else 4.0)
            )
            usable = probes is not None and await ready(probes, budget)
        except Exception:
            usable = False
        return JSONResponse(
            {"status": "ok" if usable else "unavailable"}, status_code=200 if usable else 503
        )

    return app


def _reference_time(runtime: QueryRuntime) -> datetime | None:
    """The environment's reference time through the query service (None without one)."""
    service = runtime.service()
    catalogue = getattr(service, "catalogue", None)
    if catalogue is None:
        return None
    environment = catalogue.environment()
    return environment.reference_time  # type: ignore[no-any-return]


def _configure_logging() -> None:
    """Query execution records (plan hash, route, timings) reach stdout under uvicorn."""
    logger = logging.getLogger("floatchat")
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(asctime)s %(name)s %(levelname)s %(message)s"))
        logger.addHandler(handler)
    logger.setLevel(logging.INFO)


app = create_app()
