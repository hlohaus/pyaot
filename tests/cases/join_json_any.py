import json
parts = ["a", "b"]
print("-".join(parts))
print("-".join(x.upper() for x in parts))
print("-".join({"a": 1, "b": 2}))
d: dict[str, object] = {"a": 1, "b": [1, "x", None, True], "c": {"d": 2.5}}
print(json.dumps(d))
print(json.dumps(d, sort_keys=True, indent=2))
x: object = [1, {"k": "v"}]
print(json.dumps(x))
print(json.dumps({"nested": d}))
class A:
    def __init__(self, x=1):
        self.x = x
class B(A):
    def __init__(self):
        return super().__init__(x=5)
print(B().x)
class Bad:
    def __init__(self):
        return 1
try:
    Bad()
except TypeError as e:
    print("TypeError", e)
