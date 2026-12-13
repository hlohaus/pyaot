# Under --ffi the eight shim modules resolve to the real stdlib.
import binascii
import contextlib
import copy
import functools
import mimetypes
import platform
import secrets
import types


@functools.lru_cache(maxsize=8)
def square(n):
    return n * n


print(square(7), square(7), square.cache_info().hits)
print(functools.reduce(lambda a, b: a + b, [1, 2, 3], 100))
def power(base, exponent):
    return base ** exponent


print(functools.partial(power, 2)(10))


@contextlib.contextmanager
def managed(name):
    print("enter", name)
    yield name.upper()
    print("exit", name)


with managed("ffi") as value:
    print("inside", value)
with contextlib.suppress(ValueError):
    raise ValueError("hidden")
print("suppressed")

print(platform.system() == platform.uname().system)
print(len(platform.python_version_tuple()))
print(binascii.hexlify(b"ffi"), binascii.crc32(b"ffi") > 0)
print(len(secrets.token_bytes(8)), len(secrets.token_hex(4)))
print(secrets.compare_digest("abc", "abc"))
original = {"items": [1, 2]}
cloned = copy.deepcopy(original)
cloned["items"].append(3)
print(original, cloned)
namespace = types.SimpleNamespace(answer=42)
print(namespace.answer, callable(lambda: 1))
module = types.ModuleType("demo")
module.value = 5
print(module.__name__, module.value)
print(mimetypes.guess_type("index.html")[0])
