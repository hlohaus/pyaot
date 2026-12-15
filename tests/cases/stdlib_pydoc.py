import pydoc


class Foo:
    """A foo class.

    Details here.
    """

    def bar(self, x: int, y=2) -> int:
        """Bar it."""
        return x + y

    @staticmethod
    def make(name: str) -> str:
        """Make one."""
        return name

    value = 42


def func(a, b=1, *args: float, flag: bool = True, **kw) -> str:
    """Do func.

    More detail.
    """
    return str(a)


print(repr(pydoc.render_doc(Foo)))
print(repr(pydoc.render_doc(func)))
print(repr(pydoc.render_doc(Foo.bar)))
print(pydoc.describe(Foo), pydoc.describe(func))
print(pydoc.getdoc(Foo))
print(pydoc.splitdoc("Summary.\n\nBody."))
print(pydoc.isdata(42), pydoc.isdata(func), pydoc.isdata(Foo))
print(repr(pydoc.render_doc(func, renderer=pydoc.plaintext)))
pydoc.help(func)
print(Foo.__doc__.splitlines()[0], Foo.__module__, Foo.__qualname__)
print(Foo.bar.__doc__, Foo.bar.__qualname__)
print("bar" in Foo.__dict__, Foo.__dict__["__doc__"].splitlines()[0])
