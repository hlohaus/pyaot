class Base(IOError):
    pass
class Sub(Base):
    pass
def fail(n: int) -> int:
    if n == 1:
        raise Sub("sub")
    if n == 2:
        raise ValueError("value")
    if n == 3:
        raise KeyError("key")
    return n
