import os
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
pem = key.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption(),
)
# A freshly generated RSA key's PEM length is not fixed: DER integer
# encodings gain/lose leading zero bytes depending on the random key
# material (observed 912, 916 and 920 bytes for 1024-bit keys), so
# printing len(pem) makes native-vs-CPython output differ randomly.
# Assert the deterministic properties instead, including that the
# foreign bytes object is written in full and reads back unchanged.
print(pem.startswith(b"-----BEGIN PRIVATE KEY-----\n"))
print(pem.endswith(b"-----END PRIVATE KEY-----\n"))
print(len(pem) > 900)
path = "key_write_test.pem"
with open(path, "wb") as f:
    written = f.write(pem)
print("written", written == len(pem))
print("size", os.path.getsize(path) == len(pem))
with open(path, "rb") as f:
    print("roundtrip", f.read() == pem)
os.remove(path)
