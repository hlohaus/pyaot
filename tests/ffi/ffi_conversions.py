from fractions import Fraction
from collections import Counter
x: int = Fraction(3, 1)
print(x, x + 1)
y: float = Fraction(1, 2)
print(y + 0.5)
name: str = Counter("ab").most_common(1)[0][0]
print(name)
vals: list[int] = [Fraction(1, 1), Fraction(2, 1)]
print(sum(vals), vals[0] + vals[1])
d: dict[str, int] = Counter("aab")
print(d["a"], d["b"])
print(int(Fraction(7, 2)), float(Fraction(1, 4)), str(Fraction(1, 2)))
print(list(Counter("ba")), tuple(Counter("ba")))
c = Counter()
c.update(["a", "a", "b"])
print(c["a"], c["b"])
lst = [1, 2]
lst.extend(Fraction(1, 2).as_integer_ratio())
print(lst)
