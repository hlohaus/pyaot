import locale, reprlib, pprint, decimal, array, codecs
from decimal import Decimal
print(locale.setlocale(locale.LC_ALL, "C"), locale.getlocale(),
      locale.localeconv()["decimal_point"], locale.strxfrm("abc"))
print(reprlib.repr([1,2,3,4,5,6,7,8]), reprlib.repr("x"*40))
print(pprint.pformat({"b": [1,2], "a": {"x": 1}}))
print(Decimal("1.20") + Decimal("3.4"), Decimal("2.5") * 4,
      Decimal(1) / Decimal(3), Decimal("2.675").quantize(Decimal("0.01")))
print(Decimal("1e3"), Decimal("-0.001"), Decimal("10") % Decimal(3),
      Decimal("7") // Decimal(2), Decimal(5) > Decimal("4.9"))
print(decimal.getcontext().prec, Decimal("3.14159").as_tuple())
a = array.array("i", [1,2,3]); a.append(4)
print(a, a.tobytes().hex(), array.array("h", a.tobytes()[:4]).tolist())
print(codecs.encode("héllo", "utf-8"), codecs.decode(b"abc", "utf-8"))
print(codecs.encode(b"\x01\xff", "hex"), codecs.decode(b"6162", "hex"))
print(codecs.lookup("utf-8").name, codecs.BOM_UTF8.hex())
