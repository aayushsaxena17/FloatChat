"""Accounts (ADR-0087): the provider subject mapped to a FloatChat role.

``PostgresAccountStore`` writes ``app.account`` and ``app.audit_event`` on the application
login; ``MemoryAccountStore`` serves the tests. Role changes are audited with actor, target,
before and after.
"""

import json
import threading
import uuid
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from typing import Any, Protocol

from sqlalchemy import text
from sqlalchemy.engine import Engine

from ..query.errors import QueryError
from .principal import ROLES

EMAIL_MAX = 320
NAME_MAX = 200
LISTED_MAX = 500


@dataclass(frozen=True)
class Profile:
    email: str | None = None
    email_verified: bool = False
    display_name: str | None = None

    @classmethod
    def from_claims(cls, claims: dict[str, Any] | None) -> "Profile":
        if not claims:
            return cls()
        email = claims.get("email")
        name = claims.get("name") or claims.get("preferred_username") or claims.get("nickname")
        return cls(
            email=email.strip()[:EMAIL_MAX].lower() if isinstance(email, str) and email else None,
            email_verified=bool(claims.get("email_verified", False)),
            display_name=name.strip()[:NAME_MAX]
            if isinstance(name, str) and name.strip()
            else None,
        )


@dataclass(frozen=True)
class Account:
    id: str
    issuer: str
    subject: str
    role: str
    email: str | None = None
    email_verified: bool = False
    display_name: str | None = None
    quota_overrides: dict[str, Any] | None = None
    created_at: datetime | None = None
    last_seen_at: datetime | None = None
    profile_refreshed_at: datetime | None = None
    disabled_at: datetime | None = None

    @property
    def disabled(self) -> bool:
        return self.disabled_at is not None

    def as_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "subject": self.subject,
            "role": self.role,
            "email": self.email,
            "email_verified": self.email_verified,
            "display_name": self.display_name,
            "quota_overrides": dict(self.quota_overrides or {}),
            "created_at": _iso(self.created_at),
            "last_seen_at": _iso(self.last_seen_at),
            "disabled": self.disabled,
        }


def _iso(value: datetime | None) -> str | None:
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=UTC)
    return value.astimezone(UTC).isoformat().replace("+00:00", "Z")


def validate_role(role: str) -> str:
    if role not in ROLES:
        raise ValueError("unknown role")
    return role


class AccountStore(Protocol):
    def find(self, issuer: str, subject: str) -> Account | None: ...

    def create(self, issuer: str, subject: str, profile: Profile, role: str) -> Account: ...

    def touch(
        self, account_id: str, profile: Profile | None, role: str | None = None
    ) -> Account: ...

    def get(self, account_id: str) -> Account | None: ...

    def list(self, *, search: str | None = None, limit: int = 200) -> list[Account]: ...

    def update(
        self,
        account_id: str,
        *,
        actor_id: str | None,
        role: str | None = None,
        disabled: bool | None = None,
        quota_overrides: dict[str, Any] | None = None,
    ) -> Account: ...

    def administrators(self) -> int: ...


