class Meta(type):
    def __init__(self, name, bases, namespace, **kwargs):
        print("meta", name, sorted(namespace.keys()))

class Base:
    def __init_subclass__(cls, tag=""):
        print("subclass", cls.__name__, tag)

class C(Base, metaclass=Meta, tag="hi"):
    x = 1
    def method(self):
        return self.x

print(C().method())
