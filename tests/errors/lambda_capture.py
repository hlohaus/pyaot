def make(n: int) -> int:
    f = lambda x: x + n
    return f(1)

print(make(10))
