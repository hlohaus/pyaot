import asyncio
import asyncio.events as events
from asyncio.events import TimerHandle, get_event_loop

print(issubclass(events.AbstractEventLoop,
                 asyncio.AbstractEventLoop))
print(issubclass(TimerHandle, events.Handle))
print(events._get_running_loop())
print(events.get_event_loop() is not None)

seen = []

def later():
    seen.append("later")

def soon():
    seen.append("soon")

async def main():
    loop = events.get_running_loop()
    print(loop is asyncio.get_running_loop())
    print(events._get_running_loop() is loop)
    handle = loop.call_later(0.01, later)
    print(isinstance(handle, events.Handle), handle.cancelled())
    await asyncio.sleep(0.05)
    print(seen)
    h2 = loop.call_soon(soon)
    h2.cancel()
    print(h2.cancelled())
    await asyncio.sleep(0)
    print(seen)
    return 42

print(asyncio.run(main()))
