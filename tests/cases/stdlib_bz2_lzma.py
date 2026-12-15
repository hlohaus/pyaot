import bz2
import io
import lzma
import os
import tarfile
import tempfile
import zipfile

data = b"hello hello hello, compression world!\n" * 100

for level in (1, 9):
    blob = bz2.compress(data, level)
    print(level, len(blob), blob[:4],
          bz2.decompress(blob) == data)
print(bz2.compress(b"hello hello", 1).hex())
print(bz2.decompress(bz2.compress(b"a") + bz2.compress(b"b")))
print(bz2.decompress(b""))
c = bz2.BZ2Compressor(1)
total = c.compress(b"hello ") + c.compress(b"world") + c.flush()
print(total.hex(), bz2.decompress(total))
d = bz2.BZ2Decompressor()
print(d.decompress(bz2.compress(b"abcdef"), max_length=2),
      d.needs_input, d.decompress(b"", max_length=2),
      d.decompress(b""))
d = bz2.BZ2Decompressor()
print(d.decompress(bz2.compress(b"abc") + b"junk"),
      d.eof, d.unused_data)
for bad in (b"not bz2 at all", bz2.compress(b"hi")[:10]):
    try:
        bz2.decompress(bad)
        print("no error")
    except (OSError, ValueError) as e:
        print(type(e).__name__, e)
try:
    bz2.compress(b"x", 0)
except ValueError as e:
    print("ValueError", e)

buf = io.BytesIO()
with bz2.BZ2File(buf, mode="wb",
                 compresslevel=1) as f:
    print(f.write(data), f.tell())
print(bz2.decompress(buf.getvalue()) == data)
with bz2.BZ2File(io.BytesIO(buf.getvalue()),
                 mode="rb") as f:
    print(f.readline())
    print(f.seek(0), f.read() == data)

def check_lzma(label, blob, fmt, filters):
    print(label, len(blob), blob[:6].hex(),
          lzma.decompress(blob, format=fmt,
                          filters=filters) == data)


check_lzma("default", lzma.compress(data),
           lzma.FORMAT_AUTO, None)
check_lzma("preset0", lzma.compress(data, preset=0),
           lzma.FORMAT_AUTO, None)
check_lzma("preset9", lzma.compress(data, preset=9),
           lzma.FORMAT_AUTO, None)
check_lzma("sha256",
           lzma.compress(data, check=lzma.CHECK_SHA256),
           lzma.FORMAT_AUTO, None)
check_lzma("nocheck",
           lzma.compress(data, check=lzma.CHECK_NONE),
           lzma.FORMAT_AUTO, None)
check_lzma("alone",
           lzma.compress(data, format=lzma.FORMAT_ALONE),
           lzma.FORMAT_ALONE, None)
raw_filters = [{"id": lzma.FILTER_LZMA1, "preset": 6}]
check_lzma("raw",
           lzma.compress(data, format=lzma.FORMAT_RAW,
                         filters=raw_filters),
           lzma.FORMAT_RAW, raw_filters)
check_lzma("delta", lzma.compress(
    data, filters=[{"id": lzma.FILTER_DELTA, "dist": 1},
                   {"id": lzma.FILTER_LZMA2, "preset": 6}]),
    lzma.FORMAT_AUTO, None)
check_lzma("bcj", lzma.compress(
    data, filters=[{"id": lzma.FILTER_X86},
                   {"id": lzma.FILTER_LZMA2,
                    "dict_size": 1 << 20, "lc": 3,
                    "lp": 0, "pb": 2}]),
    lzma.FORMAT_AUTO, None)
print(lzma.compress(b"hello hello", preset=1).hex())
print(lzma.decompress(lzma.compress(b"a")
                      + lzma.compress(b"b")))
print(lzma.is_check_supported(lzma.CHECK_CRC64),
      lzma.is_check_supported(99))
c = lzma.LZMACompressor(preset=1)
total = c.compress(b"hello ") + c.compress(b"world") \
    + c.flush()
print(len(total), lzma.decompress(total))
d = lzma.LZMADecompressor()
print(d.decompress(lzma.compress(b"abcdef"), max_length=2),
      d.needs_input, d.decompress(b"", max_length=2),
      d.decompress(b""))
d = lzma.LZMADecompressor()
print(d.decompress(lzma.compress(b"abc") + b"junk"),
      d.eof, d.unused_data)
for bad in (b"not xz at all", lzma.compress(b"hi")[:10]):
    try:
        lzma.decompress(bad)
        print("no error")
    except lzma.LZMAError as e:
        print("LZMAError", e)
try:
    lzma.compress(b"x", preset=10)
except lzma.LZMAError as e:
    print("LZMAError", e)
try:
    lzma.compress(b"x", format=99)
except ValueError as e:
    print("ValueError", e)

buf = io.BytesIO()
with lzma.LZMAFile(buf, mode="wb", preset=1) as f:
    print(f.write(data), f.tell())
print(lzma.decompress(buf.getvalue()) == data)
with lzma.LZMAFile(io.BytesIO(buf.getvalue()),
                   mode="rb") as f:
    print(f.readline())
    print(f.seek(0), f.read() == data)

with tempfile.TemporaryDirectory() as td:
    path = os.path.join(td, "data.txt.bz2")
    with bz2.open(path, "wt", encoding="utf-8") as f:
        f.write("héllo\nworld\n")
    with bz2.open(path, "rt", encoding="utf-8") as f:
        print(repr(f.read()))
    path = os.path.join(td, "data.txt.xz")
    with lzma.open(path, "wt", encoding="utf-8") as f:
        f.write("héllo\nworld\n")
    with lzma.open(path, "rt", encoding="utf-8") as f:
        print(repr(f.read()))

# tarfile bz2/xz wiring
for mode, magic in (("w:bz2", b"BZh"), ("w:xz", b"\xfd7zXZ")):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode=mode) as tf:
        info = tarfile.TarInfo("hello.txt")
        info.size = len(data)
        info.mtime = 0
        tf.addfile(info, io.BytesIO(data))
    raw = buf.getvalue()
    print(mode, raw[:len(magic)] == magic)
    with tarfile.open(fileobj=io.BytesIO(raw),
                      mode="r:*") as tf:
        member = tf.next()
        print(member.name,
              tf.extractfile(member).read() == data)

# zipfile ZIP_BZIP2/ZIP_LZMA wiring
for comp in (zipfile.ZIP_BZIP2, zipfile.ZIP_LZMA):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", comp) as zf:
        zf.writestr("hello.txt", data)
    raw = buf.getvalue()
    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        info = zf.getinfo("hello.txt")
        print(comp, info.compress_type,
              info.extract_version,
              zf.read("hello.txt") == data,
              zf.testzip())
