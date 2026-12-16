import asyncio
import pkgutil

# asyncio submodules / Runner / isfuture
import asyncio.base_events
import asyncio.streams

print(asyncio.base_events.BaseEventLoop is not None,
      asyncio.streams.StreamReader is not None)

async def answer():
    return 42

print(asyncio.isfuture(asyncio.Future()),
      asyncio.iscoroutine(answer()))
with asyncio.Runner() as runner:
    print(runner.run(answer()))

# pkgutil
print(callable(pkgutil.iter_modules), callable(pkgutil.get_data))

