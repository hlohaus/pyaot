import os
import secrets

print(len(os.urandom(16)), type(os.urandom(4)).__name__)
print(os.urandom(0))
print(os.urandom(32) != os.urandom(32))
print(len(secrets.token_bytes()))
print(len(secrets.token_bytes(8)))
print(len(secrets.token_hex()))
print(len(secrets.token_hex(8)))
hex_token = secrets.token_hex(16)
print(all(c in "0123456789abcdef" for c in hex_token))
url_token = secrets.token_urlsafe(32)
print("=" not in url_token, len(url_token) >= 43)
print(all(c.isalnum() or c in "-_" for c in url_token))
print(0 <= secrets.randbelow(10) < 10)
print(secrets.randbelow(1))
try:
    secrets.randbelow(0)
except ValueError as e:
    print("ValueError", e)
print(0 <= secrets.randbits(8) < 256)
print(secrets.randbits(0))
print(secrets.choice([42]))
print(secrets.choice("x"))
try:
    secrets.choice([])
except IndexError as e:
    print("IndexError", e)
print(secrets.compare_digest(b"abc", b"abc"))
print(secrets.compare_digest(b"abc", b"abd"))
print(secrets.compare_digest("abc", "abc"))
print(secrets.compare_digest(b"abc", b"abcd"))
try:
    secrets.compare_digest(b"abc", "abc")
except TypeError:
    print("TypeError")
rng = secrets.SystemRandom()
print(0.0 <= rng.random() < 1.0)
print(rng.randint(5, 5))
print(rng.choice([7]))
items = [1, 2, 3, 4, 5]
rng.shuffle(items)
print(sorted(items))
