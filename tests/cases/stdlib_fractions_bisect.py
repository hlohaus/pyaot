import bisect
import numbers
from fractions import Fraction

print(Fraction(6, 8), Fraction("1.5"), Fraction("3/2"),
      Fraction(0.25), Fraction(7))
print(Fraction(1, 3) + Fraction(1, 6), Fraction(2, 3) * 3,
      Fraction(3, 4) - 1, Fraction(1, 2) / Fraction(3, 4))
print(Fraction(355, 113).limit_denominator(100))
print(Fraction(1, 2) == 0.5, Fraction(1, 3) < 0.34,
      hash(Fraction(1, 2)) == hash(0.5),
      hash(Fraction(4, 2)) == hash(2))
print(float(Fraction(1, 4)), int(Fraction(-7, 2)),
      Fraction(-7, 2).__floor__(), Fraction(-7, 2).__ceil__())
print(Fraction(5, 2).__round__(),
      Fraction(7, 2).__round__(),
      Fraction(1, 3).__round__(2))
print(Fraction(3, 2).numerator, Fraction(3, 2).denominator,
      Fraction(3, 2).as_integer_ratio())
print(isinstance(Fraction(1, 2), numbers.Rational),
      isinstance(Fraction(1, 2), numbers.Number))


print(issubclass(numbers.Integral, numbers.Rational),
      issubclass(numbers.Real, numbers.Complex))

data = [1, 3, 3, 7, 9]
print(bisect.bisect_left(data, 3), bisect.bisect_right(data, 3),
      bisect.bisect(data, 8))
bisect.insort(data, 5)
bisect.insort_left(data, 3)
print(data)
pairs = [(1, "a"), (3, "b"), (5, "c")]
def first(pair):
    return pair[0]


print(bisect.bisect_left(pairs, 3, key=first))
