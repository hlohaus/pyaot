b = b"hello"
print(b, len(b), b[0], b[-1], b[1:3], b[::-1])
print(b + b" world", b * 2, 2 * b"ab")
print(b"a\x00b", len(b"a\x00b"), list(b"abc"))
print(b"hello" == b"hello", b"abc" < b"abd", b"abc" == "abc")
print(104 in b, b"ell" in b, b"z" in b)
print("héllo".encode(), "héllo".encode().decode())
print(b"caf\xc3\xa9".decode())
ba = bytearray(b"abc")
ba[0] = 65
ba.append(100)
ba.extend(b"ef")
print(ba, ba.pop(), ba)
alias = ba
ba += b"!"
print(alias)
ba[1:3] = b"XYZ"
print(ba)
del ba[0]
print(ba)
print(bytes([72, 105]), bytes(3), bytearray("hi", "utf-8"))
print(b"Hello World".upper(), b"Hello".lower(), b"a b c".split())
print(b"a,b,,c".split(b","), b"  pad  ".strip(), b"xxhixx".strip(b"x"))
print(b",".join([b"a", b"b"]), b"hello".find(b"l"), b"hello".count(b"l"))
print(b"hello".startswith(b"he"), b"hello".endswith((b"lo", b"x")))
print(b"aaa".replace(b"a", b"b", 2), b"abc".center(7, b"-"))
print(b"42".zfill(5), b"-42".zfill(5), b"hi".ljust(4, b"."))
print(b"deadbeef".hex(), bytes.fromhex("de ad be ef"))
print(b"\x01\x02".hex(":"), b"\x01\x02\x03".hex(":", -1))
print((258).to_bytes(2, "big"), (258).to_bytes(2, "little"))
print(int.from_bytes(b"\x01\x02", "big"), int.from_bytes(b"\xff", "big", signed=True))
print(b"aBc".swapcase(), b"hello world".title(), b"hELLO".capitalize())
print(b"123".isdigit(), b"abc".isalpha(), b"a1".isalnum(), b" ".isspace())
print(b"ABC".isupper(), b"abc".islower(), b"abc".isascii())
print(b"one\ntwo\r\nthree".splitlines())
print(b"a=b=c".partition(b"="), b"a=b=c".rpartition(b"="))
print(b"foobar".removeprefix(b"foo"), b"foobar".removesuffix(b"bar"))
print(b"a\tb".expandtabs(4))
d = {b"key": 1}
print(d[b"key"], b"key" in d)
s = {b"a", b"b", b"a"}
print(len(s), b"a" in s)
total = 0
for byte in b"abc":
    total += byte
print(total, sum(b"abc"), sorted(b"cba"))
print(bool(b""), bool(b"x"), repr(bytearray(b"hi")))
print(b"it's", b'say "hi"', b"both ' and \"")
try:
    b"\xff".decode()
except UnicodeDecodeError:
    print("decode error")
print(b"\xffa".decode("utf-8", "ignore"), b"\xffa".decode("utf-8", "replace"))
print("héllo".encode("ascii", "ignore"), "héllo".encode("ascii", "replace"))
print(isinstance(b"x", bytes), isinstance(bytearray(), bytearray), type(b"x"))
import base64
import hashlib
print(base64.b64encode(b"hello"), base64.b64decode(b"aGVsbG8="))
print(base64.b64decode("aGVsbG8="), base64.urlsafe_b64encode(b"subjects?_d"))
print(hashlib.sha256(b"hello").hexdigest())
print(hashlib.md5(b"hello").digest().hex())
h = hashlib.sha1()
h.update(b"hel")
h.update(bytearray(b"lo"))
print(h.hexdigest(), len(h.digest()))
with open("/tmp/pyaot_test_bytes.bin", "wb") as f:
    print(f.write(b"a\x00b\nsecond"))
with open("/tmp/pyaot_test_bytes.bin", "rb") as f:
    print(f.read())
with open("/tmp/pyaot_test_bytes.bin", "rb") as f:
    print(f.readline(), f.read(3))
