import decimal
from decimal import Decimal, InvalidOperation
try:
    Decimal("nope")
except InvalidOperation as e:
    print("caught", type(e).__name__)
try:
    raise ValueError("boom")
except Exception as e:
    print("conv", type(e).__name__, e)
with decimal.localcontext() as ctx:
    ctx.prec = 3
    print(Decimal(1) / Decimal(3))
print(isinstance(Decimal("1"), Decimal), isinstance(1, Decimal))
print(isinstance(Decimal("1"), int), isinstance(1, int))
s = {Decimal("1"), Decimal("2")}
print(len(s), Decimal("1") in s)
try:
    x = [1][5]
except IndexError as e:
    print("idx", type(e).__name__)
import fractions
try:
    fractions.Fraction(1, 0)
except ZeroDivisionError as e:
    print("zdiv", type(e).__name__)
