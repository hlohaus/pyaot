# Serving launcher for the compiled API entry: exactly ONE uvicorn
# worker. Providers are network-bound, so extra workers only
# multiply the import cost and memory (each worker is a fresh
# interpreter process re-importing g4f + the slim stack); one
# worker + async concurrency is the measured best configuration.
# Not run by the offline smoke tests (construction only there).
#
# Build with --prewarm-file prewarm_rsa.py (see that file): the
# 4096-bit RSA session key create_app() would otherwise generate
# synchronously is generated in a background thread overlapping
# the imports below and route registration, then installed via
# the registered callback whenever ready -- the main thread
# never waits for it.  Without prewarm (plain CPython,
# PYAOT_NO_PREWARM=1, or a prewarm error) this is a no-op and
# g4f generates the key inline as before.
import sys

import uvicorn

from g4f.api import create_app

WORKERS = 1


def register_prewarm_install() -> None:
    pw = sys.modules.get("_pyaot_prewarm")
    if pw is None:
        return
    def install(key):
        # Imported here, in the prewarm thread: importing crypto
        # at registration time serializes the main thread on the
        # cryptography import lock (~0.2-0.3s measured).
        from g4f.gui.server import crypto

        if crypto.SESSION_KEY is None:
            crypto.SESSION_KEY = key

    pw.install = install


def main() -> None:
    register_prewarm_install()
    # Explicit loop/http/ws: uvicorn's "auto" probes for uvloop,
    # httptools and wsproto (none bundled) on every startup;
    # asyncio + h11 + websockets is what auto resolves to here.
    uvicorn.run(create_app(), host="0.0.0.0", port=1337,
                workers=WORKERS, loop="asyncio", http="h11",
                ws="websockets")


if __name__ == "__main__":
    main()
