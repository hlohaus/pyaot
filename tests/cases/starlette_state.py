"""app.state and request.state take arbitrary attributes."""
from typing import Any

from starlette.datastructures import State


class Router:
    def __init__(self, suffix: str):
        self.suffix = suffix


def register(app: Any) -> None:
    app.state.router = Router(".local")
    app.state.count = 1


class App:
    def __init__(self):
        self.state = State()


app = App()
register(app)
app.state.count += 1
print(app.state.router.suffix, app.state.count)
print(hasattr(app.state, "count"), hasattr(app.state, "missing"))
print(getattr(app.state, "missing", "default"))
try:
    app.state.missing
except AttributeError:
    print("AttributeError")
del app.state.count
print(hasattr(app.state, "count"))
filled = State({"a": 1})
print(filled.a)
