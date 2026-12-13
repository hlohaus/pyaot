import functools
from functools import (partial, partialmethod, lru_cache, cache,
                       reduce, cmp_to_key, total_ordering, wraps,
                       singledispatch, singledispatchmethod,
                       cached_property)


def add(a, b, c=0):
    return a + b + c


p = partial(add, 1, c=10)
print(p(2), p.func is add, p.args, p.keywords)
print(partial(add, 1, 2)())


class Calc:
    def request(self, method, path):
        return method + " " + path

    get = partialmethod(request, "GET")
    post = partialmethod(request, "POST")


calc = Calc()
print(calc.get("/x"), calc.post("/y"))


calls = []


@lru_cache(maxsize=2)
def square(n):
    calls.append(n)
    return n * n


print(square(3), square(3), square(4), square(5), square(3))
print(calls)
print(square.cache_info())
print(square.cache_info().hits, square.cache_info().currsize)
square.cache_clear()
print(square.cache_info())
print(square.cache_parameters())


@lru_cache
def cube(n):
    return n ** 3


print(cube(2), cube(2), cube.cache_info().maxsize)


@cache
def double(n):
    return n * 2


print(double(21), double(21), double.cache_info())


@lru_cache(maxsize=None, typed=True)
def kind(x):
    return type(x).__name__


print(kind(1), kind(True), kind(1.0), kind(1))
print(kind.cache_info().misses)

try:
    kind([1])
except TypeError as e:
    print("TypeError", e)


class Service:
    def __init__(self):
        self.calls = 0

    @lru_cache(maxsize=None)
    def compute(self, n):
        self.calls += 1
        return n + 100


svc = Service()
print(svc.compute(1), svc.compute(1), svc.calls)


print(reduce(lambda a, b: a + b, [1, 2, 3, 4]))
print(reduce(lambda a, b: a + b, [], 99))
print(reduce(lambda a, b: a * b, [2, 3, 4], 1))
try:
    reduce(lambda a, b: a + b, [])
except TypeError as e:
    print("TypeError", e)


def by_length_then_alpha(a, b):
    if len(a) != len(b):
        return len(a) - len(b)
    return (a > b) - (a < b)


print(sorted(["ccc", "a", "bb", "ab"], key=cmp_to_key(
    by_length_then_alpha)))


@total_ordering
class Version:
    def __init__(self, major, minor):
        self.major = major
        self.minor = minor

    def __eq__(self, other):
        return (self.major, self.minor) == (other.major,
                                            other.minor)

    def __lt__(self, other):
        return (self.major, self.minor) < (other.major,
                                           other.minor)


v1 = Version(1, 2)
v2 = Version(1, 10)
print(v1 < v2, v1 <= v1, v2 > v1, v2 >= v2, v1 == Version(1, 2))
print(sorted([v2, v1])[0].minor)


def my_decorator(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs) + "!"

    return wrapper


@my_decorator
def greet(name):
    """Greet someone."""
    return "hi " + name


print(greet.__name__, greet.__doc__)
print(greet("amy"))


@singledispatch
def describe(arg):
    return "object: " + str(arg)


@describe.register(int)
def _(arg):
    return "int: " + str(arg)


@describe.register(str)
def _(arg):
    return "str: " + arg


print(describe(42), describe("x"), describe(1.5), describe(True))


class Shape:
    pass


class Circle(Shape):
    pass


@singledispatch
def area(arg):
    return "unknown"


@area.register(Shape)
def _(arg):
    return "shape"


print(area(Circle()), area(Shape()))


class Formatter:
    @singledispatchmethod
    def format(self, arg):
        return "default " + str(arg)

    @format.register(int)
    def _(self, arg):
        return "int " + str(arg)


fmt = Formatter()
print(fmt.format(3), fmt.format("s"))


class Lazy:
    def __init__(self):
        self.calls = 0

    @cached_property
    def value(self):
        self.calls += 1
        return 42


lazy = Lazy()
print(lazy.value, lazy.value, lazy.calls)
print(functools.WRAPPER_ASSIGNMENTS[1])
