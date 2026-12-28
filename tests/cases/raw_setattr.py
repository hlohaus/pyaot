"""object.__setattr__ / super().__setattr__ inside a class with its own __setattr__."""
from typing import Any



class Box:
    _data: Any

    def __init__(self, data: Any):
        object.__setattr__(self, "_data", data)

    def __setattr__(self, name, value):
        self._data[name] = value

    def __getattr__(self, name):
        if name in self._data:
            return self._data[name]
        raise AttributeError(name)


class Frozen:
    size: int

    def __init__(self, size: int):
        super().__setattr__("size", size)

    def __setattr__(self, name, value):
        raise AttributeError("frozen: " + name)


data: Any = {}
box = Box(data)
box.a = 1
print(box.a, data, hasattr(box, "b"))
frozen = Frozen(3)
print(frozen.size)
try:
    frozen.size = 4
except AttributeError as e:
    print(e)
print(frozen.size)
object.__setattr__(frozen, "size", 5)
print(frozen.size)
