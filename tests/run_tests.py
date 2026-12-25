#!/usr/bin/env python3
"""Compile each test program with pyaot, run the native binary, and diff
its output against CPython. Error cases must fail to compile with a
message naming a line number.

Usage: python3 tests/run_tests.py [-v] [-j N|--jobs N] [substring ...]

Cases run concurrently (default workers = os.cpu_count(); -j1 is
serial). Each case gets its own temp/build directory; results are
streamed (flushed) in completion order with a progress count.
Optional substrings
filter cases by "label/filename" (for targeted runs).
"""
import concurrent.futures
import os
import subprocess
import sys
import tempfile
import threading

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASES = os.path.join(ROOT, "tests", "cases")
ERRORS = os.path.join(ROOT, "tests", "errors")
EXAMPLES = os.path.join(ROOT, "examples")
FFI = os.path.join(ROOT, "tests", "ffi")
FFI_ERRORS = os.path.join(ROOT, "tests", "ffi_errors")
BUNDLE = os.path.join(ROOT, "tests", "bundle")
VERBOSE = "-v" in sys.argv
_local = threading.local()


def _verbose(text):
    if VERBOSE:
        buf = getattr(_local, "buf", None)
        if buf is not None:
            buf.append(text)
        else:
            print(text, end="")


def _parse_args(argv):
    jobs = os.cpu_count() or 1
    filters = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-j", "--jobs"):
            i += 1
            jobs = int(argv[i])
        elif a.startswith("--jobs="):
            jobs = int(a.split("=", 1)[1])
        elif a.startswith("-j") and len(a) > 2:
            jobs = int(a[2:])
        elif a == "-v":
            pass
        else:
            filters.append(a)
        i += 1
    return max(1, jobs), filters


def run(cmd, **kw):
    # 300s: large shim graphs (fastapi/flask/ssl) compile in
    # ~45-65s alone, the multidict/numpy/pandas graph ~110s,
    # and slower under CPU quota contention at -j2.
    return subprocess.run(cmd, capture_output=True, text=True,
                          timeout=300, **kw)


def check_program(path, tmp):
    name = os.path.splitext(os.path.basename(path))[0]
    if name == "main":
        name = os.path.basename(os.path.dirname(path)) + "-main"
    binary = os.path.join(tmp, name)
    build = run([sys.executable, "-m", "pyaot", path, "-o", binary], cwd=ROOT)
    if build.returncode != 0:
        return f"compile failed:\n{build.stdout}{build.stderr}"
    native = run([binary])
    # Standalone aiohttp/requests shim cases diff against the
    # real packages in the gpt4free test venv (not installed for
    # the system interpreter).
    interp = sys.executable
    source = open(path).read()
    if any(pkg in source for pkg in
           ("import aiohttp", "import requests", "import fastapi",
            "from fastapi", "import flask", "from flask",
            "import uvicorn", "from pydantic", "import starlette",
            "from starlette", "import bs4", "from bs4",
            "from cryptography", "import cryptography",
            "from Crypto", "import Crypto",
            "from werkzeug", "import werkzeug",
            "from yarl", "import yarl",
            "from azure", "import azure",
            "from lxml", "import lxml",
            "from cffi", "import cffi", "import numpy",
            "from numpy", "import et_xmlfile",
            "from et_xmlfile", "import defusedxml",
            "from defusedxml", "import six",
            "from six", "import urllib3",
            "from urllib3", "import anyio",
            "from anyio", "import pandas",
            "from pandas", "import multidict",
            "from multidict",
            "import certifi", "import attr", "import attrs",
            "from aiosignal", "from annotated_doc",
            "from blinker", "from click", "import click",
            "from dotenv", "from frozenlist", "from idna",
            "from itsdangerous", "from jinja2", "import jinja2",
            "from markupsafe", "from propcache",
            "from python_socks", "from websockets",
            "import websockets", "import nest_asyncio2")):
        venv = os.path.expanduser(
            "~/workspace/gpt4free-test/.venv/bin/python")
        if os.path.isfile(venv):
            interp = venv
    cpython = run([interp, path])
    if cpython.returncode != 0 and ("ModuleNotFoundError" in cpython.stderr or "ImportError" in cpython.stderr):
        return "SKIP: CPython reference deps not installed"
    if native.returncode != 0:
        return f"native binary exited {native.returncode}:\n{native.stderr}"
    if name == "bundle_exclude":
        if not native.stdout.startswith("False\n"):
            return (f"excluded brotli still importable isolated:\n"
                    f"{native.stdout}")
    elif native.stdout != cpython.stdout:
        return (f"output differs from CPython\n--- native ---\n{native.stdout}"
                f"--- CPython ---\n{cpython.stdout}")
    if VERBOSE:
        _verbose(f"--- {name} output ---\n{native.stdout}")
    return None


