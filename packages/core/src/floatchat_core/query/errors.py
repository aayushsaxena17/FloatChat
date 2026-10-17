"""Closed registry of machine-readable error codes (PRD section 13.2, plan section 5.5).

Every error that can reach a client carries one of these codes; messages are fixed text or
built from plan field names, never from request values, SQL, object keys or exception text.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType

# Detail codes: one entry per violation inside a plan_invalid error.
DETAIL_CODES = frozenset(
    {
        "unknown_field",
        "missing_field",
        "invalid_value",
        "unknown_variable",
        "unknown_region",
        "unknown_function",
        "invalid_time_range",
        "invalid_depth_range",
        "invalid_geography",
        "unbounded_request",
        "disallowed_format",
        "cost_over_budget",
        "operation_variable_mismatch",
    }
)

# Top-level codes with their HTTP status and a fixed user-visible message.
REGISTRY = MappingProxyType(
    {
        "plan_invalid": (422, "The query plan is invalid; see details."),
        "unknown_region": (422, "The named region is not in the catalogue."),
        "cost_over_budget": (422, "The estimated cost of this request exceeds the budget."),
        "coverage_missing": (422, "No committed coverage exists for the requested scope."),
        "not_found": (404, "The requested resource does not exist."),
        "method_not_allowed": (405, "The method is not allowed on this resource."),
        "invalid_cursor": (400, "The pagination cursor is invalid."),
        "invalid_parameter": (400, "A query parameter is invalid; see details."),
        "payload_too_large": (413, "The request body exceeds the configured limit."),
        "result_too_large": (422, "The result exceeds the synchronous result limit."),
        "statement_timeout": (504, "The query exceeded its time budget."),
        "execution_failed": (502, "The query could not be executed."),
        "internal_error": (500, "An internal error occurred."),
        "service_unavailable": (503, "The query service is not configured."),
        # Stage 4 (ADR-0070, ADR-0072): the assistant's own failures; the rest of the API is
        # unaffected by any of them (PRD section 22).
        "llm_unavailable": (
            503,
            "The assistant can't answer right now. The dashboard, map and profiles still "
            "work, and you can try again in a moment.",
        ),
        "llm_budget_exhausted": (
            429,
            "The assistant has used today's budget. It resumes at 00:00 UTC.",
        ),
        "chat_limit": (422, "The conversation or message exceeds a chat limit."),
        # Stage 7 (ADR-0087, ADR-0088): identity and quotas.
        "unauthenticated": (401, "Sign in to use FloatChat."),
        "forbidden": (403, "Your role does not allow this action."),
        "account_disabled": (403, "This account is disabled."),
        "auth_unavailable": (503, "Sign-in is not available right now; try again shortly."),
        "quota_exceeded": (429, "You have reached a usage limit; see Retry-After."),
        # Stage 5 (ADR-0079, ADR-0081): jobs and export artefacts.
        "job_not_found": (404, "The job does not exist or belongs to another client."),
        "job_conflict": (409, "The job cannot be changed in its current state."),
        "artefact_unavailable": (410, "The export has expired or is not available."),
        "token_invalid": (403, "The download link is invalid or has expired."),
        "jobs_unavailable": (503, "The job service is not configured."),
        # Stage 6 (ADR-0085).
        "forecast_not_found": (404, "The forecast does not exist or belongs to another client."),
    }
)


@dataclass(frozen=True)
class Detail:
    field: str
    code: str
    message: str

    def __post_init__(self) -> None:
        if self.code not in DETAIL_CODES:
            raise ValueError("unregistered detail code")

    def as_dict(self) -> dict[str, str]:
        return {"field": self.field, "code": self.code, "message": self.message}


class QueryError(Exception):
    """A client-visible failure with a registered code; safe to serialize as is."""

    def __init__(
        self,
        code: str,
        details: Sequence[Detail] = (),
        message: str | None = None,
        *,
        headers: Mapping[str, str] | None = None,
    ) -> None:
        if code not in REGISTRY:
            raise ValueError("unregistered error code")
        super().__init__(code)
        self.code = code
        self.details = tuple(details)
        self.message = message
        # Stage 7 (ADR-0088): quota rejections carry Retry-After and the rate-limit headers.
        self.headers: dict[str, str] = dict(headers or {})

    @property
    def status(self) -> int:
        return REGISTRY[self.code][0]

    @property
    def text(self) -> str:
        return self.message or REGISTRY[self.code][1]

    def as_dict(self, correlation_id: str) -> dict[str, object]:
        return {
            "error": {
                "code": self.code,
                "message": self.text,
                "details": [detail.as_dict() for detail in self.details],
                "correlation_id": correlation_id,
            }
        }
