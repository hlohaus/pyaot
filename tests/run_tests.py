#!/usr/bin/env python3
"""Compile each test program with pyaot, run the native binary, and diff
its output against CPython. Error cases must fail to compile with a
message naming a line number.

Usage: python3 tests/run_tests.py [-v]
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASES = os.path.join(ROOT, "tests", "cases")
ERRORS = os.path.join(ROOT, "tests", "errors")
EXAMPLES = os.path.join(ROOT, "examples")
FFI = os.path.join(ROOT, "tests", "ffi")
VERBOSE = "-v" in sys.argv


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=60, **kw)


def check_program(path, tmp):
    name = os.path.splitext(os.path.basename(path))[0]
    if name == "main":
        name = os.path.basename(os.path.dirname(path)) + "-main"
    binary = os.path.join(tmp, name)
    build = run([sys.executable, "-m", "pyaot", path, "-o", binary], cwd=ROOT)
    if build.returncode != 0:
        return f"compile failed:\n{build.stdout}{build.stderr}"
    native = run([binary])
    cpython = run([sys.executable, path])
    if native.returncode != 0:
        return f"native binary exited {native.returncode}:\n{native.stderr}"
    if native.stdout != cpython.stdout:
        return (f"output differs from CPython\n--- native ---\n{native.stdout}"
                f"--- CPython ---\n{cpython.stdout}")
    if VERBOSE:
        print(f"--- {name} output ---\n{native.stdout}", end="")
    return None


def check_ffi_program(path, tmp):
    """--ffi case: build with --ffi, diff against CPython. Cases
    needing aiohttp/requests use the gpt4free test venv interpreter
    when present (its sys.path is embedded in the binary), and are
    skipped when those packages are not importable offline."""
    source = open(path).read()
    interp = sys.executable
    if "aiohttp" in source or "requests" in source:
        venv = os.path.expanduser(
            "~/workspace/gpt4free-test/.venv/bin/python")
        if os.path.isfile(venv):
            interp = venv
        else:
            try:
                import aiohttp  # noqa: F401
                import requests  # noqa: F401
            except ImportError:
                return "SKIP: aiohttp/requests not importable offline"
    name = os.path.splitext(os.path.basename(path))[0]
    binary = os.path.join(tmp, name)
    build = run([interp, "-m", "pyaot", "--ffi", path, "-o", binary],
                cwd=ROOT)
    if build.returncode != 0:
        return f"compile failed:\n{build.stdout}{build.stderr}"
    native = run([binary])
    cpython = run([interp, path])
    if native.returncode != 0:
        return f"native binary exited {native.returncode}:\n{native.stderr}"
    if native.stdout != cpython.stdout:
        return (f"output differs from CPython\n--- native ---\n{native.stdout}"
                f"--- CPython ---\n{cpython.stdout}")
    if VERBOSE:
        print(f"--- {name} output ---\n{native.stdout}", end="")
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
        print(f"    rejected as expected: {build.stderr.strip()}")
    return None


def main():
    passed = failed = 0
    with tempfile.TemporaryDirectory(prefix="pyaot-tests-") as tmp:
        groups = [
            ("example", EXAMPLES, check_program),
            ("case", CASES, check_program),
            ("error", ERRORS, check_error),
            ("ffi", FFI, check_ffi_program),
        ]
        for label, directory, check in groups:
            for filename in sorted(os.listdir(directory)):
                path = os.path.join(directory, filename)
                if os.path.isdir(path):
                    # Multi-file program: entry point is main.py inside.
                    main_py = os.path.join(path, "main.py")
                    if not os.path.isfile(main_py):
                        continue
                    path = main_py
                    filename = filename + "/main.py"
                elif not filename.endswith(".py"):
                    continue
                problem = check(path, tmp)
                if problem is not None and problem.startswith("SKIP:"):
                    print(f"SKIP {label}/{filename}: {problem[5:].strip()}")
                elif problem is None:
                    passed += 1
                    print(f"PASS {label}/{filename}")
                else:
                    failed += 1
                    print(f"FAIL {label}/{filename}: {problem}")
    print(f"\n{passed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
