import math
import os
import time
from enum import IntEnum
from typing import NamedTuple, Union

# Conditional assign + def duplicate (Crypto.Util._raw_api)
try:
    c_ubyte = int
except ImportError:
    def c_ubyte(value):
        return value

print(c_ubyte(3))

# NamedTuple
class Point(NamedTuple):
    x: int
    y: str = "a"

p = Point(1)
print(p, p.x, p[0], p[1:], p == (1, "a"), p._asdict(),
      p._replace(y="b"), Point._fields, Point._field_defaults)
print("a" in p, p.count(1), p.index("a"))
px, py = p
print(px, py)

# math function as value + two-arg log
GCD = math.gcd
print(GCD(12, 18), math.log(8, 2))

# time.struct_time
st = time.gmtime(0)
print(isinstance(st, time.struct_time), st.tm_year, st.tm_mon,
      time.strftime("%Y-%m-%d", st))
st2 = time.struct_time((2020, 1, 2, 3, 4, 5, 3, 2, 0))
print(st2.tm_year, isinstance((2020, 1, 2, 3, 4, 5, 3, 2, 0),
                              time.struct_time))

# type union
print(isinstance("x", str | bytes), isinstance(b"x", str | bytes),
      isinstance(1, Union[str, bytes]))

# filter(None), unpack generator, dynamic tuple starred
print(", ".join(filter(None, ["a", "", "b"])))
a, b, c = (i * i for i in range(3))
print(a, b, c)
print(sorted({204, 304, *range(100, 103)}))

# class-body tuple unpack in Enum, class-body If/Delete/import
class Opcode(IntEnum):
    CONT, TEXT, BINARY = 0x00, 0x01, 0x02

print(Opcode.TEXT.value, Opcode.BINARY.value)

class WithImport:
    import json
    dumps = staticmethod(json.dumps)
    del json
    x = 1
    del x
    if False:
        y = 2
    else:
        y = 3

print(WithImport.dumps({"a": 1}), hasattr(WithImport, "x"),
      WithImport.y)

# identity decorator registration + class decorator registration
registry = {}

def register(name):
    def deco(fn):
        registry[name] = fn
        return fn
    return deco

class Loaders:
    @register("load_byte")
    def load_byte(self):
        return "loaded"

print(sorted(registry.keys()), Loaders().load_byte())

seen = []

def tag(cls):
    seen.append(cls.__name__)
    return cls

@tag
class Tagged:
    pass

print(seen)

# decorator *args forwarding on methods
def always(fn):
    def wrapper(self, *args, **kwargs):
        return fn(self, *args, **kwargs)
    return wrapper

class Bag:
    def __init__(self):
        self.items = []

    @always
    def add(self, item):
        self.items.append(item)
        return len(self.items)

print(Bag().add("x"))

# exception __reduce__, super().__init__ no-op
class MyError(Exception):
    pass

print(MyError("x").__reduce__()[1])

class Adapter:
    def __init__(self):
        super().__init__()
        self.ready = True

print(Adapter().ready)

# starred call slice, chained unpack, loop over items
def show(a, b, c):
    return (a, b, c)

values = [1, 2, 3, 4]
print(show(*values[:3]))
left, top = right, bottom = (1, 2)
print(left, top, right, bottom)
for header in {"A": "1"}.items():
    name, value = header
    print(name, value)

# bytes % formatting, bytearray extended slice, bytes(generator)
print(b"%d-%s" % (3, b"x"))
data = bytearray(b"abcdefgh")
data[::2] = b"WXYZ"
print(bytes(data))
print(bytes(i for i in range(3)))

# lambda default + lambda key with captures, min/max key
def resolve(resolver=lambda r, b: "utf-8"):
    return resolver(None, b"x")

print(resolve())
aspect = 1.5
y = 10
print(min([1, 2, 3], key=lambda n: abs(aspect - n / y)))
print(max([1, 2, 3], key=lambda n: -n))

# unpack bytes, enumerate over items, format field on Any
r, g, b = bytes.fromhex("ff8000")
print(r, g, b)
for idx, (key, val) in enumerate({"a": 1}.items()):
    print(idx, key, val)
handler = len
print("{h.__name__!r}".format(h=handler))
print("{var}".format(**{"var": "x"}))

# super().__ior__ mixin, abc register
class UpdateMixin:
    def __ior__(self, other):
        self.update(other)
        return super().__ior__(other)

class MyDict(UpdateMixin, dict):
    pass

d = MyDict(a=1)
d |= {"b": 2}
print(sorted(d.items()))

from abc import ABC

class Shape(ABC):
    pass

class Circle:
    pass

print(Shape.register(Circle) is Circle)

# os additions
print(os.fspath("a/b"))
fd = os.open(__file__, os.O_RDONLY)
print(os.fstat(fd)[6] > 0)
os.close(fd)
os.environ["PYAOT_TEST_DEL"] = "1"
del os.environ["PYAOT_TEST_DEL"]
print("PYAOT_TEST_DEL" in os.environ)

# cls(...) in ABC classmethod, __init__ only on subclass
# (Crypto.Math._IntegerBase pattern)
from abc import ABC, abstractmethod


class _Base(ABC):
    @classmethod
    def make(cls, v):
        return cls(v)

    @abstractmethod
    def val(self) -> int: ...


class _Impl(_Base):
    def __init__(self, v):
        self.v = v

    def val(self) -> int:
        return self.v


print(_Impl.make(42).val())

