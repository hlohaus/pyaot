prices = {"apple": 1.5, "pear": 2.0}
prices["plum"] = 3.0
print(prices)
print(len(prices), prices["apple"], prices.get("fig", 0.0))
names = {"a": "alpha", "b": "beta"}
print(names)
print(names.get("z", "none"))
flags = {"on": True, "off": False}
print(flags)
empty = {}
print(empty, len(empty))
empty["x"] = 10
empty["x"] += 5
print(empty)
total = 0.0
for k in prices:
    total += prices[k]
print(total)
for price in prices.values():
    print(price)
for k, name in names.items():
    print(k, "=", name)
merged = prices | {"fig": 4.0}
print(merged)
print(prices == prices, prices == merged)
prices.update({"fig": 4.0})
print(prices == merged)
print(prices.pop("fig", 0.0), prices.pop("fig", 9.0))
print(names.setdefault("c", "gamma"), names)
del names["a"]
print(names, "a" in names, "b" in names)
counts = {}
for ch in "banana":
    counts[ch] = counts.get(ch, 0) + 1
print(counts)
annotated: dict[str, int] = {}
annotated["n"] = 42
print(annotated)


def lookup(d, key):
    return d.get(key, -1)


print(lookup(counts, "a"), lookup(counts, "z"))
