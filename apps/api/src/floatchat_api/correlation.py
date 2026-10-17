"""The correlation id every response carries (plan W4); shared by the middleware modules."""

import re
import uuid

from fastapi import Request

CORRELATION_HEADER = "X-Correlation-ID"
CORRELATION_TOKEN = re.compile(r"^[A-Za-z0-9._:-]{1,64}$")


def correlation_id(request: Request) -> str:
    supplied = request.headers.get(CORRELATION_HEADER, "")
    if CORRELATION_TOKEN.fullmatch(supplied):
        return supplied
    return str(uuid.uuid4())
