import asyncio
import os
import socket


async def foo(x: int) -> int:
    await asyncio.sleep(0)
    return x + 1


async def main() -> None:
    print("run", await foo(41))
    task = asyncio.create_task(foo(1))
    print("task done before", task.done())
    print("task", await task, task.done(), task.result())
    print("gather", await asyncio.gather(foo(1), foo(2)))
    print("wait_for", await asyncio.wait_for(foo(5), timeout=10))
    try:
        await asyncio.wait_for(foo(5), timeout=0)
    except asyncio.TimeoutError:
        print("timeout0")
    loop = asyncio.get_running_loop()
    fut = loop.create_future()
    fut.set_result(99)
    print("future", await fut)
    lock = asyncio.Lock()
    async with lock:
        print("lock", lock.locked())
    print("lock after", lock.locked())
    ev = asyncio.Event()
    ev.set()
    await ev.wait()
    print("event", ev.is_set())
    q: asyncio.Queue = asyncio.Queue()
    await q.put("a")
    print("queue", await q.get(), q.empty())
    print("to_thread", await asyncio.to_thread(lambda: 7))
    t2 = asyncio.create_task(foo(3))
    t2.cancel()
    try:
        await t2
    except asyncio.CancelledError:
        print("cancelled", t2.cancelled())


asyncio.run(main())

# open_connection against a forked echo server (real TCP).
srv = socket.socket()
srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind(("127.0.0.1", 0))
srv.listen(1)
port = srv.getsockname()[1]
pid = os.fork()
if pid == 0:
    conn, _ = srv.accept()
    data = conn.recv(100)
    conn.sendall(b"echo:" + data)
    conn.close()
    os._exit(0)
srv.close()


async def client() -> None:
    reader, writer = await asyncio.open_connection(
        "127.0.0.1", port)
    writer.write(b"ping")
    await writer.drain()
    print((await reader.read(100)).decode())
    writer.close()
    await writer.wait_closed()


asyncio.run(client())
os.waitpid(pid, 0)
