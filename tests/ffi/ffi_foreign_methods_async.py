import collections, functools, asyncio, abc

class Gen(collections.UserDict):
    def items_upto(self, n):
        for i in range(n):
            yield i * i
    async def fetch(self, x):
        return x + 1
    async def stream(self, n):
        for i in range(n):
            yield i
g = Gen()
print(list(g.items_upto(4)))
print(asyncio.run(g.fetch(41)))
async def collect():
    out = []
    async for v in g.stream(3):
        out.append(v)
    return out
print(asyncio.run(collect()))

class Counter:
    def __init__(self):
        self.n = 0
    @functools.lru_cache(maxsize=None)
    def double(self, x):
        self.n += 1
        return x * 2
    @staticmethod
    @functools.lru_cache(maxsize=None)
    def triple(x):
        return x * 3
    @functools.cached_property
    def expensive(self):
        self.n += 10
        return 42
c = Counter()
print(c.double(21), c.double(21), c.n, Counter.triple(2), Counter.triple(2))
print(c.expensive, c.expensive, c.n)

def shout(fn):
    def wrapper(*args, **kwargs):
        return str(fn(*args, **kwargs)).upper()
    wrapper.__name__ = fn.__name__
    return wrapper

@shout
def greet(name):
    return "hi " + name
print(greet("bob"))

@functools.lru_cache(maxsize=None)
@shout
def greet2(name):
    return "yo " + name
print(greet2("amy"), greet2("amy"), greet2.cache_info())

class Shape(abc.ABC):
    @abc.abstractmethod
    def area(self):
        ...
class Square(Shape):
    def __init__(self, s):
        self.s = s
    def area(self):
        return self.s * self.s
print(Square(3).area())
try:
    Shape()
except TypeError as e:
    print("abstract", "abstract" in str(e))
