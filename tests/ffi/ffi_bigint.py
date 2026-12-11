# Big ints crossing the FFI boundary both ways.
from fractions import Fraction

# foreign -> native: annotated int receives a big foreign int
x: int = Fraction(2**100, 1)
print(x, x + 1, x * 2)
y: int = Fraction(-(10**40), 1)
print(y, -y)

# native -> foreign: big native int passed into CPython
print(Fraction(2**100, 3))
print(Fraction(-(2**90), 7) + 1)

# containers of big ints
vals: list[int] = [Fraction(2**80, 1), Fraction(3, 1)]
print(vals[0] + vals[1], sum(vals))
native: list[int] = [2**100, -(2**100)]
print(Fraction(native[0], 1), Fraction(native[1], 1))
