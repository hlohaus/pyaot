# list(<foreign> if cond else <list[str]>) is a foreign value in codegen
# but list[str] in inference: the conversion must produce str slots
# (anondrop's list(sys.argv[1:] if argv is None else argv) read "").
import sys
from typing import List, Optional


def words(argv: Optional[List[str]] = None) -> List[str]:
    return list(sys.argv[:0] + ["alpha", "beta"] if argv is None else argv)


print(words())
print(words(["x", "y"]))
w = words()
print(len(w), w[0], w[-1].upper())
