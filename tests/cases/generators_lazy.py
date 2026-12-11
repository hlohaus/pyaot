# Truly lazy generators: side effects on next(), send/throw/close,
# yield from delegation, StopIteration.value, lazy genexps.

def traced():
    print("body start")
    yield 1
    print("body mid")
    yield 2
    print("body end")
    return 42

g = traced()
print("created")
print(next(g))
print(next(g))
try:
    next(g)
except StopIteration as e:
    print("stop value", e.value)
try:
    next(g)
except StopIteration:
    print("stop again")

def infinite():
    i = 0
    while True:
        yield i
        i += 1

inf = infinite()
print(next(inf), next(inf), next(inf))
count = 0
for v in infinite():
    print("inf", v)
    count += 1
    if count >= 3:
        break

def echo():
    x: int = yield 0
    while True:
        x = yield x * 2

e = echo()
print(next(e))
print(e.send(21))
print(e.send(100))
e.close()
try:
    next(e)
except StopIteration:
    print("echo closed")

j = traced()
try:
    j.send(5)
except TypeError:
    print("send to just-started: TypeError")

def thrower():
    try:
        yield 1
    except ValueError:
        print("caught inside")
        yield 2
    finally:
        print("thrower finally")

t = thrower()
print(next(t))
print(t.throw(ValueError("boom")))
try:
    next(t)
except StopIteration:
    print("thrower done")

def throw_uncaught():
    try:
        yield 1
    finally:
        print("uncaught finally")

t2 = throw_uncaught()
print(next(t2))
try:
    t2.throw(RuntimeError("x"))
except RuntimeError:
    print("throw propagated")

t3 = throw_uncaught()
try:
    t3.throw(KeyError)
except KeyError:
    print("throw into unstarted")
print(list(t3))

def closer():
    try:
        yield 1
        yield 2
    finally:
        print("close finally")

c = closer()
print(next(c))
c.close()
c.close()
closer().close()
print("close ok", list(c))

def sub():
    x: int = yield 10
    print("sub got", x)
    yield 20
    return 99

def outer():
    r = yield from sub()
    print("sub returned", r)
    yield 30

o = outer()
print(next(o))
print(o.send(5))
print(next(o))

def sub_throw():
    try:
        yield 1
    except KeyError:
        print("sub caught throw")
        yield 2
    finally:
        print("sub finally")
    return 3

def outer_throw():
    r = yield from sub_throw()
    print("outer got", r)
    yield 4

o2 = outer_throw()
print(next(o2))
print(o2.throw(KeyError))
print(next(o2))

def sub_close():
    try:
        yield 1
    finally:
        print("sub close finally")

def outer_close():
    yield from sub_close()

o3 = outer_close()
print(next(o3))
o3.close()
print("outer closed")

def from_list():
    yield from [7, 8]
    yield 9

print(list(from_list()))
fl = from_list()
print(next(fl))
try:
    fl.send(5)
except AttributeError:
    print("send into yield-from list: AttributeError")

# Generator expressions are lazy; the outermost iterable is
# evaluated immediately, captured variables bind late.
def side(x):
    print("side", x)
    return x

vals = (side(x) for x in range(3))
print("genexp created")
print(next(vals))
print(list(vals))
print(sum(x * x for x in range(4)))

i = 3
late = (x * i for x in range(3))
i = 10
print(list(late))
gens = [(k * 10 + y for y in range(2)) for k in range(3)]
print([list(x) for x in gens])

class Counter:
    def __init__(self, n):
        self.n = n

    def values(self):
        i = 0
        while i < self.n:
            yield i * i
            i += 1

    def __iter__(self):
        yield 100
        yield 200

print(list(Counter(4).values()))
print(list(Counter(0)), sum(Counter(0)))

def outer_fn():
    total = 0

    def gen():
        nonlocal total
        total += 1
        yield total
        total += 10
        yield total

    g = gen()
    print(next(g), total)
    print(next(g), total)

outer_fn()

class Res:
    def __enter__(self):
        print("enter res")
        return self

    def __exit__(self, exc_type, exc, tb):
        print("exit res", exc_type is None)
        return False

def with_gen():
    with Res():
        yield 1
        yield 2

w = with_gen()
print(next(w))
w.close()
print("after with close")

def ret_finally():
    try:
        return 5
    finally:
        print("ret finally")

print(ret_finally())

def break_finally():
    for i in range(5):
        try:
            if i == 2:
                break
            print("i", i)
        finally:
            print("fin", i)
    else:
        print("loop else")
    print("after loop")

break_finally()

def with_return():
    with Res():
        return 9

print(with_return())
print([z + 1 for z in from_list()])
