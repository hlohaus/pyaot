import mmap
import os
import tempfile

print(mmap.PAGESIZE > 0, mmap.ACCESS_READ, mmap.ACCESS_WRITE,
      mmap.ACCESS_COPY, mmap.PROT_READ, mmap.PROT_WRITE,
      mmap.MAP_SHARED, mmap.MAP_PRIVATE, mmap.error is OSError)

# Anonymous mapping.
m = mmap.mmap(-1, 64)
print(len(m), m.closed)
m.write(b"hello mmap world")
print(m.tell())
m.seek(0)
print(m.read(5), m.read_byte(), m.readline())
m.seek(6)
print(m.find(b"mmap"), m.find(b"nope"), m.rfind(b"o"))
print(m[0], m[6:10], m[-1])
m[0] = 72
m[6:10] = b"MMAP"
print(m[:16])
m.move(20, 0, 5)
print(m[20:25])
m.flush()
m.madvise(mmap.MADV_NORMAL)
m.close()
print(m.closed)
try:
    m.read()
    print("no error")
except ValueError:
    print("closed ValueError")

# File-backed shared mapping: writes reach the file.
fd, path = tempfile.mkstemp(prefix="pyaot-mmap-")
try:
    os.write(fd, b"0123456789abcdef\nsecond line\n")
    with mmap.mmap(fd, 0, access=mmap.ACCESS_WRITE) as fm:
        print(len(fm), fm.size())
        print(fm.readline())
        fm.seek(0)
        fm.write(b"ABCDEF")
        fm.flush()
        print(fm[:10])
    with open(path, "rb") as f:
        print(f.read(10))
    with mmap.mmap(fd, 8, access=mmap.ACCESS_READ,
                   offset=0) as rm:
        print(rm.read(), rm[0])
        try:
            rm[0] = 65
            print("wrote read-only")
        except Exception as e:
            print("readonly", type(e).__name__)
    # Copy-on-write does not reach the file.
    with mmap.mmap(fd, 0, access=mmap.ACCESS_COPY) as cm:
        cm[0] = 90
        print(cm[:4])
    with open(path, "rb") as f:
        print(f.read(4))
    # Resize grows the file.
    with mmap.mmap(fd, 0) as gm:
        gm.resize(64)
        print(len(gm))
        gm.seek(60)
        gm.write(b"end!")
        gm.flush()
    print(os.path.getsize(path))
finally:
    os.close(fd)
    os.unlink(path)

try:
    mmap.mmap(-1, 0)
    print("no error")
except OSError as e:
    print("empty OSError")
try:
    mmap.mmap(-1, -1)
    print("no error")
except OverflowError:
    print("negative OverflowError")
