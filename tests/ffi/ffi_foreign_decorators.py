import collections, functools, enum, contextlib

calls = []
@functools.lru_cache(maxsize=None)
def fib(n):
    calls.append(n)
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)
print(fib(10), len(calls), fib.cache_info())

@contextlib.contextmanager
def managed(name):
    print("enter", name)
    yield name.upper()
    print("exit", name)
with managed("x") as v:
    print("inside", v)

class Color(enum.Enum):
    RED = enum.auto()
    GREEN = 2
    @property
    def label(self):
        return self.name.lower()
print(list(Color), Color.RED.value, Color(2), Color.RED.label, Color["GREEN"])

class MyError(ValueError):
    pass
try:
    raise MyError("boom")
except ValueError as e:
    print("caught", type(e).__name__, e, isinstance(e, MyError))

class LoudList(collections.UserList):
    def append(self, item):
        print("appending", item)
        super().append(item)
ll = LoudList([1])
ll.extend([2, 3])
print(ll)
