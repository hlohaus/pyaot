import json
from json import dumps, loads

# dumps: scalars and escaping (exact CPython output)
print(json.dumps(42), json.dumps(-7), json.dumps(1.5), json.dumps(0.1))
print(json.dumps(True), json.dumps(False), json.dumps(None))
print(json.dumps("hello"), json.dumps('a"b\\c\nd\te\x01f'))
print(json.dumps("üñïçødé"))
print(json.dumps("üñïçødé", ensure_ascii=False))
print(json.dumps(float("inf")), json.dumps(float("-inf")))
print(json.dumps(1e20), json.dumps(10000000000000000.0))

# dumps: nested literal with mixed value types (inline, since a pyaot
# dict variable has one value type)
print(json.dumps({"name": "x", "age": 30, "tags": ["a", "b"],
                  "admin": False, "score": 9.5, "misc": None,
                  "nested": {"deep": [1, 2, {"z": True}]}}))
print(json.dumps({"name": "x", "age": 30, "tags": ["a", "b"]},
                 sort_keys=True))
print(json.dumps([1, "two", 3.0, True, None, [[]], {}]))
print(json.dumps({"b": 1, "a": 2}, indent=2))
print(json.dumps({"b": 1, "a": 2}, indent=2, sort_keys=True))
print(json.dumps([1, [2, 3], []], indent="\t"))
print(json.dumps({"a": [1, 2]}, separators=(",", ":")))
print(json.dumps({1: "int key", "1": "str key"}))
print(dumps((1, "a", (2, 3))))

# dumps: typed containers
counts: dict[str, int] = {"pear": 3, "apple": 5}
print(json.dumps(counts))
print(json.dumps(counts, sort_keys=True))
print(json.dumps(counts, indent=4, sort_keys=True))
names: list[str] = ["bob", "alice"]
print(json.dumps(names))
matrix: list[list[int]] = [[1, 2], [3]]
print(json.dumps(matrix, indent=1))
rows: list[dict[str, int]] = [{"a": 1}, {"b": 2}]
print(json.dumps(rows))
flags: dict[str, bool] = {"on": True, "off": False}
print(json.dumps(flags))
pair: tuple[int, str] = (7, "seven")
print(json.dumps(pair))
empty_list: list[int] = []
empty_dict: dict[str, int] = {}
print(json.dumps(empty_list), json.dumps(empty_dict))
print(json.dumps(empty_list, indent=2), json.dumps([empty_dict], indent=2))

# loads: target type from annotation
parsed: dict[str, int] = json.loads('{"a": 1, "b": 2}')
print(parsed["a"] + parsed["b"], len(parsed))
words: list[str] = json.loads('["x", "y\\u00fc", "z\\n"]')
print(words)
nums: list[int] = loads("[1, -2, 300]")
print(nums, sum(nums))
nested: list[dict[str, int]] = json.loads('[{"a": 1}, {"b": 2}]')
print(nested[0]["a"], nested[1]["b"])
grid: list[list[float]] = json.loads("[[1.5, 2], [3.25]]")
print(grid[0][0] + grid[0][1] + grid[1][0])
text: str = json.loads('"h\\u00e9llo \\ud83d\\ude00"')
print(text)
print(json.dumps(text))
count: int = json.loads(" 42 ")
ratio: float = json.loads("2")
flag: bool = json.loads("true")
print(count, ratio == 2.0, flag)
both: tuple[int, str] = json.loads('[5, "five"]')
print(both[0], both[1])

# loads: target type from an already-typed variable and a return annotation
counts = json.loads('{"pear": 1}')
print(counts)


def parse_scores(s: str) -> dict[str, float]:
    return json.loads(s)


scores = parse_scores('{"a": 1.5}')
print(scores["a"])


def take(items: list[int]) -> int:
    return sum(items)


print(take(json.loads("[10, 20, 12]")))

# round trip
original: dict[str, str] = {"k": "v ü", "q": 'a"b'}
roundtrip: dict[str, str] = json.loads(json.dumps(original))
print(roundtrip == original, json.dumps(roundtrip, sort_keys=True))

# invalid JSON and type mismatches are catchable ValueErrors
try:
    bad: dict[str, int] = json.loads("{not json}")
    print("no error", bad)
except ValueError:
    print("caught invalid")
try:
    trailing: list[int] = json.loads("[1] extra")
    print("no error", trailing)
except ValueError:
    print("caught trailing")
