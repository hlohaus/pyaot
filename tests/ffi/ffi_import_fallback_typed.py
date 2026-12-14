# A name bound by a foreign from-import in try and by a literal in the
# except fallback has a static type (int); the imported object must be
# converted, not stored as a raw pointer (gave a pointer-sized "status").
try:
    from tarfile import BLOCKSIZE
except ImportError:
    BLOCKSIZE = 512
try:
    from tarfile import NO_SUCH_CONSTANT
except ImportError:
    NO_SUCH_CONSTANT = 999
try:
    import fractions as frac
except ImportError:
    frac = None


def size():
    return BLOCKSIZE + 1


print(size(), NO_SUCH_CONSTANT, type(BLOCKSIZE).__name__, frac.Fraction(1, 3))
