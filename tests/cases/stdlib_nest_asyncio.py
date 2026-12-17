import asyncio

import nest_asyncio2 as nest_asyncio


async def inner():
    await asyncio.sleep(0)
    return 42


async def outer():
    loop = asyncio.get_running_loop()
    nest_asyncio.apply(loop)
    return loop.run_until_complete(inner())


print(asyncio.run(outer()))
