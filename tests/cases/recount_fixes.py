import asyncio
import hashlib
import hmac
import json
import base64
import os
import random
import re
import tempfile
from dataclasses import dataclass, field
from typing import Dict, NewType


# __getattribute__ dispatch (typed + Any access, virtual attr)
class Lazy:
    def __init__(self):
        self.real = 41

    def __getattribute__(self, name):
        if name == "virtual":
            return 42
        return super().__getattribute__(name)


lazy = Lazy()
print(lazy.real, lazy.virtual)
any_lazy = [lazy][0]
print(any_lazy.real, any_lazy.virtual)


# typing Dict base + NewType
class ErrorData(Dict):
    pass


err = ErrorData()
err["code"] = 7
print(dict(err), isinstance(err, dict))
UserId = NewType("UserId", int)
print(UserId(5))


# isinstance with a conditional-import class, guarded
has_uvloop = False
loop = object()
if has_uvloop:
    print(isinstance(loop, uvloop.Loop))
print("guarded isinstance ok")


# non-ASCII regex character classes
print(re.findall(r'["“\']([^"”\']{2,80})["”\']', "say “hello” and 'bye'"))
print(re.findall(r"[éü]+", "café über"))
print(re.findall(r"[^“]+", "a“b"))


# dataclasses.field(default_factory=..., repr=False, init=False)
@dataclass
class Config:
    name: str
    items: list = field(default_factory=list)
    tag: str = field(default="x", repr=False)
    cache: list = field(default_factory=list, init=False)


cfg_a = Config("a")
cfg_a.items.append(1)
cfg_b = Config("b")
print(cfg_a, cfg_b.items, cfg_b.cache, cfg_a.tag)


# base64 b32/b16
for data in [b"", b"f", b"fo", b"foo", b"foobar"]:
    enc = base64.b32encode(data)
    print(enc, base64.b32decode(enc) == data)
print(base64.b16encode(b"foo"), base64.b16decode(b"666F6F"))


# os.walk / normcase / samefile
with tempfile.TemporaryDirectory() as tmp:
    os.mkdir(os.path.join(tmp, "sub"))
    with open(os.path.join(tmp, "a.txt"), "w") as f:
        f.write("a")
    with open(os.path.join(tmp, "sub", "b.txt"), "w") as f:
        f.write("b")
    for root, dirs, files in os.walk(tmp):
        rel = root[len(tmp):] or "/"
        print(rel, sorted(dirs), sorted(files))
    print([r[len(tmp):] or "/" for r, _d, _f in
           os.walk(tmp, topdown=False)])
print(os.path.normcase("/Tmp/X"), os.path.samefile("/tmp", "/tmp"))


# random.choices / sample (shape only; sequences differ)
random.seed(1)
picked = random.choices("abc", k=10)
print(len(picked), all(c in "abc" for c in picked))
print(sorted(random.sample([1, 2, 3, 4, 5], 5)))
print(len(set(random.sample("abcdef", 4))))


# **expr to fixed parameters + filter_none pattern
def filter_none(**kwargs):
    return {k: v for k, v in kwargs.items() if v is not None}


def make_completion(a=1, b=2, c=3):
    print(a, b, c)


make_completion(**filter_none(b=20, c=None))
make_completion(**({"a": 10} if True else {}))
print({"a": 1, "b": None}, [1, None, "x"])


# local variable reassigned to a different type
def parse_hunk(text):
    old_start = text
    old_start = int(old_start) - 1
    return old_start


print(parse_hunk("10"))


# __iter__ returning an Any iterator
class Bag:
    def __init__(self, items):
        self.items = items

    def __iter__(self):
        return iter(self.items)


print([x for x in Bag([1, 2, 3])], list(Bag(["x", "y"])))


