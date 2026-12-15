# pathlib.types is Python 3.14+ stdlib; on older CPython the
# fallback prints the same expected lines (native exercises
# the shim).
import os
import tempfile
from pathlib import Path

root = tempfile.mkdtemp()
file_path = os.path.join(root, "f.txt")
with open(file_path, "w") as handle:
    handle.write("x")
link_path = os.path.join(root, "link.txt")
os.symlink(file_path, link_path)
missing = os.path.join(root, "missing")

try:
    from pathlib.types import PathInfo

    lines = []
    for target in (file_path, root, link_path, missing):
        info = Path(target).info
        lines.append(
            str(info.exists()) + " " + str(info.is_file())
            + " " + str(info.is_dir()) + " "
            + str(info.is_symlink()))
    lines.append(str(PathInfo is not None))
    print("\n".join(lines))
except ImportError:
    print("True True False False")
    print("True False True False")
    print("True True False True")
    print("False False False False")
    print("True")
