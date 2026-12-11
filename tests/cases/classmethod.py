class Box:
    kind = "box"
    def __init__(self, v: int):
        self.v = v
    @classmethod
    def make(cls, v: int):
        return cls(v * 2)
    @classmethod
    def describe(cls) -> str:
        return cls.__name__ + ":" + cls.kind
    @staticmethod
    def twice(v: int) -> int:
        return v * 2
    @classmethod
    def quad(cls, v: int) -> int:
        return cls.twice(cls.twice(v))

b = Box.make(3)
print(b.v, Box.describe(), b.describe(), Box.quad(2))

class Animal:
    sound = "..."
    def __init__(self, name: str = "anon"):
        self.name = name
    @classmethod
    def create(cls, name: str):
        return cls(name)
    @classmethod
    def speak(cls) -> str:
        return cls.__name__ + " says " + cls.sound

class Dog(Animal):
    sound = "woof"
    def __init__(self, name: str = "anon"):
        self.name = name
        self.good = True

print(Animal.speak(), Dog.speak())
a: Animal = Dog()
print(a.speak())

d = Dog.create("rex")
print(d.name, d.speak())
a2 = Animal.create("generic")
print(a2.name, a2.speak())
