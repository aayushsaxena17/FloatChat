"""A bearer token for scripts that call the API (Stage 7, ADR-0087).

    uv run python scripts/dev_token.py                 # prints a researcher token from Dex
    uv run python scripts/dev_token.py --user admin    # the development administrator

Scripts use :func:`bearer_headers`: ``FLOATCHAT_API_TOKEN`` when set (any provider), otherwise
the password grant against the dev stack's Dex issuer with the static development users. The
development passwords are not secrets (infra/dex/config.yaml).
"""

import argparse
import base64
import json
import os
import urllib.error
import urllib.parse
import urllib.request

USERS = {
    "researcher": ("researcher@floatchat.local", "floatchat-researcher"),
    "admin": ("admin@floatchat.local", "floatchat-admin"),
}
CLIENT_ID = "floatchat-web"


def dex_issuer() -> str:
    return os.environ.get("DEX_ISSUER") or (
        f"http://127.0.0.1:{os.environ.get('DEX_PORT', '5556')}/dex"
    )


def password_grant(issuer: str, user: str = "researcher", timeout: float = 20) -> str:
    login, password = USERS[user]
    body = urllib.parse.urlencode(
        {
            "grant_type": "password",
            "username": login,
            "password": password,
            "scope": "openid profile email offline_access",
        }
    ).encode()
    basic = base64.b64encode(f"{CLIENT_ID}:".encode()).decode()
    request = urllib.request.Request(
        issuer.rstrip("/") + "/token",
        data=body,
        headers={
            "Authorization": f"Basic {basic}",
            "Content-Type": "application/x-www-form-urlencoded",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            token = json.loads(response.read())["access_token"]
    except urllib.error.URLError as error:
        raise SystemExit(
            f"No token: the issuer at {issuer} did not answer ({error}). Set "
            "FLOATCHAT_API_TOKEN when the API uses another provider."
        ) from None
    assert isinstance(token, str)
    return token


def bearer_headers(user: str = "researcher") -> dict[str, str]:
    token = os.environ.get("FLOATCHAT_API_TOKEN") or password_grant(dex_issuer(), user)
    return {"Authorization": f"Bearer {token}"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--user", choices=sorted(USERS), default="researcher")
    parser.add_argument("--issuer", default=None, help="defaults to the dev stack's Dex")
    arguments = parser.parse_args()
    print(password_grant(arguments.issuer or dex_issuer(), arguments.user))


if __name__ == "__main__":
    main()
