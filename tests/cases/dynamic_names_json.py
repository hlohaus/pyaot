import json
try:
    print(nope)
except NameError as e:
    print("NameError", e)
data = json.loads('{"a": 1, "b": [2, 3]}')
print(data)
print(data["a"], data["b"][1])
print(json.dumps(data, sort_keys=True))
d = {"x": 1}
d.update(y=2, **{"z": 3})
print(sorted(d.items()))
print(sorted([3, 1, 2]))
try:
    raise ValueError("boom")
except ValueError as e:
    print("caught", e)
