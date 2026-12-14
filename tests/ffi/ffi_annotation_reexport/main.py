# A string annotation naming a class re-exported through compiled
# modules (models/__init__ -> models.stubs) resolves via __globals__.
from __future__ import annotations

import typing

from models import Cfg


def deco(fn):
    print(typing.get_type_hints(fn)["c"].__name__)
    return fn


@deco
def f(c: Cfg) -> None:
    return None
