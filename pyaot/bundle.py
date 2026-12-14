"""FFI bundling: embed foreign packages into the executable.

With ``--bundle`` (which implies ``--ffi``) the distributions the
compiled program needs are resolved from the build interpreter's
site-packages (transitive dependencies discovered from package
metadata, PEP 508 markers honoured for the subset that occurs in
practice), zipped, and appended to the native executable with a
small footer (magic + zip length + SHA-256).  At startup the FFI
runtime extracts the archive to a hash-keyed cache directory and
puts it at the front of the embedded interpreter's ``sys.path``;
the build machine's site-packages are *not* embedded in the search
path, so the binary runs where the packages are not installed
(it still needs a matching libpython and the CPython standard
library, see README).

Only the standard library is used here, like the rest of pyaot:
requirement/marker parsing is a deliberately small PEP 508 subset
(name, extras, version specifiers, and markers over
python_version / python_full_version / sys_platform / os_name /
platform_python_implementation / implementation_name / extra with
comparisons, ``and``/``or``/``not`` and parentheses).  Anything
outside that subset is a clear error, never a silent guess.
"""
from __future__ import annotations

import hashlib
import importlib.metadata
import io
import json
import os
import platform
import re
import shutil
import struct
import subprocess
import tempfile
import sys
import zipfile

MAGIC = b"PYAOTBND1"
FOOTER = struct.Struct("<9sQ32s")  # magic, zip length, sha256(zip)


class BundleError(Exception):
    pass


def _norm(name):
    return re.sub(r"[-_.]+", "-", name).lower()


# ---------- version specifiers (small PEP 440 subset) ----------

def _ver_tuple(v):
    parts = []
    for piece in re.split(r"[.!+]", v.strip()):
        m = re.match(r"(\d+)(.*)", piece)
        if not m:
            parts.append((0, piece))
        else:
            parts.append((int(m.group(1)), m.group(2)))
    return parts


def _ver_cmp(a, b):
    ta, tb = _ver_tuple(a), _ver_tuple(b)
    n = max(len(ta), len(tb))
    ta += [(0, "")] * (n - len(ta))
    tb += [(0, "")] * (n - len(tb))
    return (ta > tb) - (ta < tb)


def _spec_ok(version, spec):
    """True if `version` satisfies a comma-separated specifier set."""
    for clause in spec.split(","):
        clause = clause.strip()
        if not clause:
            continue
        m = re.match(r"(===|==|!=|<=|>=|<|>|~=)\s*(\S+)", clause)
        if not m:
            raise BundleError(f"unsupported version specifier: {clause!r}")
        op, want = m.groups()
        if want.endswith(".*"):
            base = want[:-2]
            hit = version == base or version.startswith(base + ".")
            if op == "==" and not hit:
                return False
            if op == "!=" and hit:
                return False
            continue
        c = _ver_cmp(version, want)
        ok = {"==": c == 0, "===": version == want, "!=": c != 0,
              "<": c < 0, "<=": c <= 0, ">": c > 0, ">=": c >= 0,
              # ~=1.2.3 means >=1.2.3, ==1.2.* (upper bound 1.3);
              # ~=1.2 means >=1.2, ==1.* (upper bound 2).
              "~=": c >= 0 and _ver_cmp(
                  version,
                  ".".join(want.split(".")[:-2] +
                           [str(int(want.split(".")[-2]) + 1)])
                  if len(want.split(".")) > 1 else want) < 0}[op]
        if not ok:
            return False
    return True


# ---------- PEP 508 markers (small subset) ----------

_MARKER_ENV = {
    "python_version": f"{sys.version_info.major}.{sys.version_info.minor}",
    "python_full_version": platform.python_version(),
    "sys_platform": sys.platform,
    "os_name": os.name,
    "platform_python_implementation": platform.python_implementation(),
    "implementation_name": sys.implementation.name,
    "platform_machine": platform.machine(),
    "platform_system": platform.system(),
}

_TOKEN_RE = re.compile(r"""
    \s*(?:(?P<str>'[^']*'|"[^"]*")
          |(?P<op>===|==|!=|<=|>=|<|>|~=|\bnot\s+in\b|\bin\b)
          |(?P<word>[A-Za-z_][A-Za-z0-9_.]*)
          |(?P<paren>[()]))""", re.VERBOSE)


def _marker_tokens(text):
    tokens, pos = [], 0
    while pos < len(text):
        if text[pos:].strip() == "":
            break
        m = _TOKEN_RE.match(text, pos)
        if not m:
            raise BundleError(f"unsupported marker syntax near: "
                              f"{text[pos:pos + 30]!r}")
        pos = m.end()
        kind = m.lastgroup
        tokens.append((kind, m.group(kind)))
    return tokens


