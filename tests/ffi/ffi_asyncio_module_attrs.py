# asyncio under --ffi is not a loaded module: typing an asyncio
# attribute (except asyncio.TimeoutError) and a from-import of it
# must not fail with KeyError: 'asyncio'.
import asyncio
from asyncio import TimeoutError as AsyncTimeout


def check(exc):
    try:
        raise exc
    except asyncio.TimeoutError:
        print("asyncio.TimeoutError")
    except Exception as e:
        print("other", type(e).__name__)


def check_alias(exc):
    try:
        raise exc
    except AsyncTimeout:
        print("AsyncTimeout")
    except Exception as e:
        print("other", type(e).__name__)


check(TimeoutError("t"))
check(ValueError("v"))
check_alias(TimeoutError("t"))
check_alias(KeyError("k"))
