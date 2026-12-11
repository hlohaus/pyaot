print(eval("1 + 2 * 3"))
x = eval("[i*i for i in range(4)]")
print(x)
g = {"y": 0}
exec("y = 40 + 2", g)
print(g["y"])
import builtins
h = builtins.dict()
exec("def f(a):\n    return a + 1", h)
print(h["f"](41))
code = compile("6 * 7", "<string>", "eval")
print(eval(code))
C = type("C", (), {"x": 5})
c = C()
print(c.x, type(c).__name__, isinstance(c, C))
exec("class D:\n    def get(self):\n        return 9", h)
print(h["D"]().get())
import collections
d = collections.UserDict({"a": 1})
d["b"] = 2
print(d["a"], d["b"], isinstance(d, collections.UserDict))
collections.UserDict.extra = 123
print(d.extra)
