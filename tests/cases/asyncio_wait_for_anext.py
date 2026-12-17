import asyncio


async def agen():
    yield "a"
    yield "b"


async def main():
    gen = agen().__aiter__()
    print(await asyncio.wait_for(gen.__anext__(), 10))
    print(await asyncio.wait_for(gen.__anext__(), 10))


asyncio.run(main())
