import os
import time

# Any values passed to native shim calls must be unboxed, not
# passed as PyAny struct bits (memory corruption).
vals = [1, "bar", 2.5, b"bytes"]
y = vals[1]
print(os.path.join(y, "baz"))
print(os.path.join("/tmp", y, "qux.txt"))
print(os.path.relpath(y))
print(os.path.basename(os.path.join("/a", y)))
print(os.path.dirname(os.path.join("/a", y)))
n = vals[0]
print(os.urandom(n + 3) is not None, len(os.urandom(4)))
time.sleep(0.0)
f = open(os.path.join("/tmp", y + "_any_unbox.txt"), "w")
f.write("hi")
f.close()
print(open("/tmp/bar_any_unbox.txt").read())
os.remove("/tmp/bar_any_unbox.txt")
mode = vals[1]
print(os.path.exists("/tmp"), os.path.isabs("/tmp"))
data = vals[3]
import base64
print(base64.b64encode(data))
print(base64.b64decode(base64.b64encode(data)))
