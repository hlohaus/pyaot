"""fastapi.security objects awaited directly, as in a middleware."""
import asyncio
from typing import Any

from starlette.exceptions import HTTPException
from starlette.requests import Request
from fastapi.security import APIKeyHeader, HTTPBasic, HTTPBearer


def make(headers: dict) -> Any:
    raw = [(k.encode(), v.encode()) for k, v in headers.items()]
    return Request({"type": "http", "method": "GET", "path": "/", "query_string": b"", "headers": raw})


class Api:
    def __init__(self) -> None:
        self.get_key = APIKeyHeader(name="g4f-api-key")

    security = HTTPBearer(auto_error=False)
    basic_security = HTTPBasic()

    async def check(self, headers: dict) -> None:
        request = make(headers)
        try:
            print("key", await self.get_key(request))
        except HTTPException as e:
            print("key error", e.status_code)
        print("bearer", getattr(await self.security(request), "credentials", None))
        try:
            c = await self.basic_security(request)
            print("basic", c.username, c.password)
        except HTTPException as e:
            print("basic error", e.status_code)


async def main() -> None:
    api = Api()
    for headers in ({}, {"g4f-api-key": "a"}, {"authorization": "Bearer b"},
                    {"authorization": "Basic dTpw"}, {"authorization": "Basic !!"},
                    {"authorization": "Bearer"}):
        print(headers)
        await api.check(headers)


asyncio.run(main())
