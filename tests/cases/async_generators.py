# Async generators, async for, async with in the sequential model.
import asyncio

async def agen():
    print("agen start")
    yield 1
    print("agen mid")
    yield 2
    print("agen end")

class Ctx:
    async def __aenter__(self):
        print("enter")
        return 7

    async def __aexit__(self, exc_type, exc, tb):
        print("exit", exc_type is None)
        return False

class AIter:
    def __init__(self):
        self.i = 0

    def __aiter__(self):
        return self

    async def __anext__(self):
        self.i += 1
        if self.i > 3:
            raise StopAsyncIteration
        return self.i * 10

async def echo():
    x: int = yield 0
    while True:
        x = yield x + 1

async def thrower():
    try:
        yield 1
    except ValueError:
        print("athrow caught")
        yield 2
    finally:
        print("athrow finally")

async def closer():
    try:
        yield 1
        yield 2
    finally:
        print("aclose finally")

async def lazy_coro():
    print("coro body")
    return 5

async def main():
    print("main start")
    async for v in agen():
        print("got", v)
    async with Ctx() as val:
        print("inside", val)
    try:
        async with Ctx():
            raise ValueError("boom")
    except ValueError:
        print("async with propagated")
    async for v in AIter():
        print("aiter", v)
    e = echo()
    print(await e.__anext__())
    print(await e.asend(41))
    await e.aclose()
    print("echo closed")
    t = thrower()
    print(await t.__anext__())
    print(await t.athrow(ValueError("x")))
    try:
        print(await t.__anext__())
    except StopAsyncIteration:
        print("thrower exhausted")
    c = closer()
    print(await c.__anext__())
    await c.aclose()
    await c.aclose()
    await closer().aclose()
    print("close ok")
    vals = [x async for x in agen()]
    print(vals)
    coro = lazy_coro()
    print("coro created")
    print(await coro)
    await asyncio.sleep(0)
    print("main end")
    return 5

print("before run")
print(asyncio.run(main()))
print("after run")
