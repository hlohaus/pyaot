"""CLI: python3 -m pyaot input.py -o output [--emit-c [path]]"""
import argparse
import os
import sys

from .compiler import CompileError, compile_file, compile_source


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="pyaot",
        description="Ahead-of-time compiler for a subset of Python: "
                    "Python -> C11 -> native executable (via cc/gcc/clang).")
    parser.add_argument("input", help="input .py file")
    parser.add_argument("-o", "--output",
                        help="output executable (default: input name without .py)")
    parser.add_argument("--emit-c", nargs="?", const="", metavar="PATH",
                        help="keep the generated C file; with PATH write it there, "
                             "without PATH write <output>.c, with '-' print to stdout "
                             "and do not build an executable")
    parser.add_argument("--cc", help="C compiler to use (default: cc, gcc, or clang)")
    parser.add_argument("--ffi", action="store_true",
                        help="foreign imports via embedded CPython: imports "
                             "that are neither local modules nor stdlib "
                             "shims become foreign imports and the binary "
                             "links libpython (python3-config --embed). "
                             "Without --ffi binaries are standalone.")
    parser.add_argument("--ffi-only", action="store_true",
                        help="compile nothing natively (implies "
                             "--ffi): the binary is a tiny stub "
                             "that initializes the embedded "
                             "CPython and runs the entry source "
                             "as __main__ in it, so all imports "
                             "resolve at runtime (bundled or "
                             "installed packages). Smaller and "
                             "much faster to build than compiling "
                             "the import graph; no native-code "
                             "speedup. Combine with --bundle/"
                             "--static-python for a self-contained "
                             "binary (pass --bundle-requirements "
                             "for dynamically loaded submodules)")
    parser.add_argument("--bundle", action="store_true",
                        help="embed the foreign packages into the "
                             "executable (implies --ffi): the "
                             "distributions providing the program's "
                             "foreign imports, plus transitive "
                             "dependencies, are zipped and appended "
                             "to the binary and extracted to a "
                             "hash-keyed cache at startup, so the "
                             "binary runs where the packages are not "
                             "installed (matching libpython still "
                             "required)")
    parser.add_argument("--bundle-requirements", metavar="FILE",
                        help="bundle the distributions named in this "
                             "requirements file (plus transitive "
                             "dependencies) instead of only those "
                             "providing the program's foreign imports; "
                             "implies --bundle and --ffi")
    parser.add_argument("--lenient", action="store_true",
                        help="standalone builds: compile what pyaot "
                             "supports and stub the rest -- imports "
                             "that are neither local nor shimmed, and "
                             "functions pyaot cannot compile, raise "
                             "NotImplementedError when used (decisions "
                             "cached in ~/.cache/pyaot/lenient.json)")
    parser.add_argument("--static-python", action="store_true",
                        help="link libpython statically and embed "
                             "the standard library in the bundle "
                             "(implies --bundle), so the binary "
                             "needs no system libpython/stdlib at "
                             "runtime; requires the static "
                             "libpythonX.Y.a and libz.a for the "
                             "target")
    parser.add_argument("--bundle-sourceless", action="store_true",
                        help="bundle bytecode only (sourceless "
                             "<module>.pyc instead of .py + "
                             "__pycache__): smaller, but tracebacks "
                             "show no source lines; the runtime "
                             "Python must match the build X.Y")
    parser.add_argument("--bundle-exclude", metavar="NAME",
                        action="append", default=[],
                        help="exclude this distribution from the "
                             "bundle even if a requirement pulls "
                             "it in (repeatable; for optional "
                             "dependencies the program must handle "
                             "their absence). A requirements file "
                             "can also list !name lines")
    parser.add_argument("--exclude-module", metavar="NAME",
                        action="append", default=[],
                        help="pretend this top-level foreign "
                             "module is not installed: importing "
                             "it raises ImportError, so optional-"
                             "dependency fallbacks run and heavy "
                             "packages are never imported "
                             "(repeatable, --ffi only)")
    parser.add_argument("--prewarm-code", metavar="CODE",
                        help="Python snippet run in a background "
                             "thread of the embedded CPython as "
                             "soon as it is ready (--ffi/--bundle/"
                             "--static-python), so GIL-releasing "
                             "startup work (key generation, native "
                             "extension loading) overlaps native "
                             "module init. The snippet gets globals "
                             "{prewarm, result}; main code waits via "
                             "sys.modules['_pyaot_prewarm'].done."
                             "wait() and reads .result/.error. "
                             "PYAOT_NO_PREWARM=1 disables at runtime")
    parser.add_argument("--prewarm-file", metavar="FILE",
                        help="like --prewarm-code, read the snippet "
                             "from FILE")
    parser.add_argument("--no-strip", action="store_true",
                        help="keep symbols in the built executable "
                             "(default: strip, for size)")
    parser.add_argument("--no-cache", action="store_true", help="disable the content-hash cc cache (~/.cache/pyaot, PYAOT_CACHE_DIR)")
    parser.add_argument("--target", metavar="TRIPLE",
                        help="cross-compile for this target triple "
                             "(e.g. aarch64-linux-gnu): with --cc clang "
                             "passes --target=TRIPLE; with a cross gcc "
                             "(--cc aarch64-linux-gnu-gcc) the triple "
                             "must match the compiler. Standalone "
                             "binaries need only a target libc sysroot; "
                             "--ffi/--bundle additionally need "
                             "--target-python-config and target-arch "
                             "wheels")
    parser.add_argument("--sysroot", metavar="PATH",
                        help="target sysroot for cross-compilation "
                             "(passed as --sysroot=PATH to cc)")
    parser.add_argument("--target-python-config", metavar="PATH",
                        help="path to the TARGET sysroot's "
                             "python3-config for --ffi/--bundle "
                             "cross builds (its --embed flags must "
                             "describe target libpython)")
    parser.add_argument("-O", dest="opt", default="2", choices=["0", "1", "2", "3", "s"],
                        help="C optimization level (default: 2)")
    parser.add_argument("--split-tu", action="store_true", default=None,
                        help="split generated C into translation units "
                             "compiled in parallel (bounds cc memory "
                             "on large graphs; default: auto for "
                             "generated C >= 8 MB, PYAOT_SPLIT_TU env)")
    parser.add_argument("--no-split-tu", dest="split_tu",
                        action="store_false",
                        help="disable TU splitting")
    parser.add_argument("--tu-jobs", type=int, default=None,
                        help="parallel cc jobs for TU splitting "
                             "(default: one per CPU, bounded by available "
                             "memory at ~1.5 GB per job; PYAOT_TU_JOBS env)")
    args = parser.parse_args(argv)
    if args.bundle_sourceless:
        os.environ["PYAOT_BUNDLE_SOURCELESS"] = "1"

    output = args.output or os.path.splitext(os.path.basename(args.input))[0]
    bundle = (args.bundle or bool(args.bundle_requirements)
              or args.static_python)
    prewarm_code = args.prewarm_code
    if args.prewarm_file:
        if prewarm_code:
            print("pyaot: error: --prewarm-code and --prewarm-file "
                  "are mutually exclusive", file=sys.stderr)
            return 1
        with open(args.prewarm_file, "r", encoding="utf-8") as f:
            prewarm_code = f.read()
    try:
        if args.emit_c == "-":
            if bundle:
                print("pyaot: error: --bundle cannot be used with "
                      "--emit-c - (the package archive is appended "
                      "to the built executable, not the C source)",
                      file=sys.stderr)
                return 1
            with open(args.input, "r", encoding="utf-8") as f:
                sys.stdout.write(compile_source(f.read(), filename=args.input, ffi=args.ffi,
                                   exclude_modules=args.exclude_module,
                                   prewarm_code=prewarm_code,
                                   ffi_only=args.ffi_only,
                                   bundle=bundle,
                                   static_python=args.static_python))
            return 0
        emit_c = None
        if args.emit_c is not None:
            emit_c = args.emit_c or (output + ".c")
        compile_file(args.input, output, emit_c=emit_c, cc=args.cc,
                     opt="-O" + args.opt, ffi=args.ffi, bundle=bundle,
                     bundle_requirements=args.bundle_requirements, use_cache=not args.no_cache,
                     bundle_exclude=args.bundle_exclude,
                     strip=not args.no_strip,
                     exclude_modules=args.exclude_module,
                     target=args.target, sysroot=args.sysroot,
                     target_python_config=args.target_python_config,
                     static_python=args.static_python,
                     prewarm_code=prewarm_code,
                     ffi_only=args.ffi_only,
                     split_tu=args.split_tu, tu_jobs=args.tu_jobs,
                     lenient=args.lenient)
    except CompileError as e:
        print(f"pyaot: error: {getattr(e, 'filename', None) or args.input}:{e}",
              file=sys.stderr)
        return 1
    except OSError as e:
        print(f"pyaot: error: {e}", file=sys.stderr)
        return 1
    if emit_c:
        print(f"wrote {emit_c}")
    print(f"wrote {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
