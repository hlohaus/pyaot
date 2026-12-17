import json
from typing import Any


def f(provider, model: str, messages: list, tool_calls=None, **kwargs):
    print(model, messages, kwargs.get("ignore_stream"), kwargs.get("proxy"))
    yield "ok"


def load() -> Any:
    return json.loads(
        '{"model": "x", "messages": [{"role": "user"}],'
        ' "ignore_stream": true}'
    )


kwargs = load()
for chunk in f("P", **{**kwargs, "model": "x", "proxy": None}):
    print(chunk)
