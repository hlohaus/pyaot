import getpass
import os

print("warning ok", issubclass(getpass.GetPassWarning, UserWarning))

# getuser() environment precedence, as in CPython.  Empty
# values are skipped by getuser(), like unset ones.
saved = {}
for name in ("LOGNAME", "USER", "LNAME", "USERNAME"):
    saved[name] = os.environ.get(name, "")
    os.environ[name] = ""
os.environ["USERNAME"] = "fallback-user"
print("username env", getpass.getuser())
os.environ["USER"] = "real-user"
print("user env wins", getpass.getuser())
os.environ["LOGNAME"] = "logname-user"
print("logname env wins", getpass.getuser())
for name in ("LOGNAME", "USER", "LNAME", "USERNAME"):
    os.environ[name] = saved[name]
print("getuser nonempty", len(getpass.getuser()) > 0)
