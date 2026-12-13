import asyncio
import json
import subprocess
import sys
import time
import socket
from typing import Annotated, Any

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.security import HTTPBearer

# ---------- FastAPI via direct ASGI calls ----------
app = FastAPI(title="t")
security = HTTPBearer(auto_error=False)


def dep():
    return "dep-value"


@app.get("/items/{item_id}")
async def get_item(item_id: int, q: str = "hi",
                   x_token: Annotated[str, Header()] = "none",
                   d: Annotated[str, Depends(dep)] = None):
    return {"item_id": item_id, "q": q, "token": x_token, "dep": d}


@app.post("/echo", status_code=201)
async def echo(payload: dict):
    return {"got": payload}


@app.get("/boom")
async def boom():
    raise HTTPException(status_code=418, detail="teapot")


@app.get("/stream")
async def stream():
    async def gen():
        yield "one\n"
        yield "two\n"
    return StreamingResponse(gen(), media_type="text/plain")


@app.get("/who")
async def who(credentials: Annotated[Any, Depends(security)] = None):
    if credentials is None:
        return {"auth": None}
    return {"auth": credentials.credentials}


async def call_asgi(application, method, path, query=b"", headers=None,
                    body=b""):
    scope = {
        "type": "http", "http_version": "1.1", "method": method,
        "scheme": "http", "path": path, "raw_path": path.encode(),
        "query_string": query,
        "headers": [(k.lower().encode(), v.encode())
                    for k, v in (headers or [])],
        "client": ("127.0.0.1", 12345), "server": ("test", 80),
    }
    sent = []
    received = [False]

    async def receive():
        if not received[0]:
            received[0] = True
            return {"type": "http.request", "body": body,
                    "more_body": False}
        return {"type": "http.disconnect"}

    async def send(message):
        sent.append((message.get("type"), message.get("status"),
                     message.get("headers"), message.get("body")))

    await application(scope, receive, send)
    status = 0
    resp_headers = {}
    resp_body = b""
    for entry in sent:
        mtype = entry[0]
        mstatus = entry[1]
        mheaders = entry[2]
        mbody = entry[3]
        if mtype == "http.response.start":
            status = mstatus
            for pair in (mheaders or []):
                k = pair[0]
                v = pair[1]
                resp_headers[(k.decode() if isinstance(k, bytes) else k).lower()] = v.decode() if isinstance(v, bytes) else v
        elif mtype == "http.response.body":
            resp_body += mbody or b"" 
    return status, resp_headers, resp_body


async def fastapi_checks():
    status, headers, body = await call_asgi(
        app, "GET", "/items/42", b"q=yo", [("X-Token", "abc")])
    print("item", status, body.decode())
    status, headers, body = await call_asgi(
        app, "GET", "/items/notint")
    print("badint", status)
    status, headers, body = await call_asgi(
        app, "POST", "/echo", b"",
        [("Content-Type", "application/json")], b'{"a": 1}')
    print("echo", status, body.decode())
    status, headers, body = await call_asgi(app, "GET", "/boom")
    print("boom", status, body.decode())
    status, headers, body = await call_asgi(app, "GET", "/stream")
    print("stream", status, repr(body.decode()))
    status, headers, body = await call_asgi(app, "GET", "/who")
    print("who-anon", status, body.decode())
    status, headers, body = await call_asgi(
        app, "GET", "/who", b"",
        [("Authorization", "Bearer secret123")])
    print("who-auth", status, body.decode())
    status, headers, body = await call_asgi(app, "GET", "/nope")
    print("missing", status)
    paths = sorted([r.path for r in app.routes
                    if r.path.startswith("/items")])
    print("routes", paths)


asyncio.run(fastapi_checks())

# ---------- uvicorn real socket serving (self-spawn) ----------
if len(sys.argv) > 1 and sys.argv[1] == "serve":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=int(sys.argv[2]),
                log_level="warning")
else:
    port = 18741
    cmd = [sys.executable]
    if sys.argv[0].endswith(".py"):
        cmd.append(sys.argv[0])
    cmd += ["serve", str(port)]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True)
    try:
        body = None
        for _ in range(100):
            try:
                sock = socket.create_connection(
                    ("127.0.0.1", port), timeout=2)
                sock.sendall(
                    b"GET /items/7?q=live HTTP/1.1\r\n"
                    b"Host: 127.0.0.1\r\nConnection: close\r\n\r\n")
                chunks = []
                while True:
                    chunk = sock.recv(65536)
                    if not chunk:
                        break
                    chunks.append(chunk)
                sock.close()
                raw = b"".join(chunks).decode()
                body = raw.split("\r\n\r\n", 1)[1]
                if "chunked" in raw.lower():
                    body = body.split("\r\n", 1)[1].rsplit(
                        "\r\n", 1)[0]
                break
            except Exception:
                time.sleep(0.1)
        print("uvicorn-live", body)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
