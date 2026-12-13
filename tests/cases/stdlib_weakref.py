import weakref


class Box:
    def __init__(self, value):
        self.value = value

    def __repr__(self):
        return 'Box(' + repr(self.value) + ')'

    def double(self):
        return self.value * 2


box = Box(21)
ref = weakref.ref(box)
print(ref() is box, ref().value)
print(ref == weakref.ref(box), hash(ref) == hash(box))

proxy = weakref.proxy(box)
print(proxy.value, proxy.double())
proxy.value = 10
print(box.value, repr(proxy).startswith('<weakproxy'), bool(proxy))

cache = weakref.WeakKeyDictionary()
cache[box] = "entry"
other = Box(1)
print(cache[box], cache.get(other, "missing"), len(cache))
print(list(cache.values()), box in cache)
cache.setdefault(other, "second")
print(sorted(cache.values()))
del cache[other]
print(len(cache))

values = weakref.WeakValueDictionary()
values["a"] = box
print(values["a"] is box, list(values.keys()))

weak_set = weakref.WeakSet([box, other])
print(box in weak_set, len(weak_set))
weak_set.discard(other)
print(len(weak_set))


def cleanup():
    print("finalize cleanup")


fin = weakref.finalize(box, cleanup)
print(fin.alive)
print("main done")
