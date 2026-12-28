# except clauses whose class is only known at run time.
import importlib
from typing import Any
from runtime_except_pkg import errs


def module() -> Any:
    return importlib.import_module("runtime_except_pkg.errs")


def one(n: int) -> str:
    m = module()
    try:
        m.fail(n)
    except m.Base as e:
        return "base " + str(e)
    return "ok"


def many(n: int) -> str:
    m = module()
    try:
        m.fail(n)
    except (m.Base, ValueError):
        return "caught"
    return "ok"


def held(n: int) -> str:
    kinds: Any = (errs.Base, KeyError)
    try:
        errs.fail(n)
    except kinds as e:
        return "held " + type(e).__name__
    return "ok"


for f in (one, many, held):
    for n in range(4):
        try:
            print(f.__name__, n, f(n))
        except Exception as e:
            print(f.__name__, n, "escaped", type(e).__name__)


class Own(OSError):
    pass


def kinds(which: int) -> Any:
    return [OSError, (ValueError, LookupError), Exception][which]


def called(n: int, which: int) -> str:
    try:
        if n == 0:
            raise Own("own")
        if n == 1:
            raise FileNotFoundError("nofile")
        if n == 2:
            raise IndexError("index")
        raise errs.Sub("sub")
    except kinds(which) as e:
        assert isinstance(e, kinds(which))
        return type(e).__name__
    except RuntimeError:
        return "no"


for n in range(4):
    for which in range(3):
        try:
            print(n, which, called(n, which))
        except Exception as e:
            print(n, which, "escaped", type(e).__name__, e)


import json
import socket
import struct

try:
    json.JSONDecoder().decode("{bad")
except json.JSONDecodeError:
    print("decoder")
try:
    struct.unpack("<I", b"x")
except struct.error:
    print("struct.error")
try:
    raise socket.timeout("slow")
except socket.timeout:
    print("socket.timeout")
