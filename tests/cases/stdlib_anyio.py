import anyio


async def worker(name: str, results,
                 delay: float):
    await anyio.sleep(delay)
    results.append(name)


async def locked(name: str, order, lock):
    async with lock:
        order.append(name)
        await anyio.sleep(0.01)


async def main():
    results: list[str] = []
    async with anyio.create_task_group() as tg:
        tg.start_soon(worker, "slow", results, 0.05)
        tg.start_soon(worker, "fast", results, 0.01)
    print("taskgroup", results)

    with anyio.move_on_after(0.05) as scope:
        await anyio.sleep(1)
        print("not cancelled")
    print("move_on_after", scope.cancelled_caught,
          scope.cancel_called)

    try:
        with anyio.fail_after(0.05):
            await anyio.sleep(1)
        print("no timeout")
    except TimeoutError:
        print("fail_after TimeoutError")

    event = anyio.Event()

    async def setter():
        await anyio.sleep(0.01)
        event.set()

    async with anyio.create_task_group() as tg:
        tg.start_soon(setter)
        await event.wait()
    print("event", event.is_set())

    lock = anyio.Lock()
    order: list[str] = []

    async with anyio.create_task_group() as tg:
        tg.start_soon(locked, "a", order, lock)
        tg.start_soon(locked, "b", order, lock)
    print("lock", order, lock.locked())

    sem = anyio.Semaphore(1)
    await sem.acquire()
    try:
        sem.acquire_nowait()
        print("sem allowed")
    except anyio.WouldBlock:
        print("sem WouldBlock", sem.value)
    sem.release()
    print("sem released", sem.value)

    limiter = anyio.CapacityLimiter(2)
    await limiter.acquire()
    print("limiter", limiter.borrowed_tokens,
          limiter.available_tokens)
    limiter.release()

    send, receive = anyio.create_memory_object_stream(2)
    await send.send("one")
    send.send_nowait("two")
    try:
        send.send_nowait("three")
        print("stream allowed")
    except anyio.WouldBlock:
        print("stream WouldBlock")
    print("stream", await receive.receive(),
          receive.receive_nowait())
    await send.aclose()
    try:
        await receive.receive()
        print("stream not ended")
    except anyio.EndOfStream:
        print("stream EndOfStream")

    print("to_thread",
          await anyio.to_thread.run_sync(
              lambda x: x * 3, 7))
    print("cancelled class",
          anyio.get_cancelled_exc_class().__name__)
    return "done"


print(anyio.run(main))
