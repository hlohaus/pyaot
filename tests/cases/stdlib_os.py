import os
import os.path
from os import getenv, environ
from os.path import join, basename, dirname, splitext

# os.path: pure POSIX path manipulation (exact CPython output)
print(os.path.join("a", "b", "c"))
print(os.path.join("a/", "b"), os.path.join("a", "/b"), join("", "b"))
print(join("a", ""), join("/a", "b", "..", "c"))
print(basename("/a/b/c.txt"), basename("/a/b/"), basename("file"))
print(dirname("/a/b/c.txt"), dirname("file"), dirname("/a"))
print(splitext("archive.tar.gz"), splitext("/a/b"), splitext(".hidden"))
print(os.path.split("/a/b/c.txt"), os.path.split("file"))
print(os.path.normpath("a/b/../c"), os.path.normpath("/a//b/./c/"))
print(os.path.normpath("../a"), os.path.normpath("a/../../b"))
print(os.path.normpath(""), os.path.normpath("/"), os.path.normpath("//a/b"))
print(os.sep, os.name, os.path.sep, os.curdir, os.pardir)
print(os.path.expanduser("no-tilde-here"))
print(os.path.expanduser("~").startswith("/"))
print(os.path.abspath("some/rel/path").startswith("/"))
print(os.path.abspath("/already/abs/../abs"))

# environment
print(getenv("PYAOT_TEST_MISSING_XYZ", "fallback"))
print(os.getenv("PYAOT_TEST_MISSING_XYZ") or "empty")
print(os.environ.get("PYAOT_TEST_MISSING_XYZ", "dflt"))
print(environ.get("PYAOT_TEST_MISSING_XYZ", "dflt2"))
print("PYAOT_TEST_MISSING_XYZ" in os.environ)
print("PATH" in os.environ, os.environ.get("PATH", "") != "")
print(os.environ["PATH"] != "")
os.environ["PYAOT_TEST_SET_XYZ"] = "set-value"
print(os.environ.get("PYAOT_TEST_SET_XYZ"))
print(os.environ.setdefault("PYAOT_TEST_SET_XYZ", "other"))
print(os.environ.setdefault("PYAOT_TEST_NEW_XYZ", "new-value"))
print(os.environ["PYAOT_TEST_NEW_XYZ"])
env_copy = os.environ.copy()
print(env_copy.get("PYAOT_TEST_SET_XYZ"), "PATH" in env_copy)
try:
    print(os.environ["PYAOT_TEST_MISSING_XYZ"])
except KeyError:
    print("caught KeyError")

# filesystem round trip in the current directory
base = "pyaot_test_dir_xyz"
print(os.path.exists(base))
os.makedirs(base + "/sub", exist_ok=True)
os.makedirs(base + "/sub", exist_ok=True)
print(os.path.isdir(base), os.path.isdir(base + "/sub"))
print(os.path.isfile(base))
f = open(base + "/sub/data.txt", "w")
f.write("hello")
f.close()
print(os.path.exists(base + "/sub/data.txt"))
print(os.path.isfile(base + "/sub/data.txt"))
print(os.path.getsize(base + "/sub/data.txt"))
print(sorted(os.listdir(base + "/sub")))
print(sorted(os.listdir(base)))
os.rename(base + "/sub/data.txt", base + "/sub/renamed.txt")
print(sorted(os.listdir(base + "/sub")))
os.remove(base + "/sub/renamed.txt")
os.rmdir(base + "/sub")
os.rmdir(base)
print(os.path.exists(base))
print(len(os.listdir(".")) > 0)
print(os.getcwd().startswith("/"), os.path.basename(os.getcwd()) != "")
print(os.cpu_count() >= 1)
