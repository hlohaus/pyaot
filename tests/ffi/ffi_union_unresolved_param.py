# Union[Exception, str]: Exception is unresolved, so the param is
# inferred from all call sites (str and a foreign exception), not
# pinned to str by the first one.
import json
from typing import Union
from fractions import Fraction


def format_exception(e: Union[Exception, str], extra: str = None) -> str:
    return json.dumps({"error": {"message": f"{type(e).__name__}: {e}" if not isinstance(e, str) else e}})


def from_message(message: str):
    return format_exception(message)


def from_exception(exception: Exception):
    return format_exception(exception)


print(from_message("plain"))
try:
    Fraction(1, 0)
except Exception as err:
    print(from_exception(err))
try:
    Fraction("x")
except ValueError as err:
    print(from_exception(err))
