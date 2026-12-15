# **typed-dict splat into typed parameters: the mapping's value
# type is not the parameter type.  An Any/None-default parameter
# absent from a dict[str, int] must bind None, not 0; a default
# referencing a defining-module global must not resolve in the
# caller; mutable defaults are the shared default object.
import bz2
import io
import lzma
import tarfile
from typing import Any


def f(a: Any = None, b: int = 9) -> str:
    return str(a is None) + " " + str(b) + " " + repr(a)


kw = {"b": 5}
print(f(**kw))
print(f())
print(f(a="x", b=1))
kw2 = {"a": "y"}
print(f(**kw2))


def g(a: int, b: str = "d", c: Any = None) -> str:
    return str(a) + b + repr(c)


print(g(**{"a": 1}))
print(g(**{"a": 2, "b": "x", "c": [1]}))


class C:
    def __init__(self, mode: str = "rb", level: int = 9,
                 fileobj: Any = None) -> None:
        self.mode = mode
        self.level = level
        self.fileobj = fileobj


c = C(**{"level": 3})
print(c.mode, c.level, c.fileobj)


def h(items: list = []) -> int:
    items.append(1)
    return len(items)


print(h(**{"items": [1, 2]}), h(**{}), h(**{}))


def wrap(*args, **kwargs) -> str:
    return f(*args, **kwargs)


print(wrap(b=7))
print(wrap("z", 2))

# Shim signatures with Any=None parameters (preset/filters,
# fileobj) splatted from a typed dict used to garble/crash.
data = b"hello hello hello" * 10
print(len(lzma.compress(data, **{"preset": 1})))
print(len(lzma.compress(data, **{"format": lzma.FORMAT_ALONE})))
buf = io.BytesIO()
with bz2.BZ2File(buf, mode="wb", **{"compresslevel": 1}) as fh:
    print(fh.write(data))
print(bz2.decompress(buf.getvalue()) == data)
buf = io.BytesIO()
with tarfile.open(fileobj=buf, **{"mode": "w:bz2"}) as tf:
    info = tarfile.TarInfo("a.txt")
    info.size = len(data)
    info.mtime = 0
    tf.addfile(info, io.BytesIO(data))
print(buf.getvalue()[:3])
