import asyncio
from typing import Annotated, List, Optional

from fastapi import Depends, FastAPI, Header, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field


Messages = List[dict]


class Config(BaseModel):
    model: str = Field(default="")
    provider: Optional[str] = None
    messages: Messages = Field(
        examples=[[{"role": "user", "content": ""}]])
    stream: bool = False


app = FastAPI()


class Api:
    security = HTTPBearer(auto_error=False)

    def register(self, app):
        prefix = "/v1"

        @app.post("/v1/chat/completions")
        @app.post("/{mode}/{provider:path}/chat/completions")
        async def chat_completions(
            config: Config,
            request: Request = None,
            credentials: Annotated[
                HTTPAuthorizationCredentials,
                Depends(Api.security)] = None,
            mode: str | None = None,
            provider: str | None = None,
            x_user: Annotated[str | None, Header()] | None = None,
        ):
            print("handler", prefix, config.model, config.provider,
                  config.stream, mode, provider, config.messages)
            print("dump", config.model_dump(exclude_none=True))
            return {"ok": True, "model": config.model}


Api().register(app)


async def call(path, body):
    scope = {"type": "http", "http_version": "1.1", "method": "POST",
             "scheme": "http", "path": path,
             "raw_path": path.encode(), "query_string": b"",
             "headers": [(b"content-type", b"application/json")],
             "client": ("127.0.0.1", 12345), "server": ("test", 80)}
    state = [False]

    async def receive():
        if not state[0]:
            state[0] = True
            return {"type": "http.request", "body": body,
                    "more_body": False}
        return {"type": "http.disconnect"}

    async def send(message):
        print("send", message.get("type"), message.get("status"),
              message.get("body"))

    await app(scope, receive, send)


asyncio.run(call(
    "/v1/chat/completions",
    b'{"model":"mock-model","provider":"http://127.0.0.1:18099/v1",'
    b'"messages":[{"role":"user","content":"hi"}]}'))
c = Config(model="m", messages=[])
print(c.model, c.provider, c.stream, c.model_dump())
