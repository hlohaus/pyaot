"""Lenient standalone builds (pyaot --lenient).

A standalone binary (no embedded CPython) can only run code pyaot
compiles.  In lenient mode the compiler does not stop at the first
construct it cannot compile:

* an import that is neither a local module nor a pyaot shim raises
  ModuleNotFoundError at runtime, like a package that is not
  installed (code using its names still compiles);
* a compile error stubs the innermost function around it: the body
  becomes ``raise NotImplementedError(...)`` (a generator stays a
  generator).  If that does not clear the error, the enclosing
  class or statement is stubbed instead.  Then the compile restarts.

So everything the program really uses and pyaot supports is native
code, and the rest fails loudly only when it is reached.  Decisions
are cached per file content (``~/.cache/pyaot/lenient.json``), so a
rebuild of unchanged sources replays them without the retry loop.
"""

import ast
import hashlib
import json
import os

STUB_MODULE_SOURCE = '''\
# pyaot --lenient: {name!r} is not available in this standalone build.


class _PyaotUnavailable:
    def __init__(self, what: str):
        self._pyaot_what = what

    def __call__(self, *args, **kwargs):
        raise NotImplementedError(
            "pyaot standalone build: " + self._pyaot_what
            + " is not available")

    def __getattr__(self, attr: str):
        return _PyaotUnavailable(self._pyaot_what + "." + attr)

    def __repr__(self):
        return "<unavailable " + self._pyaot_what + ">"


def __getattr__(name: str):
    return _PyaotUnavailable({name!r} + "." + name)


# Importing it fails like a missing package does in CPython, so
# `try: import x / except ImportError:` fallbacks take their usual
# path.  (The names above only let code that uses it compile.)
raise ModuleNotFoundError(
    "No module named " + {name!r}
    + " (not available in this pyaot standalone build)")
'''


def stub_module_source(name):
    return STUB_MODULE_SOURCE.format(name=name)


def cache_path():
    root = os.environ.get("PYAOT_CACHE_DIR") or os.path.join(
        os.path.expanduser("~"), ".cache", "pyaot")
    return os.path.join(root, "lenient.json")


def _digest(source):
    return hashlib.sha256(source.encode("utf-8", "surrogatepass")).hexdigest()[:20]


class Decisions:
    """Stub decisions: {path: {"sha": source digest, "stubs": [[kind,
    line, col, name, message], ...]}}."""

    def __init__(self, path=None):
        self.path = path or cache_path()
        try:
            with open(self.path, encoding="utf-8") as f:
                self.data = json.load(f)
        except (OSError, ValueError):
            self.data = {}
        self.added = 0
        self.stub_modules = set()

    def for_file(self, filename, source):
        entry = self.data.get(filename)
        if not entry or entry.get("sha") != _digest(source):
            return []
        return entry.get("stubs", [])

    def add(self, filename, source, stub):
        entry = self.data.get(filename)
        sha = _digest(source)
        if not entry or entry.get("sha") != sha:
            entry = self.data[filename] = {"sha": sha, "stubs": []}
        key = stub[:4]
        if any(s[:4] == key for s in entry["stubs"]):
            return False
        entry["stubs"].append(stub)
        self.added += 1
        return True

    def save(self):
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            tmp = self.path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=0)
            os.replace(tmp, self.path)
        except OSError:
            pass

    def count(self):
        return sum(len(e.get("stubs", [])) for e in self.data.values())


# --- locating the stub for an error -------------------------------------

_DEFS = (ast.FunctionDef, ast.AsyncFunctionDef)


def _contains(node, line):
    start = getattr(node, "lineno", None)
    end = getattr(node, "end_lineno", None) or start
    if start is None:
        return False
    # Decorators sit above the def line.
    for dec in getattr(node, "decorator_list", ()) or ():
        start = min(start, dec.lineno)
    return start <= line <= end


def _path_to(tree, line):
    """Statements/defs from the module down to the innermost one
    containing line."""
    path = []
    body = tree.body
    while True:
        nxt = None
        for stmt in _child_stmts(body):
            if _contains(stmt, line):
                nxt = stmt
                break
        if nxt is None:
            return path
        path.append(nxt)
        body = _stmt_bodies(nxt)


def _child_stmts(body):
    return [s for s in body if isinstance(s, ast.stmt)]


def _stmt_bodies(stmt):
    out = []
    for field in ("body", "orelse", "finalbody"):
        out.extend(getattr(stmt, field, None) or [])
    for handler in getattr(stmt, "handlers", None) or []:
        out.extend(handler.body)
    for case in getattr(stmt, "cases", None) or []:
        out.extend(case.body)
    return out


def _kind(node):
    if isinstance(node, _DEFS):
        return "func"
    if isinstance(node, ast.ClassDef):
        return "class"
    return "stmt"


def candidates(tree, line):
    """Stub candidates for an error at line, innermost first: the
    innermost function (statements inside it are not stubbed one by
    one), then every enclosing def/class/statement outwards."""
    path = _path_to(tree, line)
    if not path:
        return []
    funcs = [i for i, n in enumerate(path) if isinstance(n, _DEFS)]
    start = funcs[-1] if funcs else len(path) - 1
    out = []
    for node in reversed(path[:start + 1]):
        out.append([_kind(node), node.lineno, node.col_offset,
                    getattr(node, "name", "")])
    return out


# --- applying stubs -----------------------------------------------------

_KEEP_DECORATORS = {"staticmethod", "classmethod", "property",
                    "abstractmethod", "cached_property", "overload"}


