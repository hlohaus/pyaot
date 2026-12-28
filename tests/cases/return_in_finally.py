"""`return` inside try/finally restores the caller's exception handler."""
import asyncio


def plain():
    try:
        return 1
    finally:
        print("finally")


def nested(n):
    try:
        try:
            if n:
                return n
        except ValueError:
            return -1
        finally:
            print("inner")
    finally:
        print("outer")
    return 0


def looped():
    for i in range(3):
        try:
            if i == 1:
                return i
            continue
        finally:
            print("loop", i)


def generate():
    try:
        yield 1
        return
    finally:
        print("generator done")


async def work():
    try:
        await asyncio.sleep(0)
        return "work"
    finally:
        await asyncio.sleep(0)


def fail():
    raise ValueError("boom")


def guarded(action):
    # The handler that `action` leaves behind must be ours again.
    try:
        result = action()
        fail()
        return result
    except ValueError as e:
        return "caught " + str(e)


print(guarded(plain))
print(guarded(lambda: nested(2)), guarded(lambda: nested(0)))
print(guarded(looped))
print(guarded(lambda: list(generate())))
print(guarded(lambda: asyncio.run(work())))
plain()
nested(1)
asyncio.run(work())
try:
    fail()
except ValueError:
    print("still fine")
