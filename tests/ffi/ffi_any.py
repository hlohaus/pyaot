from typing import Any

x: Any = 1
print(x, type(x).__name__)
x = "hi"
print(x, x.upper())
xs: list[Any] = [1, "a", 2.5, None, True]
print(xs)
d: dict[str, Any] = {"a": 1, "b": "two"}
print(d["a"] + 1, d["b"].upper())
mixed = [1, "a"]
print(mixed, len(mixed))
