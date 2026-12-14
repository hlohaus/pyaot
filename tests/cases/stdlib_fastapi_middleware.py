import asyncio
from typing import Any
from fastapi import FastAPI, Request

for kwargs in [{}, {"docs_url": "/api-docs"}, {"docs_url": None},
               {"openapi_url": None}]:
    print([r.path for r in FastAPI(**kwargs).routes])

app = FastAPI(title="t")

@app.middleware("http")
async def add_header(request: Request, call_next):
    body = await request.body()
    print("mw", request.method, request.url.path, body)
    response = await call_next(request)
    response.headers["x-mw"] = "1"
    print("mw status", response.status_code)
    return response

@app.post("/echo")
async def echo(payload: dict):
    return {"got": payload}

@app.get("/hi")
async def hi():
    return {"hi": True}

async def call(method, path, body=b""):
    scope = {"type": "http", "http_version": "1.1", "method": method,
             "scheme": "http", "path": path, "raw_path": path.encode(),
             "query_string": b"",
             "headers": [(b"host", b"test"),
                         (b"content-type", b"application/json"),
                         (b"content-length", str(len(body)).encode())],
             "client": ("test", 1234), "server": ("test", 80)}
    sent: Any = []
    received = [False]
    async def receive():
        if not received[0]:
            received[0] = True
            return {"type": "http.request", "body": body,
                    "more_body": False}
        return {"type": "http.disconnect"}
    async def send(message: Any):
        sent.append((message.get("type"), message.get("status"),
                     message.get("headers"), message.get("body")))
    await app(scope, receive, send)
    status = 0
    headers: Any = {}
    resp_body = b""
    for entry in sent:
        if entry[0] == "http.response.start":
            status = entry[1]
            for pair in (entry[2] or []):
                k = pair[0]
                v = pair[1]
                headers[(k.decode() if isinstance(k, bytes) else k).lower()] = \
                    v.decode() if isinstance(v, bytes) else v
        elif entry[0] == "http.response.body":
            resp_body += entry[3] or b""
    print(status, headers.get("x-mw"), resp_body.decode())

asyncio.run(call("POST", "/echo", b'{"a": 1}'))
asyncio.run(call("GET", "/hi"))
print("middleware count", len(app.user_middleware))
