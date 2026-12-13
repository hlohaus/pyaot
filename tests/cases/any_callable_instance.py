from typing import Any


class Bearer:
    def __call__(self, request: Any) -> Any:
        if request is None:
            return None
        return "creds:" + str(request)


fn: Any = Bearer()
print(callable(fn))
print(fn(None))
print(fn(request=None))
print(fn("abc"))
print(fn(request="xyz"))
try:
    fn()
except TypeError as e:
    print("typeerror", type(e).__name__)
print(fn(None))
