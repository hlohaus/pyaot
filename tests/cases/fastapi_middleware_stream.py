"""@app.middleware("http") passes a streamed response on chunk by chunk."""
import asyncio
import contextvars
from typing import Any

from fastapi import BackgroundTasks, FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse

app = FastAPI()
events: list[str] = []
current: contextvars.ContextVar[str] = contextvars.ContextVar("current", default="unset")


@app.middleware("http")
async def outer(request: Request, call_next: Any) -> Any:
    token = current.set(request.url.path)
    try:
        response = await call_next(request)
    except ValueError as error:
        return JSONResponse({"error": str(error)}, status_code=500)
    finally:
        current.reset(token)
    response.headers["x-outer"] = "1"
    return response


@app.middleware("http")
async def inner(request: Request, call_next: Any) -> Any:
    if request.url.path == "/blocked":
        return JSONResponse({"blocked": True}, status_code=403)
    response = await call_next(request)
    if request.url.path == "/replaced":
        return JSONResponse({"replaced": response.status_code})
    if request.url.path == "/tee":
        source = response.body_iterator

        async def tee() -> Any:
            async for chunk in source:
                events.append("tee")
                yield chunk
        response.body_iterator = tee()
    return response


async def words(count: int, fail: bool = False) -> Any:
    try:
        for i in range(count):
            events.append(f"produce {i} {current.get()}")
            yield f"w{i} "
            await asyncio.sleep(0.02)
        if fail:
            raise KeyError("late")
    finally:
        events.append("closed")


@app.get("/stream")
async def stream() -> Any:
    return StreamingResponse(words(3), media_type="text/event-stream", headers={"x-inner": "2"})


@app.get("/tee")
async def tee_route() -> Any:
    return StreamingResponse(words(2), media_type="text/plain")


@app.get("/replaced")
async def replaced() -> Any:
    return StreamingResponse(words(50), media_type="text/plain")


@app.get("/json")
async def plain(tasks: BackgroundTasks) -> Any:
    tasks.add_task(events.append, "background")
    return {"path": current.get()}


@app.get("/error")
async def error() -> Any:
    raise ValueError("broken")


@app.post("/echo")
async def echo(request: Request) -> Any:
    return {"body": (await request.body()).decode()}


async def call(path: str, method: str = "GET", body: bytes = b"", leave: bool = False) -> None:
    events.clear()
    parts: list[bytes] = []
    sent = [False]
    head: dict[str, Any] = {}

    async def receive() -> Any:
        if not sent[0]:
            sent[0] = True
            return {"type": "http.request", "body": body, "more_body": False}
        await asyncio.sleep(60)
        return {"type": "http.disconnect"}

    async def send(message: Any) -> None:
        if message["type"] == "http.response.start":
            head["status"] = message["status"]
            for key, value in message["headers"]:
                if key.startswith(b"x-") or key == b"content-type":
                    head[key.decode()] = value.decode()
        elif message.get("body"):
            events.append("receive " + message["body"].decode())
            parts.append(message["body"])
            if leave:
                raise OSError("gone")

    scope: Any = {"type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1", "method": method,
                  "scheme": "http", "path": path, "raw_path": path.encode(), "query_string": b"",
                  "root_path": "", "headers": [], "client": ("127.0.0.1", 1), "server": ("127.0.0.1", 80)}
    try:
        await app(scope, receive, send)
    except OSError as failure:
        print("raised", failure)
    print(method, path, sorted((k, str(v)) for k, v in head.items()), b"".join(parts))
    if path != "/replaced":
        print("  ", events)
    else:
        print("  ", len(events) < 20, "closed" in events)


async def main() -> None:
    for path in ("/stream", "/tee", "/json", "/error", "/blocked", "/replaced"):
        await call(path)
    await call("/echo", "POST", b"hello")
    await call("/stream", leave=True)


asyncio.run(main())
