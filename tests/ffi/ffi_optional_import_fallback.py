# Optional-import fallback under --ffi: foreign from-import
# competing with fallback def (present module wins), excluded/
# missing module fallback, foreign bytes slicing.
try:
    from brotli import compress
except ImportError:
    def compress(data):
        return b"fallback:" + data

print(compress(b"abc")[:20])

try:
    from nonexistent_xyz_pyaot import thing
except (ImportError, ModuleNotFoundError):
    def thing():
        return "fallback"

print(thing())

try:
    from json import dumps
except ImportError:
    def dumps(obj):
        return "fallback"

print(dumps({"a": 1}))
