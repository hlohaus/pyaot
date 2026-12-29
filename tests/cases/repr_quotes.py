"""repr() quotes a text like CPython."""
from typing import Any
def main() -> None:
    a = "it's"
    b: Any = {"k": "it's", 'q"': 'a"b', "both": "a'b\"c", "it's": 1}
    print(repr(a), [a], {"x": a}, (a, 'd"'), {a})
    print(b, [b], repr(b), f"{a!r}", str([a]))
    print([b"it's", b'q"', b"a'b\"c"], repr(b"it's"))
    print("%r" % a, "{!r}".format(a), ["\n\t\\\x00\x7fä"])
    try:
        raise ValueError("it's")
    except ValueError as e:
        print(repr(e), [e])
main()
