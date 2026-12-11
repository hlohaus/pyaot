import random
import time
from random import seed, randint
from time import monotonic, sleep

# random: MT19937 with CPython-compatible seeding, so seeded output
# matches CPython exactly
random.seed(42)
print(random.random())
print(random.random(), random.random())
print(random.randint(1, 100), random.randint(1, 6), randint(-5, 5))
print(random.uniform(1.0, 2.0))
print(random.choice(["a", "b", "c", "d"]))
print(random.choice("abcdef"))
print(random.choice((10, 20, 30)))
print(random.randrange(100), random.randrange(5, 15), random.randrange(0, 100, 7))
print(random.randrange(10, 0, -3))
print(random.getrandbits(16), random.getrandbits(1), random.getrandbits(40))
seed(1234)
deck: list[int] = [1, 2, 3, 4, 5, 6, 7, 8]
random.shuffle(deck)
print(deck)
random.seed(0)
print(random.random(), random.randint(0, 1000000))
random.seed(-99)
print(random.random())
random.seed(2 ** 40 + 7)
print(random.random(), random.randint(1, 10))

# unseeded / reseeded values are in range
random.seed()
r = random.random()
print(0.0 <= r < 1.0)
print(1 <= random.randint(1, 10) <= 10)

try:
    print(random.randint(5, 4))
except ValueError:
    print("caught randint")
try:
    empty: list[int] = []
    print(random.choice(empty))
except IndexError:
    print("caught choice")

# time: range/monotonicity checks only (values differ per run)
t0 = time.time()
print(t0 > 1700000000.0)
print(time.time_ns() > 1700000000000000000)
m0 = monotonic()
sleep(0.02)
m1 = time.monotonic()
print(m1 > m0, m1 - m0 >= 0.01, m1 - m0 < 5.0)
p0 = time.perf_counter()
time.sleep(0.01)
print(time.perf_counter() > p0)
print(time.monotonic_ns() > 0, time.perf_counter_ns() > 0)
try:
    time.sleep(-1.0)
except ValueError:
    print("caught sleep")
