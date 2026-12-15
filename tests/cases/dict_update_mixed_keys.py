def make_any():
    d = {}
    d[1] = "a"
    d["usage"] = "U"
    del d[1]
    return d

m = make_any()
print(m, flush=True)
e = {"a": "x"}
e.update(m)
print(sorted(e.keys()), e.get("usage"), flush=True)
f = {**{"a": "x"}, **m}
print(sorted(f.keys()), f.get("usage"), flush=True)

def show(**data):
    print(sorted(data.keys()), data.get("usage"), flush=True)

show(id="x", **m)
