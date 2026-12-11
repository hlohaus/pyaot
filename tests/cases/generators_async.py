import asyncio

def count_up(n: int):
    for i in range(n):
        yield i * i

def combined():
    yield from count_up(3)
    yield 99

print(list(count_up(4)), list(combined()), sum(count_up(5)))
for v in count_up(3):
    print(v, end=" ")
print()

async def fetch(x: int) -> int:
    await asyncio.sleep(0)
    return x * 3

async def main() -> int:
    a = await fetch(10)
    b = await fetch(4)
    return a + b

print(asyncio.run(main()))
