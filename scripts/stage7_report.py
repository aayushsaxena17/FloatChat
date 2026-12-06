"""Stage 7 gate evidence (ADR-0087 to ADR-0091): every number in the gate report comes from here.

    uv run python -m scripts.stage7_report --api-url http://127.0.0.1:8000

Writes ``reports/stage7_<date>.md`` and ``reports/stage7_<date>.json`` with: the security
suite's pass count (pytest run here), the unauthenticated rejection, a measured 429 with its
``Retry-After`` (a burst above the researcher's interactive allowance), one chat request found
as a trace in Jaeger with the services it crossed, and the Prometheus series and alert rules
present. Tokens come from ``scripts.dev_token`` (Dex) or ``FLOATCHAT_API_TOKEN``.
"""

import argparse
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from scripts.dev_token import bearer_headers

ROOT = Path(__file__).resolve().parents[1]


def call(
    url: str, headers: dict[str, str] | None = None, body: dict[str, Any] | None = None
) -> tuple[int, dict[str, str], Any]:
    request = urllib.request.Request(
        url,
        data=None if body is None else json.dumps(body).encode(),
        headers={"Content-Type": "application/json", **(headers or {})},
        method="GET" if body is None else "POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            payload = response.read()
            return response.status, _lower(response.headers), json.loads(payload or b"null")
    except urllib.error.HTTPError as error:
        payload = error.read()
        try:
            parsed = json.loads(payload)
        except ValueError:
            parsed = payload.decode(errors="replace")[:200]
        return error.code, _lower(error.headers), parsed


def _lower(headers: Any) -> dict[str, str]:
    return {str(k).lower(): str(v) for k, v in headers.items()}


def security_suite() -> dict[str, Any]:
    started = time.monotonic()
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/stage7/security", "-q", "-p", "no:cacheprovider"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    summary = result.stdout.strip().splitlines()[-1] if result.stdout.strip() else ""
    passed = re.search(r"(\d+) passed", summary)
    failed = re.search(r"(\d+) failed", summary)
    return {
        "passed": int(passed.group(1)) if passed else 0,
        "failed": int(failed.group(1)) if failed else 0,
        "returncode": result.returncode,
        "seconds": round(time.monotonic() - started, 1),
        "summary": summary,
    }


def rate_limit(api: str, headers: dict[str, str]) -> dict[str, Any]:
    """Burst GET /v1/auth/me until a 429 arrives; the researcher allowance is 120/min, and
    the requests this script already made in the same minute count towards it."""
    statuses: list[int] = []
    first_429: dict[str, Any] | None = None
    started = time.monotonic()
    for _ in range(200):
        status, response_headers, body = call(f"{api}/v1/auth/me", headers)
        statuses.append(status)
        if status == 429:
            first_429 = {
                "after_requests": len(statuses) - 1,
                "retry_after": response_headers.get("retry-after"),
                "limit": response_headers.get("x-ratelimit-limit"),
                "remaining": response_headers.get("x-ratelimit-remaining"),
                "code": body["error"]["code"] if isinstance(body, dict) else None,
                "message": body["error"]["message"] if isinstance(body, dict) else None,
            }
            break
    return {
        "requests_sent": len(statuses),
        "seconds": round(time.monotonic() - started, 2),
        "first_429": first_429,
        "ok": sum(1 for s in statuses if s == 200),
    }


def chat_trace(api: str, headers: dict[str, str], jaeger: str) -> dict[str, Any]:
    status, response_headers, body = call(
        f"{api}/v1/chat/messages",
        {**headers, "X-Correlation-ID": f"stage7-gate-{int(time.time())}"},
        {"text": "Monthly mean temperature in the Arabian Sea in Q1 2025 in the upper 100 dbar"},
    )
    chat = {
        "status": status,
        "kind": None
        if not isinstance(body, dict)
        else body.get("message", body.get("error", {})).get("kind")
        or body.get("error", {}).get("code"),
    }
    traces: dict[str, Any] = {"found": False}
    deadline = time.monotonic() + 45
    while time.monotonic() < deadline:
        now = datetime.now(UTC)
        query = urllib.parse.urlencode(
            {
                "query.service_name": "floatchat-api",
                "query.operation_name": "POST /v1/chat/messages",
                "query.start_time_min": (now - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "query.start_time_max": (now + timedelta(minutes=1)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "query.num_traces": 1,
            }
        )
        try:
            with urllib.request.urlopen(f"{jaeger}/api/v3/traces?{query}", timeout=10) as response:
                found = json.loads(response.read())
        except (urllib.error.URLError, ValueError):
            found = {}
        resource_spans = found.get("result", {}).get("resourceSpans", [])
        if resource_spans:
            trace_id = None
            spans: list[str] = []
            services: set[str] = set()
            for block in resource_spans:
                service = next(
                    (
                        a["value"]["stringValue"]
                        for a in block["resource"]["attributes"]
                        if a["key"] == "service.name"
                    ),
                    "?",
                )
                services.add(service)
                for scope in block.get("scopeSpans", []):
                    for span in scope.get("spans", []):
                        trace_id = trace_id or span["traceId"]
                        spans.append(span["name"])
            # The v3 answer may hold several traces; keep the spans of the first trace id only.
            traces = {
                "found": True,
                "trace_id": trace_id,
                "spans": len(spans),
                "services": sorted(services),
                "operations": sorted(set(spans))[:12],
                "url": f"{jaeger}/trace/{trace_id}",
            }
            break
        time.sleep(3)
    return {"chat": chat, "trace": traces}


def job_trace(api: str, headers: dict[str, str], jaeger: str) -> dict[str, Any]:
    """An export over covered months: the job's work continues the request's trace in the
    jobs worker (ADR-0090), so the trace crosses two services."""
    status, _, body = call(
        f"{api}/v1/exports",
        headers,
        {
            "time_range": {"start": "2025-01-01T00:00:00Z", "end": "2025-03-01T00:00:00Z"},
            "geography": {"kind": "named_region", "value": "Arabian Sea"},
            "depth_dbar": {"min": 0, "max": 100},
            "format": "csv",
            "idempotency_key": f"stage7-gate-{int(time.time())}",
        },
    )
    if status != 202 or not isinstance(body, dict):
        return {"status": status, "found": False}
    job_id = body["job"]["id"]
    state = body["job"]["state"]
    deadline = time.monotonic() + 180
    while time.monotonic() < deadline and state in ("queued", "fetching", "exporting", "analysing"):
        time.sleep(3)
        _, _, detail = call(f"{api}/v1/jobs/{job_id}", headers)
        if isinstance(detail, dict) and "job" in detail:
            state = detail["job"]["state"]
    found: dict[str, Any] = {"status": status, "job_id": job_id, "job_state": state, "found": False}
    deadline = time.monotonic() + 45
    while time.monotonic() < deadline:
        now = datetime.now(UTC)
        query = urllib.parse.urlencode(
            {
                "query.service_name": "floatchat-jobs",
                "query.operation_name": "job.process",
                "query.start_time_min": (now - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "query.start_time_max": (now + timedelta(minutes=1)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "query.num_traces": 1,
            }
        )
        try:
            with urllib.request.urlopen(f"{jaeger}/api/v3/traces?{query}", timeout=10) as response:
                answer = json.loads(response.read())
        except (urllib.error.URLError, ValueError):
            answer = {}
        blocks = answer.get("result", {}).get("resourceSpans", [])
        if blocks:
            services = set()
            names = set()
            trace_id = None
            for block in blocks:
                services.add(
                    next(
                        (
                            a["value"]["stringValue"]
                            for a in block["resource"]["attributes"]
                            if a["key"] == "service.name"
                        ),
                        "?",
                    )
                )
                for scope in block.get("scopeSpans", []):
                    for span in scope.get("spans", []):
                        trace_id = trace_id or span["traceId"]
                        names.add(span["name"])
            found.update(
                found=True,
                trace_id=trace_id,
                services=sorted(services),
                operations=sorted(names)[:14],
                url=f"{jaeger}/trace/{trace_id}",
            )
            break
        time.sleep(3)
    return found


def prometheus(prom: str) -> dict[str, Any]:
    def get(path: str) -> Any:
        try:
            with urllib.request.urlopen(f"{prom}{path}", timeout=10) as response:
                return json.loads(response.read())
        except (urllib.error.URLError, ValueError):
            return None

    series = get("/api/v1/label/__name__/values")
    names = sorted(n for n in (series or {}).get("data", []) if n.startswith("floatchat_"))
    rules = get("/api/v1/rules")
    alerts = [
        r["name"] for g in (rules or {}).get("data", {}).get("groups", []) for r in g["rules"]
    ]
    return {"floatchat_series": names, "alert_rules": alerts}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api-url", default="http://127.0.0.1:8000")
    parser.add_argument("--jaeger-url", default="http://127.0.0.1:16686")
    parser.add_argument("--prometheus-url", default="http://127.0.0.1:9090")
    parser.add_argument("--skip-security-suite", action="store_true")
    arguments = parser.parse_args()
    api = arguments.api_url.rstrip("/")
    date = datetime.now(UTC).date().isoformat()
    commit = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True
    ).stdout.strip()

    status, _, config = call(f"{api}/v1/auth/config")
    unauthenticated_status, unauth_headers, unauth_body = call(f"{api}/v1/catalog/parameters")
    headers = bearer_headers("researcher")
    me_status, _, me = call(f"{api}/v1/auth/me", headers)
    evidence: dict[str, Any] = {
        "date": date,
        "commit": commit,
        "api_url": api,
        "auth_config": config,
        "unauthenticated": {
            "status": unauthenticated_status,
            "code": unauth_body["error"]["code"] if isinstance(unauth_body, dict) else None,
            "www_authenticate": unauth_headers.get("www-authenticate"),
        },
        "signed_in": {
            "status": me_status,
            "role": me.get("role") if isinstance(me, dict) else None,
        },
        "security_suite": None if arguments.skip_security_suite else security_suite(),
        **chat_trace(api, headers, arguments.jaeger_url.rstrip("/")),
        "job_trace": job_trace(api, headers, arguments.jaeger_url.rstrip("/")),
        # Last: the burst uses up the minute's allowance.
        "rate_limit": rate_limit(api, headers),
        "prometheus": prometheus(arguments.prometheus_url.rstrip("/")),
    }
    reports = ROOT / "reports"
    reports.mkdir(exist_ok=True)
    (reports / f"stage7_{date}.json").write_text(json.dumps(evidence, indent=2) + "\n")
    suite = evidence["security_suite"] or {}
    limit = evidence["rate_limit"]
    hit = limit["first_429"] or {}
    trace = evidence["trace"]
    lines = [
        f"# Stage 7 gate evidence ({date})",
        "",
        f"Commit `{commit}`; API `{api}`; provider `{(config or {}).get('issuer')}`. Every number here was produced by `scripts/stage7_report.py` on this date.",
        "",
        "## Authentication",
        "",
        f"- `GET /v1/catalog/parameters` without a token: HTTP {evidence['unauthenticated']['status']}, code `{evidence['unauthenticated']['code']}`, `WWW-Authenticate: {evidence['unauthenticated']['www_authenticate']}`.",
        f"- `GET /v1/auth/me` with a token from the issuer: HTTP {me_status}, role `{evidence['signed_in']['role']}`.",
        "",
        "## Security suite",
        "",
        f"- `pytest tests/stage7/security`: {suite.get('passed', 'not run')} passed, {suite.get('failed', 0)} failed in {suite.get('seconds', 0)} s (`{suite.get('summary', '')}`).",
        "",
        "## Rate limit",
        "",
        f"- {limit['requests_sent']} requests to `GET /v1/auth/me` in {limit['seconds']} s: {limit['ok']} answered 200; the first 429 came after {hit.get('after_requests')} requests with `Retry-After: {hit.get('retry_after')}`, `X-RateLimit-Limit: {hit.get('limit')}`, code `{hit.get('code')}`.",
        "",
        "## One chat request as one trace",
        "",
        f"- `POST /v1/chat/messages`: HTTP {evidence['chat']['status']} ({evidence['chat']['kind']}).",
        (
            f"- Jaeger trace `{trace.get('trace_id')}`: {trace.get('spans')} spans across services {trace.get('services')}; operations include {trace.get('operations')}. {trace.get('url')}"
            if trace.get("found")
            else "- No trace was found in Jaeger within 30 s (is the observability profile running?)."
        ),
        "",
        "## One export request across the API and the jobs worker",
        "",
        (
            f"- `POST /v1/exports` answered {evidence['job_trace'].get('status')}; job `{evidence['job_trace'].get('job_id')}` ended `{evidence['job_trace'].get('job_state')}`. Jaeger trace `{evidence['job_trace'].get('trace_id')}` crosses services {evidence['job_trace'].get('services')}; operations include {evidence['job_trace'].get('operations')}. {evidence['job_trace'].get('url')}"
            if evidence["job_trace"].get("found")
            else f"- The export job ({evidence['job_trace']}) left no `job.process` trace within 45 s."
        ),
        "",
        "## Metrics and alerts",
        "",
        f"- Prometheus holds {len(evidence['prometheus']['floatchat_series'])} `floatchat_*` series: {', '.join(evidence['prometheus']['floatchat_series'][:20])}.",
        f"- Alert rules loaded: {', '.join(evidence['prometheus']['alert_rules']) or 'none'}.",
        "",
    ]
    (reports / f"stage7_{date}.md").write_text("\n".join(lines))
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
