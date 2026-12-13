import types

ns = types.SimpleNamespace(x=1, y="two")
print(ns.x, ns.y)
print(ns)
ns.z = [3]
print(ns.z)
print(ns == types.SimpleNamespace(x=1, y="two", z=[3]))
print(ns == types.SimpleNamespace(x=1))
print(vars(ns)["x"])

mod = types.ModuleType("mymod", "docs")
print(mod.__name__, mod.__doc__)
mod.answer = 42
print(mod.answer, isinstance(mod, types.ModuleType))


class LazyModule(types.ModuleType):
    def __getattr__(self, name):
        return "lazy:" + name


lazy = LazyModule("lazy")
print(lazy.__name__, lazy.whatever,
      isinstance(lazy, types.ModuleType))

print(isinstance(None, types.NoneType))
print(types.NoneType is type(None))
print(types.EllipsisType is type(Ellipsis))

proxy = types.MappingProxyType({"a": 1, "b": 2})
print(proxy["a"], len(proxy), "b" in proxy, proxy.get("c", 3))
print(sorted(proxy.keys()), proxy.copy())
print(proxy == {"a": 1, "b": 2})


class WithDynamic:
    def __init__(self):
        self._value = 5

    @types.DynamicClassAttribute
    def value(self):
        return self._value * 2


print(WithDynamic().value)
print(types.resolve_bases([int, str]))
