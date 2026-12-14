# Duplicate method definitions: last definition wins (CPython
# semantics), including the @overload stub + implementation
# pattern.  Defaults of overwritten definitions are still
# evaluated at class-definition time, in body order.
from typing import overload

order = []


def mark(label):
    order.append(label)
    return label


class Message:
    @classmethod
    def model_construct(cls, content, _seen=mark("first")):
        return "first:" + content

    @classmethod
    def model_construct(cls, content, reasoning=None,
                        _seen=mark("second")):
        return "second:" + content + ":" + str(reasoning)

    @overload
    def render(self, value: int) -> str:
        ...

    @overload
    def render(self, value: str) -> str:
        ...

    def render(self, value):
        return "render:" + str(value)

    def greet(self, name="early", _seen=mark("greet-first")):
        return "early " + name

    def greet(self, name="late"):
        return "late " + name

    @property
    def size(self):
        return 1

    @property
    def size(self):
        return 2


class Child(Message):
    def greet(self, name="child"):
        return "child " + name


print(order)
print(Message.model_construct("hi"))
print(Message.model_construct("hi", reasoning="why"))
m = Message()
print(m.render(3), m.render("x"), m.greet(), m.size)
print(Child().greet(), Child().render(9))
