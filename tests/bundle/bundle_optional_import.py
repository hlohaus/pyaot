# Auto-bundled (--bundle): an optional foreign import that is not
# installed is skipped with a warning (the program's own
# try/except ImportError fallback runs), while installed foreign
# imports are bundled and work isolated.
try:
    import nonexistent_optional_pkg_xyz

    HAS_OPTIONAL = True
except ImportError:
    HAS_OPTIONAL = False

import requests

print(HAS_OPTIONAL)
session = requests.Session()
prepared = session.prepare_request(
    requests.Request("GET", "https://example.invalid/path",
                     params={"q": "1"}))
print(prepared.method, prepared.url)
session.close()
