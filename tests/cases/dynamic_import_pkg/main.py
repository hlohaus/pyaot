import importlib
import sys
import types

for name in ["a", "b", "missing"]:
    try:
        m = importlib.import_module(f"pkg.{name}")
        print(name, m.Widget().name())
    except ImportError:
        print(name, "ImportError")
print(sorted(k for k in sys.modules if k.startswith("pkg")))
m = sys.modules["pkg.b"]
print(m.Widget().name(), m.__name__, sys.modules["pkg.b"] is m)

class Lazy(types.ModuleType):
    pass

sys.modules["pkg.b"].__class__ = Lazy
print(sys.modules["pkg.b"].__class__.__name__)
try:
    raise ModuleNotFoundError("nope")
except ImportError:
    print("caught")
