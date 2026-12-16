import hashlib
import inspect
import logging
import logging.config
import os
import pickle
import shutil
import ssl
import tempfile
import traceback
from io import BytesIO
from uuid import UUID

# logging.config dictConfig + Formatter.formatMessage
logging.config.dictConfig({
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"plain": {"format": "%(levelname)s:%(message)s"}},
    "handlers": {"console": {"class": "logging.StreamHandler",
                             "formatter": "plain",
                             "stream": "ext://sys.stdout"}},
    "root": {"level": "INFO", "handlers": ["console"]},
})
logging.getLogger("pyaot-test").info("hello")
record = logging.LogRecord("x", logging.INFO, "path", 1,
                           "msg %s", ("arg",), None)
print(logging.Formatter("%(levelname)s").formatMessage(record))

# inspect.cleandoc, shutil.copyfileobj, pickle._Unpickler
print(inspect.cleandoc("  first\n    second\n  "))
src = BytesIO(b"abcdef")
dst = BytesIO()
shutil.copyfileobj(src, dst, 2)
print(dst.getvalue())

class Restricted(pickle._Unpickler):
    pass

print(pickle.loads(pickle.dumps([1, 2])))

# ssl.VerifyMode call, tempfile.SpooledTemporaryFile rollover
print(ssl.VerifyMode(0) == ssl.CERT_NONE)
spool = tempfile.SpooledTemporaryFile(max_size=4)
spool.write(b"abcdefgh")
spool.seek(0)
spool_data = spool.read()
print(len(spool_data), spool_data[0])
spool.close()

# traceback.FrameSummary
frame = traceback.FrameSummary("file.py", 10, "func",
                               line="  x = 1  ")
print(str(frame).splitlines()[0], frame.line)

# hashlib scrypt / pbkdf2_hmac, uuid.UUID
print(hashlib.scrypt(b"password", salt=b"salt", n=1024, r=8,
                     p=1, dklen=16).hex())
print(hashlib.pbkdf2_hmac("sha256", b"password", b"salt", 1000,
                          dklen=16).hex())
u = UUID("12345678-1234-5678-1234-567812345678")
print(u, u.hex, u.version, isinstance(u, UUID), repr(u),
      UUID(bytes=u.bytes) == u)
