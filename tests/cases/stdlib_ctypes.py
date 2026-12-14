import ctypes
import ctypes.util

# Scalar types.
i = ctypes.c_int(42)
print(i.value, ctypes.sizeof(i), ctypes.sizeof(ctypes.c_int))
i.value = -7
print(i.value)
print(ctypes.c_uint(-1).value)
print(ctypes.c_double(1.5).value, ctypes.c_float(0.5).value)
print(ctypes.c_char(b"a").value, ctypes.c_bool(1).value)
print(ctypes.c_char_p(b"hello").value)
print(ctypes.c_void_p(None).value)
print(ctypes.c_longlong(2 ** 40).value)

# Buffers and pointers.
buf = ctypes.create_string_buffer(b"hello", 16)
print(buf.value, buf.raw[:6], ctypes.sizeof(buf))
buf.value = b"bye"
print(buf.value)
print(ctypes.string_at(ctypes.addressof(buf)))
p = ctypes.POINTER(ctypes.c_int)(i)
print(p.contents.value, p[0])
p[0] = 99
print(i.value)
print(bool(p), bool(ctypes.POINTER(ctypes.c_int)()))

# Arrays via Array subclass.
class IntArray(ctypes.Array):
    _type_ = ctypes.c_int
    _length_ = 3


arr = IntArray(1, 2, 3)
print(list(arr), len(arr), arr[1])
arr[1] = 20
print(list(arr), ctypes.sizeof(arr))

# Structures with natural alignment.
class Point(ctypes.Structure):
    _fields_ = [("x", ctypes.c_int), ("y", ctypes.c_double),
                ("tag", ctypes.c_int)]


pt = Point(3, 2.5, 7)
print(pt.x, pt.y, pt.tag)
print(ctypes.sizeof(Point), ctypes.alignment(Point))
pt.x = 10
print(pt.x)


class Packed(ctypes.Structure):
    _pack_ = 1
    _fields_ = [("a", ctypes.c_char), ("b", ctypes.c_int)]


print(ctypes.sizeof(Packed))


class Inner(ctypes.Structure):
    _fields_ = [("v", ctypes.c_int)]


class Outer(ctypes.Structure):
    _fields_ = [("inner", Inner), ("n", ctypes.c_int)]


outer = Outer()
outer.inner.v = 5
outer.n = 6
print(outer.inner.v, outer.n, ctypes.sizeof(Outer))


class Bits(ctypes.Structure):
    _fields_ = [("a", ctypes.c_uint, 3),
                ("b", ctypes.c_uint, 5)]


bits = Bits()
bits.a = 5
bits.b = 17
print(bits.a, bits.b)

# cast / byref / memmove / memset / memcmp.
print(ctypes.cast(ctypes.byref(i), ctypes.c_void_p).value ==
      ctypes.addressof(i))
dst = ctypes.create_string_buffer(8)
ctypes.memset(dst, 65, 4)
print(dst.raw[:4])
ctypes.memmove(dst, b"xy", 2)
print(dst.raw[:4])

# Real foreign calls into libm/libc.
libm_name = ctypes.util.find_library("m")
print(libm_name is not None)
libm = ctypes.CDLL(libm_name)
libm.sqrt.argtypes = [ctypes.c_double]
libm.sqrt.restype = ctypes.c_double
print(libm.sqrt(16.0), libm.sqrt(2.0) > 1.41)
libm.pow.argtypes = [ctypes.c_double, ctypes.c_double]
libm.pow.restype = ctypes.c_double
print(libm.pow(2.0, 10.0))
libc = ctypes.CDLL("libc.so.6")
# Attribute names colliding with builtins (abs) need
# __getitem__ in pyaot standalone (documented limit).
libc_abs = libc["abs"]
libc_abs.argtypes = [ctypes.c_int]
libc_abs.restype = ctypes.c_int
print(libc_abs(-123))
libc.strlen.argtypes = [ctypes.c_char_p]
libc.strlen.restype = ctypes.c_size_t
print(libc.strlen(b"hello world"))
out = ctypes.create_string_buffer(32)
libc.snprintf.argtypes = [ctypes.c_char_p, ctypes.c_size_t,
                          ctypes.c_char_p]
libc.snprintf.restype = ctypes.c_int
n = libc.snprintf(out, 32, b"%s=%d", b"answer", 42)
print(n, out.value)
# byref out-parameter: strtol with endptr.
endptr = ctypes.c_char_p()
libc.strtol.argtypes = [ctypes.c_char_p,
                        ctypes.POINTER(ctypes.c_char_p),
                        ctypes.c_int]
libc.strtol.restype = ctypes.c_long
value = libc.strtol(b"123abc", ctypes.byref(endptr), 10)
print(value, endptr.value)
# Callback through qsort.
CMP = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_void_p,
                       ctypes.c_void_p)


def compare(a, b):
    va = ctypes.cast(a, ctypes.POINTER(ctypes.c_int))[0]
    vb = ctypes.cast(b, ctypes.POINTER(ctypes.c_int))[0]
    if va > vb:
        return 1
    if va < vb:
        return -1
    return 0


data = IntArray(3, 1, 2)
libc.qsort.argtypes = [ctypes.c_void_p, ctypes.c_size_t,
                       ctypes.c_size_t, CMP]
libc.qsort.restype = None
libc.qsort(data, 3, ctypes.sizeof(ctypes.c_int), CMP(compare))
print(list(data))

# errno.
ctypes.set_errno(42)
print(ctypes.get_errno())

# Missing symbol / library raise clearly.
try:
    libm.no_such_function_xyz
except AttributeError:
    print("missing symbol: AttributeError")
try:
    ctypes.CDLL("libno_such_library_xyz.so")
except OSError:
    print("missing library: OSError")
