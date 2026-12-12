import asyncio
import builtins
import json
from fastapi import FastAPI, Request

app = FastAPI()


def sanitize_headers(headers: dict) -> dict:
    return {
        k: ("***" if k.lower() in ("authorization",) else v)
        for k, v in headers.items()
    }


def get_tags(extra_tags):
    tags: list[str] = []

    def add(tag):
        if tag and tag not in tags:
            tags.append(tag)

    for tag in extra_tags or []:
        add(tag)
    return tags


print("tags", ",".join(get_tags(json.loads('["a", "b", "a"]'))))


class Api:
    def register(self):
        @app.middleware("http")
        async def authorization(request: Request, call_next):
            print("auth", request.headers.get("host"))
            response = await call_next(request)
            print("auth done", response.status_code)
            return response


@app.middleware("http")
async def log_requests(request: Request, call_next):
    print("log", request.url.path)
    response = await call_next(request)
    print("log done", response.status_code)
    print("sanitized", sanitize_headers(dict(response.headers)).get("content-type"))
    return response


Api().register()


@app.get("/ping")
async def ping():
    await asyncio.sleep(0)
    return {"ok": True}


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
print("status", messages[0]["status"])
print("body", messages[1].get("body", b"").decode())
