import asyncio
import builtins
from typing import Any
from fastapi import FastAPI


class TagMiddleware:
    def __init__(self, app, suffix: str = ""):
        self.app = app
        self.suffix = suffix

    async def __call__(self, scope, receive, send):
        async def send_tagged(message: dict[str, Any]):
            if message["type"] == "http.response.start":
                headers = list(message.get("headers") or [])
                headers.append((b"x-tag", self.suffix.encode()))
                message = dict(message)
                message["headers"] = headers
            await send(message)

        await self.app(scope, receive, send_tagged)


class InnerMiddleware:
    # The outer middleware's only reference to this instance is
    # its native `app` field; it must stay alive (foreign objects
    # stored in native fields are kept referenced).
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        await self.app(scope, receive, send)


app = FastAPI()
app.add_middleware(InnerMiddleware)
app.add_middleware(TagMiddleware, suffix="native")


@app.get("/ping")
async def ping():
    await asyncio.sleep(0)
    return {"ok": True}


async def stream():
    yield 1
    yield 2


print("aiter", builtins.aiter(stream()) is not None)


async def collect():
    messages = builtins.list()

    async def receive():
        return {"type": "http.request", "body": b""}

    async def send(message):
        messages.append(message)

    scope = {
        "type": "http",
        "http_version": "1.1",
        "method": "GET",
        "scheme": "http",
        "path": "/ping",
        "raw_path": b"/ping",
        "query_string": b"",
        "root_path": "",
        "headers": [(b"host", b"test")],
        "client": ("test", 1234),
        "server": ("test", 80),
    }
    await app(scope, receive, send)
    return messages


messages = asyncio.run(collect())
start = messages[0]
body = messages[1].get("body", b"")
print("status", start["status"])
print("tag", builtins.dict(start["headers"]).get(b"x-tag"))
print("body", body.decode())