class MemoryAccountStore:
    def __init__(self) -> None:
        self._accounts: dict[str, Account] = {}
        self.audit: list[dict[str, Any]] = []
        self._lock = threading.Lock()

    def find(self, issuer: str, subject: str) -> Account | None:
        with self._lock:
            for account in self._accounts.values():
                if account.issuer == issuer and account.subject == subject:
                    return account
        return None

    def create(self, issuer: str, subject: str, profile: Profile, role: str) -> Account:
        now = datetime.now(UTC)
        account = Account(
            str(uuid.uuid4()),
            issuer,
            subject,
            validate_role(role),
            profile.email,
            profile.email_verified,
            profile.display_name,
            {},
            now,
            now,
            now,
            None,
        )
        with self._lock:
            self._accounts[account.id] = account
        return account

    def touch(self, account_id: str, profile: Profile | None, role: str | None = None) -> Account:
        now = datetime.now(UTC)
        with self._lock:
            account = self._accounts[account_id]
            changes: dict[str, Any] = {"last_seen_at": now}
            if profile is not None:
                changes.update(
                    email=profile.email,
                    email_verified=profile.email_verified,
                    display_name=profile.display_name,
                    profile_refreshed_at=now,
                )
            if role is not None:
                changes["role"] = validate_role(role)
            account = replace(account, **changes)
            self._accounts[account_id] = account
        return account

    def get(self, account_id: str) -> Account | None:
        with self._lock:
            return self._accounts.get(account_id)

    def list(self, *, search: str | None = None, limit: int = 200) -> list[Account]:
        needle = (search or "").strip().lower()
        with self._lock:
            rows = [
                a
                for a in self._accounts.values()
                if not needle
                or needle in (a.email or "").lower()
                or needle in (a.display_name or "").lower()
                or needle in a.subject.lower()
            ]
        rows.sort(key=lambda a: a.last_seen_at or datetime.min.replace(tzinfo=UTC), reverse=True)
        return rows[: min(limit, LISTED_MAX)]

    def update(
        self,
        account_id: str,
        *,
        actor_id: str | None,
        role: str | None = None,
        disabled: bool | None = None,
        quota_overrides: dict[str, Any] | None = None,
    ) -> Account:
        with self._lock:
            before = self._accounts.get(account_id)
            if before is None:
                raise QueryError("not_found")
            changes: dict[str, Any] = {}
            if role is not None:
                changes["role"] = validate_role(role)
            if disabled is not None:
                changes["disabled_at"] = datetime.now(UTC) if disabled else None
            if quota_overrides is not None:
                changes["quota_overrides"] = dict(quota_overrides)
            after = replace(before, **changes)
            self._accounts[account_id] = after
            self.audit.append(
                {
                    "actor": actor_id,
                    "target": account_id,
                    "action": "account.update",
                    "before": _audit_view(before),
                    "after": _audit_view(after),
                }
            )
        return after

    def administrators(self) -> int:
        with self._lock:
            return sum(
                1 for a in self._accounts.values() if a.role == "administrator" and not a.disabled
            )


def _audit_view(account: Account) -> dict[str, Any]:
    return {
        "role": account.role,
        "disabled": account.disabled,
        "quota_overrides": dict(account.quota_overrides or {}),
    }


COLUMNS = (
    "id, issuer, subject, role, email, email_verified, display_name, quota_overrides,"
    " created_at, last_seen_at, profile_refreshed_at, disabled_at"
)


def _row(row: Any) -> Account:
    overrides = row.quota_overrides
    if isinstance(overrides, str):
        overrides = json.loads(overrides)
    return Account(
        str(row.id),
        row.issuer,
        row.subject,
        row.role,
        row.email,
        bool(row.email_verified),
        row.display_name,
        dict(overrides or {}),
        row.created_at,
        row.last_seen_at,
        row.profile_refreshed_at,
        row.disabled_at,
    )


