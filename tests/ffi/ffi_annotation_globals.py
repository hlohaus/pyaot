# String annotations (from __future__ import annotations) of a compiled
# function passed to Python resolve through the wrapper's __globals__,
# as FastAPI does for `request: Request`.
from __future__ import annotations

import typing
from fractions import Fraction
from typing import Optional


def deco(fn):
    hints = typing.get_type_hints(fn)
    for key in ("x", "label", "return"):
        print(key, hints[key])
    return fn


@deco
def half(x: Fraction, label: Optional[str] = None) -> Fraction:
    return x / 2


print(half(Fraction(1, 3)))
