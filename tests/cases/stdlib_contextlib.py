import asyncio
from contextlib import (contextmanager, asynccontextmanager,
                        suppress, closing, nullcontext, ExitStack,
                        AsyncExitStack, ContextDecorator)


@contextmanager
def managed(name):
    print("enter", name)
    try:
        yield name.upper()
    finally:
        print("exit", name)


with managed("a") as value:
    print("body", value)

try:
    with managed("b"):
        raise ValueError("boom")
except ValueError as e:
    print("caught", e)


@contextmanager
def suppressing():
    try:
        yield
    except ValueError:
        print("suppressed inside")


with suppressing():
    raise ValueError("hidden")
print("after suppressing")


@contextmanager
def no_yield():
    if False:
        yield


try:
    with no_yield():
        pass
except RuntimeError as e:
    print("RuntimeError", e)


@contextmanager
def two_yields():
    yield 1
    yield 2


try:
    with two_yields():
        pass
except RuntimeError as e:
    print("RuntimeError", e)


class Resource:
    @contextmanager
    def session(self, name):
        print("session start", name)
        yield name
        print("session end", name)


with Resource().session("s1") as name:
    print("in", name)


with suppress(ValueError, KeyError):
    raise ValueError("gone")
print("suppress ok")

try:
    with suppress(ValueError):
        raise TypeError("kept")
except TypeError as e:
    print("kept", e)


class Closable:
    def __init__(self):
        self.closed = False

    def close(self):
        self.closed = True
        print("closed")


thing = Closable()
with closing(thing) as t:
    print(t is thing, thing.closed)
print(thing.closed)

with nullcontext(42) as value:
    print(value)
with nullcontext() as value:
    print(value)


events = []


def record(name):
    events.append(name)


with ExitStack() as stack:
    stack.callback(record, "first")
    stack.callback(record, "second")
    stack.enter_context(managed("stacked"))
    print("inside stack")
print(events)


stack = ExitStack()
stack.callback(record, "popped")
new_stack = stack.pop_all()
stack.close()
print(events)
new_stack.close()
print(events)


def bad_callback():
    raise RuntimeError("callback failed")


try:
    with ExitStack() as stack:
        stack.callback(record, "before-bad")
        stack.callback(bad_callback)
except RuntimeError as e:
    print("RuntimeError", e)
print(events)


class traced(ContextDecorator):
    def __enter__(self):
        print("traced enter")
        return self

    def __exit__(self, exc_type, exc, tb):
        print("traced exit")
        return False


@traced()
def work(n):
    print("work", n)
    return n * 2


print(work(21))


@asynccontextmanager
async def amanaged(name):
    print("aenter", name)
    try:
        yield name.upper()
    finally:
        print("aexit", name)


async def main():
    async with amanaged("x") as value:
        print("abody", value)
    try:
        async with amanaged("y"):
            raise ValueError("aboom")
    except ValueError as e:
        print("acaught", e)
    async with AsyncExitStack() as stack:
        value = await stack.enter_async_context(amanaged("z"))
        print("astack", value)
        stack.callback(record, "acallback")
    print(events)


asyncio.run(main())
