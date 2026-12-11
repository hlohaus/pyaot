# Arbitrary-precision int: overflow promotes instead of raising.
import json
import math
import random

# factorial and powers
f = 1
for i in range(1, 51):
    f *= i
print(f)
print(2**200)
print(10**30 + 1, -(10**30), 3**64, (-2)**99)
print(9223372036854775807 + 1)
print(-9223372036854775808 - 1)
print(123456789012345678901234567890 * 98765432109876543210)
big_literal = 340282366920938463463374607431768211456
print(big_literal, big_literal - 1)

# floor division / modulo sign rules with big operands
a = 10**40 + 12345
b = 10**20 + 7
print(a // b, a % b, divmod(a, b))
print(-a // b, -a % b, divmod(-a, b))
print(a // -b, a % -b, divmod(a, -b))
print(-a // -b, -a % -b)
print(divmod(-7, 3), divmod(7, -3), divmod(7.5, 2))

# shifts and bitwise, including negatives
print(1 << 100, (2**100) >> 50, (-(2**100)) >> 50)
print(-1 >> 100, 5 >> 100, -5 >> 100)
print((2**80) & (2**40 - 1), (2**80) | 255, (2**80) ^ (2**80 - 1))
print(-1 & (2**70), -8 | 3, -8 ^ 3, ~0, ~(2**70), ~(-1))
x = 1
x <<= 90
x >>= 30
x |= 7
x &= 2**70
print(x)

# comparisons, exact against float
print(2**100 > 2**99, 10**30 == 10**30, 10**30 != 10**30 + 1)
print(10**30 == 1e30, 2**53 + 1 > 9007199254740992.0)
print(2**100 == float(2**100), 2**100 + 1 == float(2**100))
print(-(2**70) < -1.5, 2**70 > 1e21, sorted([2**90, -5, 2**40, 0, -(2**90)]))
print(min(2**80, 2**79), max(-(2**80), 5), abs(-(2**80)), sum([2**70, 2**70, 1]))

# bool interplay
print(True + 2**70, (2**70) * True, True == 1, hash(True), bool(2**100), bool(0))

# bases and parsing
print(hex(2**100), oct(2**64), bin(2**65 + 3))
print(hex(-(2**70)), oct(-9), bin(-5))
print(int("123456789012345678901234567890123456789"))
print(int("ff" * 20, 16), int("1010" * 30, 2), int("z" * 10, 36))
print(int("-0x123456789abcdef0123456789", 0))
print(int("  +1_000_000_000_000_000_000_000  "))
print(f"{2**100:x}", f"{2**100:,}", f"{2**100:#x}", f"{-(2**70):030d}")
print(f"{10**25:.3e}", "%x" % (2**80), "%d" % (-(2**80)))
print(f"{2**90:b}", f"{-(2**90):o}")

# hash: CPython-compatible, consistent across int/float
print(hash(42), hash(-1), hash(0), hash(2**100), hash(-(2**100)))
print(hash(2**61 - 1), hash(2.0) == hash(2), hash(0.5))
print(hash(10**30), hash(1e30))

# containers, keys, indexing, slicing
d = {2**100: "big", -7: "neg", 10**30: "huge"}
print(d[2**100], d[10**30], 2**100 in d, 2**101 in d, len(d))
s = {2**80, 2**80, 2**81, 5}
print(len(s), 2**80 in s, sorted(s))
lst = [10**25, 20, 30]
print(lst[0] + 1, lst[-1])
print([1, 2, 3, 4, 5][1:2**70], "hello"[-(2**70):3], b"abcdef"[::2**70])
print([1, 2, 3][2**70 - 2**70])
total = 0
for i in range(2**70, 2**70 + 4):
    total += i
print(total)
print([i - 2**70 for i in range(2**70, 2**70 + 3)])

# conversions
print(float(2**100), float(-(10**30)), int(1e30), int(-1e30))
print(str(2**128), repr(-(2**128)))
print((2**100).to_bytes(16, "big").hex())
print((-1).to_bytes(4, "little", signed=True).hex())
print((-(2**70)).to_bytes(16, "big", signed=True).hex())
print(int.from_bytes(b"\xff" * 20, "big"))
print(int.from_bytes(b"\xff" * 20, "big", signed=True))
print(int.from_bytes((10**40).to_bytes(32, "little"), "little"))
try:
    (2**100).to_bytes(8, "big")
except OverflowError as e:
    print("OverflowError", e)
try:
    float(10**400)
except OverflowError as e:
    print("OverflowError", e)

# int methods and attributes
print((2**100).bit_length(), (2**100 + 2**50 + 1).bit_count(), (-1).bit_count())
print((2**80).real == 2**80, (2**80).imag, (2**80).numerator == 2**80,
      (2**80).denominator)
print(round(12345678901234567890, -10), round(25, -1), round(35, -1))
print(round(2.5), round(1e30))

# math helpers on big ints
print(math.gcd(2**80 * 3 * 5, 2**60 * 3 * 7), math.lcm(2**50, 3**30))
print(math.isqrt(10**50), math.isqrt(2**100 - 1))
print(math.factorial(30), math.comb(100, 50), math.perm(50, 10))
print(math.floor(1e30), math.ceil(-1e30), math.sqrt(2**100))

# json round-trip of big ints
parsed: dict[str, int] = json.loads('{"n": 123456789012345678901234567890}')
print(parsed)
print(json.dumps({"n": 2**100}))

# random with big seed / bounds (CPython-compatible stream)
random.seed(2**100 + 12345)
print(random.getrandbits(200))
print(random.getrandbits(64), random.getrandbits(0))
random.seed(42)
print(random.randint(2**80, 2**80 + 1000))
print(random.randrange(2**90, 2**90 + 10000, 7))

# match statement, defaults, class fields with big values
def describe(v: int, scale: int = 2**70) -> int:
    match v:
        case 340282366920938463463374607431768211456:
            return scale
        case _:
            return v + scale

print(describe(2**128), describe(5))


class Counter:
    limit: int = 2**90

    def __init__(self):
        self.total = 2**90

    def bump(self) -> int:
        self.total += 2**90
        return self.total


c = Counter()
print(Counter.limit, c.bump(), c.total)

# errors keep CPython types
try:
    x = 1 << -1
except ValueError as e:
    print("ValueError", e)
try:
    x = (2**100) // 0
except ZeroDivisionError as e:
    print("ZeroDivisionError", e)
