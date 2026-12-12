import importlib

check = importlib.import_module("builtins")


class Base:
    pass


class Mixin:
    pass


class Child(Base, Mixin):
    pass


class Grandchild(Child):
    pass


class Unrelated:
    pass


print(check.issubclass(Child, Base), check.issubclass(Child, Mixin))
print(check.issubclass(Grandchild, Base), check.issubclass(Base, Child))
print(check.issubclass(Child, Unrelated))
print(check.isinstance(Child(), Base), check.isinstance(Child(), Mixin))

foreign_child = check.type("ForeignChild", (Grandchild,), {})
print(check.issubclass(foreign_child, Base))
print(check.isinstance(foreign_child(), Mixin))