def check_ffi_program(path, tmp):
    """--ffi case: build with --ffi, diff against CPython. Cases
    needing third-party packages (aiohttp/requests/fastapi/flask/
    pydantic/cryptography) use the gpt4free test venv interpreter
    when present (its sys.path is embedded in the binary), and are
    skipped when those packages are not importable offline."""
    source = open(path).read()
    interp = sys.executable
    if any(pkg in source for pkg in
           ("aiohttp", "requests", "fastapi", "flask", "pydantic",
            "cryptography", "bs4", "Crypto", "werkzeug",
            "lxml", "cffi")):
        venv = os.path.expanduser(
            "~/workspace/gpt4free-test/.venv/bin/python")
        if os.path.isfile(venv):
            interp = venv
        else:
            try:
                import aiohttp  # noqa: F401
                import requests  # noqa: F401
                import fastapi  # noqa: F401
                import flask  # noqa: F401
                import pydantic  # noqa: F401
                import cryptography  # noqa: F401
            except ImportError:
                return ("SKIP: third-party packages not importable "
                        "offline")
    name = os.path.splitext(os.path.basename(path))[0]
    binary = os.path.join(tmp, name)
    cmd = [interp, "-m", "pyaot", "--ffi"]
    if name == "ffi_prewarm":
        cmd += ["--prewarm-code", "result['answer'] = 6 * 7"]
    if name == "ffi_only_entry":
        cmd += ["--ffi-only", "--exclude-module", "colorsys"]
    if name == "ffi_only_exit":
        cmd += ["--ffi-only"]
    cmd += [path, "-o", binary]
    build = run(cmd, cwd=ROOT)
    if build.returncode != 0:
        return f"compile failed:\n{build.stdout}{build.stderr}"
    if name == "ffi_only_entry":
        native = run([binary, "x", "y"])
        expected = ("name __main__\nargv ['x', 'y']\n"
                    "json {\"a\": [1, 2]}\ncolorsys excluded\n")
        if native.returncode != 0 or native.stdout != expected:
            return (f"ffi-only entry: rc={native.returncode} "
                    f"stdout={native.stdout!r} "
                    f"stderr={native.stderr!r}")
        return None
    if name == "ffi_only_exit":
        native = run([binary])
        if native.returncode != 3 or \
                native.stdout != "before exit\n":
            return (f"ffi-only exit: rc={native.returncode} "
                    f"stdout={native.stdout!r} "
                    f"stderr={native.stderr!r}")
        return None
    native = run([binary])
    cpython = run([interp, path])
    if native.returncode != 0:
        return f"native binary exited {native.returncode}:\n{native.stderr}"
    if name == "bundle_exclude":
        if not native.stdout.startswith("False\n"):
            return (f"excluded brotli still importable isolated:\n"
                    f"{native.stdout}")
    elif native.stdout != cpython.stdout:
        return (f"output differs from CPython\n--- native ---\n{native.stdout}"
                f"--- CPython ---\n{cpython.stdout}")
    if VERBOSE:
        _verbose(f"--- {name} output ---\n{native.stdout}")
    return None


def check_bundle_program(path, tmp):
    """--bundle case: build with the gpt4free test venv interpreter
    (where the g4f-min packages are installed), then run the binary
    isolated -- fresh HOME (empty bundle cache), no PYTHONPATH,
    cwd elsewhere -- and diff against CPython under the venv.
    bundle_g4f_min.py additionally builds the same program --ffi
    *without* bundling under the system interpreter (when it lacks
    the packages) and checks that isolated run fails, proving the
    bundle is what makes the bundled binary work."""
    venv = os.path.expanduser("~/workspace/gpt4free-test/.venv/bin/python")
    if not os.path.isfile(venv):
        return "SKIP: gpt4free test venv not present"
    name = os.path.splitext(os.path.basename(path))[0]
    binary = os.path.join(tmp, name)
    cmd = [venv, "-m", "pyaot", "--bundle"]
    if name == "bundle_ffi_only":
        cmd += ["--ffi-only"]
    if name == "bundle_g4f_min":
        cmd += ["--bundle-requirements",
                os.path.join(ROOT, "requirements-g4f-min.txt")]
    if name == "bundle_exclude":
        cmd += ["--bundle-exclude", "brotli"]
    if name == "bundle_static_python":
        cmd += ["--static-python"]
    cmd += [path, "-o", binary]
    build = run(cmd, cwd=ROOT)
    if build.returncode != 0:
        return f"bundle compile failed:\n{build.stdout}{build.stderr}"
    if name == "bundle_static_python":
        # The whole point: no shared libpython dependency.
        import shutil
        readelf = shutil.which("readelf")
        if readelf:
            needed = run([readelf, "-d", binary]).stdout
            if "libpython" in needed:
                return ("static-python binary still needs "
                        f"libpython:\n{needed}")
    home = os.path.join(tmp, name + "-home")
    os.makedirs(home, exist_ok=True)
    env = {"HOME": home, "PATH": "/usr/bin:/bin",
           "PYTHONPATH": "/nonexistent"}
    native = run([binary], cwd=tmp, env=env)
    cpython = run([venv, path], cwd=ROOT)
    if native.returncode != 0:
        return (f"bundled binary exited {native.returncode} isolated:\n"
                f"{native.stderr}")
    if name == "bundle_exclude":
        if not native.stdout.startswith("False\n"):
            return (f"excluded brotli still importable isolated:\n"
                    f"{native.stdout}")
    elif native.stdout != cpython.stdout:
        return (f"isolated output differs from CPython\n"
                f"--- native ---\n{native.stdout}"
                f"--- CPython ---\n{cpython.stdout}")
    if name == "bundle_g4f_min":
        import shutil
        system_py = shutil.which("python3")
        if system_py and os.path.realpath(system_py) != \
                os.path.realpath(venv):
            probe = run([system_py, "-c", "import aiohttp"])
            if probe.returncode != 0:
                plain = os.path.join(tmp, name + "-unbundled")
                build2 = run([system_py, "-m", "pyaot", "--ffi",
                              path, "-o", plain], cwd=ROOT)
                if build2.returncode == 0:
                    home2 = os.path.join(tmp, name + "-home2")
                    os.makedirs(home2, exist_ok=True)
                    env2 = dict(env, HOME=home2)
                    run2 = run([plain], cwd=tmp, env=env2)
                    if run2.returncode == 0:
                        return ("unbundled --ffi binary unexpectedly "
                                "ran isolated; bundle proof invalid")
    if VERBOSE:
        _verbose(f"--- {name} output ---\n{native.stdout}")
    return None


