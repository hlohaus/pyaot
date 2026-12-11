from dataclasses import dataclass

@dataclass
class Point:
    x: int
    y: int = 0
    label: str = "p"

p = Point(3, 4)
q = Point(3, 4)
r = Point(1)
print(p, q, r)
print(p == q, p == r, p.x + p.y)
with open("/tmp/pyaot_test_file.txt", "w") as f:
    f.write("line one\nline two\n")
with open("/tmp/pyaot_test_file.txt") as f:
    content = f.read()
print(content, end="")
with open("/tmp/pyaot_test_file.txt") as f:
    for line in f.readlines():
        print(repr(line))
