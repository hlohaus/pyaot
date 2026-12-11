import statistics, itertools
from fractions import Fraction
from collections import Counter, OrderedDict
from decimal import Decimal
print(statistics.mean([1, 2, 3, 4]), statistics.median([1, 3, 5]))
f = Fraction(1, 3) + Fraction(1, 6)
print(f, float(f), f.numerator, f.denominator)
c = Counter("aabbc")
print(c["a"], c.most_common(1), sorted(c.elements()))
print(list(itertools.chain([1, 2], [3])))
print([q * q for q in itertools.islice(itertools.count(5), 3)])
d = Decimal("1.5") * Decimal("2")
print(d, d + 1, -d, abs(Decimal("-2")), d > 2, d == Decimal("3.0"))
od = OrderedDict()
od["b"] = 2
od["a"] = 1
print(list(od.keys()), od["a"])
lst = [Decimal("3"), Decimal("1")]
lst.sort()
print(lst, sorted(lst, key=lambda v: -v))
print(len(c), "a" in c, bool(c))
for k in sorted(c):
    print(k, c[k])
a, b = Fraction(1, 2), Fraction(1, 3)
print(a + b, a * b, a / b)
