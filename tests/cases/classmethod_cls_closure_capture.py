import asyncio
from typing import Union


class Router:
    _cache: dict[str, Union[dict, list]] = {"P": ["a"]}

    @classmethod
    async def get_models(cls, provider, timeout: float = 4.0):
        name = getattr(provider, "__name__", str(provider))
        static = ("x",)
        models_needs_auth = bool(
            getattr(provider, "models_needs_auth", False))
        print("before", type(cls._cache), models_needs_auth)

        async def _load():
            cls._cache[name] = static
            return static

        cached = cls._cache.get(name)
        print("cached", cached)
        if cached is not None:
            return cached
        return await _load()

    @classmethod
    def sync_get(cls, name):
        def read():
            return cls._cache.get(name)

        return read()


class P:
    models_needs_auth = False


class Q:
    models_needs_auth = False


print(asyncio.run(Router.get_models(P)))
print(asyncio.run(Router.get_models(Q)))
print(Router.sync_get("P"))
print(Router._cache)
