# numba is a passthrough standalone (jit returns the plain
# function; pyaot already compiles it natively), torch is a
# stub (constructing/calling raises NotImplementedError),
# typing_extensions constructs/decorators pass through.
# numba/torch are not installed for CPython here, so the
# fallback prints the same lines; native exercises the shims.
from typing import Any

from typing_extensions import (
    Annotated, Doc, Final, Literal, NotRequired, Self, TypedDict,
    assert_type, cast, final, get_args, get_origin, override,
    reveal_type,
)


class Point(TypedDict):
    x: int
    y: NotRequired[int]


p = Point(x=1)
print("typeddict", p["x"], cast(int, 3), assert_type(4, int),
      reveal_type(5))
print("constructs", Annotated[int, 5] is not None,
      Literal[1, 2] is not None, Final[int] is not None,
      Self is not None, Doc("hi").documentation)
print("origin/args", get_origin(int) is None, get_args(int) == ())


class Sealed:
    @final
    def value(self) -> int:
        return 7


class Child(Sealed):
    @override
    def value(self) -> int:
        return 8


print("decorators", Sealed().value(), Child().value())

try:
    import numba
    from numba import float64, jit, njit, objmode, prange
    _have_numba = True
except ImportError:
    _have_numba = False

    def jit(fn=None, **kwargs):
        if fn is None or not callable(fn):
            return lambda f: f
        return fn

    njit = jit
    prange = range


@jit
def add(a: int, b: int) -> int:
    return a + b


@njit(parallel=True, fastmath=True)
def total(n: int) -> int:
    s = 0
    for i in prange(n):
        s += i
    return s


@jit("float64(float64)")
def half(x: float) -> float:
    return x / 2.0


print("numba jit", add(2, 3), total(10), half(5.0))
if _have_numba:
    print("numba version", numba.__version__ == "0+pyaot",
          numba.cuda.is_available(), float64)
    with objmode(y="float64"):
        y = 1.5
    print("objmode", y)
    try:
        numba.typed.Dict.empty()
        print("typed no error")
    except NotImplementedError as e:
        print("typed NotImplementedError", "pyaot:" in str(e))
else:
    print("numba version True False float64")
    print("objmode 1.5")
    print("typed NotImplementedError True")

try:
    import torch
    import torch.nn as nn
    from torch import Tensor
    from torch.nn import Linear, Module
    _have_torch = True
except ImportError:
    _have_torch = False
    Module = object


class Net(Module):
    pass


if _have_torch:

    print("torch version", torch.__version__ == "0+pyaot",
          torch.cuda.is_available(), torch.cuda.device_count())
    print("torch dtype/device", repr(torch.float32),
          torch.device("cuda:1").type,
          torch.device("cuda:1").index,
          torch.is_tensor(3))
    print("torch subclass", Net is not None, Tensor is not None,
          Linear is not None)
    with torch.no_grad():
        print("no_grad ok")
    torch.manual_seed(0)
    for make in [lambda: torch.tensor([1, 2]),
                 lambda: torch.zeros(3),
                 lambda: Linear(4, 2),
                 lambda: Net()]:
        try:
            make()
            print("no error")
        except NotImplementedError as e:
            print("NotImplementedError", "pyaot:" in str(e))
else:
    print("torch version True False 0")
    print("torch dtype/device torch.float32 cuda 1 False")
    print("torch subclass True True True")
    print("no_grad ok")
    for _i in range(4):
        print("NotImplementedError True")