class _MarkerParser:
    def __init__(self, tokens, extra):
        self.tokens = tokens
        self.i = 0
        self.extra = extra

    def peek(self):
        return self.tokens[self.i] if self.i < len(self.tokens) else (None, None)

    def next(self):
        tok = self.peek()
        self.i += 1
        return tok

    def parse(self):
        value = self.parse_or()
        if self.i != len(self.tokens):
            raise BundleError("unsupported marker syntax (trailing tokens)")
        return value

    def parse_or(self):
        value = self.parse_and()
        while self.peek() == ("word", "or"):
            self.next()
            value = self.parse_and() or value
        return value

    def parse_and(self):
        value = self.parse_atom()
        while self.peek() == ("word", "and"):
            self.next()
            value = self.parse_atom() and value
        return value

    def parse_atom(self):
        kind, tok = self.peek()
        if tok == "(":
            self.next()
            value = self.parse_or()
            if self.next()[1] != ")":
                raise BundleError("unbalanced marker parentheses")
            return value
        if tok == "not":
            self.next()
            return not self.parse_atom()
        # comparison: operand op operand
        left = self.operand()
        kind, op = self.next()
        if kind != "op":
            raise BundleError(f"expected marker operator, got {op!r}")
        right = self.operand()
        op = re.sub(r"\s+", " ", op)
        if op == "in":
            return left in right
        if op == "not in":
            return left not in right
        if op in ("==", "!=", "<", "<=", ">", ">=", "~="):
            # Version-like operands compare as versions, else strings.
            if re.match(r"^\d", left) and re.match(r"^\d", right):
                c = _ver_cmp(left, right)
                return {"==": c == 0, "!=": c != 0, "<": c < 0,
                        "<=": c <= 0, ">": c > 0, ">=": c >= 0,
                        "~=": _spec_ok(left, "~=" + right)}[op]
            return {"==": left == right, "!=": left != right,
                    "<": left < right, "<=": left <= right,
                    ">": left > right, ">=": left >= right,
                    "~=": left == right}[op]
        if op == "===":
            return left == right
        raise BundleError(f"unsupported marker operator: {op!r}")

    def operand(self):
        kind, tok = self.next()
        if kind == "str":
            return tok[1:-1]
        if kind == "word":
            if tok == "extra":
                return self.extra
            if tok in _MARKER_ENV:
                return _MARKER_ENV[tok]
            raise BundleError(f"unsupported marker variable: {tok!r}")
        raise BundleError(f"unsupported marker operand: {tok!r}")


def marker_ok(marker, extra=""):
    if not marker or not marker.strip():
        return True
    return _MarkerParser(_marker_tokens(marker), extra).parse()


# ---------- requirement parsing ----------

_REQ_RE = re.compile(r"""
    ^\s*(?P<name>[A-Za-z0-9][A-Za-z0-9._-]*[A-Za-z0-9]|[A-Za-z0-9])
    \s*(?:\[(?P<extras>[^\]]*)\])?
    \s*(?:\(\s*(?P<pspec>(?:===|==|!=|<=|>=|<|>|~=)[^;)]*?)\s*\)
        |(?P<spec>(?:===|==|!=|<=|>=|<|>|~=)[^;]*?))?\s*$
""", re.VERBOSE)


def parse_requirement(text):
    """-> (name, extras tuple, spec, marker) for one requirement."""
    marker = ""
    if ";" in text:
        text, marker = text.split(";", 1)
        marker = marker.strip()
    if "@" in text:
        raise BundleError(f"direct-URL requirements cannot be bundled: "
                          f"{text.strip()!r}")
    m = _REQ_RE.match(text)
    if not m:
        raise BundleError(f"cannot parse requirement: {text.strip()!r}")
    extras = tuple(e.strip() for e in (m.group("extras") or "").split(",")
                   if e.strip())
    spec = m.group("pspec") or m.group("spec") or ""
    return m.group("name"), extras, spec.strip(), marker


def parse_requirements_file(path):
    reqs = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.split(" #", 1)[0].strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("-"):
                raise BundleError(
                    f"unsupported requirements-file option: {line!r} "
                    "(only plain requirement lines can be bundled)")
            if line.startswith("!"):
                # Exclusion: !name drops that distribution (and its
                # exclusive transitive deps) even if another
                # requirement pulls it in, e.g. an extra.  For
                # optional dependencies the program must already
                # handle their absence (try/except ImportError).
                reqs.append(("!" + line[1:].strip(), (), "", ""))
                continue
            reqs.append(parse_requirement(line))
    return reqs


