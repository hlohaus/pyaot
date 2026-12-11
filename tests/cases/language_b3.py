class Counter:
    def __init__(self, n):
        self.n = n
    def __bool__(self):
        return self.n > 0
    def __len__(self):
        return self.n
c = Counter(0)
print(bool(c), not c)
c.n = 3
print(bool(c), len(c))
print(getattr(c, "n"), hasattr(c, "n"), hasattr(c, "zzz"), getattr(c, "zzz", 42))
setattr(c, "n", 10)
print(c.n)
print(type(1), type("s"), type(1.5), type(True), type([1]), type({"a": 1}), type(c).__name__)
print(type(1).__name__, type(1) == type(2), type(1) == type("s"))
xs = [1, 2]
ys = xs
print(id(xs) == id(ys))
print(isinstance(1, int), isinstance(True, int), isinstance(1, bool), isinstance("s", (int, str)), isinstance(c, Counter))
print(2 ** 62)
