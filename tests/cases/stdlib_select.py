import os
import select
import socket

print(select.POLLIN, select.POLLOUT, select.POLLERR,
      select.POLLHUP, select.EPOLLIN, select.EPOLLET > 0)

r, w = os.pipe()
print(select.select([r], [], [], 0))
os.write(w, b"x")
ready_r, ready_w, ready_x = select.select([r], [w], [r], 0)
print(ready_r == [r], ready_w == [w], ready_x)
print(os.read(r, 1))

# Objects with fileno() are returned as themselves.
class Wrap:
    def __init__(self, fd):
        self._fd = fd

    def fileno(self):
        return self._fd


wrapped = Wrap(r)
os.write(w, b"y")
out_r, _out_w, _out_x = select.select([wrapped], [], [], 1)
print(out_r[0] is wrapped, os.read(r, 1))

poller = select.poll()
poller.register(r, select.POLLIN)
print(poller.poll(0))
os.write(w, b"z")
print(poller.poll(1000))
print(os.read(r, 1))
poller.modify(r, select.POLLOUT)
print(poller.poll(0))
poller.unregister(r)
print(poller.poll(0))
try:
    poller.unregister(r)
except KeyError:
    print("KeyError")

ep = select.epoll()
ep.register(r, select.EPOLLIN)
print(ep.poll(0))
os.write(w, b"q")
print(ep.poll(1))
print(os.read(r, 1))
ep.modify(r, select.EPOLLOUT)
print(ep.poll(0))
ep.unregister(r)
print(ep.poll(0), ep.closed)
ep.close()
print(ep.closed)
try:
    ep.poll(0)
except ValueError:
    print("ValueError")

# Edge-triggered epoll over a socketpair.
left, right = socket.socketpair()
ep2 = select.epoll()
ep2.register(left, select.EPOLLIN | select.EPOLLET)
right.send(b"hello")
events = ep2.poll(1)
print(len(events), events[0][1] & select.EPOLLIN != 0)
print(left.recv(5))
print(ep2.poll(0))
ep2.close()
left.close()
right.close()

try:
    select.select([2000], [], [], 0)
except ValueError as exc:
    print("ValueError", str(exc))

print(select.select([], [], [], 0))
os.close(r)
os.close(w)
