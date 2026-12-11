import cmath
from cmath import sqrt as csqrt

z = 1 + 2j
print(z, z.real, z.imag, abs(z), z.conjugate())
print(z + 1, z - 1j, z * 2, z / 2, -z, z ** 2, (1j) ** 0.5)
print(complex(), complex(3), complex(3, 4), complex("1-2j"), complex(z, 1))
print(z == 1 + 2j, z != 2j, bool(z), bool(0j), 2 + 0j == 2)
print([z, 3j], z in [1 + 2j], {1j: "a"}[1j], len({1j, 1j, 2j}))
print(hash(2 + 0j) == hash(2), isinstance(z, complex), type(z).__name__)
print(cmath.sqrt(-1), csqrt(4), cmath.exp(0), cmath.phase(1j))
print(cmath.polar(1 + 1j), cmath.rect(2, 0), cmath.log(cmath.e))
print(cmath.isinf(cmath.infj), cmath.isnan(cmath.nanj), cmath.isfinite(z))
print(f"{z}", f"{1.5 + 2.25j:.1f}", f"{z:+.2f}")
print(sum([1j, 2j, 3]), sorted([3j, 1j], key=abs))
w: complex = 5
print(w + 0j, w + 1j)
try:
    print(1 / 0j)
except ZeroDivisionError as e:
    print("zdiv", e)
