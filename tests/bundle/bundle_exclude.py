# --bundle-exclude brotli: an installed optional dependency is
# dropped from the bundle even though the program imports it;
# the try/except ImportError fallback runs isolated, while the
# rest of the bundle (requests) still works.  The runner checks
# the isolated output starts with False (CPython in the venv,
# where brotli is installed, would print True).
try:
    import brotli

    HAS_BROTLI = True
except ImportError:
    HAS_BROTLI = False

import requests

print(HAS_BROTLI)
session = requests.Session()
prepared = session.prepare_request(
    requests.Request("GET", "https://example.invalid/path",
                     params={"q": "1"}))
print(prepared.method, prepared.url)
session.close()

# From-import competing with a fallback def: with brotli
# excluded from the bundle the fallback definition must run.
try:
    from brotli import compress
except ImportError:
    def compress(data):
        return b"fallback:" + data

print(compress(b"abc"))
