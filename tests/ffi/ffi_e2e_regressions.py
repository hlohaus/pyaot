# Regressions from compiling real g4f entries end-to-end (--ffi).
# Uses fastapi/flask/pydantic from the gpt4free test venv.
import json
import os
import tempfile

from fastapi import FastAPI
from flask import Flask
from pydantic import BaseModel


# os.environ.get with a non-str default, converted with float().
print(float(os.environ.get("PYAOT_E2E_UNSET_XYZ", 30)))
print(float(os.environ.get("PYAOT_E2E_UNSET_XYZ", "30") or 30))


# Native super() under --ffi stays native.
class Base:
    def greet(self):
        return "base"


class Child(Base):
    def greet(self):
        return super().greet() + "+child"


print(Child().greet())


# Native class attribute holding an instance of the class itself.
class Stamp:
    def __init__(self, value):
        self.value = value


Stamp.min = Stamp(1)
Stamp.max = Stamp(9)
print(Stamp.min.value, Stamp.max.value)


# json.load/json.dump with a native file object.
fd, path = tempfile.mkstemp(suffix=".json")
os.close(fd)
with open(path, "w") as f:
    json.dump({"a": [1, 2]}, f)
with open(path) as f:
    print(json.load(f))
os.unlink(path)


# globals() under --ffi sees module-level names.
marker = 41
print(globals().get("marker"), globals().get("missing_xyz"))


# Pydantic model with a forward reference to a sibling model.
class Choice(BaseModel):
    text: str


class Completion(BaseModel):
    choices: list[Choice]


print(Completion(choices=[{"text": "hi"}]).choices[0].text)


# Nested FastAPI handlers (closures) keep a real signature, so
# route registration can introspect them.
def register(app):
    @app.websocket("/ws")
    async def ws_handler(websocket):
        pass

    @app.get("/hello")
    def hello(name: str = "world"):
        return {"hello": name}

    return app


api = register(FastAPI())
print(sorted(r.path for r in api.routes if r.path in ("/ws", "/hello")))


# Flask: the same bound method registered for two routes keeps one
# identity (endpoint), and dict-iteration keys reach foreign code
# as strings.
class Site:
    def index(self):
        return "index"

    def chat(self):
        return "chat"


site = Site()
routes = {
    "/": {"function": site.index},
    "/index": {"function": site.index},
    "/chat": {"function": site.chat},
}
gui = Flask(__name__)
for route in routes:
    gui.add_url_rule(route, view_func=routes[route]["function"])
print(sorted(str(r) for r in gui.url_map.iter_rules()))


# A real pathlib.PosixPath from foreign code converts to the
# native shim Path when assigned to a Path-annotated parameter.
from pathlib import Path


def join_path(p: Path) -> Path:
    return p / "x"


foreign_path = eval("__import__('pathlib').Path('/tmp')")
print(join_path(foreign_path))
print(join_path(Path("/var")))
