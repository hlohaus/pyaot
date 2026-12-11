#!/usr/bin/env python3
"""Fast incremental recount: how many .py files compile as entry points.

Parallel across files; results cached by (file content hash, compiler
hash, mode) in ~/.cache/pyaot/recount.json so re-recounts only redo
changed files / changed compiler. Method: `python -m pyaot [--ffi]
FILE --emit-c -` (front-end + C codegen, no cc), per-file timeout.
Usage: recount.py ROOT [--ffi] [--jobs N] [--timeout S] [--sample N]
       [--exclude NAME] [--no-cache]
"""
import argparse, collections, hashlib, json, os, pathlib, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

def hfile(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--ffi", action="store_true")
    ap.add_argument("--jobs", "-j", type=int, default=os.cpu_count() or 1)
    ap.add_argument("--timeout", type=float, default=60)
    ap.add_argument("--sample", type=int, default=0, help="every Nth sorted file")
    ap.add_argument("--exclude", action="append", default=[])
    ap.add_argument("--no-cache", action="store_true")
    ap.add_argument("--python", default=sys.executable)
    a = ap.parse_args()
    root = pathlib.Path(a.root)
    files = sorted(p for p in root.rglob("*.py")
                   if "__pycache__" not in p.parts
                   and not any(x in p.parts for x in a.exclude))
    if a.sample:
        files = files[::a.sample]
    mode = "ffi" if a.ffi else "standalone"
    compiler = pathlib.Path(__file__).resolve().parent.parent / "pyaot" / "compiler.py"
    chash = hfile(compiler)[:16]
    cache_path = pathlib.Path(os.environ.get(
        "PYAOT_CACHE_DIR", pathlib.Path.home() / ".cache" / "pyaot")) / "recount.json"
    cache = {}
    if not a.no_cache and cache_path.exists():
        try:
            cache = json.loads(cache_path.read_text())
        except Exception:
            cache = {}
    def key(f):
        return f"{mode}:{chash}:{hfile(f)}:{f}"
    todo = [f for f in files if key(f) not in cache]
    print(f"{mode}: {len(files)} files, {len(files)-len(todo)} cached, "
          f"{len(todo)} to compile, jobs={a.jobs}", flush=True)
    def one(f):
        cmd = [a.python, "-m", "pyaot"] + (["--ffi"] if a.ffi else []) + \
              [str(f), "--emit-c", "-"]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True,
                               timeout=a.timeout,
                               cwd=str(compiler.parent.parent))
            err = (r.stderr.strip().splitlines() or [""])[-1]
            err = re.sub(r"^pyaot: error: .*?:(line \d+:)?", "", err)
            err = re.sub(r"'[^']*'", "'X'", err)[:200]
            return f, r.returncode == 0, err
        except subprocess.TimeoutExpired:
            return f, False, f"TIMEOUT>{a.timeout}s"
    t0 = time.time()
    if todo:
        with ThreadPoolExecutor(max_workers=a.jobs) as ex:
            for f, ok, err in ex.map(one, todo):
                cache[key(f)] = [ok, err]
    wall = time.time() - t0
    if not a.no_cache:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = cache_path.with_suffix(f".tmp{os.getpid()}")
        tmp.write_text(json.dumps(cache))
        os.replace(tmp, cache_path)
    rows = [(f, *cache[key(f)]) for f in files]
    ok = [str(f) for f, o, _ in rows if o]
    tally = collections.Counter(e for _, o, e in rows if not o)
    print(f"{mode}: {len(ok)}/{len(rows)} compile "
          f"(wall {wall:.1f}s for {len(todo)} uncached)")
    for k, v in tally.most_common(15):
        print(f"  {v} {k}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
