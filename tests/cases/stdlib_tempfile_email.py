import os
import tempfile
from datetime import datetime, timezone
from email.message import Message
from email.utils import (format_datetime, formataddr, formatdate,
                         getaddresses, mktime_tz, parseaddr,
                         parsedate, parsedate_to_datetime,
                         parsedate_tz)

print(os.path.isdir(tempfile.gettempdir()),
      tempfile.gettempprefix())

fd, path = tempfile.mkstemp(suffix=".txt", prefix="probe-")
os.write(fd, b"hello")
os.close(fd)
print(os.path.basename(path).startswith("probe-"),
      path.endswith(".txt"))
with open(path, "rb") as handle:
    print(handle.read())
os.unlink(path)

with tempfile.NamedTemporaryFile(mode="w", suffix=".log",
                                 delete=False) as handle:
    handle.write("line\n")
    tmp_name: str = handle.name
print(os.path.exists(tmp_name), tmp_name.endswith(".log"))
os.unlink(tmp_name)

with tempfile.TemporaryDirectory(prefix="probe-dir-") as tmp:
    print(os.path.isdir(tmp),
          os.path.basename(tmp).startswith("probe-dir-"))
    with open(os.path.join(tmp, "f.txt"), "w") as handle:
        handle.write("x")
print(os.path.exists(tmp))

print(formatdate(0, usegmt=True))
print(formatdate(1700000000, usegmt=True))
print(parsedate("Tue, 14 Nov 2023 22:13:20 GMT"))
print(parsedate_tz("Tue, 14 Nov 2023 22:13:20 +0200"))
dt = parsedate_to_datetime("Tue, 14 Nov 2023 22:13:20 +0200")
print(dt.isoformat(), dt.utcoffset().total_seconds())
print(mktime_tz(parsedate_tz("Tue, 14 Nov 2023 22:13:20 GMT")))
print(format_datetime(datetime(2023, 11, 14, 22, 13, 20,
                               tzinfo=timezone.utc), usegmt=True))
print(parseaddr("Kevin <kevin@example.com>"))
print(parseaddr("kevin@example.com"))
print(formataddr(("Kevin", "kevin@example.com")))
print(getaddresses(["A <a@x.com>, b@y.com"]))

msg = Message()
msg["From"] = "a@example.com"
msg["Subject"] = "Hello"
msg["X-Tag"] = "one"
msg["X-Tag"] = "two"
msg.set_payload("body text")
print(msg["subject"], msg.get_all("X-Tag"), "From" in msg)
print(msg.get_content_type(), msg.is_multipart())
print(msg.as_string())
