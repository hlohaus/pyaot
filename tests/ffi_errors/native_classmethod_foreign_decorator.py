import functools
class C:
    @classmethod
    @functools.lru_cache(maxsize=None)
    def make(cls, x):
        return x
print(C.make(1))
