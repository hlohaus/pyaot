class AnyProvider:
    pass
AnyProvider.__name__ = "G4FSpace"
print(AnyProvider.__name__)
cls = AnyProvider
print(cls.__name__)
class ApiLlm7Io:
    pass
ApiLlm7Io.__name__ = "LLM7"
print(ApiLlm7Io.__name__)
def make(name):
    class Inner:
        pass
    Inner.__name__ = name
    return Inner
print(make("Dynamic").__name__)
from typing import Any
def rename(c: Any, n: str):
    c.__name__ = n
    return c
class Foo:
    pass
print(rename(Foo, "Bar").__name__, Foo.__name__)
from typing import Any
class Base:
    pass
def make(name: str) -> Any:
    return type(name, (Base,), {})
c = make("ApiLlm7Io")
print(c.__name__)
c.__name__ = "LLM7"
print(c.__name__)
c.__qualname__ = "LLM7Q"
print(c.__qualname__)
c.__module__ = "custom"
print(c.__module__)
