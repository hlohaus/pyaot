# type(name, bases, ns) under --ffi with a foreign str name and namespace
# key held in Any values: must not fail "type() argument 1 must be str"
# (g4f's create_custom_provider with a provider name from foreign code).
from typing import Any
from urllib.parse import urlparse


class Base:
    pass


def make(name: Any, key: Any) -> Any:
    ns = {"x": 1}
    ns[key] = 42
    return type(name, (Base,), ns)


parsed = urlparse("https://Dyn/attr")
C = make(parsed.netloc, parsed.path[1:])
print(C.__name__, C.attr, C.x, isinstance(C(), Base))
