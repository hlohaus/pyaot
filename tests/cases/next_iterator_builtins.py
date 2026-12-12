d = {"a": 1, "b": 2, "c": 3}
print(next(reversed(d), None))
names = ["x", "auth0_token", "y"]
print(next(filter(lambda n: "auth0" in n, names), None))
print(next(filter(lambda n: "zzz" in n, names), "none"))
print(next(map(len, names)))
