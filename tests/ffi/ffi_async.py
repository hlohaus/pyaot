import asyncio
async def compute():
    await asyncio.sleep(0)
    return 42
print(asyncio.run(compute()))
from asyncio import run
async def compute2():
    return "hi"
print(run(compute2()))
