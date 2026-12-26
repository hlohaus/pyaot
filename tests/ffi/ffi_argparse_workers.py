# --ffi argparse with type=int/default=None (the g4f CLI smoke
# shape): Namespace.__getattr__ compares the stored value with
# the _NONE sentinel chr(0)+"pyaot-none"+chr(0); under --ffi the
# Any comparison converts the native str (embedded NUL stored as
# C0 80) to a foreign str, which used to die with
# UnicodeDecodeError byte 0xc0 instead of printing workers 1.
import argparse
from typing import Any

p = argparse.ArgumentParser()
p.add_argument("--workers", type=int, default=None)
p.add_argument("--bind", default=None)
args = p.parse_args(["--workers", "1"])
print("workers", args.workers)
print("bind", args.bind)
empty = p.parse_args([])
print(empty.workers, empty.bind)

x: Any = "default/file.txt"
sentinel = chr(0) + "pyaot-none" + chr(0)
print(x == sentinel)
y: Any = sentinel
print(y == sentinel, len(y))
