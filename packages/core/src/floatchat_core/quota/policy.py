"""Quota policy (ADR-0088): role defaults from the environment, per-account overrides on top."""

from dataclasses import dataclass, fields
from typing import Any

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ROUTE_CLASSES = ("interactive", "chat", "jobs", "admin")


@dataclass(frozen=True)
class QuotaPolicy:
    interactive_per_minute: int
    chat_per_minute: int
    jobs_per_minute: int
    admin_per_minute: int
    concurrent_jobs: int
    llm_tokens_per_day: int
    time_span_days: int
    area_deg2: float

    def per_minute(self, route_class: str) -> int:
        return int(getattr(self, f"{route_class}_per_minute"))

    def as_dict(self) -> dict[str, Any]:
        return {field.name: getattr(self, field.name) for field in fields(self)}


OVERRIDE_KEYS = frozenset(field.name for field in fields(QuotaPolicy))
BOUNDS: dict[str, tuple[float, float]] = {
    "interactive_per_minute": (1, 100_000),
    "chat_per_minute": (1, 100_000),
    "jobs_per_minute": (1, 100_000),
    "admin_per_minute": (1, 100_000),
    "concurrent_jobs": (0, 1_000),
    "llm_tokens_per_day": (0, 10**10),
    "time_span_days": (1, 7320),
    "area_deg2": (1, 64_800),
}


class QuotaSettings(BaseSettings):
    """Role defaults; ``QUOTA_`` environment variables override them."""

    model_config = SettingsConfigDict(env_prefix="QUOTA_", env_file=None, extra="ignore")

    researcher_interactive_per_minute: int = Field(default=120, ge=1)
    researcher_chat_per_minute: int = Field(default=20, ge=1)
    researcher_jobs_per_minute: int = Field(default=10, ge=1)
    researcher_concurrent_jobs: int = Field(default=3, ge=0)
    researcher_llm_tokens_per_day: int = Field(default=200_000, ge=0)
    researcher_time_span_days: int = Field(default=366, ge=1, le=7320)
    researcher_area_deg2: float = Field(default=20_000.0, gt=0)
    administrator_interactive_per_minute: int = Field(default=600, ge=1)
    administrator_chat_per_minute: int = Field(default=60, ge=1)
    administrator_jobs_per_minute: int = Field(default=60, ge=1)
    administrator_concurrent_jobs: int = Field(default=10, ge=0)
    administrator_llm_tokens_per_day: int = Field(default=1_000_000, ge=0)
    administrator_time_span_days: int = Field(default=366, ge=1, le=7320)
    administrator_area_deg2: float = Field(default=64_800.0, gt=0)
    admin_per_minute: int = Field(default=300, ge=1)
    # Unauthenticated public routes, per client address.
    public_per_minute: int = Field(default=60, ge=1)
    # Proxies in front of the API (Caddy, Cloudflare in Stage 8): how many X-Forwarded-For
    # hops to trust when reading the client address. 0 uses the socket peer.
    trusted_proxy_hops: int = Field(default=0, ge=0, le=5)
    window_seconds: int = Field(default=60, ge=1, le=3600)
    usage_flush_seconds: float = Field(default=10.0, gt=0, le=600)

    def defaults_for(self, role: str) -> QuotaPolicy:
        prefix = "administrator" if role == "administrator" else "researcher"

        def value(name: str) -> Any:
            return getattr(self, f"{prefix}_{name}")

        return QuotaPolicy(
            interactive_per_minute=value("interactive_per_minute"),
            chat_per_minute=value("chat_per_minute"),
            jobs_per_minute=value("jobs_per_minute"),
            admin_per_minute=self.admin_per_minute,
            concurrent_jobs=value("concurrent_jobs"),
            llm_tokens_per_day=value("llm_tokens_per_day"),
            time_span_days=value("time_span_days"),
            area_deg2=value("area_deg2"),
        )


def validate_overrides(overrides: dict[str, Any] | None) -> dict[str, Any]:
    """The subset of a policy an administrator may pin on one account."""
    clean: dict[str, Any] = {}
    for key, value in (overrides or {}).items():
        if key not in OVERRIDE_KEYS:
            raise ValueError(f"unknown quota {key}")
        if isinstance(value, bool) or not isinstance(value, int | float):
            raise ValueError(f"{key} must be a number")
        low, high = BOUNDS[key]
        if not low <= value <= high:
            raise ValueError(f"{key} must be between {low:g} and {high:g}")
        clean[key] = float(value) if key == "area_deg2" else int(value)
    return clean


def resolve_policy(
    settings: QuotaSettings, role: str, overrides: dict[str, Any] | None = None
) -> QuotaPolicy:
    base = settings.defaults_for(role).as_dict()
    base.update(validate_overrides(overrides))
    return QuotaPolicy(**base)
