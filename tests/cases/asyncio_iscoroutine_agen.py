# asyncio.iscoroutine() must be False for an async generator
# (it has __aiter__/__anext__, not __await__), so sync dispatch
# helpers like g4f's to_sync_generator iterate it instead of
# trying to await it.  Coroutines keep __await__ and no
# __aiter__; plain generators keep __iter__/__next__ only.
import asyncio
from typing import Any


async def await_callback(callback: Any, timeout: Any = None) -> Any:
    return await callback()


def to_sync_generator(generator: Any, stream: bool = True,
                      timeout: Any = None):
    if asyncio.iscoroutine(generator):
        yield asyncio.run(generator)
        return
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    gen = generator.__aiter__()
    try:
        while True:
            yield loop.run_until_complete(
                await_callback(gen.__anext__, timeout))
    except StopAsyncIteration:
        pass
    finally:
        asyncio.set_event_loop(None)
        loop.close()


class Provider:
    supports_stream = True

    @classmethod
    async def create_async_generator(cls, model: Any = None,
                                     messages: Any = None,
                                     **kwargs: Any):
        yield "first"
        yield "last"

    @classmethod
    async def create_async(cls, model: Any = None,
                           messages: Any = None, **kwargs: Any):
        return "async-result"


def get_provider_method(provider: Any) -> Any:
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        return to_sync_generator(
            provider.create_async_generator(*args, **kwargs),
            stream=provider.supports_stream)

    return wrapper


for chunk in get_provider_method(Provider)(model="m", messages=[]):
    print("chunk:", chunk)
print("coro via to_sync:",
      list(to_sync_generator(Provider.create_async(model="m"))))


async def agen():
    yield 1


async def coro():
    return 2


def gen():
    yield 3


def check(name: str, obj: Any) -> None:
    print(name, "iscoroutine", asyncio.iscoroutine(obj),
          "await", hasattr(obj, "__await__"),
          "aiter", hasattr(obj, "__aiter__"),
          "anext", hasattr(obj, "__anext__"),
          "iter", hasattr(obj, "__iter__"),
          "next", hasattr(obj, "__next__"))


check("agen", agen())
check("coro", coro())
check("gen", gen())
check("anext", agen().__anext__())
check("listiter", iter([1]))
print("done")
