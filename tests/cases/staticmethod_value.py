# staticmethod(fn) used as a value, assigned to a class
# attribute after the class body (g4f models.Model.__all__).
_all = ["a", "b"]


class Model:
    name = "m"


Model.__all__ = staticmethod(lambda: _all)
print(Model.__all__())
print(Model().__all__())


def greet(who):
    return "hi " + who


Model.greet = staticmethod(greet)
print(Model.greet("x"), Model().greet("y"))
sm = staticmethod(greet)
print(sm("z"))
