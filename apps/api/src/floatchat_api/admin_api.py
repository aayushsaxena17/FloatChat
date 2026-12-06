"""Administration (ADR-0091): accounts, roles and quota overrides, usage, ingestion runs.

Every route needs the ``administrator`` role. Role changes are audited by the account store;
the last administrator cannot be demoted or disabled; a changed account loses its cached
principal so the next request sees the new role.
"""

import logging
from collections.abc import Callable
from datetime import UTC, datetime
from threading import RLock
from typing import Any

from fastapi import APIRouter, FastAPI, Query, Request
from floatchat_core.admin import AdminStore, PostgresAdminStore
from floatchat_core.admin.store import window_start
from floatchat_core.auth import ROLES, AccountStore
from floatchat_core.chat.store import app_engine_from_url
from floatchat_core.config import Settings
from floatchat_core.query.errors import Detail, QueryError
from floatchat_core.quota import QuotaSettings, resolve_policy, validate_overrides
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from floatchat_api.auth_api import AuthRuntime, require_administrator
from floatchat_api.quota_api import QuotaRuntime

log = logging.getLogger("floatchat.admin")


class AdminRuntime:
    def __init__(
        self,
        auth: AuthRuntime,
        quotas: QuotaRuntime,
        store: AdminStore | None = None,
        *,
        database_settings_factory: Callable[[], Settings] = Settings,
        clock: Callable[[], datetime] = lambda: datetime.now(UTC),
    ) -> None:
        self.auth = auth
        self.quotas = quotas
        self._store = store
        self._database_settings_factory = database_settings_factory
        self.clock = clock
        self._lock = RLock()

    def store(self) -> AdminStore:
        with self._lock:
            if self._store is None:
                try:
                    settings = self._database_settings_factory()
                except Exception:
                    raise QueryError("service_unavailable") from None
                self._store = PostgresAdminStore(
                    app_engine_from_url(settings.database_url.get_secret_value())
                )
            return self._store

    def accounts(self) -> AccountStore:
        return self.auth.authenticator().store


class AccountPatch(BaseModel):
    role: str | None = None
    disabled: bool | None = None
    quota_overrides: dict[str, float] | None = None


class AccountRecord(BaseModel):
    id: str
    subject: str
    role: str
    email: str | None = None
    email_verified: bool = False
    display_name: str | None = None
    quota_overrides: dict[str, Any] = Field(default_factory=dict)
    created_at: str | None = None
    last_seen_at: str | None = None
    disabled: bool = False
    usage_7d: dict[str, int] = Field(default_factory=dict)
    usage_30d: dict[str, int] = Field(default_factory=dict)
    policy: dict[str, Any] = Field(default_factory=dict)


class AccountList(BaseModel):
    accounts: list[AccountRecord]
    roles: list[str]
    defaults: dict[str, dict[str, Any]]


class UsageReport(BaseModel):
    days: int
    since: str
    series: list[dict[str, Any]]
    totals: dict[str, int]


class IngestionRunList(BaseModel):
    runs: list[dict[str, Any]]


class IngestionRunDetail(BaseModel):
    run: dict[str, Any]
    chunks: list[dict[str, Any]]
    events: list[dict[str, Any]]


def install_admin(app: FastAPI, runtime: AdminRuntime) -> None:
    router = APIRouter(prefix="/v1/admin")

    def _record(account: Any, usage7: dict[str, Any], usage30: dict[str, Any]) -> dict[str, Any]:
        quota_settings: QuotaSettings = runtime.quotas.settings()
        try:
            policy = resolve_policy(quota_settings, account.role, account.quota_overrides)
        except ValueError:
            policy = resolve_policy(quota_settings, account.role)
        return {
            **account.as_dict(),
            "usage_7d": usage7.get(account.id, {}),
            "usage_30d": usage30.get(account.id, {}),
            "policy": policy.as_dict(),
        }

    @router.get("/accounts", response_model=AccountList)
    async def list_accounts(
        request: Request,
        search: str | None = Query(default=None, max_length=200),
        limit: int = Query(default=200, ge=1, le=500),
    ) -> Any:
        require_administrator(request)
        accounts = runtime.accounts()
        store = runtime.store()
        today = runtime.clock().date()
        rows, usage7, usage30 = await run_in_threadpool(
            lambda: (
                accounts.list(search=search, limit=limit),
                store.usage_by_account(window_start(7, today)),
                store.usage_by_account(window_start(30, today)),
            )
        )
        quota_settings = runtime.quotas.settings()
        return {
            "accounts": [_record(account, usage7, usage30) for account in rows],
            "roles": list(ROLES),
            "defaults": {role: quota_settings.defaults_for(role).as_dict() for role in ROLES},
        }

    @router.patch("/accounts/{account_id}", response_model=AccountRecord)
    async def patch_account(account_id: str, body: AccountPatch, request: Request) -> Any:
        actor = require_administrator(request)
        accounts = runtime.accounts()
        if body.role is not None and body.role not in ROLES:
            raise QueryError(
                "invalid_parameter", (Detail("role", "invalid_value", "unknown role"),)
            )
        overrides = None
        if body.quota_overrides is not None:
            try:
                overrides = validate_overrides(body.quota_overrides)
            except ValueError as error:
                raise QueryError(
                    "invalid_parameter",
                    (Detail("quota_overrides", "invalid_value", str(error)),),
                ) from None
        target = await run_in_threadpool(accounts.get, account_id)
        if target is None:
            raise QueryError("not_found")
        demoting = body.role is not None and body.role != "administrator"
        disabling = body.disabled is True
        if target.role == "administrator" and not target.disabled and (demoting or disabling):
            remaining = await run_in_threadpool(accounts.administrators)
            if remaining <= 1:
                raise QueryError(
                    "forbidden",
                    message="This is the last administrator; promote someone else first.",
                )
        updated = await run_in_threadpool(
            lambda: accounts.update(
                account_id,
                actor_id=actor.account_id,
                role=body.role,
                disabled=body.disabled,
                quota_overrides=overrides,
            )
        )
        runtime.auth.authenticator().forget(account_id)
        log.info("account %s updated by %s", account_id, actor.account_id)
        return _record(updated, {}, {})

    @router.get("/usage", response_model=UsageReport)
    async def usage(request: Request, days: int = Query(default=30, ge=1, le=366)) -> Any:
        require_administrator(request)
        since = window_start(days, runtime.clock().date())
        store = runtime.store()
        series = await run_in_threadpool(store.usage_series, since)
        totals = {"requests": 0, "rejected": 0, "llm_tokens": 0, "jobs_created": 0}
        for row in series:
            for name in totals:
                totals[name] += int(getattr(row, name))
        return {
            "days": days,
            "since": since.isoformat(),
            "series": [row.as_dict() for row in series],
            "totals": totals,
        }

    @router.get("/ingestion/runs", response_model=IngestionRunList)
    async def ingestion_runs(request: Request, limit: int = Query(default=50, ge=1, le=500)) -> Any:
        require_administrator(request)
        store = runtime.store()
        runs = await run_in_threadpool(store.ingestion_runs, limit)
        return {"runs": [run.as_dict() for run in runs]}

    @router.get("/ingestion/runs/{run_id}", response_model=IngestionRunDetail)
    async def ingestion_run(run_id: str, request: Request) -> Any:
        require_administrator(request)
        store = runtime.store()
        detail = await run_in_threadpool(store.ingestion_run, run_id)
        if detail is None:
            raise QueryError("not_found")
        return detail

    app.include_router(router)
