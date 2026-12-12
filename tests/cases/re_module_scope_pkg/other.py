import re

# Same variable name as in main.py, different group counts.
pattern = re.compile(r"(\w+)=(\w+)")


def pairs(text):
    return pattern.findall(text)
