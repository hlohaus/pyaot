try:
    import nonexistent_pkg_xyz
    HAS = True
except ImportError:
    HAS = False
print(HAS)
if HAS:
    def f():
        return 1
else:
    def f():
        return 2
print(f())
try:
    class C:
        def m(self):
            return 1
except Exception:
    class C:
        def m(self):
            return 2
print(C().m())
if True:
    class Only:
        def m(self):
            return 3
print(Only().m())
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    class Fallback:
        pass
else:
    class Fallback:
        def m(self):
            return 4
print(Fallback().m())
