import binascii

print(binascii.hexlify(b"hello"))
print(binascii.hexlify(b"\x00\xff\x10"))
print(binascii.hexlify(b"abcdef", b":", 2))
print(binascii.hexlify(b"abcdef", ":", -2))
print(binascii.unhexlify(b"68656c6c6f"))
print(binascii.unhexlify("00ff10"))
print(binascii.a2b_hex(b"deadbeef"), binascii.b2a_hex(b"\xde\xad"))
print(binascii.b2a_base64(b"hello world"))
print(binascii.b2a_base64(b"hello world", newline=False))
print(binascii.b2a_base64(b""))
print(binascii.a2b_base64(b"aGVsbG8gd29ybGQ=\n"))
print(binascii.a2b_base64(b"aGVs bG8="))
print(binascii.a2b_base64("aGVsbG8="))
print(binascii.crc32(b"hello"))
print(binascii.crc32(b""))
print(binascii.crc32(b"world", binascii.crc32(b"hello ")))
print(binascii.crc32(b"hello world"))
try:
    binascii.unhexlify(b"abc")
except binascii.Error as e:
    print("Error", e, isinstance(e, ValueError))
try:
    binascii.unhexlify(b"zz")
except binascii.Error as e:
    print("Error", e)
try:
    binascii.hexlify("hello")
except TypeError as e:
    print("TypeError")
print(binascii.b2a_qp(b"hello world="))
print(binascii.a2b_qp(b"hello=20world=3D"))
print(binascii.a2b_qp(b"hello_world", header=True))
