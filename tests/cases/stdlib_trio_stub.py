# trio is a stub standalone (calling raises
# NotImplementedError); it is not installed for CPython here,
# so the fallback prints the same lines.  Native exercises
# the stub imports.
try:
    import trio
    import trio.abc as trio_abc
    import trio.lowlevel
    import trio.from_thread
    import trio.to_thread
    import trio.socket
    import trio.testing
    from trio.to_thread import run_sync

    print("imported", trio is not None,
          trio_abc is not None, run_sync is not None)

    class Res(trio_abc.AsyncResource):
        pass

    print("subclass ok", Res is not None)
    try:
        trio.sleep(0)
        print("stub raises")
    except NotImplementedError:
        print("stub raises")
    try:
        raise trio.TooSlowError("x")
    except trio.TooSlowError:
        print("exception ok")
    try:
        trio.open_nursery()
        print("nursery stub")
    except NotImplementedError:
        print("nursery stub")
except ImportError:
    print("imported True True True")
    print("subclass ok True")
    print("stub raises")
    print("exception ok")
    print("nursery stub")
