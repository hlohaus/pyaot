import functools
def add(a, b=10, *rest, **kw):
    return a + b + sum(rest) + kw.get("z", 0)
print(list(map(add, [1, 2])))
print(functools.reduce(lambda a, b: a + b, [1, 2, 3], 100))
print(functools.reduce(add, [1, 2], 100))
class Counter2:
    def __init__(self):
        self.n = 0
    def inc(self, x):
        self.n += x
        return self.n
c = Counter2()
print(list(map(c.inc, [1, 2, 3])))
def make_adder(n):
    def adder(x):
        return x + n
    return adder
print(list(map(make_adder(5), [1, 2])))
print(sorted(["bbb", "a", "cc"], key=len))
import itertools
print(list(itertools.starmap(lambda a, b: a * b, [(2, 3), (4, 5)])))
def boom(x):
    raise ValueError("bad " + str(x))
try:
    list(map(boom, [1]))
except ValueError as e:
    print("caught", e)
