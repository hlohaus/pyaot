"""List addition with other element types, **dict with untyped keys, long JSON."""
import json
from typing import Any


def call(x: int, a: Any = None, b: Any = None) -> str:
    return f"{x} {a} {b}"


def main() -> None:
    print([1, 2] + ["x"], [[1]] + [["a"]])
    base: list[dict[str, Any]] = [{"type": "x", "n": 1}]
    for item in base + [{"type": "function", "name": n} for n in ("p", "q")]:
        print(item["type"], item.get("name"), sorted(item))
    options: dict = {}
    for key in ("a", "b"):
        options[key] = key.upper()
    print(call(1, **options))
    untyped: dict[Any, Any] = {"a": 1, "b": [2]}
    print(call(2, **untyped))
    try:
        untyped["c"] = 3
        print(call(3, **untyped))
    except TypeError:
        print("TypeError")
    value: Any = {"b": [1, True, None, 1.5, 'q"ä\n'], "a": {}, "l": [], "n": {"k": [[]]}, "big": 2 ** 70}
    print(json.dumps(value))
    print(json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False))
    print(json.dumps(value, separators=(",", ":")))
    print(json.dumps({"x": [1, 2], "y": []}), json.dumps([{"k": "v"}, {}], indent=1))
    print(json.dumps((1, "a", [2.0])), json.dumps({"s": True}, sort_keys=True))
    models: Any = {"models": [{"id": f"m{i}", "tags": ["a", "b"]} for i in range(20000)]}
    text = json.dumps(models)
    print(len(text), json.loads(text) == models, len(",".join([str(i) for i in range(30000)])))


main()
