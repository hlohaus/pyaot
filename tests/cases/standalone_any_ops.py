# Standalone Any arithmetic: values inferred through sum() over
# unknown elements / tuple unpack / max(0, any) / math.*(any)
# must use the native
# PyAny runtime, never pyffi_* (no embedded CPython standalone).
import math


def saved_of(messages):
    saved = sum(len(m) for m in messages)
    return max(0, saved)

def pair(messages):
    return messages, saved_of(messages)

def main():
    total = 0
    total += saved_of(["ab", "cde"])
    msgs, dedup_saved = pair(["x"])
    if dedup_saved:
        total += dedup_saved
    x = saved_of(["abcd"])
    y = x + 1
    z = x * 2 - 1
    pct = (x / 8) * 100
    print(total, x, y, z, pct)
    print(0 < x < 10, x > 0 and total > 0, max(0, x - 10), min(x, 3))
    print(f"saved {dedup_saved} bytes, {pct:.1f}%")
    a = saved_of([])
    print(a, bool(a), a + 5, -a if a else "zero")
    print(math.ceil(x / 2), math.floor(pct), math.sqrt(x),
          math.gcd(x, 6), math.isnan(pct))

main()
