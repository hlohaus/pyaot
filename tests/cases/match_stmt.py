from dataclasses import dataclass

@dataclass
class Point:
    x: int
    y: int

class Shape:
    __match_args__ = ("kind", "size")
    def __init__(self, kind, size):
        self.kind = kind
        self.size = size

def describe(v):
    match v:
        case 0:
            return "zero"
        case 1 | 2 | 3:
            return "small"
        case int() as n if n > 100:
            return "big"
        case int():
            return "int"
        case _:
            return "other"

for v in [0, 2, 50, 500]:
    print(v, describe(v))

xs = [1, 2, 3, 4]
match xs:
    case [1, *rest]:
        print("starts1", rest)
    case _:
        print("no")
match xs:
    case [a, b]:
        print("pair", a, b)
    case [a, b, c, d]:
        print("quad", a, b, c, d)
match (1, "hi"):
    case (1, s):
        print("tuple", s)
info = {"name": "bob", "age": "30", "city": "x"}
match info:
    case {"name": name, "age": age, **extra}:
        print(name, age, extra)
match info:
    case {"missing": m}:
        print("missing", m)
    case {"name": name}:
        print("only name", name)
p = Point(3, 4)
match p:
    case Point(0, y):
        print("on y axis", y)
    case Point(x, y):
        print("point", x, y)
match p:
    case Point(x=3, y=y):
        print("x is 3, y", y)
shape = Shape("circle", 9)
match shape:
    case Shape("circle", size):
        print("circle", size)
    case Shape(kind, size):
        print("shape", kind, size)
flag = True
match flag:
    case 1:
        print("one")
    case True:
        print("true")
nothing = None
match nothing:
    case None:
        print("none")
    case _:
        print("something")
word = "hello"
match word:
    case "hello":
        print("greeting")
    case str() as w:
        print("word", w)
pair = [7, 7]
match pair:
    case [x, y] if x == y:
        print("equal pair", x)
    case [x, y]:
        print("pair", x, y)
nested = {"items": [1, 2]}
match nested:
    case {"items": [first, *others]}:
        print("first", first, others)
for lst in [[1], [1, 2], [1, 2, 3]]:
    match lst:
        case [x]:
            print("one", x)
        case [x, y]:
            print("two", x, y)
        case [*all_items]:
            print("many", all_items)
