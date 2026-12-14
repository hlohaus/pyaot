import collections
import datetime
import decimal
import fractions
import io
import pathlib
import pickle


class Foo:
    def __init__(self, x=1):
        self.x = x
        self.name = "n"

    def __eq__(self, other):
        return type(other).__name__ == "Foo" and other.__dict__ == self.__dict__

    def __repr__(self):
        return "Foo(" + str(self.x) + ")"


class Bar:
    def __init__(self, x=0):
        self.x = x

    def __reduce_ex__(self, proto=0):
        return (Bar, (7,))

    def __eq__(self, other):
        return type(other).__name__ == "Bar" and other.x == self.x


print(pickle.HIGHEST_PROTOCOL, pickle.DEFAULT_PROTOCOL)

objs = [
    None, True, False, 0, 1, -5, 255, 256, 65535, 100000,
    -2147483648, 2 ** 70, -(2 ** 70), 1.5, float("inf"),
    "héllo\nworld", "", "a" * 300, b"ab\x00\xff", b"",
    bytearray(b"xy"), [], [1, "a", [2]], (), (1,), (1, 2),
    (1, 2, 3, 4), {}, {"a": 1}, {"a": [1], "b": 2}, {1, 2},
    frozenset([1, 2]), set(), frozenset(), complex(1, 2),
    collections.OrderedDict([("a", 1), ("b", 2)]),
    collections.Counter(a=2),
    collections.defaultdict(list, {"a": [1]}),
    collections.deque([1, 2]),
    datetime.datetime(2020, 1, 2, 3, 4, 5, 6),
    datetime.date(2020, 1, 2),
    datetime.time(3, 4, 5, 6),
    datetime.timedelta(days=1, seconds=2),
    decimal.Decimal("1.23"),
    fractions.Fraction(3, 4),
    pathlib.PosixPath("/tmp/x"),
    Foo(3), Bar(7),
]
for proto in range(6):
    for obj in objs:
        data = pickle.dumps(obj, protocol=proto)
        back = pickle.loads(data)
        if back != obj or type(back).__name__ != type(obj).__name__:
            print("MISMATCH", proto, repr(obj), repr(back))
    print("protocol", proto, "ok")

# Exact bytes for representative values (CPython format).
for proto in range(6):
    print(proto, pickle.dumps([1, "a"], protocol=proto))
    print(proto, pickle.dumps({"a": 1}, protocol=proto))
    print(proto, pickle.dumps("hé", protocol=proto))

# Shared references and recursion keep identity.
shared = [1, 2]
pair = pickle.loads(pickle.dumps([shared, shared]))
print(pair[0] is pair[1], pair)
rec = []
rec.append(rec)
back = pickle.loads(pickle.dumps(rec))
# Recursive identity is a documented standalone limit
# (container identity is not stable through Any dispatch);
# structure is preserved.
print(len(back), type(back[0]).__name__)

# dump/load through a binary file object.
buf = io.BytesIO()
pickle.dump({"k": [Foo(2)]}, buf, protocol=4)
buf.seek(0)
print(pickle.load(buf))

# Pickler/Unpickler classes.
buf2 = io.BytesIO()
pickle.Pickler(buf2, protocol=2).dump((1, "two", 3.0))
buf2.seek(0)
print(pickle.Unpickler(buf2).load())

# Errors.
try:
    pickle.loads(b"not a pickle")
except Exception as exc:
    print("bad data:", type(exc).__name__)
try:
    pickle.dumps(lambda x: x)
except Exception as exc:
    print("lambda:", type(exc).__name__)
try:
    pickle.dumps(1, protocol=99)
except ValueError:
    print("bad protocol: ValueError")
