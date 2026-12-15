import os
import queue
import stat
import tempfile
import threading

print(stat.S_ISDIR(0o40755), stat.S_ISREG(0o100644),
      stat.S_ISLNK(0o120777), stat.S_ISFIFO(0o10644))
print(stat.S_IFMT(0o100644) == stat.S_IFREG,
      oct(stat.S_IMODE(0o100755)))
print(stat.filemode(0o100644), stat.filemode(0o40755),
      stat.filemode(0o120777), stat.filemode(0o104755))
root = tempfile.mkdtemp()
p = os.path.join(root, "f.txt")
with open(p, "w") as f:
    f.write("hi")
st = os.stat(p)
print(stat.S_ISREG(st[stat.ST_MODE]), st[stat.ST_SIZE])

q = queue.Queue(maxsize=2)
q.put("a")
q.put_nowait("b")
print(q.full(), q.qsize())
try:
    q.put_nowait("c")
except queue.Full:
    print("full")
print(q.get(), q.get_nowait(), q.empty())
try:
    q.get_nowait()
except queue.Empty:
    print("empty")
try:
    q.get(timeout=0.01)
except queue.Empty:
    print("timeout empty")

lq = queue.LifoQueue()
for x in (1, 2, 3):
    lq.put(x)
print([lq.get(), lq.get(), lq.get()])

pq = queue.PriorityQueue()
for x in ((2, "b"), (1, "a"), (3, "c")):
    pq.put(x)
print([pq.get(), pq.get(), pq.get()])

sq = queue.SimpleQueue()
sq.put(7)
print(sq.get(), sq.empty())

tq = queue.Queue()
def producer():
    for i in range(3):
        tq.put(i)
    tq.task_done()
t = threading.Thread(target=producer)
t.start()
print([tq.get(), tq.get(), tq.get()])
t.join()
print("done")
