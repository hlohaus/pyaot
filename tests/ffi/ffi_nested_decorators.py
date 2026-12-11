import functools, re, os, collections, json
def outer():
    @functools.lru_cache(maxsize=None)
    def fib(n):
        return n if n < 2 else fib(n - 1) + fib(n - 2)
    print(fib(10), fib.cache_info())
outer()
data = collections.UserDict({"s": "a1b2", "p": "/tmp"})
print(re.sub(r"\d", "#", data["s"]))
print(os.path.join(data["p"], "x.txt"))
print(json.dumps(collections.OrderedDict([("b", 1), ("a", [2])]), sort_keys=True))