# asyncio subprocess + wrap_future + exceptions namespace
async def amain():
    proc = await asyncio.create_subprocess_shell(
        "echo shell-out; echo shell-err >&2; exit 3",
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        stdin=asyncio.subprocess.DEVNULL)
    out, err = await proc.communicate()
    print(out, err, proc.returncode)
    from concurrent.futures import Future as CFuture
    cf = CFuture()
    wrapped = asyncio.wrap_future(cf)
    cf.set_result(42)
    print(await asyncio.shield(wrapped))
    try:
        raise asyncio.exceptions.CancelledError()
    except asyncio.CancelledError:
        print("cancelled-caught")


asyncio.run(amain())


# json default= (typed, nested, literal) + runtime TypeError
class Auth:
    def __init__(self):
        self.token = "abc"
        self.n = 3

    def get_dict(self):
        return {"token": self.token, "n": self.n}


def to_json(obj):
    return obj.get_dict() if hasattr(obj, "get_dict") else str(obj)


print(json.dumps(Auth(), default=to_json))
print(json.dumps({"a": Auth()}, default=to_json))
print(json.dumps([Auth(), 1], default=to_json))
try:
    print(json.dumps(Auth()))
except TypeError:
    print("TypeError True")


# hashlib constructor as hmac digestmod value
print(hmac.new(b"", b"a=1", hashlib.sha256).hexdigest())


# del slice of an Any-held list mutates the original
def trim(result):
    del result[1:3]
    return result


print(trim([0, 1, 2, 3, 4]))
xs = [0, 1, 2, 3, 4, 5]
ys = [xs][0]
del ys[::2]
print(xs)


# default object repr shape (address differs run to run)
class Widget:
    pass


w = Widget()
print(str(w).startswith("<"), "Widget object at " in str(w))
print(repr(w).startswith("<"), "Widget object at " in repr(w))


# re.sub callable whose generated code contains braces
class Repl:
    def __call__(self, m):
        d = {"x": m.group(0).upper()}
        return d["x"] + "!"


print(re.sub(r"[a-z]+", Repl(), "ab cd"))
print(re.sub(r"\d+", lambda m: "{" + m.group(0) + "}", "a12b3"))


# hashlib sha3 family + parameter type widening
import hashlib as _hashlib

for _name in ("sha3_224", "sha3_256", "sha3_384", "sha3_512"):
    print(_name, _hashlib.new(_name, b"abc").hexdigest())
print(_hashlib.sha3_512(b"").hexdigest())
_h = _hashlib.sha3_256()
_h.update(b"a" * 200)
_h.update(b"b" * 200)
print(_h.hexdigest(), _h.digest_size, _h.block_size, _h.name)


class _Conv:
    def __init__(self, token: str, characterID: str = 1):
        self.token = token
        self.characterID = characterID


print(_Conv("t").characterID, _Conv("t", "x").characterID)


def _get_nested(data, path, default=""):
    return default


print(_get_nested([], [1], ""), _get_nested([], [8], 0))


# json.JSONDecoder raw_decode/decode + JSONEncoder
_dec = json.JSONDecoder()
print(_dec.raw_decode('{"a": [1, 2]} trailing'))
print(_dec.decode('[1, "x", null]'))
import json.decoder as _json_decoder

print(_json_decoder.JSONDecoder().raw_decode("  [3]rest", 2))
_enc = json.JSONEncoder()
print(_enc.encode({"b": 1}))
print("".join(_enc.iterencode([1, 2])))
try:
    print(_dec.decode("{bad"))
except json.JSONDecodeError:
    print("decode-error")
try:
    print(_dec.raw_decode("nope"))
except _json_decoder.JSONDecodeError:
    print("raw-decode-error")


# async with on a conditional fallback class (constructor raises)
class _Fallback:
    def __init__(self, *args, **kwargs):
        raise ImportError("not available")


async def _amain2():
    try:
        async with _Fallback() as _session:
            print("never")
    except ImportError:
        print("import-error")

    class _Plain:
        pass

    try:
        async with _Plain():
            print("never2")
    except TypeError:
        print("type-error")


asyncio.run(_amain2())
