"""type(x) is T, also for None and untyped values."""
from typing import Any, Optional
class A: pass
class B(A): pass
def f(q: Optional[list[int]], d: Optional[dict[str, int]], s: Optional[str], a: Optional[A], t: tuple[int, str], z: set[int]) -> None:
    print(type(q) is list, type(d) is dict, type(s) is str, type(a) is A, type(a) is B, type(t) is tuple, type(z) is set)
    print(type(q) == list, type(q) is not list, type(q) in (list, tuple), type(d) == dict)
def g(x: Any) -> None:
    print(type(x) is list, type(x) is dict, type(x) is str, type(x) is int, type(x) is bool, type(x) is A, type(x) is tuple, type(x) in (int, float), type(x).__name__)
f([1], {"a": 1}, "s", B(), (1, "a"), {1})
f(None, None, None, None, (1, "a"), {1})
for v in ([1], {"a": 1}, "s", 1, True, A(), (1,), 1.5, None):
    g(v)
n = 5
print(type(n) is int, type(1.5) is float, type(True) is bool, type(True) is int, type([1]) is list, type([1]) is tuple, type({}) is dict)
def h(x: Any, y: Any) -> None:
    t: Any = type(x)
    print(t is type(y), t is list, t is not int, t == type(y))
h([1], [2]); h(1, "a"); h(A(), B()); h(A(), A()); h(None, None)
