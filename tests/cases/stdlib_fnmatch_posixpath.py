import fnmatch
import posixpath

print(fnmatch.fnmatch("foo.txt", "*.txt"),
      fnmatch.fnmatch("foo.txt", "*.py"),
      fnmatch.fnmatchcase("Foo.TXT", "*.txt"))
print(fnmatch.filter(["a.py", "b.txt", "c.py"], "*.py"))
print(fnmatch.translate("*.txt"))
print(fnmatch.fnmatch("file1", "file[0-9]"),
      fnmatch.fnmatch("filea", "file[!0-9]"))
print(posixpath.join("/a", "b", "c.txt"),
      posixpath.basename("/a/b/c.txt"),
      posixpath.dirname("/a/b/c.txt"))
print(posixpath.splitext("archive.tar.gz"),
      posixpath.normpath("/a/b/../c//d"),
      posixpath.isabs("/x"), posixpath.isabs("x"))
print(posixpath.split("/a/b.txt"),
      posixpath.commonpath(["/a/b/c", "/a/b/d"]))
