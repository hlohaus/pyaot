"""Tuples and lists are sorted by value; every task has its own context."""
import asyncio
import contextvars
from typing import Any
def main() -> None:
    head: dict[str, Any] = {"b": 2, "a": "x", "c": 1}
    print(sorted((k, str(v)) for k, v in head.items()))
    print(sorted([(k, str(v)) for k, v in head.items()]))
    print(sorted(head.items(), key=lambda p: p[0]))
    d: dict[str, int] = {"b": 2, "a": 1}
    print(sorted(d.items()), sorted((k, v) for k, v in d.items()), sorted(d.items(), reverse=True))
    print(sorted([(2, "b"), (1, "z"), (1, "a")]), min([(2, "b"), (1, "z")]), max((k, v) for k, v in d.items()))
    x = [(2, "b"), (1, "z")]
    x.sort()
    print(x, sorted([[3, 1], [2, 9]]))
main()
v: contextvars.ContextVar[int] = contextvars.ContextVar("v", default=0)
async def child(name: str) -> None:
    print(name, v.get())
    v.set(v.get() + 10)
    await asyncio.sleep(0.01)
    print(name, v.get())
async def gen() -> Any:
    yield v.get()
    v.set(5)
    yield v.get()
async def amain() -> None:
    token = v.set(1)
    t = asyncio.ensure_future(child("a"))
    v.reset(token)
    u = asyncio.create_task(child("b"))
    await asyncio.sleep(0)
    print("main", v.get())
    await asyncio.gather(t, u, child("c"))
    print("main", v.get())
    await child("same")
    print("main", v.get())
    async for x in gen():
        print("gen", x)
    print("main", v.get())
    await asyncio.to_thread(v.set, 77)
    print("thread", v.get())
    ctx = contextvars.copy_context()
    ctx.run(v.set, 99)
    print(v.get(), ctx[v])
asyncio.run(amain())
print(v.get())
