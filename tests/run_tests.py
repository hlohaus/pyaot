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
FFI_ERRORS = os.path.join(ROOT, "tests", "ffi_errors")
BUNDLE = os.path.join(ROOT, "tests", "bundle")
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
    if name == "bundle_g4f_min":
        cmd += ["--bundle-requirements",
                os.path.join(ROOT, "requirements-g4f-min.txt")]
    cmd += [path, "-o", binary]
    build = run(cmd, cwd=ROOT)
    if build.returncode != 0:
        return f"bundle compile failed:\n{build.stdout}{build.stderr}"
    home = os.path.join(tmp, name + "-home")
    os.makedirs(home, exist_ok=True)
    env = {"HOME": home, "PATH": "/usr/bin:/bin",
           "PYTHONPATH": "/nonexistent"}
    native = run([binary], cwd=tmp, env=env)
    cpython = run([venv, path], cwd=ROOT)
    if native.returncode != 0:
        return (f"bundled binary exited {native.returncode} isolated:\n"
                f"{native.stderr}")
    if native.stdout != cpython.stdout:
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
            ("ffi-error", FFI_ERRORS, check_ffi_error),
            ("bundle", BUNDLE, check_bundle_program),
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
