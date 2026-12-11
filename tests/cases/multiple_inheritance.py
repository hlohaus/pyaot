# Multiple inheritance: C3 MRO, diamond, cooperative super().
class A:
    kind = "A"
    def __init__(self):
        print("A init")
        self.a = 1
    def who(self):
        return "A"
    def describe(self):
        return "describe " + self.who()

class B(A):
    def __init__(self):
        print("B init")
        super().__init__()
        self.b = 2
    def who(self):
        return "B>" + super().who()

class C(A):
    kind = "C"
    def __init__(self):
        print("C init")
        super().__init__()
        self.c = 3
    def who(self):
        return "C>" + super().who()

class D(B, C):
    def __init__(self):
        print("D init")
        super().__init__()
        self.d = 4
    def who(self):
        return "D>" + super().who()

d = D()
print(d.a, d.b, d.c, d.d)
print(d.who())
print(d.describe())
print(d.kind)
print(isinstance(d, A), isinstance(d, B), isinstance(d, C),
      isinstance(d, D))
print(issubclass(D, A), issubclass(D, C), issubclass(A, D),
      issubclass(D, (int, C)))
print(super(B, d).who())
print(super(C, d).who())
print(super(D, d).who())

# Mixin-style MI: independent bases with their own fields/methods.
class Named:
    def __init__(self, name):
        self.name = name
    def label(self):
        return "name=" + self.name

class Sized:
    def __init__(self, size):
        self.size = size
    def label(self):
        return "size=" + str(self.size)

class Widget(Named, Sized):
    def __init__(self, name, size):
        Named.__init__(self, name)
        Sized.__init__(self, size)

w = Widget("gear", 7)
print(w.name, w.size, w.label())
print(isinstance(w, Named), isinstance(w, Sized))

# Dunders resolved through the MRO.
class Eq:
    def __eq__(self, other):
        return self.value == other.value

class Val:
    def __init__(self, value):
        self.value = value

class Item(Eq, Val):
    pass

print(Item(3) == Item(3), Item(3) == Item(4))

# Exceptions with multiple bases.
class AppError(Exception):
    pass

class Retryable:
    def retry(self):
        return True

class Timeout(AppError, Retryable):
    pass

try:
    raise Timeout("slow")
except AppError as e:
    print("caught", str(e))

t = Timeout("x")
print(t.retry(), isinstance(t, Exception), isinstance(t, Retryable))

# Class variables and properties via super().
class Base:
    kind = "base-kind"
    @property
    def label(self):
        return "base-label"

class Child(Base):
    kind = "child-kind"
    @property
    def label(self):
        return "child+" + super().label
    def parent_kind(self):
        return super().kind

ch = Child()
print(ch.label, ch.parent_kind(), ch.kind)

# classmethod/staticmethod through MI.
class Factory:
    @classmethod
    def make(cls):
        return cls.__name__ if False else "made"
    @staticmethod
    def util(x):
        return x * 2

class Product(Factory, Named):
    def __init__(self):
        Named.__init__(self, "prod")

p = Product()
print(p.name, Product.util(21), p.util(5))