class PostgresAccountStore:
    def __init__(self, engine: Engine) -> None:
        self.engine = engine

    def find(self, issuer: str, subject: str) -> Account | None:
        with self.engine.begin() as connection:
            row = connection.execute(
                text(f"SELECT {COLUMNS} FROM app.account WHERE issuer = :iss AND subject = :sub"),
                {"iss": issuer, "sub": subject},
            ).first()
        return None if row is None else _row(row)

    def create(self, issuer: str, subject: str, profile: Profile, role: str) -> Account:
        with self.engine.begin() as connection:
            row = connection.execute(
                text(
                    "INSERT INTO app.account(issuer, subject, role, email, email_verified,"
                    " display_name, profile_refreshed_at)"
                    " VALUES (:iss, :sub, :role, :email, :verified, :name, clock_timestamp())"
                    " ON CONFLICT (issuer, subject) DO UPDATE SET"
                    " last_seen_at = clock_timestamp()"
                    f" RETURNING {COLUMNS}"
                ),
                {
                    "iss": issuer,
                    "sub": subject,
                    "role": validate_role(role),
                    "email": profile.email,
                    "verified": profile.email_verified,
                    "name": profile.display_name,
                },
            ).one()
        return _row(row)

    def touch(self, account_id: str, profile: Profile | None, role: str | None = None) -> Account:
        assignments = ["last_seen_at = clock_timestamp()"]
        parameters: dict[str, Any] = {"id": account_id}
        if profile is not None:
            assignments += [
                "email = :email",
                "email_verified = :verified",
                "display_name = :name",
                "profile_refreshed_at = clock_timestamp()",
            ]
            parameters.update(
                email=profile.email, verified=profile.email_verified, name=profile.display_name
            )
        if role is not None:
            assignments.append("role = :role")
            parameters["role"] = validate_role(role)
        with self.engine.begin() as connection:
            row = connection.execute(
                text(
                    f"UPDATE app.account SET {', '.join(assignments)}"
                    f" WHERE id = CAST(:id AS uuid) RETURNING {COLUMNS}"
                ),
                parameters,
            ).one()
        return _row(row)

    def get(self, account_id: str) -> Account | None:
        with self.engine.begin() as connection:
            row = connection.execute(
                text(f"SELECT {COLUMNS} FROM app.account WHERE id = CAST(:id AS uuid)"),
                {"id": account_id},
            ).first()
        return None if row is None else _row(row)

    def list(self, *, search: str | None = None, limit: int = 200) -> list[Account]:
        needle = (search or "").strip().lower()
        statement = f"SELECT {COLUMNS} FROM app.account"
        parameters: dict[str, Any] = {"limit": min(limit, LISTED_MAX)}
        if needle:
            statement += (
                " WHERE lower(coalesce(email, '')) LIKE :needle"
                " OR lower(coalesce(display_name, '')) LIKE :needle OR lower(subject) LIKE :needle"
            )
            parameters["needle"] = f"%{needle}%"
        statement += " ORDER BY last_seen_at DESC LIMIT :limit"
        with self.engine.begin() as connection:
            rows = connection.execute(text(statement), parameters).all()
        return [_row(row) for row in rows]

    def update(
        self,
        account_id: str,
        *,
        actor_id: str | None,
        role: str | None = None,
        disabled: bool | None = None,
        quota_overrides: dict[str, Any] | None = None,
    ) -> Account:
        assignments: list[str] = []
        parameters: dict[str, Any] = {"id": account_id}
        if role is not None:
            assignments.append("role = :role")
            parameters["role"] = validate_role(role)
        if disabled is not None:
            assignments.append(
                "disabled_at = clock_timestamp()" if disabled else "disabled_at = NULL"
            )
        if quota_overrides is not None:
            assignments.append("quota_overrides = CAST(:overrides AS jsonb)")
            parameters["overrides"] = json.dumps(quota_overrides, sort_keys=True)
        with self.engine.begin() as connection:
            before_row = connection.execute(
                text(f"SELECT {COLUMNS} FROM app.account WHERE id = CAST(:id AS uuid) FOR UPDATE"),
                {"id": account_id},
            ).first()
            if before_row is None:
                raise QueryError("not_found")
            before = _row(before_row)
            if not assignments:
                return before
            after = _row(
                connection.execute(
                    text(
                        f"UPDATE app.account SET {', '.join(assignments)}"
                        f" WHERE id = CAST(:id AS uuid) RETURNING {COLUMNS}"
                    ),
                    parameters,
                ).one()
            )
            connection.execute(
                text(
                    "INSERT INTO app.audit_event(actor_account_id, target_account_id, action,"
                    " before, after) VALUES (CAST(:actor AS uuid), CAST(:target AS uuid),"
                    " 'account.update', CAST(:before AS jsonb), CAST(:after AS jsonb))"
                ),
                {
                    "actor": actor_id,
                    "target": account_id,
                    "before": json.dumps(_audit_view(before), sort_keys=True),
                    "after": json.dumps(_audit_view(after), sort_keys=True),
                },
            )
        return after

    def administrators(self) -> int:
        with self.engine.begin() as connection:
            value = connection.execute(
                text(
                    "SELECT count(*) FROM app.account"
                    " WHERE role = 'administrator' AND disabled_at IS NULL"
                )
            ).scalar_one()
        return int(value)
