# Optional-import fallback definitions: import binding competing
# with a conditional def/class, tuple handlers, function-level
# optional imports, builtin container base fallback.
import sys

try:
    from json import dumps
except ImportError:
    def dumps(obj):
        return "fallback"

print(dumps({"a": 1}))

try:
    from math import sqrt
except ImportError:
    def sqrt(x):
        return -1.0

print(sqrt(16.0))

try:
    from collections import UserDict as D
except ImportError:
    class D(dict):
        pass

d = D()
d["a"] = 1
print(d["a"], len(d))

try:
    import nonexistent_xyz_pyaot
    HAS = True
except (ImportError, ModuleNotFoundError):
    HAS = False

print(HAS)


def probe():
    try:
        import nonexistent_xyz_pyaot
        return "has"
    except ImportError:
        return "fallback"


print(probe())
print(sys.version_info[0] >= 3, sys.version_info.major)

if sys.version_info[0] >= 3:
    class Foo:
        def v(self):
            return "new"
else:
    class Foo:
        def v(self):
            return "old"

print(Foo().v())
