import io
import os
import tempfile
import zipfile

data = b"hello hello hello world" * 50
buf = io.BytesIO()
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("a.txt", data)
    z.writestr("dir/b.txt", "text data")
    zi = zipfile.ZipInfo("c.bin", date_time=(2020, 1, 2, 3, 4, 6))
    zi.external_attr = 0o644 << 16
    zi.comment = b"member comment"
    z.writestr(zi, bytes([i for i in range(256)]))
    z.writestr("empty/", b"")
    z.comment = b"archive comment"
archive = buf.getvalue()
print(zipfile.is_zipfile(io.BytesIO(archive)),
      zipfile.is_zipfile(io.BytesIO(b"not a zip")))
with zipfile.ZipFile(io.BytesIO(archive)) as z:
    print(z.namelist())
    print(z.comment, z.testzip())
    info = z.getinfo("c.bin")
    print(info.filename, info.file_size, info.date_time,
          info.compress_type, oct(info.external_attr >> 16),
          info.comment, info.is_dir())
    print(z.getinfo("empty/").is_dir())
    print(z.read("a.txt") == data, z.read("dir/b.txt"))
    print(z.read(info) == bytes([i for i in range(256)]))
    with z.open("a.txt") as f:
        print(f.read(5), f.tell(), f.seek(0), f.readline()[:5])
    try:
        z.read("missing.txt")
    except KeyError as e:
        print("KeyError", e.args[0])

buf = io.BytesIO()
with zipfile.ZipFile(buf, "w") as z:
    with z.open("stream.txt", "w") as f:
        f.write(b"streamed ")
        f.write(b"data here")
    z.writestr("stored.txt", b"stored bytes")
with zipfile.ZipFile(buf, "a") as z:
    z.writestr("appended.txt", b"appended")
with zipfile.ZipFile(io.BytesIO(buf.getvalue())) as z:
    print(z.namelist())
    print(z.read("stream.txt"), z.read("appended.txt"))
    info = z.getinfo("stored.txt")
    print(info.compress_type, info.compress_size, info.file_size)

try:
    zipfile.ZipFile(io.BytesIO(b"not a zip at all........"))
except zipfile.BadZipFile as e:
    print("BadZipFile", e)
try:
    zipfile.ZipFile(io.BytesIO(), "w", compression=99)
except NotImplementedError as e:
    print("NotImplementedError", e)

with tempfile.TemporaryDirectory() as td:
    src = os.path.join(td, "src.txt")
    with open(src, "wb") as f:
        f.write(data)
    archive_path = os.path.join(td, "out.zip")
    with zipfile.ZipFile(archive_path, "w",
                         zipfile.ZIP_DEFLATED) as z:
        z.write(src, arcname="src.txt")
        z.writestr("../evil.txt", b"evil")
        z.writestr("ok/inner.txt", b"inner")
    out_dir = os.path.join(td, "extracted")
    with zipfile.ZipFile(archive_path) as z:
        print(os.path.relpath(str(z.extract("src.txt", out_dir)),
                              out_dir))
        z.extractall(out_dir)
    found = []
    stack = [out_dir]
    while stack:
        root = stack.pop()
        for name in os.listdir(root):
            full = os.path.join(root, name)
            if os.path.isdir(full):
                stack.append(full)
            else:
                found.append(os.path.relpath(full, out_dir))
    print(sorted(found))
    with open(os.path.join(out_dir, "src.txt"), "rb") as f:
        print(f.read() == data)
