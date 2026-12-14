# Conditional duplicate class with an unavailable foreign base
# (g4f/requests/curl_cffi.py FormData pattern): standalone the
# fallback branch runs; the unknown-base branch would raise
# NameError if taken, like CPython.
try:
    from pyaot_nonexistent_pkg import CurlMime
    has = True
except ImportError:
    has = False

if has:
    class FormData(CurlMime):
        pass
else:
    class FormData:
        def __init__(self):
            raise RuntimeError("runtime not available")

print("ok", has)
try:
    FormData()
except RuntimeError as e:
    print(str(e))

try:
    if True:
        class C(UndefinedBase):
            pass
    print("no error")
except NameError as e:
    print("NameError", str(e))
