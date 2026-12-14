# A typing alias imported under try/except (a typeobj value
# "typing.Annotated") passed to foreign code must resolve in typing,
# not builtins (g4f.api: "module 'builtins' has no attribute
# 'typing.Annotated'").
import inspect

try:
    from typing import Annotated
except ImportError:
    class Annotated:
        pass


def handler(x: Annotated[int, "meta"]) -> int:
    return x


print(inspect.isclass(type(Annotated)), repr(Annotated).startswith("typing.Annotated"))
print(handler(3))
