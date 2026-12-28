"""A dependency on a function of an enclosing scope is not a query parameter."""
import asyncio
from typing import Any

from fastapi import Depends, FastAPI, Security


def build() -> Any:
    app = FastAPI()
    limit = 7

    def check(token: str = "") -> str:
        return token

    @app.get("/depends")
    def first(c: str = Depends(check)):
        return {"c": c}

    @app.get("/security")
    def second(c: str = Security(check)):
        return {"c": c}

    @app.get("/plain")
    def third(size: int = limit):
        return {"size": size}

    return app


async def get(app: Any, path: str, query: bytes) -> None:
    scope: Any = {"type": "http", "http_version": "1.1", "method": "GET",
                  "scheme": "http", "path": path, "raw_path": path.encode(),
                  "query_string": query, "headers": [],
                  "client": ("test", 1234), "server": ("test", 80)}
    sent: Any = []

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message: Any):
        sent.append(message)

    await app(scope, receive, send)
    body = b"".join([m.get("body", b"") for m in sent])
    print(path, query.decode(), sent[0]["status"], body.decode())


async def main() -> None:
    app = build()
    for path in ("/depends", "/security"):
        await get(app, path, b"c=forged&token=t")
        await get(app, path, b"c=forged")
    await get(app, "/plain", b"")
    await get(app, "/plain", b"size=3")


asyncio.run(main())