# ---------- distribution resolution ----------

def resolve_distributions(requirements, exclude=()):
    """requirements: [(name, extras, spec, marker)] ->
    {normalized name: Distribution}, transitive deps included,
    markers evaluated against this interpreter.  The installed
    version must satisfy each specifier (bundling copies what is
    installed; it does not download)."""
    excluded = {_norm(e) for e in exclude}
    excluded |= {_norm(name[1:]) for name, *_ in requirements
                 if name.startswith("!")}
    requirements = [r for r in requirements
                    if not r[0].startswith("!")]
    found = {}          # norm name -> Distribution
    extras_seen = {}    # norm name -> set of extras already expanded
    expanded = set()    # norm names whose deps were already walked

    def visit(name, extras, spec, marker, via):
        if not marker_ok(marker):
            return
        key = _norm(name)
        if key in excluded:
            print(f"bundle: excluding {name!r} (needed by {via})",
                  file=sys.stderr)
            return
        try:
            dist = importlib.metadata.distribution(name)
        except importlib.metadata.PackageNotFoundError:
            raise BundleError(
                f"cannot bundle {name!r} (needed by {via}): not "
                f"installed for the build interpreter "
                f"({sys.executable}); install it there first")
        if spec and not _spec_ok(dist.version, spec):
            raise BundleError(
                f"cannot bundle {name}{spec} (needed by {via}): "
                f"installed version is {dist.version}")
        found[key] = dist
        seen = extras_seen.setdefault(key, set())
        new_extras = [e for e in extras if e not in seen]
        if seen and not new_extras:
            return  # already expanded with at least these extras
        if key in expanded and not new_extras:
            return  # plain expansion already done
        expanded.add(key)
        seen.update(extras)
        contexts = set(extras) | {""}
        for dep_text in dist.requires or []:
            dep_name, dep_extras, dep_spec, dep_marker = \
                parse_requirement(dep_text)
            # A dependency applies if its marker holds for the plain
            # install or for any requested extra of this distribution.
            if dep_marker and not any(marker_ok(dep_marker, e)
                                      for e in contexts):
                continue
            visit(dep_name, dep_extras, dep_spec, "",
                  f"{dist.metadata['Name']} {dist.version}")

    for name, extras, spec, marker in requirements:
        visit(name, extras, spec, marker, "the bundle request")
    return found


def distributions_for_modules(module_names, optional_modules=(), exclude=()):
    """Map foreign top-level import names to distributions.
    Stdlib modules are skipped (the embedded interpreter provides
    them); unknown names are a clear error, unless the import is
    optional in the source (try/except ImportError) and no
    distribution provides it -- then it is skipped with a warning,
    mirroring the program's own fallback."""
    optional = {m.split(".")[0] for m in optional_modules}
    mapping = importlib.metadata.packages_distributions()
    reqs = []
    for mod in sorted({m.split(".")[0] for m in module_names}):
        if mod in sys.stdlib_module_names:
            continue
        dists = mapping.get(mod)
        if not dists:
            if mod in optional:
                print(f"bundle: skipping optional foreign import "
                      f"{mod!r}: no installed distribution provides "
                      f"it for the build interpreter "
                      f"({sys.executable})", file=sys.stderr)
                continue
            raise BundleError(
                f"cannot bundle foreign import {mod!r}: no installed "
                f"distribution provides it for the build interpreter "
                f"({sys.executable})")
        for dist_name in dists:
            reqs.append((dist_name, (), "", ""))
    return resolve_distributions(reqs, exclude=exclude)


# ---------- archive building ----------

