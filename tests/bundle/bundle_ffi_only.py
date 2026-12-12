# --ffi-only --bundle: nothing compiled natively, the entry runs
# in the embedded CPython and imports the bundled package.
# Runner builds with --ffi-only --bundle and runs isolated.
import brotli

data = brotli.compress(b"hello ffi-only bundle " * 10)
print("roundtrip", brotli.decompress(data)[:21])
print("smaller", len(data) < 210)
