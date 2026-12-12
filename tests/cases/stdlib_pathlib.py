import os
from pathlib import Path, PurePosixPath

p = Path("a/b/c.txt")
print(p, repr(p), p.name, p.stem, p.suffix, p.parent, list(p.parts))
print(Path("a") / "b" / "c.py", Path("/x//y/./z"), Path(""))
print(p.with_suffix(".md"), p.with_name("d.txt"), p.with_stem("e"))
print(Path("a/b").relative_to("a"), Path("a/b").is_relative_to("x"))
print(PurePosixPath("a.tar.gz").suffixes,
      PurePosixPath(".bashrc").suffix)
print(Path("a/b.py").match("*.py"), Path("a/b.py").match("a/*.py"))

base = Path("/tmp/pyaot_pathlib_test")
base.mkdir(parents=True, exist_ok=True)
f = base / "hello.txt"
with open(f, "w") as stream:
    stream.write("opened path")
with open(f) as stream:
    print(stream.read())
with open(f, "wb") as binary_writer:
    binary_writer.write(b"bytes")
with open(f, "rb") as binary_reader:
    print(binary_reader.read())
print(f.write_text("hello path"))
print(f.read_text(), f.exists(), f.is_file(), base.is_dir())
print(f.stat().st_size)
(base / "sub").mkdir(exist_ok=True)
(base / "sub" / "x.py").write_text("x")
(base / "y.py").write_text("y")
print([str(q.relative_to(str(base))) for q in base.glob("*.py")])
print(sorted([str(q.relative_to(str(base)))
              for q in base.rglob("*.py")]))
print(sorted([q.name for q in base.iterdir()]))
print(f.read_bytes(), f.write_bytes(b"zz"), f.read_bytes())
f.unlink()
(base / "y.py").unlink()
(base / "sub" / "x.py").unlink()
(base / "sub").rmdir()
base.rmdir()
print(f.exists(), base.exists())
print(Path("relative.txt").is_absolute(), Path("/abs").is_absolute())
print(os.path.basename(str(p)))