def _stdlib_files(dynload_suffix=None):
    """{arcname: source path} for the CPython standard library,
    under __pyaot_stdlib__/ in the archive (--static-python: the
    binary must not need a system libpython *or* stdlib).
    Test suites and other dead weight are skipped; lib-dynload
    extension modules are included only for dynload_suffix
    (e.g. ".cpython-312-aarch64-linux-gnu.so" when cross-building;
    default: the build interpreter's EXT_SUFFIX), since a sysroot
    may carry several architectures side by side."""
    import sysconfig
    # Cross builds where the target stdlib differs from the build
    # interpreter's (e.g. building for Python 3.15 arm64 with a
    # 3.12 host): PYAOT_STDLIB_DIR points at the target stdlib
    # tree, PYAOT_DYNLOAD_DIR at its lib-dynload directory.
    stdlib = os.environ.get("PYAOT_STDLIB_DIR") or \
        sysconfig.get_path("stdlib")
    dynload_dir = os.environ.get("PYAOT_DYNLOAD_DIR")
    suffix = dynload_suffix or sysconfig.get_config_var("EXT_SUFFIX")
    # Not importable or not needed in an embedded runtime: tests,
    # IDLE/tkinter (no _tkinter), pydoc's help topics (pydoc falls
    # back when pydoc_data is missing), lib2to3, ensurepip's wheels.
    skip_dirs = {"test", "tests", "idlelib", "turtledemo",
                 "__pycache__", "site-packages", "dist-packages",
                 "ensurepip", "tkinter", "pydoc_data", "lib2to3"}
    skip_files = {"turtle.py", "antigravity.py", "__hello__.py",
                  "this.py"}
    # _sysconfigdata of other multiarch triplets (Debian/Ubuntu keep
    # several side by side): only the target's is ever imported.
    triplet = None
    if suffix and suffix.count("-") >= 2:
        triplet = suffix.split("-", 2)[2].rsplit(".", 1)[0]
    files = {}
    for dirpath, dirnames, filenames in os.walk(stdlib):
        rel_dir = os.path.relpath(dirpath, stdlib)
        parts = [] if rel_dir == "." else rel_dir.split(os.sep)
        dirnames[:] = [d for d in dirnames
                       if d not in skip_dirs
                       and not d.startswith("config-")]
        if parts and parts[0] == "lib-dynload":
            dirnames[:] = []
            if dynload_dir:
                continue  # handled separately below
            for name in filenames:
                if suffix and name.endswith(suffix):
                    arc = "__pyaot_stdlib__/lib-dynload/" + name
                    files[arc] = os.path.join(dirpath, name)
            continue
        for name in filenames:
            if name.endswith((".pyc", ".pyo", ".a")):
                continue
            if name == "EXTERNALLY-MANAGED" or (
                    not parts and name in skip_files):
                continue
            if not parts and triplet and \
                    name.startswith("_sysconfigdata_") and \
                    triplet not in name:
                continue
            arc = "__pyaot_stdlib__/" + "/".join(parts + [name])
            files[arc] = os.path.join(dirpath, name)
    if dynload_dir:
        for name in sorted(os.listdir(dynload_dir)):
            if suffix and name.endswith(suffix):
                arc = "__pyaot_stdlib__/lib-dynload/" + name
                files[arc] = os.path.join(dynload_dir, name)
    return files


def _pyc_bytes(source, arc):
    """Unchecked-hash .pyc for a bundled .py (PEP 552 flags=0x1:
    hash-based, check_source off, so extraction mtimes do not
    matter).  Returns None if the source does not compile with
    the build interpreter (e.g. newer syntax); the runtime then
    compiles from source as before."""
    import importlib.util
    import marshal
    import struct
    try:
        code = compile(source, arc, "exec", dont_inherit=True)
    except (SyntaxError, ValueError, MemoryError, RecursionError):
        return None
    header = importlib.util.MAGIC_NUMBER + struct.pack(
        "<I", 0x1) + importlib.util.source_hash(source)
    return header + marshal.dumps(code)


