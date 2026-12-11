class Desc:
    def __init__(self):
        self.value = 0
        self.name = ""
    def __set_name__(self, owner, name):
        self.name = name
    def __get__(self, obj, objtype=None):
        if obj is None:
            return -1
        return self.value * 2
    def __set__(self, obj, value):
        self.value = value + 1
    def __delete__(self, obj):
        self.value = 0

class C:
    x = Desc()

c = C()
print(C.x, c.x)
c.x = 10
print(c.x)
del c.x
print(c.x)

class P:
    __slots__ = ("x", "y")
    def __init__(self, x, y):
        self.x = x
        self.y = y

p = P(1, 2)
p.x = 5
print(p.x + p.y)
