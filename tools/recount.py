#!/usr/bin/env python3
"""Fast incremental recount: how many .py files compile as entry points.

Parallel across files; results cached by (file content hash, compiler
hash, mode) in ~/.cache/pyaot/recount.json so re-recounts only redo
changed files / changed compiler. Method: `python -m pyaot [--ffi]
FILE --emit-c -` (front-end + C codegen, no cc), per-file timeout.
Usage: recount.py ROOT [ROOT ...] [--ffi] [--jobs N] [--timeout S] [--sample N]
       [--exclude NAME] [--no-cache] [--report OUT.json] [--stub]
       [--no-cover] [--c-dir DIR | --no-save-c]

The generated C of every compile is saved as DIR/<module>.c (default
~/.cache/pyaot/recount-c/<mode>/), next to <module>.err on failure.

With --stub, compiles share work: a successful compile of `import pkg.a`
compiles every local module in a's import graph, so those modules count
as compiling without a compile of their own ("covered").  Modules with
the largest static import closure are compiled first so few compiles
cover most of the package.  --no-cover compiles every module separately.
"""
import argparse, ast, collections, hashlib, json, os, pathlib, re, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor

def hfile(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()

def module_name(root, f):
    if root.is_file():          # a top-level single-file module
        return root.stem
    parts = [root.name, *f.relative_to(root).with_suffix("").parts]
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)

