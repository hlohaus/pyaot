# Auto-bundled (--bundle): requests + pycryptodome, the subset of
# g4f's slim extra installed in the test venv. Run isolated.
# requests + pycryptodome only (the installed subset of g4f slim).
import requests
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

data = b"hello bundled slim subset"
key = b"0123456789abcdef0123456789abcdef"
iv = b"0123456789abcdef"
ct = AES.new(key, AES.MODE_CBC, iv).encrypt(pad(data, AES.block_size))
print(unpad(AES.new(key, AES.MODE_CBC, iv).decrypt(ct), AES.block_size) == data)
session = requests.Session()
prepared = session.prepare_request(
    requests.Request("GET", "https://example.invalid/path", params={"q": "1"}))
print(prepared.method, prepared.url)
session.close()
