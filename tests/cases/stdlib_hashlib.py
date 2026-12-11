import hashlib

print(hashlib.md5("hello".encode()).hexdigest())
print(hashlib.sha1("hello".encode()).hexdigest())
print(hashlib.sha256("hello".encode()).hexdigest())
print(hashlib.sha512("hello".encode()).hexdigest())
print(hashlib.sha224("hello".encode()).hexdigest())
print(hashlib.sha384("hello".encode()).hexdigest())
h = hashlib.sha256()
h.update("hel".encode())
h.update("lo".encode())
print(h.hexdigest(), h.name, h.digest_size, h.block_size)
print(hashlib.new("md5", "hello".encode()).hexdigest())
print(hashlib.md5("".encode()).hexdigest())
print(hashlib.sha256(("x" * 1000).encode()).hexdigest())
import warnings
warnings.warn("careful")
warnings.filterwarnings("ignore")
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
print("warnings ok")
