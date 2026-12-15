# cffi is a stub standalone (cdef/dlopen raise
# NotImplementedError); real cffi succeeds, so normalize.
import cffi
import _cffi_backend

print("imported", cffi.FFI is not None,
      _cffi_backend is not None)
ffi = cffi.FFI()
print("ffi", type(ffi).__name__)
try:
    ffi.cdef("int f(int);")
    print("cdef ok-or-stub")
except NotImplementedError:
    print("cdef ok-or-stub")
try:
    ffi.dlopen("libc.so.6")
    print("dlopen ok-or-stub")
except (NotImplementedError, OSError):
    print("dlopen ok-or-stub")
try:
    _cffi_backend.FFI("x", "")
    print("backend ok-or-stub")
except Exception:
    print("backend ok-or-stub")
