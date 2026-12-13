import gzip
import os
import tempfile
import zipfile
import zlib

data = b"hello hello hello world" * 50
print(zlib.decompress(zlib.compress(data, 9)) == data)
print(zlib.crc32(b"hello"), zlib.adler32(b"hello"))
co = zlib.compressobj(6, zlib.DEFLATED, 31)
gz = co.compress(data)
gz += co.flush()
print(gzip.decompress(gz) == data)
print(gzip.decompress(gzip.compress(data, mtime=0)) == data)
with tempfile.TemporaryDirectory() as td:
    path = os.path.join(td, "x.zip")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("a.txt", data)
        z.writestr("dir/b.txt", "text")
    with zipfile.ZipFile(path) as z:
        print(z.namelist(), z.testzip())
        print(z.read("a.txt") == data, z.read("dir/b.txt"))
