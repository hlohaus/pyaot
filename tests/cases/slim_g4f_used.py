# Paths g4f (slim/min) actually uses: bytes/bytearray encoding
# forms, bytes(range), sum of lists (websockets header parsing),
# nested-class decorators (Crypto SelfTest), optional imports
# (bs4 html5lib / uvicorn watchfiles), socket constants.
# html5lib/watchfiles/pytest are not installed for CPython
# here, so those sections print fallback lines there; native
# exercises the shims.
from typing import Any

print(bytes("héllo", "utf-8"))
print(bytearray("héllo", encoding="utf-8", errors="strict"))
enc = "ascii"
print(bytes("abc", enc))
print(bytes("héllo", "latin-1"))


def enc_any(x: Any) -> Any:
    return bytes(x, encoding="ascii")


print(enc_any("xy"))
try:
    enc_any(123)
except TypeError:
    print("TypeError")
print(bytes(range(5)))
print(bytearray(range(0, 10, 3)))
ba = bytearray(b"abc")
ba.reverse()
print(ba)


def from_bytes(byte_string, byteorder="big"):
    if byteorder == "little":
        byte_string = bytearray(byte_string)
        byte_string.reverse()
        return bytes(byte_string)
    return byte_string


print(from_bytes(b"ab", "little"))
print(sum([[1], [2, 3]], []))
print(sum([["a"], ["b"]], []))
print(sum((x for x in [[1], [2]]), []))

try:
    import html5lib
    from html5lib.constants import namespaces

    print(html5lib is None)
    print(namespaces["html"])
except ImportError:
    print(False)
    print("http://www.w3.org/1999/xhtml")
try:
    import watchfiles

    print(watchfiles.Change.added)
except ImportError:
    print(1)

import socket

print(socket.SOL_SOCKET, socket.SO_REUSEADDR, socket.AF_INET6)
srv = socket.create_server(("127.0.0.1", 0))
print(srv.getsockname()[0])
srv.close()

try:
    import pytest

    def make():
        class T:
            @pytest.mark.parametrize("x", [1, 2])
            def test_x(self, x):
                return x

        return T

    print(make()().test_x(5))
except ImportError:
    print(5)

import csv
import io

Dyn = type("Dyn", (), {"x": 1})
buf = io.StringIO()
writer = csv.writer(buf)
writer.writerow(["a", "b"])
print(buf.getvalue(), end="")
