import configparser
import io
import os
import tempfile

text = """
[DEFAULT]
base = /srv
debug = true

[server]
host = example.com
port = 8080
ratio = 0.5
path = %(base)s/app
home = %(base)s

[empty]
"""
cp = configparser.ConfigParser()
cp.read_string(text)
print(cp.sections())
print(cp.get("server", "host"), cp.getint("server", "port"),
      cp.getfloat("server", "ratio"),
      cp.getboolean("server", "debug"))
print(cp.get("server", "path"), cp.get("server", "home"))
print(cp.get("server", "path", raw=True))
print(cp["server"]["host"], "port" in cp["server"],
      sorted(cp["server"].keys()))
print(cp.has_section("empty"), cp.has_option("server", "base"),
      cp.defaults())
print(cp.get("server", "missing", fallback="fb"),
      cp.getint("server", "missing", fallback=9))
try:
    cp.get("nope", "x")
except configparser.NoSectionError:
    print("no section")
try:
    cp.get("server", "nope")
except configparser.NoOptionError:
    print("no option")
cp.set("server", "port", "9090")
cp.add_section("extra")
cp["extra"]["name"] = "x"
print(cp.getint("server", "port"), cp["extra"]["name"])
print(cp.remove_option("extra", "name"),
      cp.remove_section("extra"), cp.sections())
out = io.StringIO()
cp.write(out)
print(out.getvalue())

raw = configparser.RawConfigParser()
raw.read_string("[s]\na = %(b)s\nb = 1\n")
print(raw.get("s", "a"))

ext = configparser.ConfigParser(
    interpolation=configparser.ExtendedInterpolation())
ext.read_string("[a]\nx = 1\n[b]\ny = ${a:x}-${x}\nx = 2\n")
print(ext.get("b", "y"))

d = configparser.ConfigParser()
d.read_dict({"s": {"k": "v", "n": "3"}})
print(d.get("s", "k"), d.getint("s", "n"))

root = tempfile.mkdtemp()
path = os.path.join(root, "c.ini")
with open(path, "w") as f:
    f.write("[s]\nkey: value\nmulti = one\n\ttwo\n")
fcp = configparser.ConfigParser()
print(len(fcp.read([path,
                    os.path.join(root, "missing.ini")])))
print(fcp.get("s", "key"), repr(fcp.get("s", "multi")))

nv = configparser.ConfigParser(allow_no_value=True)
nv.read_string("[s]\nflag\n")
print(nv.get("s", "flag"), nv.has_option("s", "flag"))
