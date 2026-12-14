import json

values: set[int] = {1, 2}
try:
    print(json.dumps(values))
except TypeError:
    print("TypeError True")
print(json.dumps(values, default=lambda o: sorted(o)))
