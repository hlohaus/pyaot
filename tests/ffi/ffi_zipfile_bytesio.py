import io
import zipfile

# Foreign (real stdlib) zipfile over a native shim BytesIO:
# repeated bound-method lookups (tell/write/seek) must not
# free the cached callback wrappers.
buf = io.BytesIO()
with zipfile.ZipFile(buf, "w") as zf:
    zf.writestr("a.txt", "hello")
    zf.writestr("b.txt", "world!")
print(len(buf.getvalue()) > 0)
buf.seek(0)
with zipfile.ZipFile(buf) as zf:
    print(zf.namelist())
    print(zf.read("a.txt"))
    print(zf.read("b.txt"))
