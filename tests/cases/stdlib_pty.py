import os
import pty
import sys
from pty import CHILD, STDERR_FILENO, STDIN_FILENO, STDOUT_FILENO

print(STDIN_FILENO, STDOUT_FILENO, STDERR_FILENO, CHILD)

# openpty: a real master/slave pair.
master, slave = pty.openpty()
print(os.isatty(master), os.isatty(slave),
      os.get_inheritable(master), os.get_inheritable(slave),
      os.get_blocking(master))
os.write(slave, b"from-slave\n")
print(os.read(master, 1024))
os.close(slave)
os.close(master)

# Deprecated master_open/slave_open still work.
master, slave_name = pty.master_open()
print(slave_name.startswith("/dev/pts/"), os.isatty(master))
slave = pty.slave_open(slave_name)
print(os.isatty(slave))
os.write(slave, b"via-name\n")
print(os.read(master, 1024))
os.close(slave)
os.close(master)

sys.stdout.flush()
# fork: child is a session leader with the slave as its
# controlling terminal on stdin/stdout/stderr.
pid, master = pty.fork()
if pid == CHILD:
    os.write(1, b"child isatty=")
    os.write(1, str(os.isatty(0) and os.isatty(1)
                    and os.isatty(2)).encode())
    os.write(1, b" leader=")
    os.write(1, str(os.getpgrp() == os.getpid()).encode())
    os.write(1, b"\n")
    os._exit(3)
data = b""
try:
    while True:
        chunk = os.read(master, 1024)
        if not chunk:
            break
        data += chunk
except OSError:
    pass
os.close(master)
print(data)
print("fork status", os.waitpid(pid, 0)[1])

# spawn: PATH search, string argv, exit status, custom
# master_read.
sys.stdout.flush()
print("spawn echo", pty.spawn(["echo", "spawn-hello"]))
sys.stdout.flush()
print("spawn true", pty.spawn("/bin/true"))
sys.stdout.flush()
print("spawn exit7",
      pty.spawn(["/bin/sh", "-c", "exit 7"]))


def upper_read(fd):
    return os.read(fd, 1024).upper()


sys.stdout.flush()
print("spawn upper",
      pty.spawn(["/bin/echo", "quiet"], upper_read))