def static_closure_sizes(root_of, files):
    """Number of package modules each file imports, transitively (by
    static import statements; a cheap estimate of its compile's reach)."""
    by_name = {module_name(root_of[f], f): f for f in files}
    edges = {}
    for f in files:
        name = module_name(root_of[f], f)
        pkg = name if f.name == "__init__.py" else name.rpartition(".")[0]
        deps = set()
        try:
            tree = ast.parse(f.read_bytes())
        except (SyntaxError, ValueError):
            tree = ast.Module(body=[], type_ignores=[])
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and node.args and \
                    isinstance(node.args[0], ast.Constant) and \
                    isinstance(node.args[0].value, str) and \
                    ((isinstance(node.func, ast.Attribute)
                      and node.func.attr == "import_module")
                     or (isinstance(node.func, ast.Name)
                         and node.func.id == "__import__")):
                # Dynamic import with a literal target: part of the
                # import graph (relative form starts with dots).
                t = node.args[0].value
                if t.startswith("."):
                    level = len(t) - len(t.lstrip("."))
                    up = pkg.split(".")
                    up = up[:len(up) - (level - 1)] if level > 1 else up
                    t = ".".join(up + ([t.lstrip(".")] if t.lstrip(".") else []))
                targets = [t]
            elif isinstance(node, ast.Import):
                targets = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                base = node.module or ""
                if node.level:
                    up = pkg.split(".")
                    up = up[:len(up) - (node.level - 1)] if node.level > 1 else up
                    base = ".".join(up + ([base] if base else []))
                targets = [base] + [f"{base}.{a.name}" for a in node.names]
            else:
                continue
            for t in targets:
                while t:
                    if t in by_name:
                        deps.add(t)
                    t = t.rpartition(".")[0]
        edges[name] = deps
    sizes = {}
    for name, f in by_name.items():
        seen, stack = set(), [name]
        while stack:
            for d in edges.get(stack.pop(), ()):
                if d not in seen:
                    seen.add(d)
                    stack.append(d)
        sizes[f] = len(seen)
    return sizes

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("roots", nargs="+", metavar="root",
                    help="package directories (or single-file modules); "
                         "with --stub all of them are local to each other")
    ap.add_argument("--ffi", action="store_true")
    ap.add_argument("--jobs", "-j", type=int, default=os.cpu_count() or 1)
    ap.add_argument("--timeout", type=float, default=60)
    ap.add_argument("--sample", type=int, default=0, help="every Nth sorted file")
    ap.add_argument("--exclude", action="append", default=[])
    ap.add_argument("--no-cache", action="store_true")
    ap.add_argument("--python", default=sys.executable)
    ap.add_argument("--report", help="write per-file results as JSON")
    ap.add_argument("--c-dir", help="where to save the generated C "
                    "(default: <cache>/recount-c/<mode>)")
    ap.add_argument("--no-save-c", action="store_true",
                    help="discard the generated C")
    ap.add_argument("--no-cover", action="store_true",
                    help="with --stub, compile every module separately "
                         "instead of counting modules covered by another "
                         "module's successful compile")
    ap.add_argument("--stub", action="store_true",
                    help="compile `import pkg.mod` from an entry outside the "
                         "package (how package modules really load) instead "
                         "of each file as a script, where sibling modules "
                         "shadow the standard library (e.g. pkg/types.py)")
    a = ap.parse_args()
    roots = [pathlib.Path(r) for r in a.roots]
    root_of = {}
    for root in roots:
        found = [root] if root.is_file() else root.rglob("*.py")
        for p in found:
            if "__pycache__" not in p.parts \
                    and not any(x in p.parts for x in a.exclude):
                root_of[p] = root
    files = sorted(root_of)
    if a.sample:
        files = files[::a.sample]
    dupes = [name for name, n in collections.Counter(
        module_name(root_of[f], f) for f in files).items() if n > 1]
    if dupes:
        # e.g. pkg/foo.py and pkg/foo/__init__.py: both map to
        # pkg.foo, share one stub/C file, and only one can be
        # imported by that name.  Counted as separate files above;
        # say so instead of silently merging them.
        print(f"warning: {len(dupes)} duplicate module names "
              f"(counted per file): {', '.join(sorted(dupes)[:10])}")
    mode = ("ffi" if a.ffi else "standalone") + ("-stub" if a.stub else "")
    stub_dir = None
    if a.stub:
        import tempfile
        stub_dir = pathlib.Path(tempfile.mkdtemp(prefix="pyaot-recount-"))
        for root in roots:
            (stub_dir / root.name).symlink_to(root.resolve(),
                                              target_is_directory=root.is_dir())
    compiler = pathlib.Path(__file__).resolve().parent.parent / "pyaot" / "compiler.py"
    # Everything that can change a compile result must be in the cache
    # key: compiler, shims, bundle/__main__, the interpreter (its
    # installed packages decide --ffi foreign imports), and the
    # exclude list.  Hashing only compiler.py served stale counts
    # after shim changes.
    pkg_dir = compiler.parent
    chash = hashlib.sha256(b"".join(
        (pkg_dir / n).read_bytes() if (pkg_dir / n).exists() else b""
        for n in ("compiler.py", "shim_sources.py", "bundle.py",
                  "__main__.py"))).hexdigest()[:16]
    chash += ":" + hashlib.sha256(
        f"{a.python}:{sys.version}:{','.join(sorted(a.exclude))}"
        .encode()).hexdigest()[:8]
    cache_path = pathlib.Path(os.environ.get(
        "PYAOT_CACHE_DIR", pathlib.Path.home() / ".cache" / "pyaot")) / "recount.json"
    cache = {}
    if not a.no_cache and cache_path.exists():
        try:
            cache = json.loads(cache_path.read_text())
        except Exception:
            cache = {}
    c_dir = None
    if not a.no_save_c:
        c_dir = pathlib.Path(a.c_dir) if a.c_dir else \
            cache_path.parent / "recount-c" / mode
        c_dir.mkdir(parents=True, exist_ok=True)
    _hashes = {}
    def key(f):
        # Module name is part of the context: the same file compiled
        # as pkg.mod vs other.mod resolves relative imports
        # differently, so it must not share a cached result.
        if f not in _hashes:
            _hashes[f] = hfile(f)
        return f"{mode}:{chash}:{_hashes[f]}:{module_name(root_of[f], f)}:{f}"
    todo = [f for f in files if key(f) not in cache]
    print(f"{mode}: {len(files)} files, {len(files)-len(todo)} cached, "
          f"{len(todo)} to compile, jobs={a.jobs}", flush=True)
    def entry_for(f):
        if not a.stub:
            return str(f)
        parts = module_name(root_of[f], f).split(".")
        if not all(p.isidentifier() for p in parts):
            return str(f)  # not importable by name (e.g. "foo-bar.py")
        stub = stub_dir / ("entry_" + "_".join(parts) + ".py")
        stub.write_text(f"import {'.'.join(parts)}\n")
        return str(stub)
    cover = a.stub and not a.no_cover
    report_dir = pathlib.Path(tempfile.mkdtemp(prefix="pyaot-recount-mods-")) if cover else None
    def one(f):
        cmd = [a.python, "-m", "pyaot"] + (["--ffi"] if a.ffi else []) + \
              [entry_for(f), "--emit-c", "-"]
        env = None
        report = None
        if cover:
            report = report_dir / (hashlib.sha1(str(f).encode()).hexdigest() + ".txt")
            env = dict(os.environ, PYAOT_MODULES_REPORT=str(report))
        c_file = c_dir / (module_name(root_of[f], f) + ".c") if c_dir else None
        try:
            out = open(c_file, "wb") if c_file else subprocess.DEVNULL
            try:
                r = subprocess.run(cmd, stdout=out,
                                   stderr=subprocess.PIPE, text=True,
                                   timeout=a.timeout, env=env,
                                   cwd=str(compiler.parent.parent))
            finally:
                if c_file:
                    out.close()
            if c_file:
                err_file = c_file.with_suffix(".err")
                if r.returncode != 0:
                    c_file.unlink(missing_ok=True)
                    err_file.write_text(r.stderr)
                else:
                    err_file.unlink(missing_ok=True)
            err = (r.stderr.strip().splitlines() or [""])[-1]
            err = re.sub(r"^pyaot: error: .*?:(line \d+:)?", "", err).strip()
            # Keep the missing-import target: replacing every quoted
            # name with 'X' erased which imports are missing and how
            # many files each one blocks.  Other quoted names still
            # normalize so the blocker tally groups by cause.
            missing = re.match(
                r"cannot import '([^']+)'(?: from '([^']+)')?", err)
            if missing:
                target = missing.group(2) or missing.group(1)
                err = f"cannot import '{target}'"
            else:
                err = re.sub(r"'[^']*'", "'X'", err)[:200]
            covered = []
            if r.returncode == 0 and report is not None and report.exists():
                covered = report.read_text().split()
            return f, r.returncode == 0, err, covered
        except subprocess.TimeoutExpired:
            return f, False, f"TIMEOUT>{a.timeout}s", []
        except Exception as e:
            # A recount-side failure (unwritable C dir, spawn error)
            # is a counted failure row, not a dead worker thread
            # silently dropping the file from the totals.
            return f, False, f"recount error: {type(e).__name__}: {e}"[:200], []
    t0 = time.time()
    compiled = 0
    def save_cache():
        if a.no_cache:
            return
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = cache_path.with_suffix(f".tmp{os.getpid()}")
        tmp.write_text(json.dumps(cache))
        os.replace(tmp, cache_path)
    finished = 0
    def record(f, ok, err, covered=(), done=None, real=None):
        # Save incrementally: a killed/timed-out recount used to
        # lose every result because the cache was written only at
        # the end, so the next run recounted from zero.
        nonlocal finished
        cache[key(f)] = [ok, err]
        if done is not None:
            for path in covered:
                g = real.get(path)
                if g is not None and g not in done:
                    done.add(g)
                    cache[key(g)] = [True, ""]
        finished += 1
        if finished % 10 == 0:
            save_cache()
            print(f"  {finished}/{len(todo)} done "
                  f"({time.time() - t0:.0f}s)", flush=True)
    if todo and cover:
        # Largest import closure first; skip modules a finished compile
        # already covered.  Workers pull from one shared queue.
        sizes = static_closure_sizes(root_of, files)
        queue = sorted(todo, key=lambda f: -sizes.get(f, 0))
        real = {os.path.realpath(f): f for f in todo}
        done = set()
        lock = threading.Lock()
        def worker():
            nonlocal compiled
            while True:
                with lock:
                    while queue and queue[0] in done:
                        queue.pop(0)
                    if not queue:
                        return
                    f = queue.pop(0)
                    done.add(f)
                    compiled += 1
                f, ok, err, covered = one(f)
                with lock:
                    record(f, ok, err, covered, done, real)
        threads = [threading.Thread(target=worker) for _ in range(a.jobs)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
    elif todo:
        compiled = len(todo)
        with ThreadPoolExecutor(max_workers=a.jobs) as ex:
            for f, ok, err, _ in ex.map(one, todo):
                record(f, ok, err)
    wall = time.time() - t0
    save_cache()
    rows = [(f, *cache[key(f)]) for f in files]
    ok = [str(f) for f, o, _ in rows if o]
    failed = [(f, e) for f, o, e in rows if not o]
    tally = collections.Counter(e for _, e in failed)
    print(f"{mode}: {len(ok)}/{len(rows)} compile, {len(failed)} fail "
          f"(wall {wall:.1f}s, {compiled} compiles for {len(todo)} uncached)")
    shown = tally.most_common(15)
    for k, v in shown:
        print(f"  {v} {k}")
    rest = len(failed) - sum(v for _, v in shown)
    if rest:
        print(f"  {rest} other ({len(tally) - len(shown)} distinct errors)")
    # Missing imports, counted per target and per top-level package:
    # how many files each missing import blocks.
    missing = collections.Counter()
    for _, e in failed:
        m = re.match(r"cannot import '([^']+)'", e)
        if m:
            missing[m.group(1)] += 1
    if missing:
        by_pkg = collections.Counter()
        for name, v in missing.items():
            by_pkg[name.split(".")[0]] += v
        print(f"missing imports: {sum(missing.values())} files blocked by "
              f"{len(missing)} imports ({len(by_pkg)} top-level packages)")
        for k, v in by_pkg.most_common(15):
            print(f"  {v} {k}")
        rest = sum(missing.values()) - sum(
            v for _, v in by_pkg.most_common(15))
        if rest:
            print(f"  {rest} other packages")
    if a.report:
        def missing_of(e):
            m = re.match(r"cannot import '([^']+)'", e)
            return m.group(1) if m else None
        pathlib.Path(a.report).write_text(json.dumps(
            [{"file": str(f), "ok": o, "error": e,
              "missing_import": missing_of(e)} for f, o, e in rows], indent=1))
    return 0

if __name__ == "__main__":
    sys.exit(main())
