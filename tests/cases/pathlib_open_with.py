# Path.open() used as a context manager: the result crosses
# through Any (method return widening), so the Any file value
# must support __enter__/__exit__ (and iteration) like a real
# TextIOWrapper.  g4f's usage logging does exactly this after
# every GUI conversation.
import os
from pathlib import Path
from typing import Any


def run(path: Path):
    yield "chunk"
    with path.open("a") as f:
        f.write("hello\n")
    yield "done"


tmp = Path(os.environ.get("TMPDIR", "/tmp")) / "pyaot_pathlib_open_with.txt"
if tmp.exists():
    tmp.unlink()
for chunk in run(tmp):
    print(chunk)
with tmp.open("r") as f:
    print(repr(f.read()))
with tmp.open("r") as f:
    for line in f:
        print("line", repr(line))


def check(obj: Any) -> None:
    print("enter", hasattr(obj, "__enter__"),
          "exit", hasattr(obj, "__exit__"),
          "iter", hasattr(obj, "__iter__"),
          "next", hasattr(obj, "__next__"),
          "type", type(obj).__name__)


check(tmp.open("r"))
tmp.unlink()
print("done")
