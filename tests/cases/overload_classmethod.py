from __future__ import annotations

from typing import Optional, overload


class Factory:
    @classmethod
    @overload
    def make(cls, name: str) -> str: ...

    @classmethod
    @overload
    def make(cls, name: None) -> None: ...

    @classmethod
    def make(cls, name: Optional[str]) -> Optional[str]:
        if name is None:
            return None
        return cls.__name__ + ":" + name

    @overload
    @staticmethod
    def pick(value: int) -> int: ...

    @overload
    @staticmethod
    def pick(value: str) -> str: ...

    @staticmethod
    def pick(value):
        return value


print(Factory.make("a"))
print(Factory.make(None))
print(Factory.pick(3), Factory.pick("x"))
