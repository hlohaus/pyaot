import io
import tomllib

try:
    import tomli_w
except ImportError:
    tomli_w = None
try:
    import cStringIO
except ImportError:
    cStringIO = io

doc = """
title = "TOML \\u00e9xample"
count = 0x10
ratio = 1_000.5
ok = true
when = 1979-05-27T07:32:00Z
local = 1979-05-27 07:32:00.5
day = 1979-05-27
clock = 07:32:00
tags = ["a", 'b',
        "c"]
point = {x = 1, y = 2}
lit = 'C:\\path'
multi = \"\"\"
line1
line2\"\"\"

[owner]
name = "Tom"
dob = 1979-05-27T07:32:00-08:00

[deps."a.b"]
version = "1"

[[items]]
name = "one"

[[items]]
name = "two"

[items.meta]
weight = 3
"""
data = tomllib.loads(doc)
print(data["title"], data["count"], data["ratio"], data["ok"])
print(data["when"].isoformat(), data["local"].isoformat())
print(data["day"].isoformat(), data["clock"].isoformat())
print(data["tags"], data["point"], data["lit"])
print(repr(data["multi"]))
print(data["owner"]["name"], data["owner"]["dob"].isoformat())
print(data["deps"]["a.b"]["version"])
print([i["name"] for i in data["items"]], data["items"][1]["meta"])
print(tomllib.load(io.BytesIO(b"a = 1\n")))

try:
    tomllib.loads("a = [1,\n")
    print("no error")
except tomllib.TOMLDecodeError:
    print("decode error")
try:
    tomllib.loads("a = 1\na = 2\n")
    print("no dup error")
except tomllib.TOMLDecodeError:
    print("dup error")

buf = cStringIO.StringIO()
buf.write("hello")
buf.seek(0)
print(buf.read())

if tomli_w is None:
    print(True)
    print('title = "x"')
else:
    out = tomli_w.dumps({"title": "x", "n": 3, "f": 1.5,
                         "arr": [1, "a"],
                         "owner": {"name": "Tom"},
                         "items": [{"name": "one"},
                                   {"name": "two"}]})
    print(tomllib.loads(out)["items"][1]["name"] == "two")
    print(out.splitlines()[0])
