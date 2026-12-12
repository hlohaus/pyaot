# Regressions from compiling a real g4f entry end-to-end.
import json
from typing import Optional


# Class-body names are visible to later class-body statements.
class Site:
    url = "https://example.invalid"
    screenshot = f"{url}/shot.png"
    host = url.split("/")[2]


print(Site.screenshot, Site.host)


# A function returning json.loads(...) on one path and None on
# another has an Any return type, not void.
def load_maybe(text):
    if text:
        return json.loads(text)
    return None


print(load_maybe('{"a": 1}'), load_maybe(""))


# Optional[float] parameters accept None.
def timeout_or(value: Optional[float]) -> float:
    if value is None:
        return 30.0
    return value


print(timeout_or(None), timeout_or(1.5))


# A comprehension whose element expression is void (set.add).
seen = set()
ignored = [seen.add(x) for x in [1, 2, 2, 3]]
print(sorted(seen), ignored)


# sum() over an Any iterable (from json.loads).
print(sum(json.loads("[1, 2, 3]")))


# Truthiness of an Optional container parameter (None or a dict).
def snapshot(frames=None):
    return json.dumps(frames or {})


print(snapshot(), snapshot({"a": 1}))


# Iterating a typed dict where the loop variable is used as Any.
def show(value):
    print("route", value)


routes: dict[str, dict[str, object]] = {
    "/chat": {"function": "chat"},
    "/agent": {"function": "agent"},
}
for route in sorted(routes):
    show(route)
    print(routes[route]["function"])


# A module-level function whose name is also assigned in a
# conditional branch (defined-ness flag sharing).
def log(message):
    print("log", message)


log("hello")


# Incompatible comparison raises TypeError like CPython.
try:
    print("a" < 1.5)
except TypeError:
    print("TypeError")
