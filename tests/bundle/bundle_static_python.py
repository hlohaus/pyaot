# --static-python: libpython linked statically, stdlib embedded
# in the bundle; the binary must run isolated with no system
# libpython/stdlib (runner also checks readelf NEEDED).
import brotli
import hashlib
import json
import sqlite3
import ssl

print("sqlite", sqlite3.sqlite_version)
print("ssl", ssl.OPENSSL_VERSION.split()[0])
print("sha256", hashlib.sha256(b"x").hexdigest())
print("json", json.dumps({"a": [1, 2, 3]}))
print("brotli", brotli.decompress(brotli.compress(b"hello")).decode())
