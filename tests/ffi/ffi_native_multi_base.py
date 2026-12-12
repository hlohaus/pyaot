# Foreign code subclassing two native classes (g4f provider
# pattern: class P(AsyncGeneratorProvider, ProviderModelMixin)
# loaded dynamically in embedded CPython).  Each native wrapper
# used to get its own sibling metaclass (metaclass conflict) and
# __slots__ (instance lay-out conflict); classmethod access on
# the subclass also failed (class-object getattr only knew
# class vars).
import abc


class BaseA(abc.ABC):
    kind = "A"

    @classmethod
    def who(cls):
        return "A"

    @staticmethod
    def stat():
        return "S"


class MixinB:
    extra = "B"

    @classmethod
    def what(cls):
        return "B"


Sub = type("Sub", (BaseA, MixinB), {})
print(Sub.__name__, Sub.who(), Sub.what(), Sub.stat())
print(Sub.kind, Sub.extra)
Sub.kind = "changed"
print(Sub.kind, BaseA.kind)
print(issubclass(Sub, BaseA), issubclass(Sub, MixinB))
print(isinstance(Sub(), BaseA))


# Foreign subclass overriding __init__ without super().__init__()
# (g4f SharedTokenManager): native instance must be created
# lazily, not fail with missing '_token'.
sub_init = eval(
    "lambda self: setattr(self, 'cache', {'credentials': None})")


Sub2 = type("Sub2", (BaseA,), {"__init__": sub_init})
inst = Sub2()
print(inst.cache, inst.kind, inst.who())