def build_bundle(distributions, include_stdlib=False,
                 dynload_suffix=None, sourceless=None):
    """Zip the distributions' files (as recorded in their RECORD,
    relative to site-packages) into an in-memory archive.
    Returns (zip_bytes, info dict).  Pre-existing __pycache__/*.pyc
    are skipped; instead every bundled .py gets a freshly compiled
    unchecked-hash .pyc alongside it (PYAOT_NO_PYC=1 disables), so
    first run does not pay bytecode compilation for thousands of
    files (~2s on the g4f bundle).  A .pyc whose magic does not
    match the runtime interpreter is ignored by CPython, which
    recompiles from the bundled .py, so cross-version bundles stay
    correct.  Files recorded outside site-packages
    (console scripts, data files) are skipped and reported.
    include_stdlib (--static-python) additionally embeds the
    CPython standard library under __pyaot_stdlib__/.
    sourceless (--bundle-sourceless or PYAOT_BUNDLE_SOURCELESS=1)
    ships bytecode only: each .py becomes a sourceless <module>.pyc
    (about a third smaller; tracebacks show no source lines and
    inspect.getsource() fails).  The bytecode is the build
    interpreter's, so the runtime Python must be the same X.Y; a
    file the build interpreter cannot compile keeps its .py."""
    if sourceless is None:
        sourceless = bool(os.environ.get("PYAOT_BUNDLE_SOURCELESS"))
    files = {}       # arcname -> source path
    skipped = []
    for key in sorted(distributions):
        dist = distributions[key]
        root = os.path.abspath(str(dist.locate_file("")))
        for entry in dist.files or []:
            rel = os.path.normpath(str(entry))
            if (rel.startswith(".." + os.sep) or os.path.isabs(rel)):
                skipped.append(f"{dist.metadata['Name']}: {entry} "
                               "(outside site-packages)")
                continue
            arc = rel.replace(os.sep, "/")
            if "__pycache__/" in arc or arc.endswith((".pyc", ".pyo")):
                continue
            parts = arc.split("/")
            # Test suites and dist-info bookkeeping are not needed
            # at runtime (METADATA/entry_points.txt are kept:
            # importlib.metadata reads them).
            if "tests" in parts[:-1] or "test" in parts[:-1]:
                continue
            if ".dist-info/" in arc and parts[-1] in (
                    "RECORD", "WHEEL", "INSTALLER", "REQUESTED",
                    "direct_url.json"):
                continue
            src = os.path.join(root, rel)
            if not os.path.isfile(src):
                skipped.append(f"{dist.metadata['Name']}: {entry} "
                               "(missing on disk)")
                continue
            files[arc] = src
    if include_stdlib:
        files.update(_stdlib_files(dynload_suffix))
    manifest = {
        "format": 1,
        "stdlib": bool(include_stdlib),
        "python": f"{sys.version_info.major}.{sys.version_info.minor}",
        "platform": sys.platform,
        "machine": platform.machine(),
        "distributions": {
            distributions[k].metadata["Name"]: distributions[k].version
            for k in sorted(distributions)},
    }
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED,
                         compresslevel=9) as zf:
        for arc in sorted(files):
            info = zipfile.ZipInfo(arc, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            with open(files[arc], "rb") as f:
                data = f.read()
            if arc.endswith(".so") or ".so." in arc:
                data = _stripped(data)
            if sourceless and arc.endswith(".py"):
                # Legacy sourceless layout: <module>.pyc where the .py
                # was (CPython's SourcelessFileLoader imports it; a
                # __pycache__ .pyc without its source is ignored).
                pyc = _pyc_bytes(data, arc)
                if pyc is not None:
                    pinfo = zipfile.ZipInfo(
                        arc + "c", date_time=(1980, 1, 1, 0, 0, 0))
                    pinfo.compress_type = zipfile.ZIP_DEFLATED
                    pinfo.external_attr = 0o644 << 16
                    zf.writestr(pinfo, pyc)
                    continue
            zf.writestr(info, data)
            if arc.endswith(".py") and not os.environ.get(
                    "PYAOT_NO_PYC"):
                pyc = _pyc_bytes(data, arc)
                if pyc is not None:
                    parts = arc.split("/")
                    tag = sys.implementation.cache_tag
                    stem = parts[-1][:-3]
                    parc = "/".join(parts[:-1] + [
                        "__pycache__", f"{stem}.{tag}.pyc"])
                    pinfo = zipfile.ZipInfo(
                        parc, date_time=(1980, 1, 1, 0, 0, 0))
                    pinfo.compress_type = zipfile.ZIP_DEFLATED
                    pinfo.external_attr = 0o644 << 16
                    zf.writestr(pinfo, pyc)
        info = zipfile.ZipInfo(".pyaot-bundle.json",
                               date_time=(1980, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        zf.writestr(info, json.dumps(manifest, indent=1, sort_keys=True))
    zip_bytes = buf.getvalue()
    info = {
        "distributions": manifest["distributions"],
        "files": len(files),
        "zip_bytes": len(zip_bytes),
        "skipped": skipped,
        "sha256": hashlib.sha256(zip_bytes).hexdigest(),
    }
    return zip_bytes, info


def append_bundle(executable_path, zip_bytes):
    """Append zip + footer to the built executable in place."""
    footer = FOOTER.pack(MAGIC, len(zip_bytes),
                         hashlib.sha256(zip_bytes).digest())
    with open(executable_path, "ab") as f:
        f.write(zip_bytes)
        f.write(footer)


def _stripped(data):
    """Strip symbol/debug info from a shared library's bytes;
    returns the original bytes if strip is unavailable or fails."""
    strip = shutil.which("strip")
    if not strip:
        return data
    try:
        with tempfile.NamedTemporaryFile(suffix=".so",
                                         delete=False) as f:
            f.write(data)
            path = f.name
        try:
            subprocess.run([strip, path], capture_output=True,
                           timeout=60)
            with open(path, "rb") as f:
                out = f.read()
            return out if 0 < len(out) < len(data) else data
        finally:
            os.unlink(path)
    except OSError:
        return data
