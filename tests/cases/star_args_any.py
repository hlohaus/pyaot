# f(*iterable) with *args: Any: elements of typed lists, sets, strings...
import asyncio


async def work(s: int) -> list:
    await asyncio.sleep(0.01)
    return [s]


async def work2(s: int) -> list:
    return [s]


async def main() -> None:
    print("a", await asyncio.gather(work(1), work(2)))
    jobs = [work(1), work(2)]
    print("b", await asyncio.gather(*jobs))
    print("c", await asyncio.gather(*[work(1), work(2)]))
    print("d", await asyncio.gather(*[work(i) for i in range(2)]))
    print("e", await asyncio.gather(*[work(1) for _ in range(2)]))


asyncio.run(main())


def count(*items: object) -> str:
    return ",".join(str(i) + type(i).__name__ for i in items)


from typing import Any


def anyway(*items: Any) -> str:
    return ",".join(str(i) + type(i).__name__ for i in items)


ints = [1, 2]
mixed = (1, "a", 2.5, None)
print(count(*ints), count(*mixed), count(*{7}), count(*"ab"))
print(anyway(*ints), anyway(*mixed), anyway(0, *[1.5]), anyway(*(x * 2 for x in ints)), anyway(*{"k": 1}))
