# dict() over dict-subclass instances (mapping protocol), plus
# isinstance/issubclass against the builtin base.
from typing import Any


class MyDict(dict):
    pass


d = MyDict()
d["a"] = 1
d["b"] = 2
print(dict(d))
print(dict(MyDict(a=1)))
print(dict(d, c=3))
print(isinstance(d, dict), isinstance(d, MyDict))
print(issubclass(MyDict, dict))
print(list(d), len(d), d.get("a"))
print(dict([("x", 1), ("y", 2)]))
print(dict({"p": 9}))
x: Any = d
print(dict(x), isinstance(x, dict))
