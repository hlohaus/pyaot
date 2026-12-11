from typing import Any
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y
    def norm2(self):
        return self.x * self.x + self.y * self.y
    def __repr__(self):
        return f"Point({self.x}, {self.y})"
    def __eq__(self, other):
        return isinstance(other, Point) and self.x == other.x and self.y == other.y
p = Point(3, 4)
print(p, p.norm2())
setattr(p, "label", "home")
name = "lab" + "el"
print(getattr(p, name), hasattr(p, name), hasattr(p, "nope"))
print(getattr(p, "nope", 42))
delattr(p, name)
print(hasattr(p, name))
a: Any = p
print(a, a.x, a.norm2(), a == Point(3, 4))
print(vars(p))
print(p.__dict__)
del p.x
print(hasattr(p, "x"))
try:
    print(p.x)
except AttributeError as e:
    print("AttributeError")
p.x = 10
print(p.x, p.norm2())
