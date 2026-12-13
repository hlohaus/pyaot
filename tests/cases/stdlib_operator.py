import operator

print(operator.add(2, 3), operator.sub(2, 3), operator.mul(2, 3))
print(operator.truediv(7, 2), operator.floordiv(7, 2))
print(operator.mod(7, 3), operator.pow(2, 10))
print(operator.neg(5), operator.pos(-5), operator.abs(-5))
print(operator.inv(5), operator.invert(5), operator.not_(0))
print(operator.and_(6, 3), operator.or_(6, 3), operator.xor(6, 3))
print(operator.lshift(1, 4), operator.rshift(256, 4))
print(operator.lt(1, 2), operator.le(2, 2), operator.gt(1, 2))
print(operator.ge(2, 2), operator.eq(2, 2), operator.ne(2, 2))
print(operator.concat("ab", "cd"), operator.concat([1], [2]))
print(operator.contains([1, 2, 3], 2), operator.contains("abc", "d"))
print(operator.countOf([1, 2, 2, 3], 2), operator.indexOf("abc", "c"))
try:
    operator.indexOf([1, 2], 3)
except ValueError as e:
    print("ValueError", e)
data = {"a": 1, "b": 2}
print(operator.getitem(data, "a"))
operator.setitem(data, "c", 3)
print(sorted(data.items()))
operator.delitem(data, "c")
print(sorted(data.items()))
items = [10, 20, 30]
print(operator.getitem(items, 1))
operator.setitem(items, 1, 99)
print(items)
print(operator.truth([]), operator.truth([0]))
x = [1, 2]
y = operator.iadd(x, [3])
print(x, y is x)
print(operator.imul(3, 4), operator.isub(10, 4))
print(operator.ifloordiv(7, 2), operator.itruediv(7, 2))
print(operator.iand(6, 3), operator.ior(6, 3), operator.ixor(6, 3))
print(operator.ilshift(1, 3), operator.irshift(64, 3))
print(operator.ipow(2, 8), operator.imod(17, 5))
print(operator.index(42), operator.index(True))
try:
    operator.index(1.5)
except TypeError as e:
    print("TypeError", e)
print(operator.length_hint([1, 2, 3]), operator.length_hint(42, 7))
print(operator.is_(None, None), operator.is_not(None, 0))
print(operator.call(lambda a, b=2: a + b, 1, b=5))


class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def scale(self, factor):
        return (self.x * factor, self.y * factor)


points = [Point(3, 4), Point(1, 2), Point(2, 9)]
print([(p.x, p.y) for p in sorted(points,
                                  key=operator.attrgetter("x"))])
print(operator.attrgetter("x", "y")(points[0]))
rows = [("b", 2), ("a", 1), ("c", 3)]
print(sorted(rows, key=operator.itemgetter(0)))
print(operator.itemgetter(0, 2)([10, 20, 30]))
print(operator.itemgetter("b")(data))
print(operator.methodcaller("scale", 10)(points[0]))
print(operator.methodcaller("upper")("abc"))
print(repr(operator.itemgetter(1)))
print(repr(operator.attrgetter("x")))
print(repr(operator.methodcaller("scale", 2)))
try:
    operator.itemgetter()
except TypeError as e:
    print("TypeError", e)
print(len(operator.__all__), "itemgetter" in operator.__all__)
print(operator.__add__(1, 2), operator.__lt__(1, 2))
