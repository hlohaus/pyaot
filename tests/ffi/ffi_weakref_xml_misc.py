import collections
import concurrent.futures
import email.utils
import hmac
import hashlib
import shlex
import tempfile
import traceback
import weakref
import xml.etree.ElementTree as ET


class Box:
    def __init__(self, value):
        self.value = value


box = Box(7)
print(weakref.ref(box)().value)
print(collections.Counter("aab").most_common(1))
print(hmac.new(b"k", b"m", hashlib.sha256).hexdigest()[:16])
print(shlex.split("a 'b c'"))
root = ET.fromstring("<rss><channel><title>T</title></channel></rss>")
print(root.findtext("channel/title"))
print(email.utils.formatdate(0, usegmt=True))
print(tempfile.gettempprefix())
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    print(pool.submit(lambda n: n + 1, 41).result())
try:
    raise ValueError("ffi boom")
except ValueError:
    print(traceback.format_exception_only(ValueError("ffi boom"))[0].strip())
