d = {1: "a", 2: "b"}
print(d, d[1], d.get(3, "x"), 2 in d)
d[3] = "c"
print(d.pop(1, "z"), d)
del d[2]
print(d, len(d))
for k, v in d.items():
    print(k, v)
print(sorted(d), list(d.keys()), list(d.values()), list(d.items()))
e = {"xs": [1, 2], "ys": [3]}
print(e, e["xs"][1])
e["xs"].append(9)
print(e)
f = {i: i * i for i in range(4)}
print(f)
g: dict[int, list[str]] = {1: ["a"], 2: ["b", "c"]}
print(g, g[2][1])
h = {"a": {"b": 1}}
print(h, h["a"]["b"])
print({1.5: "x", 2.5: "y"})
print({True: "t", False: "f"})
print({"a": (1, 2)})
u = {1: "a"} | {2: "b"}
print(u)
print(e.get("zz", [0]))
print(d.setdefault(9, "nine"), d)
