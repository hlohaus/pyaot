"""None next to numbers in tuples of a list, and tuples of mixed rows."""
from typing import Any
def main() -> None:
    for k, v in [("a", 1), ("b", None)]:
        print(k, v)
    for k, w in (("a", 1.5), ("b", None), ("c", 2)):
        print(k, w)
    pairs = [("a", 1), ("b", None)]
    for k, x in pairs:
        print(k, x, x is None)
    print({k: v for k, v in [("a", True), ("b", None)] if v is not None})
    print([v for _, v in [("a", 1), ("b", None)]], pairs)
    y = [1, None, 2]
    print(y, [z is None for z in y])
    for k, s in [("a", "x"), ("b", None)]:
        print(k, s)
main()
def more(flag: bool):
    if flag:
        return "x", 1
    return "y", None
def third() -> None:
    for v in (1, None, "s", 2.5):
        print(v)
    print(sorted(list((3, 1, 2))), [x for x in (1, None)], list((1, "b")))
    print(len(set((1, "b", 1))), "b" in set((1, "b")), sorted(set((2, 1, 2))), list((1, 2)))
    print(more(True), more(False))
    a, b = more(False)
    print(a, b)
    row = ("p", None)
    row = ("q", 5)
    print(row)
    d = {"m": ("a", 1), "n": ("b", None)}
    print(d["n"], d["m"][1])
    total = 0
    for _, n in [("a", 1), ("b", None), ("c", 3)]:
        if n is not None:
            total += n
    print(total)
third()