def _raise_stmt(msg, at):
    node = ast.Raise(
        exc=ast.Call(func=ast.Name(id="NotImplementedError", ctx=ast.Load()),
                     args=[ast.Constant(value=msg)], keywords=[]),
        cause=None)
    return ast.fix_missing_locations(ast.copy_location(node, at))


def _is_generator(fn):
    stack = list(fn.body)
    while stack:
        cur = stack.pop()
        if isinstance(cur, (ast.Yield, ast.YieldFrom)):
            return True
        if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef,
                            ast.ClassDef, ast.Lambda)):
            continue
        stack.extend(ast.iter_child_nodes(cur))
    return False


def _keep_decorator(dec):
    head = dec.func if isinstance(dec, ast.Call) else dec
    if isinstance(head, ast.Name):
        return head.id in _KEEP_DECORATORS
    if isinstance(head, ast.Attribute):
        return head.attr in _KEEP_DECORATORS or head.attr in (
            "setter", "getter", "deleter")
    return False


def _stub_function(fn, msg):
    gen = _is_generator(fn)
    body = []
    if fn.body and isinstance(fn.body[0], ast.Expr) and isinstance(
            getattr(fn.body[0], "value", None), ast.Constant) and \
            isinstance(fn.body[0].value.value, str):
        body.append(fn.body[0])  # keep the docstring
    body.append(_raise_stmt(msg, fn))
    if gen:
        y = ast.Expr(value=ast.Yield(value=None))
        body.append(ast.fix_missing_locations(ast.copy_location(y, fn)))
    fn.body = body
    fn.decorator_list = [d for d in fn.decorator_list if _keep_decorator(d)]
    args = fn.args
    for a in list(args.posonlyargs) + list(args.args) + \
            list(args.kwonlyargs) + [args.vararg, args.kwarg]:
        if a is not None:
            a.annotation = None
    args.defaults = [ast.copy_location(ast.Constant(value=None), d)
                     for d in args.defaults]
    args.kw_defaults = [ast.copy_location(ast.Constant(value=None), d)
                        if d is not None else None
                        for d in args.kw_defaults]
    fn.returns = None
    if hasattr(fn, "type_params"):
        fn.type_params = []
    return fn


def _stub_class(cls, msg):
    init = ast.parse(
        "def __init__(self, *args, **kwargs):\n    pass\n").body[0]
    init.body = [_raise_stmt(msg, cls)]
    for n in ast.walk(init):
        ast.copy_location(n, cls)
    cls.bases = []
    cls.keywords = []
    cls.decorator_list = []
    cls.body = [init]
    if hasattr(cls, "type_params"):
        cls.type_params = []
    return cls


def _bound_names(stmt):
    names = []
    if isinstance(stmt, (ast.Import, ast.ImportFrom)):
        for alias in stmt.names:
            if alias.name == "*":
                continue
            names.append((alias.asname or alias.name).split(".")[0])
    elif isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef,
                           ast.ClassDef)):
        names.append(stmt.name)
    else:
        targets = []
        if isinstance(stmt, ast.Assign):
            targets = stmt.targets
        elif isinstance(stmt, (ast.AnnAssign, ast.AugAssign)):
            targets = [stmt.target]
        for t in targets:
            for n in ast.walk(t):
                if isinstance(n, ast.Name) and n not in names:
                    names.append(n.id)
    return list(dict.fromkeys(names))


def _stub_stmt(stmt):
    """A statement pyaot cannot compile: bind its names to None
    (so later references still compile), else pass."""
    names = _bound_names(stmt)
    if not names:
        return ast.copy_location(ast.Pass(), stmt)
    out = []
    for name in names:
        out.append(ast.copy_location(ast.Assign(
            targets=[ast.Name(id=name, ctx=ast.Store())],
            value=ast.Constant(value=None)), stmt))
    return [ast.fix_missing_locations(n) for n in out]


class _Apply(ast.NodeTransformer):
    def __init__(self, stubs, label):
        self.stubs = {(s[0], s[1], s[2], s[3]): s for s in stubs}
        self.label = label

    def _match(self, node):
        key = (_kind(node), getattr(node, "lineno", None),
               getattr(node, "col_offset", None),
               getattr(node, "name", ""))
        return self.stubs.get(key)

    def generic_visit(self, node):
        for field, old in ast.iter_fields(node):
            if isinstance(old, list):
                new = []
                for item in old:
                    if isinstance(item, ast.stmt):
                        stub = self._match(item)
                        if stub is not None:
                            res = self._stub(item, stub)
                            new.extend(res if isinstance(res, list) else [res])
                            continue
                    if isinstance(item, ast.AST):
                        item = self.visit(item)
                        if item is None:
                            continue
                        if isinstance(item, list):
                            new.extend(item)
                            continue
                    new.append(item)
                old[:] = new
            elif isinstance(old, ast.AST):
                setattr(node, field, self.visit(old))
        return node

    def _stub(self, node, stub):
        kind, _line, _col, name, msg = stub[:5]
        what = f"{self.label}:{node.lineno} {name}".rstrip()
        text = f"pyaot standalone build: {what} not compiled ({msg})"
        if kind == "func":
            return _stub_function(node, text)
        if kind == "class":
            return _stub_class(node, text)
        return _stub_stmt(node)


def apply(tree, stubs, label):
    if not stubs:
        return tree
    _Apply(stubs, label).visit(tree)
    return ast.fix_missing_locations(tree)
