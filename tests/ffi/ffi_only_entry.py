# --ffi-only: entry runs as __main__ in the embedded CPython;
# argv passes through and --exclude-module blocks foreign imports
# (runner builds with --ffi-only --exclude-module colorsys and
# runs with args "x y"; colorsys is stdlib, so only the blocker
# can make the import fail).
import json
import sys

print("name", __name__)
print("argv", sys.argv[1:])
print("json", json.dumps({"a": [1, 2]}, sort_keys=True))
try:
    import colorsys  # noqa: F401
    print("colorsys imported")
except ImportError:
    print("colorsys excluded")
