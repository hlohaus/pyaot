import os
from pathlib import Path

base = Path("/tmp/pyaot-glob-permissions-" + str(os.getpid()))
base.mkdir()
blocked = base / "blocked"
blocked.mkdir()
try:
    (base / "ok.py").write_text("ok")
    os.chmod(str(blocked), 0)
    print([path.name for path in base.rglob("*.py")])
finally:
    os.chmod(str(blocked), 0o700)
    blocked.rmdir()
    (base / "ok.py").unlink()
    base.rmdir()
