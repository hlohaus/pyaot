"""Middlewares change a request through its scope: headers and state."""
from typing import Any

from starlette.requests import Request


def rewrite(request: Any, user: str) -> Any:
    headers = request.headers.mutablecopy()
    headers["x-user"] = user
    if "authorization" in headers:
        del headers["authorization"]
    request.scope["headers"] = headers.raw
    if hasattr(request, "_headers"):
        delattr(request, "_headers")
    return request


scope: Any = {"type": "http", "method": "GET", "path": "/", "query_string": b"",
              "headers": [(b"authorization", b"secret"), (b"x-user", b"forged"),
                          (b"x-user", b"again"), (b"accept", b"a")]}
first: Any = Request(scope)
print(first.headers["authorization"], first.headers.getlist("x-user"))
first = rewrite(first, "real")
print(first.headers.get("authorization"), first.headers.getlist("x-user"))
first.state.checked = True
second: Any = Request(scope)
print(second.headers.get("authorization"), second.headers["x-user"], second.headers["accept"])
print(second.state.checked, getattr(second.state, "other", None))
print(scope["state"])
second.state.checked = False
print(first.state.checked)
