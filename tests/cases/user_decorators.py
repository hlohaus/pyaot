def trace(fn):
    def wrapper(*args, **kwargs):
        print("calling")
        result = fn(*args, **kwargs)
        print("done", result)
        return result
    return wrapper

def repeat(n):
    def deco(fn):
        def wrapper(x):
            total = 0
            for i in range(n):
                total += fn(x)
            return total
        return wrapper
    return deco

@trace
def add(a, b):
    return a + b

@repeat(3)
def double(x):
    return x * 2

@trace
@repeat(2)
def inc(x):
    return x + 1

print(add(2, 3))
print(double(5))
print(inc(10))

class Svc:
    def audit(fn):
        def wrapper(self, x):
            print("audit", x)
            return fn(self, x) + 100
        return wrapper
    @audit
    def compute(self, x):
        return x * 3

print(Svc().compute(4))
