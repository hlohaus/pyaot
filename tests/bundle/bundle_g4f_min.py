# Bundled (--bundle --bundle-requirements requirements-g4f-min.txt)
# and run isolated: no venv, no PYTHONPATH, fresh HOME/cache.
# Offline smoke tests for g4f's minimum requirements (min extra):
# requests, aiohttp, brotli, pycryptodome (Crypto), nest-asyncio2.
import brotli
import nest_asyncio2
import requests
import aiohttp
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

data = b"hello g4f minimum requirements"
compressed = brotli.compress(data)
print(brotli.decompress(compressed) == data, len(compressed) < len(data) + 20)

key = b"0123456789abcdef0123456789abcdef"
iv = b"0123456789abcdef"
cipher = AES.new(key, AES.MODE_CBC, iv)
ct = cipher.encrypt(pad(data, AES.block_size))
decipher = AES.new(key, AES.MODE_CBC, iv)
print(unpad(decipher.decrypt(ct), AES.block_size) == data)

session = requests.Session()
req = requests.Request("GET", "https://example.invalid/path", params={"q": "1"})
prepared = session.prepare_request(req)
print(prepared.method, prepared.url)
session.close()

timeout = aiohttp.ClientTimeout(total=5)
print(timeout.total, aiohttp.FormData is not None)
print(hasattr(nest_asyncio2, "apply"))
