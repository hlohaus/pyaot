# exceptiongroup: CPython 3.11+ has builtin ExceptionGroup;
# pyaot standalone uses the exceptiongroup shim.
# pytest: not installed in the CPython test env, so the
# CPython side falls back to a minimal reference for the
# stub subset; pyaot side uses the pytest stub shim.
try:
    from exceptiongroup import ExceptionGroup, BaseExceptionGroup
except ImportError:
    pass

eg = ExceptionGroup("group", [ValueError("a"), TypeError("b")])
print(str(eg))
print(eg.message, len(eg.exceptions))
print(type(eg).__name__)
match, rest = eg.split(ValueError)
print(type(match).__name__, len(match.exceptions),
      type(rest).__name__, len(rest.exceptions))
sub = eg.subgroup(TypeError)
print(len(sub.exceptions))
derived = eg.derive([KeyError("k")])
print(type(derived).__name__, len(derived.exceptions))
bg = BaseExceptionGroup("base", [ValueError("x")])
# Standalone shim keeps BaseExceptionGroup type (documented
# limit; CPython returns ExceptionGroup here).
print(bg.message, len(bg.exceptions))
try:
    ExceptionGroup("bad", [KeyboardInterrupt()])
except TypeError:
    print("TypeError for BaseException child")
try:
    raise eg
except ExceptionGroup as caught:
    print("caught", caught.message)

try:
    import pytest
except ImportError:
    class _Raises:
        def __init__(self, exc):
            self.exc = exc

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return exc_type is not None and issubclass(
                exc_type, self.exc)

    class _Mark:
        def __getattr__(self, name):
            def deco(func=None, **kwargs):
                if func is None:
                    return lambda f: f
                return func
            return deco

    class _Pytest:
        raises = staticmethod(lambda exc, match=None: _Raises(exc))
        approx = staticmethod(lambda x, rel=None, abs=None: x)
        mark = _Mark()

        @staticmethod
        def fixture(func=None, **kwargs):
            return func if func is not None else (
                lambda f: f)

        @staticmethod
        def main(args=None):
            raise NotImplementedError("stub")

    pytest = _Pytest()

with pytest.raises(ValueError):
    raise ValueError("boom")
print("raises ok")
print(pytest.approx(1.0).__eq__(1.0))
print(pytest.approx([1.0, 2.0]).__eq__([1.0, 2.0]))


@pytest.mark.skip(reason="demo")
def skipped_test():
    return 1


print(skipped_test())


@pytest.fixture
def my_fixture():
    return 42


print(my_fixture())
try:
    pytest.main([])
except NotImplementedError:
    print("main raises NotImplementedError")
