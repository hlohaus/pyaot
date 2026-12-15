import errno
import glob
import os
import tempfile

print(errno.ENOENT, errno.EACCES, errno.EINVAL)
print(errno.errorcode[2], errno.errorcode[errno.EINVAL])
print(errno.EAGAIN == errno.EWOULDBLOCK, errno.EPERM)

root = tempfile.mkdtemp()
os.makedirs(os.path.join(root, "sub", "deep"))
os.makedirs(os.path.join(root, ".hid"))
for rel in ("a.txt", "b.py", ".hidden", "sub/c.txt",
            "sub/deep/d.txt", ".hid/e.txt"):
    with open(os.path.join(root, rel), "w") as f:
        f.write("x")
os.chdir(root)
print(sorted(glob.glob("*.txt")))
print(sorted(glob.glob("**/*.txt", recursive=True)))
print(sorted(glob.glob("**", recursive=True)))
print(sorted(glob.glob(".*")))
print(sorted(glob.glob("*/")))
print(sorted(glob.glob("sub/../*.txt")))
print(glob.glob("nope*"), glob.glob("a.txt"))
print(sorted(glob.glob("./*.txt")))
print(sorted(glob.glob("**/*.txt", recursive=True,
                       include_hidden=True)))
print(sorted(glob.glob("*.txt", root_dir="sub")))
print(sorted(glob.glob("**/*.txt", root_dir=root,
                       recursive=True)))
print(glob.glob(b"*.txt"), sorted(glob.iglob("*.py")))
print(glob.escape("a[b]*?"))
print(sorted(glob.glob("sub/*.txt")),
      sorted(glob.glob("[ab].txt")),
      sorted(glob.glob("?.py")))
