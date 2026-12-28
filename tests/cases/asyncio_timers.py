"""Timers: order, cancellation, and no stale wake after a cancelled sleep."""
import asyncio
import time


async def value(x):
    return x


async def stubborn():
    try:
        await asyncio.sleep(0.05)
    except asyncio.CancelledError:
        pass
    start = time.monotonic()
    await asyncio.sleep(0.2)
    return time.monotonic() - start > 0.19


async def main():
    loop = asyncio.get_running_loop()
    seen = []
    start = loop.time()
    for delay, name in ((0.03, "c"), (0.01, "a"), (0.02, "b"), (0.01, "a2")):
        loop.call_at(start + delay, seen.append, name)
    dropped = loop.call_later(0.015, seen.append, "never")
    dropped.cancel()
    dropped.cancel()
    print(dropped.cancelled())
    await asyncio.sleep(0.05)
    print(seen)

    task = asyncio.create_task(stubborn())
    await asyncio.sleep(0.01)
    task.cancel()
    print("slept long enough:", await task)

    total = 0
    for i in range(500):
        total += await asyncio.wait_for(value(i), 60)
    print(total)
    handles = [loop.call_later(0.01 + i / 100000, seen.append, i)
               for i in range(100)]
    for i, handle in enumerate(handles):
        if i % 10:
            handle.cancel()
    await asyncio.sleep(0.05)
    print(seen[4:])
    try:
        await asyncio.wait_for(asyncio.sleep(5), 0.02)
    except asyncio.TimeoutError:
        print("timeout")


asyncio.run(main())
