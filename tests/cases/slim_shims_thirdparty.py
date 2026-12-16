import asyncio
import os

import attr
import attrs
import certifi
from aiosignal import Signal
from annotated_doc import Doc
from blinker import signal
from frozenlist import FrozenList
from idna import decode as idna_decode
from idna import encode as idna_encode
from propcache import cached_property

# certifi: system CA bundle (path differs from bundled certifi,
# so only check existence/shape, matching both sides)
print(os.path.isfile(certifi.where()), len(certifi.contents()) > 0)

# attr / attrs
@attr.s
class AttrPoint:
    x = attr.ib()
    y = attr.ib(default=2)
    items = attr.ib(factory=list)
    doubled = attr.ib(default=3, converter=lambda v: v * 2)

print(AttrPoint(1), AttrPoint(1).items, AttrPoint(1).doubled)

@attrs.define
class AttrsPoint:
    x: int
    y: int = 2

print(AttrsPoint(1), attrs.asdict(AttrsPoint(1, 3)))

# aiosignal
async def main_signal():
    owner = object()
    sig = Signal(owner)
    calls = []

    async def receiver(value):
        calls.append(value)

    sig.append(receiver)
    sig.freeze()
    await sig.send(7)
    return calls, sig.frozen

print(asyncio.run(main_signal()))

# annotated_doc, blinker, frozenlist, propcache, idna
print(Doc("hello").documentation)
events = []
sig = signal("pyaot-test-signal")
sig.connect(lambda sender, **kw: events.append(kw.get("value")),
            weak=False)
sig.send("sender", value=5)
print(events)
frozen = FrozenList([1, 2])
frozen.append(3)
frozen.freeze()
print(list(frozen), frozen.frozen)

class Cached:
    @cached_property
    def value(self):
        return 42

print(Cached().value)
print(idna_encode("münchen.de"), idna_decode(b"xn--mnchen-3ya.de"))

