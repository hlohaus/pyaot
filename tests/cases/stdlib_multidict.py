from multidict import (CIMultiDict, CIMultiDictProxy, MultiDict,
                       MultiDictProxy, MultiMapping,
                       MutableMultiMapping, istr)
import multidict._multidict as _md
import numpy.linalg._umath_linalg as umath
import pandas._libs.tslibs.fields as fields
import pandas._libs.byteswap as byteswap

m = MultiDict([("a", 1), ("b", 2), ("a", 3)])
print(repr(m), list(m), len(m), m["a"], m.getall("a"), "a" in m)
print(m.getone("b"), m.get("nope"), m.get("nope", 7))
m.add("a", 4)
m["b"] = 20
print(repr(m))
print(m.popone("a"), repr(m), m.popall("a"), repr(m))
m.update([("x", 1), ("x", 2)])
m.extend(y=5)
print(repr(m), m.setdefault("y", 9), m.setdefault("z", 9))
print(m.popitem(), m.to_dict(), m.copy() == m)
print(list(m.keys()), list(m.values()), list(m.items()))
print(isinstance(m, MultiMapping),
      isinstance(m, MutableMultiMapping), bool(MultiDict()))
m2 = MultiDict([("a", 1), ("b", 2), ("a", 3)])
m2["a"] = 9
print(repr(m2))
m2.update([("b", 5), ("b", 6), ("c", 7)])
print(repr(m2))
m3 = MultiDict([("a", 1)])
m3.merge([("a", 2), ("b", 3)])
print(repr(m3), MultiDict(a=1) == {"a": 1},
      MultiDict([("a", 1), ("a", 2)]) == {"a": 1})
try:
    m["nope"]
except KeyError as e:
    print("KeyError", e)
del m2["b"]
print(repr(m2))

ci = CIMultiDict([("Content-Type", "text"), ("x-a", "1")])
ci.add("content-type", "json")
print(repr(ci), ci["CONTENT-TYPE"], ci.getall("Content-Type"),
      list(ci.keys()))
print(ci.popone("content-type"), repr(ci))
ci["X-A"] = "2"
print(repr(ci), isinstance(ci.copy(), CIMultiDict))

print(repr(istr("AbC")), istr("AbC") == "AbC",
      isinstance(istr("x"), str), isinstance(_md.MultiDict([("a", 1)]), _md.MultiDict))

p = MultiDictProxy(m)
print(repr(p), p["x"], list(p.items()), isinstance(p, MultiMapping))
cp = CIMultiDictProxy(ci)
print(repr(cp), cp["x-a"], cp.copy() == ci)

print(round(float(umath.det([[2.0, 0.0], [0.0, 3.0]])), 6))
print([[round(float(v), 6) for v in row]
       for row in umath.inv([[2.0, 0.0], [0.0, 4.0]]).tolist()])
print([[round(float(v), 6) for v in row]
       for row in umath.solve([[2.0, 0.0], [0.0, 2.0]],
                              [[4.0], [6.0]]).tolist()])
print(hasattr(umath, "eig"), hasattr(umath, "svd"),
      hasattr(fields, "get_date_field"),
      hasattr(byteswap, "read_uint16_with_byteswap"))
