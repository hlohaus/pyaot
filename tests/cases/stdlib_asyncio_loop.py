import asyncio


async def worker(name, delay):
    print("start", name)
    await asyncio.sleep(delay)
    print("end", name)
    return name


async def ticker(name):
    for i in range(3):
        print(name, i)
        await asyncio.sleep(0)
    print(name, "done")


async def cancellable():
    try:
        await asyncio.sleep(10)
    except asyncio.CancelledError:
        print("cancellable cleanup")
        raise


async def failer():
    await asyncio.sleep(0.01)
    raise ValueError("boom")


async def lock_user(lock, name, delay):
    async with lock:
        print("locked", name)
        await asyncio.sleep(delay)
        print("unlocking", name)


async def producer(queue):
    for i in range(3):
        await asyncio.sleep(0.01)
        await queue.put(i)
        print("put", i)


async def consumer(queue):
    total = 0
    for i in range(3):
        item = await queue.get()
        print("got", item)
        total += item
        queue.task_done()
    return total


async def echo_handler(reader, writer):
    data = await reader.readline()
    await asyncio.sleep(0.01)
    writer.write(b"echo:" + data)
    await writer.drain()
    writer.close()
    await writer.wait_closed()


async def client(port, msg):
    reader, writer = await asyncio.open_connection(
        "127.0.0.1", port)
    writer.write(msg + b"\n")
    await writer.drain()
    data = await reader.readline()
    writer.close()
    await writer.wait_closed()
    return data.decode().strip()


async def main():
    # Concurrent tasks: shorter sleep finishes first.
    t1 = asyncio.create_task(worker("a", 0.05))
    t2 = asyncio.create_task(worker("b", 0.01))
    print("main")
    print("gather", await asyncio.gather(t1, t2))

    # sleep(0) interleaving.
    await asyncio.gather(ticker("x"), ticker("y"))

    # call_soon / call_later ordering.
    loop = asyncio.get_running_loop()
    def _soon():
        print("call_soon")

    def _later():
        print("call_later")

    loop.call_soon(_soon)
    loop.call_later(0.02, _later)
    await asyncio.sleep(0.04)
    print("after timers")

    # Cancellation of a sleeping task runs its cleanup.
    task = asyncio.create_task(cancellable())
    await asyncio.sleep(0.01)
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        print("cancelled", task.cancelled(), task.done())

    # Cancel before first step: body never runs.
    never = asyncio.create_task(worker("never", 0))
    never.cancel()
    try:
        await never
    except asyncio.CancelledError:
        print("never cancelled", never.cancelled())

    # wait_for timeout cancels the inner task.
    try:
        await asyncio.wait_for(cancellable(), timeout=0.02)
    except asyncio.TimeoutError:
        print("wait_for timeout")
    print("wait_for ok",
          await asyncio.wait_for(worker("w", 0.01), timeout=1))

    # gather with exceptions.
    results = await asyncio.gather(
        worker("g", 0.01), failer(), return_exceptions=True)
    print("gather exc", results[0],
          type(results[1]).__name__, str(results[1]))
    try:
        await asyncio.gather(failer())
    except ValueError as exc:
        print("gather raised", str(exc))

    # shield: outer cancellation does not cancel inner.
    inner = asyncio.create_task(worker("shielded", 0.03))
    outer = asyncio.create_task(
        _await_shield(inner))
    await asyncio.sleep(0.01)
    outer.cancel()
    try:
        await outer
    except asyncio.CancelledError:
        print("outer cancelled")
    print("shielded result", await inner)

    # wait FIRST_COMPLETED and timeout.
    slow = asyncio.create_task(worker("slow", 0.05))
    fast = asyncio.create_task(worker("fast", 0.01))
    done, pending = await asyncio.wait(
        {slow, fast}, return_when=asyncio.FIRST_COMPLETED)
    print("wait first", len(done), len(pending),
          fast in done, slow in pending)
    done, pending = await asyncio.wait({slow}, timeout=0.01)
    print("wait timeout", len(done), len(pending))
    print("slow done", await slow)

    # Lock contention: second waiter blocks until release.
    lock = asyncio.Lock()
    await asyncio.gather(lock_user(lock, "l1", 0.02),
                         lock_user(lock, "l2", 0))
    print("lock free", lock.locked())

    # Event wakes waiters.
    event = asyncio.Event()

    async def waiter(name):
        await event.wait()
        print("event woke", name)

    wtasks = [asyncio.create_task(waiter("e1")),
              asyncio.create_task(waiter("e2"))]
    await asyncio.sleep(0.01)
    event.set()
    await asyncio.gather(*wtasks)

    # Semaphore limits concurrency.
    sem = asyncio.Semaphore(1)

    async def sem_user(name: str):
        async with sem:
            print("sem", name)
            await asyncio.sleep(0.01)

    await asyncio.gather(sem_user("s1"), sem_user("s2"))
    print("sem done")

    # Queue producer/consumer with join.
    queue = asyncio.Queue(maxsize=2)
    prod = asyncio.create_task(producer(queue))
    cons = asyncio.create_task(consumer(queue))
    print("queue total", await cons)
    await prod
    await queue.join()
    print("queue joined", queue.empty())

    # Condition notify.
    cond = asyncio.Condition()
    state = {"ready": False}

    async def cond_waiter():
        async with cond:
            await cond.wait_for(lambda: state["ready"])
            print("cond woke")

    ctask = asyncio.create_task(cond_waiter())
    await asyncio.sleep(0.01)
    async with cond:
        state["ready"] = True
        cond.notify_all()
    await ctask

    # Future completed by another task.
    fut = loop.create_future()

    async def setter():
        await asyncio.sleep(0.01)
        fut.set_result(99)

    asyncio.create_task(setter())
    print("future", await fut)

    # current_task / all_tasks.
    current = asyncio.current_task()
    print("current is main task", current is not None,
          len(asyncio.all_tasks()) >= 1)

    # timeout context manager.
    try:
        async with asyncio.timeout(0.02):
            await asyncio.sleep(10)
    except asyncio.TimeoutError:
        print("timeout ctx")

    # TaskGroup.
    async with asyncio.TaskGroup() as tg:
        tg.create_task(worker("tg1", 0.02))
        tg.create_task(worker("tg2", 0.01))
    print("taskgroup done")

    # Concurrent echo server clients.
    server = await asyncio.start_server(
        echo_handler, "127.0.0.1", 0)
    port = server.sockets[0].getsockname()[1]
    replies = await asyncio.gather(
        client(port, b"one"), client(port, b"two"))
    print("echo", replies)
    server.close()
    await server.wait_closed()
    print("server closed", not server.is_serving())


async def _await_shield(inner):
    return await asyncio.shield(inner)


asyncio.run(main())

# run_until_complete / run_forever with stop.
loop = asyncio.new_event_loop()
print("run_until_complete",
      loop.run_until_complete(worker("ruc", 0.01)))


async def stopper():
    await asyncio.sleep(0.02)
    print("stopping")
    loop.stop()


loop.create_task(stopper())
def _forever_soon():
    print("forever soon")


loop.call_soon(_forever_soon)
loop.run_forever()
print("run_forever returned")
loop.close()
print("loop closed", loop.is_closed())

# get_running_loop outside a loop raises.
try:
    asyncio.get_running_loop()
    print("running loop present")
except RuntimeError:
    print("no running loop")
