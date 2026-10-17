"""The authenticated caller as the routes see it (ADR-0087)."""

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

ROLES = ("researcher", "administrator")
BEARER_MAX_CHARS = 8192


@dataclass(frozen=True)
class Principal:
    account_id: str
    issuer: str
    subject: str
    role: str
    email: str | None = None
    email_verified: bool = False
    display_name: str | None = None
    quota_overrides: Mapping[str, Any] = field(default_factory=dict)

    @property
    def administrator(self) -> bool:
        return self.role == "administrator"

    def as_dict(self) -> dict[str, Any]:
        return {
            "account_id": self.account_id,
            "subject": self.subject,
            "role": self.role,
            "email": self.email,
            "email_verified": self.email_verified,
            "display_name": self.display_name,
        }
