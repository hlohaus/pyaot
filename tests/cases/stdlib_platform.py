import os
import platform
import sys

print(platform.system() == os.uname()[0])
print(platform.node() == os.uname()[1])
print(platform.release() == os.uname()[2])
print(platform.machine() == os.uname()[4])
print(platform.machine() != "")
print(platform.processor() in ("", platform.machine()))
u = platform.uname()
print(u.system == platform.system(), u.machine == platform.machine())
print(len(u), u[0] == platform.system())
print(platform.system() in platform.platform())
print(platform.architecture()[0] in ("64bit", "32bit"))
version = platform.python_version()
parts = version.split(".")
print(len(parts), all(p.isdigit() for p in parts))
print(platform.python_version_tuple() == tuple(parts))
print(platform.python_implementation() in ("CPython", "pyaot"))
print(sys.platform in ("linux", "darwin", "win32"))
print(platform.system_alias("Linux", "1", "2"))
