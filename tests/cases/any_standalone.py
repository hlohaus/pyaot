from typing import Any
x: Any = 1
print(x + 1)
y = [1, "two", 3.5, None, True]
print(y)
print(y[1], len(y))
d = {"a": 1, "b": "two"}
print(d["b"], d)
s = {1, "x"}
print(sorted([str(v) for v in s]))
z: Any = "hi"
print(z.upper(), z * 2)
print(x == 1, x < 2, "two" in y)

def show(x: Any):
    print(x, type(x).__name__, isinstance(x, int), bool(x))
show(5); show("hi"); show([1, "a"]); show(None); show(2.5)
vals: list[Any] = [3, 1, "x", 2.0]
print(len(vals), vals[0] + vals[3], vals[-1])
vals.append("y"); vals[0] = 10
print(vals)
for v in vals:
    print(v)
print(sum([1, 2.5, 3]))
print(sorted([3, 1, 2]))
mixed = [1, "a", 2]
print([str(v) for v in mixed])
d: dict[str, Any] = {"a": 1, "b": [1, 2]}
print(d["b"][1], list(d.keys()))
print(int("42"), float(3), str(9), bool(0))
x: Any = 17
print(x // 5, x % 5, x ** 2, -x, abs(-x), x > 10)
print("%d-%s" % (x, "ok"))
print(f"{x:05d}")
def add(a, b):
    return a + b
f: Any = add
print(f(2, 3), callable(f))
g = len
print(g([1, 2, 3]))
print(min(3, 7), max([1, 9, 4]))
s: Any = "Hello World"
print(s.lower().split(), s[0:5], s[::-1])
print(1 in [1, "a"], "a" in {"a": 1})
t: Any = (1, "two")
print(t[1], len(t))
print(list("abc"), tuple([1, 2]), set([1, 1, 2]))
