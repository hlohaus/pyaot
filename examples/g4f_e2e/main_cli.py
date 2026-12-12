# Compiled g4f CLI entry (the real `g4f` command): same as
# `from g4f.cli import main; main()`, plus registering a prewarm
# install callback so the 4096-bit RSA session key generated in
# the background thread (see prewarm_rsa.py) is installed as
# crypto.SESSION_KEY whenever it is ready, without the main
# thread waiting for it.  Build with --prewarm-file
# prewarm_rsa.py.  --version/--help and non-serving modes skip
# registration (and the crypto import, which measurably slows
# --version if done at entry top level), so they stay fast.
# Without prewarm this is exactly the plain entry.
import sys

from g4f.cli import main

_SKIP = ("--version", "-v", "--help", "-h", "version")


def register_prewarm_install() -> None:
    if any(a in sys.argv for a in _SKIP):
        return
    # Only serving modes use the session key.
    for a in sys.argv[1:]:
        if not a.startswith("-"):
            if a not in ("api", "gui"):
                return
            break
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


if __name__ == "__main__":
    register_prewarm_install()
    main()
