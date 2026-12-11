class Vec:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __add__(self, other):
        if isinstance(other, Vec):
            return Vec(self.x + other.x, self.y + other.y)
        return NotImplemented

    def __radd__(self, other: int):
        return Vec(other + self.x, other + self.y)

    def __mul__(self, n):
        return Vec(self.x * n, self.y * n)

    def __rmul__(self, n):
        return Vec(self.x * n, self.y * n)

    def __iadd__(self, other):
        self.x += other.x
        self.y += other.y
        return self

    def __neg__(self):
        return Vec(-self.x, -self.y)

    def __abs__(self):
        return abs(self.x) + abs(self.y)

    def __eq__(self, other: "Vec"):
        if isinstance(other, Vec):
            return self.x == other.x and self.y == other.y
        return NotImplemented

    def __lt__(self, other):
        return self.x + self.y < other.x + other.y

    def __le__(self, other):
        return self.x + self.y <= other.x + other.y

    def __gt__(self, other):
        return self.x + self.y > other.x + other.y

    def __ge__(self, other):
        return self.x + self.y >= other.x + other.y

    def __repr__(self):
        return f"Vec({self.x}, {self.y})"


a = Vec(1, 2)
b = Vec(3, 4)
print(a + b)
print(10 + a)
print(a * 3)
print(3 * a)
print(-a)
print(abs(Vec(-1, -2)))
print(a == Vec(1, 2), a != b, a == 5, a != 5)
print(a < b, a <= a, b > a, b >= b)
a += b
print(a)
vecs = [Vec(5, 5), Vec(1, 1), Vec(3, 3)]
vecs.sort()
print(vecs)
print(sorted([Vec(2, 2), Vec(0, 1)], reverse=True))
print(Vec(1, 1) in vecs, vecs.index(Vec(3, 3)), vecs.count(Vec(3, 3)))
vecs.remove(Vec(3, 3))
print(vecs)


class Money:
    def __init__(self, cents):
        self.cents = cents

    def __add__(self, other):
        return NotImplemented

    def __radd__(self, other):
        return Money(self.cents + other)

    def __int__(self):
        return self.cents

    def __float__(self):
        return self.cents / 100.0

    def __repr__(self):
        return f"Money({self.cents})"


m = Money(250)
print(50 + m)
print(int(m), float(m))


class Bag:
    def __init__(self):
        self.items = []

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        return self.items[i]

    def __setitem__(self, i, v):
        self.items[i] = v

    def __delitem__(self, i):
        del self.items[i]

    def __contains__(self, v):
        return v in self.items

    def __iter__(self):
        return iter(self.items)

    def add(self, v):
        self.items.append(v)


bag = Bag()
bag.add(10)
bag.add(20)
bag.add(30)
print(len(bag), bag[0], bag[-1])
bag[1] = 99
print(bag[1], 99 in bag, 7 in bag)
del bag[0]
print(len(bag), bag[0])
total = 0
for v in bag:
    total += v
print(total, list(bag), sum(bag))


class Counter:
    def __init__(self, n):
        self.n = n
        self.i = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self.i >= self.n:
            raise StopIteration
        self.i += 1
        return self.i


print(list(Counter(4)))
it = iter(Counter(2))
print(next(it), next(it), next(it, -1))
for v in Counter(3):
    print("c", v)
print([v * 2 for v in Counter(3)])


class Squares:
    def __init__(self, n):
        self.n = n

    def __getitem__(self, i):
        if i >= self.n:
            raise IndexError(i)
        return i * i


sq = Squares(4)
print(list(sq), 9 in sq, 7 in sq)
for v in sq:
    print("sq", v)


class Adder:
    def __init__(self, base):
        self.base = base

    def __call__(self, x):
        return self.base + x


add5 = Adder(5)
print(add5(10), callable(add5), callable(42), callable(len))
print(Adder(1)(2))


class Token:
    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return f"Token({self.name})"


t1 = Token("a")
t2 = Token("b")
registry = {t1: 1, t2: 2}
print(registry[t1], registry.get(t2), t1 in registry)
registry[t1] = 100
print(registry[t1], len(registry))
for k in registry:
    print(k, registry[k])
seen = {t1, t2, t1}
print(len(seen), t1 in seen)
print(hash(42), hash(-1), hash(True))
print(str(Vec(7, 8)))
it2 = iter([1, 2, 3])
print(next(it2), list(it2))
