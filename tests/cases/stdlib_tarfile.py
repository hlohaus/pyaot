import io
import os
import shutil
import tarfile

root = "/tmp/pyaot_tar_test"
if os.path.islink(root + "/extracted/src/link"):
    os.unlink(root + "/extracted/src/link")
if os.path.islink(root + "/src/link"):
    os.unlink(root + "/src/link")
if os.path.exists(root):
    shutil.rmtree(root)
os.makedirs(root + "/src/sub")
f = open(root + "/src/sub/f.txt", "w")
f.write("content\n")
f.close()
f = open(root + "/src/top.txt", "w")
f.write("top")
f.close()
os.symlink("top.txt", root + "/src/link")

for fmt, label in [(tarfile.USTAR_FORMAT, "ustar"),
                   (tarfile.GNU_FORMAT, "gnu"),
                   (tarfile.PAX_FORMAT, "pax")]:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=fmt) as tf:
        for name, data in [("a.txt", b"hello\n"),
                           ("dir/b.bin", bytes([i for i in range(64)])),
                           ("x" * 60 + "/" + "y" * 60 + ".txt",
                            b"long"),
                           ("uni-\u00fc.txt",
                            "h\u00e9llo".encode("utf-8"))]:
            info = tarfile.TarInfo(name)
            info.size = len(data)
            info.mtime = 1700000000
            info.mode = 0o640
            tf.addfile(info, io.BytesIO(data))
        link = tarfile.TarInfo("link")
        link.type = tarfile.SYMTYPE
        link.linkname = "a.txt"
        link.mtime = 1700000000
        tf.addfile(link)
    raw = buf.getvalue()
    print(label, len(raw) % 512)
    with tarfile.open(fileobj=io.BytesIO(raw)) as tf:
        print(label, tf.getnames())
        member = tf.getmember("a.txt")
        print(label, member.size, oct(member.mode),
              member.mtime, member.isfile(), member.isdir())
        print(label, tf.extractfile("a.txt").read())
        print(label, tf.extractfile("uni-\u00fc.txt").read())
        print(label, tf.getmember("link").issym(),
              tf.getmember("link").linkname)
        print(label, [m.name for m in tf])

# gzip + add() + extractall with the data filter
with tarfile.open(root + "/out.tar.gz", "w:gz") as tf:
    tf.add(root + "/src", arcname="src")
print("is_tarfile", tarfile.is_tarfile(root + "/out.tar.gz"),
      tarfile.is_tarfile(root + "/src/top.txt"))
with tarfile.open(root + "/out.tar.gz", "r:*") as tf:
    print(sorted(tf.getnames()))
    tf.extractall(root + "/extracted", filter="data")
f = open(root + "/extracted/src/sub/f.txt")
print("extracted", repr(f.read()))
f.close()
print("link target",
      os.readlink(root + "/extracted/src/link"))

# append mode and gettarinfo
with tarfile.open(root + "/app.tar", "w") as tf:
    info = tarfile.TarInfo("one.txt")
    info.size = 3
    tf.addfile(info, io.BytesIO(b"one"))
with tarfile.open(root + "/app.tar", "a") as tf:
    info = tarfile.TarInfo("two.txt")
    info.size = 3
    tf.addfile(info, io.BytesIO(b"two"))
with tarfile.open(root + "/app.tar") as tf:
    print("append", tf.getnames(),
          tf.extractfile("two.txt").read())
with tarfile.open(root + "/info.tar", "w") as tf:
    info = tf.gettarinfo(root + "/src/top.txt", "top.txt")
print("gettarinfo", info.name, info.size, info.isfile(),
      oct(info.mode))

# data filter rejects parent traversal
buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w") as tf:
    info = tarfile.TarInfo("../evil.txt")
    info.size = 1
    tf.addfile(info, io.BytesIO(b"x"))
with tarfile.open(fileobj=io.BytesIO(buf.getvalue())) as tf:
    try:
        tf.extractall(root + "/evil", filter="data")
        print("evil extracted")
    except tarfile.OutsideDestinationError:
        print("evil rejected")

# tobuf round trip
info = tarfile.TarInfo("buf.txt")
info.size = 5
info.mtime = 1700000000
parsed = tarfile.TarInfo.frombuf(info.tobuf(), "utf-8",
                                "surrogateescape")
print("tobuf", parsed.name, parsed.size, parsed.mtime,
      parsed.type == tarfile.REGTYPE)
print("formats", tarfile.USTAR_FORMAT, tarfile.GNU_FORMAT,
      tarfile.PAX_FORMAT, tarfile.DEFAULT_FORMAT)
os.unlink(root + "/extracted/src/link")
os.unlink(root + "/src/link")
shutil.rmtree(root)
