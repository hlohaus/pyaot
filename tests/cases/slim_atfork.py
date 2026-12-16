import os

# os.register_at_fork hooks run around os.fork (Crypto RSA pattern).
# All output via os.write: print buffering order differs under pipes.
def _before():
    os.write(1, b"before\n")


def _child():
    os.write(1, b"child-hook\n")


_r, _w = os.pipe()


def _parent():
    os.write(_w, b"parent-hook\n")


os.register_at_fork(before=_before, after_in_child=_child,
                    after_in_parent=_parent)
_pid = os.fork()
if _pid == 0:
    os.write(1, b"in child\n")
    os._exit(0)
os.waitpid(_pid, 0)
os.write(1, os.read(_r, 64))
os.write(1, b"atfork done\n")
