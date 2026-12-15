from typing import Dict, List, Optional, TypedDict


class Point(TypedDict):
    x: int
    y: str


# Annotated dict literal: the normal TypedDict form.  This used
# to store the raw Dict* in a class-typed slot and segfault.
p: Point = {"x": 1, "y": "a"}
print(p)
print(p["x"], p["y"], len(p), sorted(p.keys()))
p["x"] = 2
print(p.get("x"), p == {"x": 2, "y": "a"})

q = Point(x=3, y="b")
print(q)


def show(pt: Point) -> Point:
    print("in", pt["x"])
    return {"x": pt["x"] + 1, "y": pt["y"]}


r = show({"x": 10, "y": "z"})
print(r)

pts: List[Point] = [{"x": 1, "y": "a"}, {"x": 2, "y": "b"}]
print([pt["x"] for pt in pts])
print(pts)

d: dict = p
print(d)

opt: Optional[Point] = {"x": 5, "y": "o"}
print(opt)
opt2: Optional[Point] = None
print(opt2)

Messages = List[Point]
msgs: Messages = [{"x": 7, "y": "m"}]
print(msgs)


class MyList(list):
    pass


ml: MyList = [1, 2, 3]
print(ml, len(ml), ml[0])
ml.append(4)
print(ml)


class MyStr(str):
    pass


ms: MyStr = "hello"
print(ms, len(ms))


class MyDict(dict):
    pass


md: MyDict = {"a": 1}
print(md, md["a"])

bare_d: dict = {"x": 2, "y": "a"}
print(bare_d)
bare_l: list = [1, "a"]
print(bare_l)
typed: Dict[str, int] = {"n": 3}
print(typed)
