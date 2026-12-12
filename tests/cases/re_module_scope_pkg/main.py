import re
from typing import Any

import other

PATTERNS = (
    re.compile(r"property '([A-Za-z0-9_]+)' is unsupported"),
    re.compile(r"`([A-Za-z0-9_]+)` is not supported"),
)


def unsupported(text):
    names = []
    for pattern in PATTERNS:
        for name in pattern.findall(text):
            names.append(name)
    return names


MARKER = re.compile(r"(\d+)\n")


def frames(content: str, options: dict[str, Any]):
    position = options.get("start", 0)  # an Any value used as pos
    out = []
    while True:
        match = MARKER.match(content, position)
        if match is None:
            break
        out.append(int(match.group(1)))
        position = match.end()
    return out


print(unsupported("property 'top_k' is unsupported; `seed` is not supported"))
print(other.pairs("a=1 b=2"))
print(frames("12\n7\n", {"start": 0}))
print(frames("x12\n7\n", {"start": 1}))