def check_error(path, tmp):
    name = os.path.splitext(os.path.basename(path))[0]
    if name == "main":
        name = os.path.basename(os.path.dirname(path)) + "-main"
    binary = os.path.join(tmp, name)
    build = run([sys.executable, "-m", "pyaot", path, "-o", binary], cwd=ROOT)
    if build.returncode == 0:
        return "compiled successfully but should have been rejected"
    if "line " not in build.stderr:
        return f"error message lacks a line number:\n{build.stderr}"
    if VERBOSE:
        _verbose(f"    rejected as expected: {build.stderr.strip()}\n")
    return None


def check_ffi_error(path, tmp):
    """--ffi error case: must fail to compile with a line number."""
    name = os.path.splitext(os.path.basename(path))[0]
    binary = os.path.join(tmp, name)
    build = run([sys.executable, "-m", "pyaot", "--ffi", path,
                 "-o", binary], cwd=ROOT)
    if build.returncode == 0:
        return "compiled successfully but should have been rejected"
    if "line " not in build.stderr:
        return f"error message lacks a line number:\n{build.stderr}"
    if VERBOSE:
        _verbose(f"    rejected as expected: {build.stderr.strip()}\n")
    return None


def _run_case(task):
    label, filename, path, check, root_tmp = task
    _local.buf = []
    tmp = tempfile.mkdtemp(prefix="case-", dir=root_tmp)
    try:
        problem = check(path, tmp)
    except Exception as exc:  # timeout etc: report like a failure
        problem = f"{type(exc).__name__}: {exc}"
    return label, filename, problem, "".join(_local.buf)


def main():
    jobs, filters = _parse_args(sys.argv[1:])
    passed = failed = 0
    with tempfile.TemporaryDirectory(prefix="pyaot-tests-") as tmp:
        groups = [
            ("example", EXAMPLES, check_program),
            ("case", CASES, check_program),
            ("error", ERRORS, check_error),
            ("ffi", FFI, check_ffi_program),
            ("ffi-error", FFI_ERRORS, check_ffi_error),
            ("bundle", BUNDLE, check_bundle_program),
        ]
        tasks = []
        for label, directory, check in groups:
            for filename in sorted(os.listdir(directory)):
                path = os.path.join(directory, filename)
                if os.path.isdir(path):
                    main_py = os.path.join(path, "main.py")
                    if not os.path.isfile(main_py):
                        continue
                    path = main_py
                    filename = filename + "/main.py"
                elif not filename.endswith(".py"):
                    continue
                if filters and not any(
                        f in f"{label}/{filename}" for f in filters):
                    continue
                tasks.append((label, filename, path, check, tmp))
        # Stream each result as its case finishes (flushed), so a
        # long suite shows progress and a killed run still shows
        # how far it got; order is completion order, not sorted.
        def report(result, done):
            nonlocal passed, failed
            label, filename, problem, verbose = result
            if verbose:
                print(verbose, end="")
            if problem is not None and problem.startswith("SKIP:"):
                print(f"SKIP {label}/{filename}: "
                      f"{problem[5:].strip()}", flush=True)
            elif problem is None:
                passed += 1
                print(f"PASS {label}/{filename} "
                      f"[{done}/{len(tasks)}]", flush=True)
            else:
                failed += 1
                print(f"FAIL {label}/{filename}: {problem} "
                      f"[{done}/{len(tasks)}]", flush=True)
        if jobs == 1:
            for done, t in enumerate(tasks, 1):
                report(_run_case(t), done)
        else:
            with concurrent.futures.ThreadPoolExecutor(
                    max_workers=jobs) as pool:
                # Cases are subprocess-bound, so threads parallelize
                # the cc/interpreter work without shared state; each
                # case builds in its own temp directory.
                futures = [pool.submit(_run_case, t) for t in tasks]
                for done, fut in enumerate(
                        concurrent.futures.as_completed(futures), 1):
                    report(fut.result(), done)
    print(f"\n{passed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
