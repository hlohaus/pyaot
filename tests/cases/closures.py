def make_counter(start):
    count = start
    def inc(step=1):
        nonlocal count
        count += step
        return count
    return inc

c = make_counter(10)
print(c(), c(), c(5))
d = make_counter(0)
print(d(), c())

def make_adder(n):
    return lambda x: x + n

add3 = make_adder(3)
print(add3(4), make_adder(10)(1))

def outer():
    x = 1
    def get():
        return x
    x = 2
    return get

print(outer()())

funcs = []
for i in range(3):
    funcs.append(lambda: i)
print([f() for f in funcs])

funcs2 = []
for i in range(3):
    funcs2.append(lambda i=i: i)
print([g() for g in funcs2])

def apply(f, v):
    return f(v)

print(apply(add3, 21))
print(apply(make_adder(100), 1))

def fib_maker():
    def fib(n):
        if n < 2:
            return n
        return fib(n - 1) + fib(n - 2)
    return fib

print(fib_maker()(10))

fact = lambda n: 1 if n <= 1 else n * fact(n - 1)
print(fact(5))

def nested3():
    a = 1
    def mid():
        b = 2
        def inner():
            nonlocal a, b
            a += 10
            b += 20
            return a + b
        return inner
    f = mid()
    print(f(), f(), a)

nested3()

class Greeter:
    def __init__(self, name):
        self.name = name
    def make(self, punct="!"):
        def greet():
            return "hi " + self.name + punct
        return greet

print(Greeter("bob").make()(), Greeter("ann").make("?")())

def with_default():
    base = 100
    def f(x=base):
        return x
    base = 200
    return f

print(with_default()(), with_default()(5))

handlers = {}
for name in ["a", "b"]:
    def handler(name=name):
        return name.upper()
    handlers[name] = handler
print(handlers["a"](), handlers["b"]())

def sort_key():
    n = 10
    xs = [3, 1, 2]
    return sorted(xs, key=lambda x: abs(x - n))

print(sort_key())
