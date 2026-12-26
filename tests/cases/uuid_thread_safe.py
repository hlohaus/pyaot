# uuid1/uuid3/uuid5 + namespaces + dynamic access, thread-safe:
# concurrent uuid1() calls must never collide (atomic monotonic
# timestamp), uuid3/uuid5 are deterministic, and uuid functions
# work as values / via importlib / getattr (not just direct
# calls).  _generate_time_safe is None in CPython builds without
# the _uuid extension and callable in pyaot, so only its
# presence/callability shape is normalised here.
import importlib
import threading
import uuid
from uuid import NAMESPACE_DNS, uuid1, uuid3, uuid5

print(str(uuid.uuid1())[14], str(uuid1())[14])
print(uuid3(NAMESPACE_DNS, "example.com"))
print(uuid5(NAMESPACE_DNS, "example.com"))
print(uuid.uuid3(uuid.NAMESPACE_DNS, "python.org"))
print(uuid.uuid5(uuid.NAMESPACE_DNS, "python.org"))
print(uuid.uuid5(uuid.NAMESPACE_URL, "https://example.com/"))
print(uuid.uuid3(uuid.NAMESPACE_OID, "example"))
print(uuid.uuid5(uuid.NAMESPACE_X500, "example"))

f = uuid.uuid1
print(str(f())[14])
m = importlib.import_module("uuid")
print(str(m.uuid1())[14], str(m.uuid4())[14],
      m.getnode() == uuid.getnode())
print(getattr(uuid, "uuid5")(uuid.NAMESPACE_URL,
                             "https://example.com/"))

safe = getattr(uuid, "_generate_time_safe", None)
print("safe-or-none" if safe is None or callable(safe) else "bad")
if callable(safe):
    data, _is_safe = safe()
    assert len(data) == 16
print("safe-ok")

ids = []
lock = threading.Lock()


def worker():
    local = [str(uuid.uuid1()) for _ in range(50)]
    with lock:
        ids.extend(local)


threads = [threading.Thread(target=worker) for _ in range(8)]
for t in threads:
    t.start()
for t in threads:
    t.join()
print(len(ids), len(set(ids)), sorted(set(i[14] for i in ids)))
