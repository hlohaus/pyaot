"""float()/int() of text, round() of floats, numbers or None."""
from typing import Any, Optional


def f(s: str) -> str:
    try:
        return str(float(s))
    except ValueError as e:
        return "VE " + str(e)


def g(s: str, base: int = 10) -> str:
    try:
        return str(int(s, base))
    except ValueError as e:
        return "VE " + str(e)


def dyn(kind: Any, s: Any) -> str:
    try:
        return str(kind(s))
    except ValueError as e:
        return "VE " + str(e)


for s in ["x", "", " ", "1x", " 1.5 ", "nan", "-inf", "infinity", "1_000.5",
          "0x10", "1__0", "_1", "1_", "1_0", "1e5", ".5", "5.", "+3", "1e",
          "nan(1)", "1.5 2", "\n7\t", "-", "1._5"]:
    print(repr(s), f(s), "|", g(s), "|", dyn(float, s), "|", dyn(int, s))
print(g("0x_1f", 16), g("0x1f", 0), g("0b1_0", 0), g("zz", 36), g("z", 16))


def q(x: float, n: int) -> float:
    return round(x, n)


def dyn_round(x: Any, n: Any) -> Any:
    fn: Any = round
    return fn(x, n)


print(q(113 / 160, 4), q(2.675, 2), q(1.005, 2), q(0.5, 0), q(2.5, 0))
print(q(1234.5, -1), q(1e300, 2), q(-0.00004, 4), q(1.5, 400), q(5e-324, 323))
print(dyn_round(2.675, 2), q(float("inf"), 2), q(float("nan"), 1))


def opt(x: float) -> str:
    s = x if x >= 0 else None
    return str(s)


def opt_int(x: int) -> Optional[int]:
    return x if x > 0 else None


def fill(d: dict[str, Any], x: int) -> Any:
    d["v"] = x if x > 1 else None
    d["t"] = round(x / 3, 2) if x else None
    return d


print(opt(1.5), opt(-1.0), opt_int(3), opt_int(0), fill({}, 0), fill({}, 5))
print([i if i % 2 else None for i in range(4)])
