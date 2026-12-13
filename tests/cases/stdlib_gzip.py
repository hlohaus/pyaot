import gzip
import io
import os
import tempfile

data = b"hello hello hello world\nsecond line\n" * 50
comp = gzip.compress(data, mtime=0)
print(comp[:10].hex(), gzip.decompress(comp) == data)
print(gzip.compress(b"hello", compresslevel=1, mtime=0)[:10].hex())
print(gzip.compress(b"hello", compresslevel=9, mtime=0)[:10].hex())
print(gzip.decompress(gzip.compress(b"one", mtime=0)
                      + gzip.compress(b"two", mtime=0)))
print(gzip.decompress(b""))
for bad in (b"not gzip", gzip.compress(b"hi", mtime=0)[:14],
            gzip.compress(b"hi", mtime=0)[:-5] + b"\x00" * 5,
            gzip.compress(b"hi", mtime=0)[:-1] + b"\x05"):
    try:
        gzip.decompress(bad)
        print("no error")
    except Exception as e:
        print(type(e).__name__, e)

buf = io.BytesIO()
with gzip.GzipFile(filename="dir/x.txt", mode="wb", fileobj=buf,
                   mtime=0, compresslevel=6) as f:
    print(f.write(data), f.tell())
print(buf.getvalue()[:19].hex())
with gzip.GzipFile(fileobj=io.BytesIO(buf.getvalue()),
                   mode="rb") as f:
    print(f.read() == data)
    print(f.seek(0), f.readline())
    print(f.tell(), f.seek(-6, 2), f.read())

buf = io.BytesIO()
f = gzip.GzipFile(fileobj=buf, mode="wb", mtime=0)
f.write(b"abc")
print(f.seek(10), f.tell())
f.close()
print(gzip.decompress(buf.getvalue()))

with tempfile.TemporaryDirectory() as td:
    path = os.path.join(td, "data.txt.gz")
    with gzip.open(path, "wt", encoding="utf-8") as f:
        f.write("héllo\nworld\n")
    with gzip.open(path, "rt", encoding="utf-8") as f:
        print(repr(f.read()))
    with gzip.open(path, "rb") as f:
        print(f.read())
    path2 = os.path.join(td, "bin.gz")
    with gzip.open(path2, "wb", compresslevel=1) as f:
        f.write(data)
    with gzip.open(path2, "rb") as f:
        print(f.read() == data, f.readline())
