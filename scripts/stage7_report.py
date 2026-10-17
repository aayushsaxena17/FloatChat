"""Stage 7 gate evidence (ADR-0087 to ADR-0091): every number in the gate report comes from here.

    uv run python scripts/stage7_report.py --api-url http://127.0.0.1:8000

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
from datetime import UTC, datetime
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
            return response.status, dict(response.headers), json.loads(payload or b"null")
    except urllib.error.HTTPError as error:
        payload = error.read()
        try:
            parsed = json.loads(payload)
        except ValueError:
            parsed = payload.decode(errors="replace")[:200]
        return error.code, dict(error.headers), parsed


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
    """Burst GET /v1/auth/me until a 429 arrives; the researcher allowance is 120/min."""
    statuses: list[int] = []
    first_429: dict[str, Any] | None = None
    started = time.monotonic()
    for _ in range(200):
        status, response_headers, body = call(f"{api}/v1/auth/me", headers)
        statuses.append(status)
        if status == 429:
            first_429 = {
                "after_requests": len(statuses) - 1,
                "retry_after": response_headers.get("Retry-After"),
                "limit": response_headers.get("X-RateLimit-Limit"),
                "remaining": response_headers.get("X-RateLimit-Remaining"),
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
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        query = urllib.parse.urlencode(
            {
                "service": "floatchat-api",
                "operation": "POST /v1/chat/messages",
                "limit": 1,
                "lookback": "1h",
            }
        )
        try:
            with urllib.request.urlopen(f"{jaeger}/api/traces?{query}", timeout=10) as response:
                data = json.loads(response.read())
        except (urllib.error.URLError, ValueError):
            data = {"data": []}
        if data.get("data"):
            trace = data["data"][0]
            services = sorted({p["serviceName"] for p in trace["processes"].values()})
            traces = {
                "found": True,
                "trace_id": trace["traceID"],
                "spans": len(trace["spans"]),
                "services": services,
                "operations": sorted({s["operationName"] for s in trace["spans"]})[:12],
                "url": f"{jaeger}/trace/{trace['traceID']}",
            }
            break
        time.sleep(2)
    return {"chat": chat, "trace": traces}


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
            "www_authenticate": unauth_headers.get("WWW-Authenticate"),
        },
        "signed_in": {
            "status": me_status,
            "role": me.get("role") if isinstance(me, dict) else None,
        },
        "security_suite": None if arguments.skip_security_suite else security_suite(),
        "rate_limit": rate_limit(api, headers),
        **chat_trace(api, headers, arguments.jaeger_url.rstrip("/")),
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
