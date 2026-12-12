import re

patterns = (
    re.compile(r"([a-z]+)"),
    re.compile(r"(\d+)"),
)

for pattern in patterns:
    print(pattern.findall("abc 123"))
