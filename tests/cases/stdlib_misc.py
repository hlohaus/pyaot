import base64
import sys
import uuid
from base64 import b64encode, b64decode
from sys import platform
from uuid import uuid4

# uuid4: a str in canonical v4 format in pyaot (a UUID in CPython,
# hence str() to normalise)
u = str(uuid.uuid4())
print(len(u), u[8], u[13], u[14], u[18], u[23])
print(u[19] in "89ab")
hexdigits = "0123456789abcdef-"
print(all(c in hexdigits for c in u))
print(uuid4() != uuid4())
print(str(uuid.uuid4()).count("-"))

# sys
print(sys.platform in ("linux", "darwin", "win32"))
print(platform == sys.platform)
print(len(sys.argv) >= 1, sys.argv[1:] == [])
print(sys.maxsize > 2 ** 62)
print(sys.byteorder in ("little", "big"))
if False:
    sys.exit(1)
    sys.exit("message")
    sys.exit()

# base64: str in, str out in pyaot; encode()/decode() keep this
# identical under CPython (where the values are bytes)
print(base64.b64encode("hello".encode()).decode())
print(b64encode("".encode()).decode() == "")
print(b64encode("héllo wörld".encode()).decode())
print(base64.b64decode("aGVsbG8=".encode()).decode())
print(b64decode(b64encode("round trip!".encode())).decode())
print(base64.urlsafe_b64encode("subjects?_d".encode()).decode())
print(base64.urlsafe_b64decode("c3ViamVjdHM_X2Q=".encode()).decode())
print(base64.b64decode("aGVs bG8=\n".encode()).decode())
try:
    print(base64.b64decode("!!!".encode(), validate=True).decode())
except ValueError:
    print("caught validate")
try:
    print(base64.b64decode("a".encode()).decode())
except ValueError:
    print("caught padding")

# str.encode()/decode() are the identity in pyaot (UTF-8 str)
print("héllo".encode().decode())
print("plain".encode("utf-8").decode())
