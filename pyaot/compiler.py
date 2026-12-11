"""pyaot: a small ahead-of-time compiler for a subset of Python.

Pipeline: Python source -> ast.parse -> type inference -> C11 codegen -> cc.
No third-party dependencies.
"""
from __future__ import annotations

import ast
import math
import os
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field

try:
    from .shim_sources import SHIM_SOURCES
except ImportError:  # compiler.py imported as a top-level module
    from shim_sources import SHIM_SOURCES

# Types: 'int' (long long), 'float' (double), 'bool' (int 0/1),
# 'str' (char *), 'list:<elem>' (List *, heap list),
# 'dict:str:<value>' (Dict *, value in int/float/bool/str/unknown),
# 'class:<module>.<Name>' (pointer to a generated struct),
# 'void', 'unknown' (not yet inferred).
NUMERIC = {"int", "float", "bool"}
C_TYPE = {
    "int": "long long",
    "float": "double",
    "bool": "int",
    "str": "char *",
    "void": "void",
}
C_ZERO = {"int": "0", "float": "0.0", "bool": "0", "str": '""', "notimpl": "0"}
ANNOTATIONS = {"int": "int", "float": "float", "bool": "bool", "str": "str", "list": "list:unknown", "dict": "dict(str;unknown)", "set": "set:unknown", "tuple": "tuple()", "None": "none", "bytes": "bytes", "bytearray": "bytearray"}
BUILTINS = {"print", "len", "int", "float", "str", "bool", "abs", "min",
            "max", "range", "round", "isinstance", "issubclass", "dict",
            "list", "repr",
            "set", "frozenset", "tuple", "sum", "any", "all", "sorted",
            "reversed", "enumerate", "zip", "map", "filter", "chr", "ord",
            "hex", "oct", "bin", "open", "input", "type", "getattr",
            "hasattr", "setattr", "id", "hash", "iter", "next", "callable",
            "bytes", "bytearray"}
DICT_VALUES = {"int", "float", "bool", "str", "unknown"}
EXCEPTIONS = {"Exception", "BaseException", "ValueError", "TypeError",
              "KeyError", "IndexError", "ZeroDivisionError", "RuntimeError",
              "AssertionError", "AttributeError", "NameError", "ImportError",
              "ModuleNotFoundError", "FileNotFoundError", "OSError", "IOError",
              "ArithmeticError", "LookupError", "StopIteration",
              "NotImplementedError", "OverflowError", "PermissionError",
              "TimeoutError", "ConnectionError", "EOFError", "MemoryError",
              "RecursionError", "SyntaxError", "IndentationError",
              "UnicodeDecodeError", "UnicodeEncodeError", "UnicodeError",
              "FileExistsError", "IsADirectoryError", "NotADirectoryError",
              "BrokenPipeError", "InterruptedError", "ChildProcessError",
              "BlockingIOError", "ConnectionResetError",
              "ConnectionAbortedError", "ConnectionRefusedError"}
BINOP_DUNDERS = {
    ast.Add: ("__add__", "__radd__", "__iadd__"),
    ast.Sub: ("__sub__", "__rsub__", "__isub__"),
    ast.Mult: ("__mul__", "__rmul__", "__imul__"),
    ast.Div: ("__truediv__", "__rtruediv__", "__itruediv__"),
    ast.FloorDiv: ("__floordiv__", "__rfloordiv__", "__ifloordiv__"),
    ast.Mod: ("__mod__", "__rmod__", "__imod__"),
    ast.Pow: ("__pow__", "__rpow__", "__ipow__"),
    ast.BitAnd: ("__and__", "__rand__", "__iand__"),
    ast.BitOr: ("__or__", "__ror__", "__ior__"),
    ast.BitXor: ("__xor__", "__rxor__", "__ixor__"),
    ast.LShift: ("__lshift__", "__rlshift__", "__ilshift__"),
    ast.RShift: ("__rshift__", "__rrshift__", "__irshift__"),
    ast.MatMult: ("__matmul__", "__rmatmul__", "__imatmul__"),
}
COMPARE_DUNDERS = {
    ast.Lt: ("__lt__", "__gt__"), ast.LtE: ("__le__", "__ge__"),
    ast.Gt: ("__gt__", "__lt__"), ast.GtE: ("__ge__", "__le__"),
    ast.Eq: ("__eq__", "__eq__"), ast.NotEq: ("__ne__", "__ne__"),
}
# math shim: name -> (return type, C function or None for special-cased)
MATH_FUNCS = {
    "sqrt": ("float", "sqrt"), "sin": ("float", "sin"),
    "cos": ("float", "cos"), "tan": ("float", "tan"),
    "asin": ("float", "asin"), "acos": ("float", "acos"),
    "atan": ("float", "atan"), "exp": ("float", "exp"),
    "log": ("float", "log"), "log10": ("float", "log10"),
    "fabs": ("float", "fabs"), "floor": ("int", None),
    "ceil": ("int", None), "trunc": ("int", None),
    "pow": ("float", "pow"), "atan2": ("float", "atan2"),
    "isinf": ("bool", None), "isnan": ("bool", None),
}
MATH_CONSTS = {"pi": "M_PI", "e": "M_E", "tau": "(2.0 * M_PI)",
               "inf": "INFINITY", "nan": "NAN"}

# Standard-library shims. A shim module is not loaded from a file; calls
# and constants are recognised statically and lowered to C runtime
# helpers (see C_RUNTIME). Anything not listed here is a compile error.
SHIM_MODULES = {"math", "typing", "__future__", "asyncio", "dataclasses",
                "json", "os", "os.path", "time", "random", "uuid", "sys",
                "base64", "re", "hashlib", "warnings"}
SHIM_FUNCS = {
    "json": {"dumps", "loads"},
    "os": {"getenv", "getcwd", "listdir", "makedirs", "mkdir", "remove",
           "unlink", "rmdir", "rename", "replace", "chdir",
           "cpu_count", "readlink", "symlink", "access", "chmod",
           "utime", "getpid", "stat", "lstat"},
    "os.path": {"join", "basename", "dirname", "splitext", "split",
                "exists", "isfile", "isdir", "abspath", "expanduser",
                "normpath", "getsize", "getmtime", "getatime",
                "getctime", "islink", "isabs", "realpath", "relpath",
                "commonpath", "splitdrive", "expandvars"},
    "time": {"time", "monotonic", "perf_counter", "sleep", "time_ns",
             "monotonic_ns", "perf_counter_ns", "localtime", "gmtime",
             "strftime", "strptime", "mktime", "ctime", "asctime"},
    "random": {"seed", "random", "randint", "uniform", "choice",
               "randrange", "shuffle", "getrandbits"},
    "uuid": {"uuid4"},
    "sys": {"exit", "exc_info"},
    "base64": {"b64encode", "b64decode", "urlsafe_b64encode",
               "urlsafe_b64decode"},
    "re": {"compile", "search", "match", "fullmatch", "findall",
           "finditer", "sub", "subn", "split", "escape"},
    "hashlib": {"md5", "sha1", "sha224", "sha256", "sha384", "sha512",
                "new"},
    "warnings": {"warn", "filterwarnings", "simplefilter",
                 "catch_warnings"},
}
RE_FLAGS = {"IGNORECASE": 2, "I": 2, "MULTILINE": 8, "M": 8,
            "DOTALL": 16, "S": 16, "VERBOSE": 64, "X": 64,
            "ASCII": 256, "A": 256, "UNICODE": 32, "U": 32}
HASH_ALGOS = {"md5": 0, "sha1": 1, "sha224": 2, "sha256": 3,
              "sha384": 4, "sha512": 5}
# module -> attribute -> (pyaot type, C expression)
SHIM_CONSTS = {
    "os": {"sep": ("str", "PYAOT_SEP"), "name": ("str", "PYAOT_OS_NAME"),
           "linesep": ("str", r'"\n"'), "pathsep": ("str", '":"'),
           "curdir": ("str", '"."'), "pardir": ("str", '".."'),
           "F_OK": ("int", "0LL"), "R_OK": ("int", "4LL"),
           "W_OK": ("int", "2LL"), "X_OK": ("int", "1LL")},
    "os.path": {"sep": ("str", "PYAOT_SEP"),
                "curdir": ("str", '"."'), "pardir": ("str", '".."')},
    "re": {name: ("int", f"{value}LL") for name, value in RE_FLAGS.items()},
    "sys": {"platform": ("str", "PYAOT_PLATFORM"),
            "maxsize": ("int", "9223372036854775807LL"),
            "byteorder": ("str", "py_sys_byteorder()"),
            "argv": ("list:str", "py_sys_argv()"),
            "stdout": ("file", "stdout"),
            "stderr": ("file", "stderr"),
            "stdin": ("file", "stdin")},
}
SHIM_SUBMODULES = {"os": {"path": "os.path"}}


def resolve_shim_chain(func, module):
    """(shim module, attribute) for a call target like os.path.join,
    os.environ.get or environ.get (from os import environ), else None."""
    if not isinstance(func, ast.Attribute):
        return None
    obj = func.value
    if isinstance(obj, ast.Name):
        if obj.id in module.imports:
            mod = module.imports[obj.id]
            if mod in SHIM_MODULES:
                return mod, func.attr
        elif module.from_imports.get(obj.id) == ("os", "environ"):
            return "os.environ", func.attr
    elif isinstance(obj, ast.Attribute) and isinstance(obj.value, ast.Name) \
            and obj.value.id in module.imports:
        mod = module.imports[obj.value.id]
        if mod == "os" and obj.attr == "environ":
            return "os.environ", func.attr
        sub = SHIM_SUBMODULES.get(mod, {}).get(obj.attr)
        if sub:
            return sub, func.attr
    return None


def shim_attr_chain(node, module):
    """(shim module, attribute) for an attribute read like os.sep or
    os.path.sep, else None. os.environ reads return ("os", "environ")."""
    if not isinstance(node, ast.Attribute):
        return None
    obj = node.value
    if isinstance(obj, ast.Name) and obj.id in module.imports:
        mod = module.imports[obj.id]
        if mod in SHIM_MODULES:
            return mod, node.attr
    elif isinstance(obj, ast.Attribute) and isinstance(obj.value, ast.Name) \
            and obj.value.id in module.imports:
        mod = module.imports[obj.value.id]
        sub = SHIM_SUBMODULES.get(mod, {}).get(obj.attr)
        if sub:
            return sub, node.attr
    return None


def resolve_module_attr(node, module, modules):
    """(module name, attribute) for a dotted module attribute like
    urllib.parse.quote or html.parser.HTMLParser, where the longest
    dotted prefix is a loaded module; else None."""
    if not isinstance(node, ast.Attribute):
        return None
    parts = []
    cur = node
    while isinstance(cur, ast.Attribute):
        parts.append(cur.attr)
        cur = cur.value
    if not isinstance(cur, ast.Name) or cur.id not in module.imports:
        return None
    base = module.imports[cur.id]
    if base in SHIM_MODULES:
        return None
    parts.reverse()
    for k in range(len(parts) - 1, -1, -1):
        candidate = base + ("." + ".".join(parts[:k]) if k else "")
        if candidate in modules and len(parts) - k == 1:
            return candidate, parts[-1]
    return None


def is_environ_node(node, module):
    if isinstance(node, ast.Name):
        return module.from_imports.get(node.id) == ("os", "environ")
    return shim_attr_chain(node, module) == ("os", "environ")


def validate_re_pattern(pattern, node):
    """Validate a literal pattern with CPython's re (the compiler is
    Python) plus pyaot-subset restrictions; return (ngroups, names).
    Invalid/unsupported literal patterns are compile-time errors."""
    if "\\N{" in pattern:
        raise CompileError(
            "unsupported regex escape \\N{...} in pyaot re shim", node)
    # non-ASCII inside a character class would be byte-wise wrong
    in_class = False
    i = 0
    while i < len(pattern):
        ch = pattern[i]
        if ch == "\\":
            i += 2
            continue
        if ch == "[":
            in_class = True
        elif ch == "]":
            in_class = False
        elif in_class and ord(ch) > 127:
            raise CompileError(
                "unsupported non-ASCII character in regex character "
                "class in pyaot re shim (byte-oriented engine)", node)
        i += 1
    try:
        import warnings as _warnings
        with _warnings.catch_warnings():
            _warnings.simplefilter("ignore")
            compiled = re.compile(pattern)
    except re.error as e:
        raise CompileError(f"invalid regex pattern: {e}", node)
    return compiled.groups, dict(compiled.groupindex)


def json_dumps_options(node):
    """Validate json.dumps kwargs; return dict with indent (None/int/str),
    separators ((item, key) or None), ensure_ascii, sort_keys."""
    opts = {"indent": None, "separators": None,
            "ensure_ascii": True, "sort_keys": False}
    for kw in node.keywords:
        if kw.arg not in opts:
            raise CompileError(
                f"json.dumps() keyword {kw.arg!r} is not supported "
                "(indent, separators, ensure_ascii, sort_keys)", node)
        value = kw.value
        if kw.arg == "indent":
            if isinstance(value, ast.Constant) and value.value is None:
                opts["indent"] = None
            elif isinstance(value, ast.Constant) \
                    and isinstance(value.value, int) \
                    and not isinstance(value.value, bool):
                if value.value < 0:
                    raise CompileError(
                        "json.dumps() indent must be non-negative in pyaot",
                        value)
                opts["indent"] = value.value
            elif isinstance(value, ast.Constant) \
                    and isinstance(value.value, str):
                opts["indent"] = value.value
            else:
                raise CompileError(
                    "json.dumps() indent= must be an int, str, or None "
                    "literal in pyaot", value)
        elif kw.arg == "separators":
            if isinstance(value, (ast.Tuple, ast.List)) \
                    and len(value.elts) == 2 and all(
                        isinstance(e, ast.Constant)
                        and isinstance(e.value, str) for e in value.elts):
                opts["separators"] = (value.elts[0].value, value.elts[1].value)
            else:
                raise CompileError(
                    "json.dumps() separators= must be a tuple of two "
                    "string literals in pyaot", value)
        else:  # ensure_ascii / sort_keys
            if isinstance(value, ast.Constant) \
                    and isinstance(value.value, bool):
                opts[kw.arg] = value.value
            else:
                raise CompileError(
                    f"json.dumps() {kw.arg}= must be a True/False literal "
                    "in pyaot", value)
    return opts


def is_dict(t):
    return isinstance(t, str) and t.startswith("dict(")


def _split_top(body):
    parts, depth, cur = [], 0, ""
    for ch in body:
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        if ch == ";" and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    parts.append(cur)
    return parts


def dict_key_type(t):
    return _split_top(t[len("dict("):-1])[0] if is_dict(t) else "unknown"


def dict_value_type(t):
    if not is_dict(t):
        return "unknown"
    parts = _split_top(t[len("dict("):-1])
    return parts[1] if len(parts) > 1 else "unknown"


def make_dict(value_type, key_type="str"):
    return f"dict({key_type};{value_type})"


DICT_KEY_TYPES = {"int", "float", "bool", "str"}


def dict_key_kind(key_type):
    if key_type == "bytes":
        return 5  # content keys
    if is_class(key_type):
        return 4  # identity (pointer) keys
    return {"int": 0, "float": 1, "str": 2, "bool": 3}.get(key_type, 2)


def dict_key_field(key_type):
    if is_class(key_type) or key_type == "bytes":
        return "kp"
    return {"str": "key", "float": "kf"}.get(key_type, "ki")


def key_arg(code, key_type):
    return f"(void *)({code})" if is_class(key_type) \
        or key_type == "bytes" else code


def dict_suffix(value_type):
    return {"float": "f", "str": "s"}.get(
        value_type, "i" if value_type in ("int", "bool", "unknown")
        else "p")


def dict_key_suffix(key_type):
    if key_type == "bytes":
        return "b"
    if is_class(key_type):
        return "p"
    return {"int": "i", "bool": "i", "float": "f"}.get(key_type, "s")


def is_set(t):
    return isinstance(t, str) and t.startswith("set:")


def make_set(elem_type):
    return f"set:{elem_type}"


def set_elem_type(t):
    return t[len("set:"):] if is_set(t) else "unknown"


def is_tuple(t):
    return isinstance(t, str) and t.startswith("tuple(")


def make_tuple(elem_types):
    return "tuple(" + ";".join(elem_types) + ")"


def tuple_elem_types(t):
    if not is_tuple(t):
        return []
    body = t[len("tuple("):-1]
    if not body:
        return []
    parts, depth, cur = [], 0, ""
    for ch in body:
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        if ch == ";" and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    parts.append(cur)
    return parts


def is_list(t):
    return isinstance(t, str) and t.startswith("list:")


def list_elem_type(t):
    return t[len("list:"):] if is_list(t) else "unknown"


def make_list(elem_type):
    return f"list:{elem_type}"


def is_bytes_like(t):
    return t in ("bytes", "bytearray")


def is_class(t):
    return isinstance(t, str) and t.startswith("class:")


def class_key(t):
    return t[len("class:"):]


def c_type(t):
    if t in ("file", "file_bytes"):
        return "FILE *"
    if t == "environ":
        return "void *"  # os.environ pseudo-value; only .get/[]/in work
    if t == "re_pattern":
        return "PyRePattern *"
    if t == "re_match":
        return "PyReMatch *"
    if t == "hash":
        return "PyHash *"
    if t == "warnings_ctx":
        return "void *"
    if t == "typeobj":
        return "char *"
    if t == "none":
        return "void *"
    if t == "notimpl":
        return "long long"
    if t.startswith("iterator:"):
        return "PyIter *"
    if t in ("bytes", "bytearray"):
        return "PyBytes *"
    if is_list(t) or is_set(t) or is_tuple(t):
        return "List *"
    if is_dict(t):
        return "Dict *"
    if is_class(t):
        mod, name = class_key(t).rsplit(".", 1)
        return f"struct Class_{mod}_{name} *"
    return C_TYPE[t]


def c_zero(t):
    if t == "none":
        return "NULL"
    if is_dict(t) or is_class(t) or is_list(t) or is_set(t) or is_tuple(t) \
            or t in ("file", "file_bytes", "environ", "re_pattern",
                     "re_match", "hash",
                     "warnings_ctx", "str", "typeobj", "bytes",
                     "bytearray") or t.startswith("iterator:"):
        return "NULL"
    return C_ZERO[t]


def dict_kind(value_type):
    # 3 doubles as bool (stored in i) and pointer identity (stored
    # in p) for list-entry comparisons; dict-value equality uses
    # kind 4 for pointers, chosen at the call site.
    if value_type == "bytes":
        return 5  # content equality
    return {"int": 0, "float": 1, "str": 2, "bool": 3}.get(value_type, 3)


def list_suffix(elem_type):
    # "none" uses the string slot (NULL) so Optional[str] values in
    # tuples/lists read back as None rather than "".
    return {"float": "f", "str": "s", "none": "s"}.get(elem_type, "i" if elem_type in ("int", "bool", "unknown") else "p")


def list_field(elem_type):
    return {"float": "f", "str": "s", "none": "s"}.get(elem_type, "i" if elem_type in ("int", "bool", "unknown") else "p")


class CompileError(Exception):
    def __init__(self, message, node=None):
        self.message = message
        self.line = getattr(node, "lineno", None)
        super().__init__(self.__str__())

    def __str__(self):
        if self.line is not None:
            return f"line {self.line}: {self.message}"
        return self.message


def promote(a, b):
    """Common type of a and b, or None if incompatible/unknown."""
    if a == "unknown":
        return b
    if b == "unknown":
        return a
    if a == b:
        return a
    if a in NUMERIC and b in NUMERIC:
        if "float" in (a, b):
            return "float"
        return "int"  # bool + int -> int
    if a == "none":
        return b
    if b == "none":
        return a
    if a == "notimpl":
        return b
    if b == "notimpl":
        return a
    if is_list(a) and is_list(b):
        merged = promote(list_elem_type(a), list_elem_type(b))
        return make_list(merged) if merged is not None else None
    if is_set(a) and is_set(b):
        merged = promote(set_elem_type(a), set_elem_type(b))
        return make_set(merged) if merged is not None else None
    if is_tuple(a) and is_tuple(b):
        ea, eb = tuple_elem_types(a), tuple_elem_types(b)
        if len(ea) != len(eb):
            return None
        merged = []
        for x, y in zip(ea, eb):
            m = promote(x, y)
            if m is None:
                return None
            merged.append(m)
        return make_tuple(merged)
    if is_dict(a) and is_dict(b):
        ka, kb = dict_key_type(a), dict_key_type(b)
        if ka == "unknown":
            key = kb
        elif kb == "unknown" or ka == kb:
            key = ka
        elif {ka, kb} == {"int", "bool"}:
            key = "int"
        else:
            return None
        merged = promote(dict_value_type(a), dict_value_type(b))
        return make_dict(merged, key) if merged is not None else None
    return None


@dataclass
class Function:
    name: str
    node: ast.FunctionDef
    module: object = None                            # owning Module
    owner_class: str | None = None                   # class key for methods
    params: list = field(default_factory=list)       # list[str]
    param_types: dict = field(default_factory=dict)  # name -> type
    return_type: str = "unknown"
    locals: dict = field(default_factory=dict)       # name -> type
    declared_globals: set = field(default_factory=set)
    defaults: dict = field(default_factory=dict)     # param -> default expr node
    kwonly: list = field(default_factory=list)       # keyword-only param names
    vararg: str | None = None                        # *args name
    kwarg: str | None = None                         # **kwargs name
    is_static: bool = False
    is_property: bool = False
    is_classmethod: bool = False
    property_kind: str | None = None  # "setter" / "deleter"
    is_async: bool = False
    is_abstract: bool = False
    is_generator: bool = False
    lambdas: dict = field(default_factory=dict)  # local name -> Function
    c_name_override: str | None = None

    @property
    def all_params(self):
        out = list(self.params)
        if self.vararg:
            out.append(self.vararg)
        out.extend(self.kwonly)
        if self.kwarg:
            out.append(self.kwarg)
        return out

    @property
    def c_name(self):
        if self.c_name_override:
            return self.c_name_override
        if self.owner_class:
            mod, cls = self.owner_class.rsplit(".", 1)
            return f"fn_{mod}_{cls}_{self.name}"
        return f"fn_{self.module.prefix}_{self.name}"


@dataclass
class ClassInfo:
    key: str                    # "<module>.<Name>"
    module: object
    name: str
    node: ast.ClassDef
    base_keys: list = field(default_factory=list)    # direct base class keys
    mro: list = field(default_factory=list)          # C3 MRO keys, self first
    fields: dict = field(default_factory=dict)       # own instance fields
    class_vars: dict = field(default_factory=dict)   # name -> type
    methods: dict = field(default_factory=dict)      # name -> Function
    tid: int = 0
    is_exception: bool = False
    exc_base: str | None = None  # builtin exception base name
    is_dataclass: bool = False
    dataclass_defaults: dict = field(default_factory=dict)

    @property
    def struct_name(self):
        mod, name = self.key.rsplit(".", 1)
        return f"Class_{mod}_{name}"


@dataclass
class Module:
    name: str                   # "__main__" for the entry module
    path: str | None
    tree: ast.Module
    functions: dict = field(default_factory=dict)    # name -> Function
    classes: dict = field(default_factory=dict)      # name -> ClassInfo
    module_vars: dict = field(default_factory=dict)  # name -> type
    imports: dict = field(default_factory=dict)      # alias -> module name/"math"
    from_imports: dict = field(default_factory=dict) # alias -> (module, orig)
    package: str | None = None                       # containing package name
    pending_from_imports: list = field(default_factory=list)  # (stmt, mod_name)
    declared_names: set = field(default_factory=set)  # top-level names in tree
    function_imports: dict = field(default_factory=dict)  # bind -> fn name

    @property
    def prefix(self):
        return "main" if self.name == "__main__" else self.name.replace(".", "_")


@dataclass
class Scope:
    """A function scope, or a module scope (function=None)."""
    module: Module
    function: Function | None = None
    renames: dict = field(default_factory=dict)  # name -> (C code, type)

    @property
    def name(self):
        return self.function.name if self.function else "<module>"


C_RUNTIME = r"""
#define _POSIX_C_SOURCE 200809L
#define _XOPEN_SOURCE 700
#define _DEFAULT_SOURCE 1
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <math.h>
#include <setjmp.h>
#include <time.h>
#include <unistd.h>
#include <errno.h>
#include <limits.h>
#include <stdint.h>
#include <ctype.h>
#include <dirent.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <fcntl.h>
#if defined(__linux__)
#define PYAOT_PLATFORM "linux"
#elif defined(__APPLE__)
#define PYAOT_PLATFORM "darwin"
#elif defined(_WIN32)
#define PYAOT_PLATFORM "win32"
#else
#define PYAOT_PLATFORM "posix"
#endif
#if defined(_WIN32)
#define PYAOT_OS_NAME "nt"
#define PYAOT_SEP "\\"
#else
#define PYAOT_OS_NAME "posix"
#define PYAOT_SEP "/"
#endif
#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif
#ifndef M_E
#define M_E 2.71828182845904523536
#endif

#if defined(__GNUC__) || defined(__clang__)
#define PYAOT_UNUSED __attribute__((unused))
#else
#define PYAOT_UNUSED
#endif

static jmp_buf *py_handler = NULL;
static PYAOT_UNUSED int py_notimpl_flag = 0;
static const char *py_exc_msg = "";
static PYAOT_UNUSED void *py_exc_obj = NULL;
static PYAOT_UNUSED void py_die(const char *msg) {
    py_exc_msg = msg;
    py_exc_obj = NULL;
    if (py_handler) longjmp(*py_handler, 1);
    fprintf(stderr, "%s\n", msg);
    exit(1);
}
static PYAOT_UNUSED void py_die_obj(const char *msg, void *obj) {
    py_exc_msg = msg;
    py_exc_obj = obj;
    if (py_handler) longjmp(*py_handler, 1);
    fprintf(stderr, "%s\n", msg);
    exit(1);
}
static PYAOT_UNUSED const char *py_exc_str(void) {
    const char *colon = strstr(py_exc_msg, ": ");
    return colon ? colon + 2 : py_exc_msg;
}
static PYAOT_UNUSED int py_exc_matches(const char *name) {
    const char *msg = py_exc_msg;
    size_t n = strlen(name);
    if (strncmp(msg, name, n) == 0 && (msg[n] == ':' || msg[n] == '\0'))
        return 1;
    if (strcmp(name, "Exception") == 0 || strcmp(name, "BaseException") == 0)
        return 1;
    if (strcmp(name, "ArithmeticError") == 0)
        return py_exc_matches("ZeroDivisionError") || py_exc_matches("OverflowError");
    if (strcmp(name, "LookupError") == 0)
        return py_exc_matches("KeyError") || py_exc_matches("IndexError");
    if (strcmp(name, "OSError") == 0 || strcmp(name, "IOError") == 0)
        return py_exc_matches("FileNotFoundError") ||
               py_exc_matches("PermissionError") ||
               py_exc_matches("TimeoutError") ||
               py_exc_matches("ConnectionError") ||
               py_exc_matches("FileExistsError") ||
               py_exc_matches("IsADirectoryError") ||
               py_exc_matches("NotADirectoryError") ||
               py_exc_matches("BrokenPipeError") ||
               py_exc_matches("InterruptedError") ||
               py_exc_matches("ChildProcessError") ||
               py_exc_matches("BlockingIOError") ||
               py_exc_matches("ConnectionResetError") ||
               py_exc_matches("ConnectionAbortedError") ||
               py_exc_matches("ConnectionRefusedError");
    if (strcmp(name, "ValueError") == 0 || strcmp(name, "UnicodeError") == 0)
        return py_exc_matches("UnicodeDecodeError") ||
               py_exc_matches("UnicodeEncodeError");
    return 0;
}
static PYAOT_UNUSED long long py_floordiv_ll(long long a, long long b) {
    if (b == 0) py_die("ZeroDivisionError: integer division or modulo by zero");
    long long q = a / b;
    if ((a % b != 0) && ((a < 0) != (b < 0))) q--;
    return q;
}
static PYAOT_UNUSED long long py_mod_ll(long long a, long long b) {
    if (b == 0) py_die("ZeroDivisionError: integer division or modulo by zero");
    long long r = a % b;
    if (r != 0 && ((r < 0) != (b < 0))) r += b;
    return r;
}
static PYAOT_UNUSED double py_div_d(double a, double b) {
    if (b == 0.0) py_die("ZeroDivisionError: division by zero");
    return a / b;
}
static PYAOT_UNUSED double py_floordiv_d(double a, double b) {
    if (b == 0.0) py_die("ZeroDivisionError: float floor division by zero");
    return floor(a / b);
}
static PYAOT_UNUSED double py_mod_d(double a, double b) {
    if (b == 0.0) py_die("ZeroDivisionError: float modulo");
    double r = fmod(a, b);
    if (r != 0.0 && ((r < 0) != (b < 0))) r += b;
    return r;
}
static PYAOT_UNUSED long long py_pow_ll(long long a, long long b) {
    if (b < 0) py_die("ValueError: negative exponent for int ** int in pyaot; use float base");
    long long r = 1;
    while (b > 0) {
        if (b & 1) {
            if (__builtin_mul_overflow(r, a, &r))
                py_die("OverflowError: int overflow (pyaot ints are 64-bit)");
        }
        b >>= 1;
        if (b && __builtin_mul_overflow(a, a, &a))
            py_die("OverflowError: int overflow (pyaot ints are 64-bit)");
    }
    return r;
}
static PYAOT_UNUSED char *py_strdup(const char *s) {
    size_t n = strlen(s) + 1;
    char *p = (char *)malloc(n);
    if (!p) py_die("MemoryError");
    memcpy(p, s, n);
    return p;
}
static PYAOT_UNUSED long long py_str_len(const char *s) {
    if (!s) py_die("TypeError: object of type 'NoneType' has no len()");
    return (long long)strlen(s);
}
static PYAOT_UNUSED int py_str_truthy(const char *s) {
    return s && s[0] != '\0';
}
static PYAOT_UNUSED char *py_str_or_none(char *s) {
    return s ? s : (char *)"None";
}
static PYAOT_UNUSED int py_str_eq_nullable(const char *a, const char *b) {
    if (!a || !b) return a == b;
    return strcmp(a, b) == 0;
}
static PYAOT_UNUSED int py_str_cmp_nullable(const char *a, const char *b) {
    if (!a || !b)
        py_die("TypeError: '<' not supported between instances of "
               "'NoneType' and 'str'");
    return strcmp(a, b);
}
static PYAOT_UNUSED char *py_str_concat(const char *a, const char *b) {
    if (!a || !b)
        py_die("TypeError: can only concatenate str (not \"NoneType\") to str");
    size_t na = strlen(a), nb = strlen(b);
    char *p = (char *)malloc(na + nb + 1);
    if (!p) py_die("MemoryError");
    memcpy(p, a, na); memcpy(p + na, b, nb + 1);
    return p;
}
static PYAOT_UNUSED char *py_str_repeat(const char *s, long long n) {
    if (n <= 0) return py_strdup("");
    size_t len = strlen(s);
    char *p = (char *)malloc(len * (size_t)n + 1);
    if (!p) py_die("MemoryError");
    for (long long i = 0; i < n; i++) memcpy(p + i * len, s, len);
    p[len * (size_t)n] = '\0';
    return p;
}
static PYAOT_UNUSED char *py_str_index(const char *s, long long i) {
    long long n = (long long)strlen(s);
    if (i < 0) i += n;
    if (i < 0 || i >= n) py_die("IndexError: string index out of range");
    char *p = (char *)malloc(2);
    if (!p) py_die("MemoryError");
    p[0] = s[i]; p[1] = '\0';
    return p;
}
static PYAOT_UNUSED char *py_int_to_str(long long v) {
    char buf[32];
    snprintf(buf, sizeof buf, "%lld", v);
    return py_strdup(buf);
}
/* Python float repr: shortest decimal that round-trips, rendered in
   fixed notation for 1e-4 <= |v| < 1e16 and exponent notation outside
   that range, like CPython. */
static PYAOT_UNUSED char *py_float_to_str(double v) {
    char buf[64], digits[24], out[96];
    if (isnan(v)) return py_strdup("nan");
    if (isinf(v)) return py_strdup(v < 0 ? "-inf" : "inf");
    if (v == 0.0) return py_strdup(signbit(v) ? "-0.0" : "0.0");
    int prec;
    for (prec = 1; prec <= 17; prec++) {
        snprintf(buf, sizeof buf, "%.*e", prec - 1, v);
        if (strtod(buf, NULL) == v) break;
    }
    /* buf is like -d.ddddde+XX ; extract sign, digits, exponent. */
    const char *p = buf;
    int neg = 0;
    if (*p == '-') { neg = 1; p++; }
    int nd = 0;
    digits[nd++] = *p++;              /* leading digit */
    if (*p == '.') {
        p++;
        while (*p && *p != 'e' && *p != 'E') digits[nd++] = *p++;
    }
    while (nd > 1 && digits[nd - 1] == '0') nd--;   /* strip trailing zeros */
    digits[nd] = '\0';
    int exp10 = atoi(p + 1);          /* value = d.ddd * 10^exp10 */
    char *o = out;
    if (neg) *o++ = '-';
    if (exp10 < -4 || exp10 >= 16) {
        *o++ = digits[0];
        if (nd > 1) {
            *o++ = '.';
            memcpy(o, digits + 1, (size_t)(nd - 1)); o += nd - 1;
        }
        o += sprintf(o, "e%+03d", exp10);
    } else if (exp10 >= nd - 1) {
        memcpy(o, digits, (size_t)nd); o += nd;
        for (int i = 0; i < exp10 - (nd - 1); i++) *o++ = '0';
        memcpy(o, ".0", 2); o += 2;
    } else if (exp10 >= 0) {
        memcpy(o, digits, (size_t)(exp10 + 1)); o += exp10 + 1;
        *o++ = '.';
        memcpy(o, digits + exp10 + 1, (size_t)(nd - exp10 - 1));
        o += nd - exp10 - 1;
    } else {
        memcpy(o, "0.", 2); o += 2;
        for (int i = 0; i < -exp10 - 1; i++) *o++ = '0';
        memcpy(o, digits, (size_t)nd); o += nd;
    }
    *o = '\0';
    return py_strdup(out);
}
typedef struct {
    long long i;
    double f;
    char *s;
    void *p;
} ListEntry;
typedef struct {
    ListEntry *data;
    long long len;
    long long cap;
} List;
static PYAOT_UNUSED List *py_list_new(void) {
    List *l = (List *)malloc(sizeof(List));
    if (!l) py_die("MemoryError");
    l->data = NULL; l->len = 0; l->cap = 0;
    return l;
}
static PYAOT_UNUSED ListEntry *py_list_slot(List *l) {
    if (l->len == l->cap) {
        l->cap = l->cap ? l->cap * 2 : 8;
        l->data = (ListEntry *)realloc(l->data, sizeof(ListEntry) * (size_t)l->cap);
        if (!l->data) py_die("MemoryError");
    }
    ListEntry *e = &l->data[l->len++];
    e->i = 0; e->f = 0.0; e->s = (char *)""; e->p = NULL;
    return e;
}
static PYAOT_UNUSED void py_list_append_i(List *l, long long v) { py_list_slot(l)->i = v; }
static PYAOT_UNUSED void py_list_append_f(List *l, double v) { py_list_slot(l)->f = v; }
static PYAOT_UNUSED void py_list_append_s(List *l, char *v) { py_list_slot(l)->s = v; }
/* sys.exc_info() subset: (type name, message, "") as strings;
   ("None", "None", "") when no exception is active. CPython
   returns (type, value, traceback) objects -- documented deviation. */
static PYAOT_UNUSED List *py_exc_info(void) {
    List *out = py_list_new();
    if (!py_exc_msg[0]) {
        py_list_append_s(out, py_strdup("None"));
        py_list_append_s(out, py_strdup("None"));
        py_list_append_s(out, py_strdup(""));
        return out;
    }
    const char *colon = strstr(py_exc_msg, ": ");
    if (colon) {
        char *type = (char *)malloc((size_t)(colon - py_exc_msg) + 1);
        if (!type) py_die("MemoryError");
        memcpy(type, py_exc_msg, (size_t)(colon - py_exc_msg));
        type[colon - py_exc_msg] = '\0';
        py_list_append_s(out, type);
        py_list_append_s(out, py_strdup(colon + 2));
    } else {
        py_list_append_s(out, py_strdup(py_exc_msg));
        py_list_append_s(out, py_strdup(""));
    }
    py_list_append_s(out, py_strdup(""));
    return out;
}
static PYAOT_UNUSED void py_list_append_p(List *l, void *v) { py_list_slot(l)->p = v; }
static PYAOT_UNUSED long long py_list_index(List *l, long long i, const char *what) {
    if (i < 0) i += l->len;
    if (i < 0 || i >= l->len) py_die(what);
    return i;
}
static PYAOT_UNUSED long long py_list_get_i(List *l, long long i) {
    return l->data[py_list_index(l, i, "IndexError: list index out of range")].i;
}
static PYAOT_UNUSED double py_list_get_f(List *l, long long i) {
    return l->data[py_list_index(l, i, "IndexError: list index out of range")].f;
}
static PYAOT_UNUSED char *py_list_get_s(List *l, long long i) {
    return l->data[py_list_index(l, i, "IndexError: list index out of range")].s;
}
static PYAOT_UNUSED void *py_list_get_p(List *l, long long i) {
    return l->data[py_list_index(l, i, "IndexError: list index out of range")].p;
}
static PYAOT_UNUSED void py_list_set_i(List *l, long long i, long long v) {
    l->data[py_list_index(l, i, "IndexError: list assignment index out of range")].i = v;
}
static PYAOT_UNUSED void py_list_set_f(List *l, long long i, double v) {
    l->data[py_list_index(l, i, "IndexError: list assignment index out of range")].f = v;
}
static PYAOT_UNUSED void py_list_set_s(List *l, long long i, char *v) {
    l->data[py_list_index(l, i, "IndexError: list assignment index out of range")].s = v;
}
static PYAOT_UNUSED void py_list_set_p(List *l, long long i, void *v) {
    l->data[py_list_index(l, i, "IndexError: list assignment index out of range")].p = v;
}
static PYAOT_UNUSED int py_list_contains_i(List *l, long long v) {
    for (long long i = 0; i < l->len; i++) if (l->data[i].i == v) return 1;
    return 0;
}
static PYAOT_UNUSED int py_list_contains_f(List *l, double v) {
    for (long long i = 0; i < l->len; i++) if (l->data[i].f == v) return 1;
    return 0;
}
static PYAOT_UNUSED int py_list_contains_s(List *l, const char *v) {
    for (long long i = 0; i < l->len; i++)
        if (py_str_eq_nullable(l->data[i].s, v)) return 1;
    return 0;
}
static PYAOT_UNUSED int py_list_contains_p(List *l, void *v) {
    for (long long i = 0; i < l->len; i++) if (l->data[i].p == v) return 1;
    return 0;
}
static PYAOT_UNUSED List *py_list_concat(List *a, List *b) {
    List *r = py_list_new();
    for (long long i = 0; i < a->len; i++) *py_list_slot(r) = a->data[i];
    for (long long i = 0; i < b->len; i++) *py_list_slot(r) = b->data[i];
    return r;
}
static PYAOT_UNUSED void py_list_extend(List *a, List *b) {
    for (long long i = 0; i < b->len; i++) *py_list_slot(a) = b->data[i];
}
static PYAOT_UNUSED List *py_list_repeat(List *a, long long n) {
    List *r = py_list_new();
    for (long long i = 0; i < n; i++) py_list_extend(r, a);
    return r;
}
static PYAOT_UNUSED List *py_list_copy(List *a) {
    List *r = py_list_new();
    py_list_extend(r, a);
    return r;
}
typedef struct {
    List *list;
    long long idx;
} PyIter;
static PYAOT_UNUSED long long py_hash_int(long long v) {
    if (v == -1) return -2;
    return v;
}
static PYAOT_UNUSED long long py_hash_float(double v) {
    if (v == (double)(long long)v && v < 9.0e18 && v > -9.0e18)
        return py_hash_int((long long)v);
    unsigned long long bits;
    memcpy(&bits, &v, sizeof(bits));
    long long h = (long long)(bits ^ (bits >> 32));
    return h == -1 ? -2 : h;
}
static PYAOT_UNUSED long long py_hash_str(const char *s) {
    /* FNV-1a; differs from CPython's salted hash (documented). */
    unsigned long long h = 1469598103934665603ULL;
    for (const unsigned char *p = (const unsigned char *)s; *p; p++) {
        h ^= *p;
        h *= 1099511628211ULL;
    }
    long long r = (long long)h;
    return r == -1 ? -2 : r;
}
static PYAOT_UNUSED long long py_hash_ptr(void *p) {
    long long h = (long long)((uintptr_t)p >> 4);
    return h == -1 ? -2 : h;
}
static PYAOT_UNUSED PyIter *py_iter_new(List *l) {
    PyIter *it = (PyIter *)malloc(sizeof(PyIter));
    if (!it) py_die("MemoryError");
    it->list = l; it->idx = 0;
    return it;
}
static PYAOT_UNUSED ListEntry *py_iter_next_entry(PyIter *it) {
    if (it->idx >= it->list->len) py_die("StopIteration");
    return &it->list->data[it->idx++];
}
static PYAOT_UNUSED List *py_list_slice(List *l, long long start, long long stop,
                                        long long step, int has_start, int has_stop) {
    List *out = py_list_new();
    long long n = l->len;
    if (step == 0) py_die("ValueError: slice step cannot be zero");
    long long lo = step > 0 ? 0 : -1;
    long long hi = step > 0 ? n : n - 1;
    long long a = has_start ? start : (step > 0 ? 0 : n - 1);
    long long b = has_stop ? stop : (step > 0 ? n : -1);
    if (a < 0) a += n;
    if (b < 0 && has_stop) b += n;
    if (a < lo) a = lo;
    if (a > hi) a = hi;
    if (b < lo) b = lo;
    if (b > hi) b = hi;
    if (step > 0) {
        for (long long i = a; i < b; i += step) *py_list_slot(out) = l->data[i];
    } else {
        for (long long i = a; i > b; i += step) *py_list_slot(out) = l->data[i];
    }
    return out;
}
static PYAOT_UNUSED void py_slice_normalize(long long n, long long *a,
                                            long long *b, long long step,
                                            int has_start, int has_stop) {
    if (step == 0) py_die("ValueError: slice step cannot be zero");
    long long lo = step > 0 ? 0 : -1;
    long long hi = step > 0 ? n : n - 1;
    long long x = has_start ? *a : (step > 0 ? 0 : n - 1);
    long long y = has_stop ? *b : (step > 0 ? n : -1);
    if (x < 0) x += n;
    if (y < 0 && has_stop) y += n;
    if (x < lo) x = lo;
    if (x > hi) x = hi;
    if (y < lo) y = lo;
    if (y > hi) y = hi;
    *a = x;
    *b = y;
}
static PYAOT_UNUSED void py_list_slice_assign(List *l, long long start,
                                              long long stop, long long step,
                                              int has_start, int has_stop,
                                              List *values) {
    long long a = start, b = stop;
    py_slice_normalize(l->len, &a, &b, step, has_start, has_stop);
    if (step == 1) {
        if (b < a) b = a;
        List *out = py_list_new();
        for (long long i = 0; i < a; i++) *py_list_slot(out) = l->data[i];
        for (long long i = 0; i < values->len; i++)
            *py_list_slot(out) = values->data[i];
        for (long long i = b; i < l->len; i++)
            *py_list_slot(out) = l->data[i];
        *l = *out;
        return;
    }
    long long count = 0;
    if (step > 0) { for (long long i = a; i < b; i += step) count++; }
    else { for (long long i = a; i > b; i += step) count++; }
    if (count != values->len)
        py_die("ValueError: attempt to assign sequence of size "
               "different from slice size");
    long long j = 0;
    if (step > 0) {
        for (long long i = a; i < b; i += step) l->data[i] = values->data[j++];
    } else {
        for (long long i = a; i > b; i += step) l->data[i] = values->data[j++];
    }
}
static PYAOT_UNUSED void py_list_del_slice(List *l, long long start,
                                           long long stop, long long step,
                                           int has_start, int has_stop) {
    long long a = start, b = stop;
    py_slice_normalize(l->len, &a, &b, step, has_start, has_stop);
    List *out = py_list_new();
    for (long long i = 0; i < l->len; i++) {
        int drop = 0;
        if (step > 0) drop = i >= a && i < b && (i - a) % step == 0;
        else drop = i <= a && i > b && (a - i) % (-step) == 0;
        if (!drop) *py_list_slot(out) = l->data[i];
    }
    *l = *out;
}
static PYAOT_UNUSED char *py_str_slice(const char *s, long long start, long long stop,
                                       long long step, int has_start, int has_stop) {
    long long n = (long long)strlen(s);
    if (step == 0) py_die("ValueError: slice step cannot be zero");
    long long lo = step > 0 ? 0 : -1;
    long long hi = step > 0 ? n : n - 1;
    long long a = has_start ? start : (step > 0 ? 0 : n - 1);
    long long b = has_stop ? stop : (step > 0 ? n : -1);
    if (a < 0) a += n;
    if (b < 0 && has_stop) b += n;
    if (a < lo) a = lo;
    if (a > hi) a = hi;
    if (b < lo) b = lo;
    if (b > hi) b = hi;
    char *out = (char *)malloc((size_t)n + 1);
    if (!out) py_die("MemoryError");
    long long j = 0;
    if (step > 0) {
        for (long long i = a; i < b; i += step) out[j++] = s[i];
    } else {
        for (long long i = a; i > b; i += step) out[j++] = s[i];
    }
    out[j] = '\0';
    return out;
}
static PYAOT_UNUSED void py_list_remove_at(List *l, long long idx) {
    idx = py_list_index(l, idx, "IndexError: pop index out of range");
    for (long long i = idx; i + 1 < l->len; i++) l->data[i] = l->data[i + 1];
    l->len--;
}
typedef struct PyBytes PyBytes;
static PYAOT_UNUSED int py_bytes_eq(PyBytes *a, PyBytes *b);
static PYAOT_UNUSED int py_entry_eq_kind(ListEntry *a, int kind, long long i,
                                         double f, const char *s, void *p) {
    if (kind == 0) return a->i == i;
    if (kind == 1) return a->f == f;
    if (kind == 2) return strcmp(a->s, s) == 0;
    if (kind == 5) return py_bytes_eq((PyBytes *)a->p, (PyBytes *)p);
    return a->p == p;
}
static PYAOT_UNUSED int py_list_contains_kind(List *l, int kind, long long i,
                                              double f, const char *s, void *p) {
    for (long long j = 0; j < l->len; j++)
        if (py_entry_eq_kind(&l->data[j], kind, i, f, s, p)) return 1;
    return 0;
}
static PYAOT_UNUSED long long py_list_index_kind(List *l, int kind, long long i,
                                                 double f, const char *s, void *p) {
    for (long long j = 0; j < l->len; j++)
        if (py_entry_eq_kind(&l->data[j], kind, i, f, s, p)) return j;
    py_die("ValueError: value is not in list");
    return -1;
}
static PYAOT_UNUSED long long py_list_count_kind(List *l, int kind, long long i,
                                                 double f, const char *s, void *p) {
    long long n = 0;
    for (long long j = 0; j < l->len; j++)
        if (py_entry_eq_kind(&l->data[j], kind, i, f, s, p)) n++;
    return n;
}
static PYAOT_UNUSED void py_list_add_unique(List *l, int kind, long long i,
                                            double f, const char *s, void *p) {
    if (py_list_contains_kind(l, kind, i, f, s, p)) return;
    ListEntry *e = py_list_slot(l);
    e->i = i; e->f = f; e->s = (char *)s; e->p = p;
}
static PYAOT_UNUSED int py_list_eq_kind(List *a, List *b, int kind) {
    if (a->len != b->len) return 0;
    for (long long j = 0; j < a->len; j++) {
        if (!py_entry_eq_kind(&a->data[j], kind, b->data[j].i, b->data[j].f,
                              b->data[j].s, b->data[j].p)) return 0;
    }
    return 1;
}
static PYAOT_UNUSED int py_set_eq_kind(List *a, List *b, int kind) {
    if (a->len != b->len) return 0;
    for (long long j = 0; j < a->len; j++) {
        if (!py_list_contains_kind(b, kind, a->data[j].i, a->data[j].f,
                                   a->data[j].s, a->data[j].p)) return 0;
    }
    return 1;
}
static PYAOT_UNUSED List *py_set_union(List *a, List *b, int kind) {
    List *out = py_list_copy(a);
    for (long long j = 0; j < b->len; j++)
        py_list_add_unique(out, kind, b->data[j].i, b->data[j].f,
                           b->data[j].s, b->data[j].p);
    return out;
}
static PYAOT_UNUSED List *py_set_intersection(List *a, List *b, int kind) {
    List *out = py_list_new();
    for (long long j = 0; j < a->len; j++) {
        if (py_list_contains_kind(b, kind, a->data[j].i, a->data[j].f,
                                  a->data[j].s, a->data[j].p))
            *py_list_slot(out) = a->data[j];
    }
    return out;
}
static PYAOT_UNUSED List *py_set_difference(List *a, List *b, int kind) {
    List *out = py_list_new();
    for (long long j = 0; j < a->len; j++) {
        if (!py_list_contains_kind(b, kind, a->data[j].i, a->data[j].f,
                                   a->data[j].s, a->data[j].p))
            *py_list_slot(out) = a->data[j];
    }
    return out;
}
static PYAOT_UNUSED void py_list_sort_kind(List *l, int kind, int reverse) {
    for (long long i = 1; i < l->len; i++) {
        ListEntry e = l->data[i];
        long long j = i - 1;
        while (j >= 0) {
            int cmp;
            if (kind == 0) cmp = (l->data[j].i > e.i) - (l->data[j].i < e.i);
            else if (kind == 1) cmp = (l->data[j].f > e.f) - (l->data[j].f < e.f);
            else cmp = strcmp(l->data[j].s, e.s);
            if (reverse) cmp = -cmp;
            if (cmp <= 0) break;
            l->data[j + 1] = l->data[j];
            j--;
        }
        l->data[j + 1] = e;
    }
}
static PYAOT_UNUSED void py_list_reverse(List *l) {
    for (long long i = 0, j = l->len - 1; i < j; i++, j--) {
        ListEntry e = l->data[i]; l->data[i] = l->data[j]; l->data[j] = e;
    }
}
static PYAOT_UNUSED void py_list_insert_entry(List *l, long long idx) {
    if (idx < 0) idx += l->len;
    if (idx < 0) idx = 0;
    if (idx > l->len) idx = l->len;
    (void)py_list_slot(l);
    for (long long i = l->len - 1; i > idx; i--) l->data[i] = l->data[i - 1];
    l->data[idx].i = 0; l->data[idx].f = 0.0;
    l->data[idx].s = (char *)""; l->data[idx].p = NULL;
}
/* ---- bytes / bytearray ---- */
struct PyBytes {
    long long len;
    long long cap;
    unsigned char *data;
    int mutable_;
};
static PYAOT_UNUSED PyBytes *py_bytes_alloc(long long len, int mutable_) {
    PyBytes *b = (PyBytes *)malloc(sizeof(PyBytes));
    if (!b) py_die("MemoryError");
    b->len = len;
    b->cap = len > 0 ? len : 1;
    b->data = (unsigned char *)malloc((size_t)b->cap);
    if (!b->data) py_die("MemoryError");
    b->mutable_ = mutable_;
    return b;
}
static PYAOT_UNUSED PyBytes *py_bytes_new(const unsigned char *data,
                                          long long len, int mutable_) {
    PyBytes *b = py_bytes_alloc(len, mutable_);
    if (len > 0) memcpy(b->data, data, (size_t)len);
    return b;
}
static PYAOT_UNUSED PyBytes *py_bytes_from_cstr(const char *s, int mutable_) {
    return py_bytes_new((const unsigned char *)s,
                        (long long)strlen(s), mutable_);
}
static PYAOT_UNUSED PyBytes *py_bytes_zeros(long long len, int mutable_) {
    if (len < 0) py_die("ValueError: negative count");
    PyBytes *b = py_bytes_alloc(len, mutable_);
    memset(b->data, 0, (size_t)len);
    return b;
}
static PYAOT_UNUSED PyBytes *py_bytes_copy(PyBytes *b, int mutable_) {
    return py_bytes_new(b->data, b->len, mutable_);
}
static PYAOT_UNUSED void py_bytes_reserve(PyBytes *b, long long need) {
    if (need > b->cap) {
        while (b->cap < need) b->cap *= 2;
        b->data = (unsigned char *)realloc(b->data, (size_t)b->cap);
        if (!b->data) py_die("MemoryError");
    }
}
static PYAOT_UNUSED PyBytes *py_bytes_concat(PyBytes *a, PyBytes *b,
                                             int mutable_) {
    PyBytes *r = py_bytes_alloc(a->len + b->len, mutable_);
    memcpy(r->data, a->data, (size_t)a->len);
    memcpy(r->data + a->len, b->data, (size_t)b->len);
    return r;
}
static PYAOT_UNUSED void py_bytes_extend_inplace(PyBytes *a, PyBytes *b) {
    py_bytes_reserve(a, a->len + b->len);
    memcpy(a->data + a->len, b->data, (size_t)b->len);
    a->len += b->len;
}
static PYAOT_UNUSED PyBytes *py_bytes_repeat(PyBytes *a, long long n,
                                             int mutable_) {
    if (n <= 0) return py_bytes_alloc(0, mutable_);
    PyBytes *r = py_bytes_alloc(a->len * n, mutable_);
    for (long long i = 0; i < n; i++)
        memcpy(r->data + i * a->len, a->data, (size_t)a->len);
    return r;
}
static PYAOT_UNUSED long long py_bytes_index(PyBytes *b, long long i) {
    if (i < 0) i += b->len;
    if (i < 0 || i >= b->len) py_die("IndexError: index out of range");
    return b->data[i];
}
static PYAOT_UNUSED void py_bytes_set(PyBytes *b, long long i, long long v) {
    if (i < 0) i += b->len;
    if (i < 0 || i >= b->len)
        py_die("IndexError: bytearray index out of range");
    if (v < 0 || v > 255)
        py_die("ValueError: byte must be in range(0, 256)");
    b->data[i] = (unsigned char)v;
}
static PYAOT_UNUSED PyBytes *py_bytes_slice(PyBytes *b, long long start,
                                            long long stop, long long step,
                                            int has_start, int has_stop,
                                            int mutable_) {
    if (step == 0) py_die("ValueError: slice step cannot be zero");
    long long n = b->len;
    long long lo = step > 0 ? 0 : -1;
    long long hi = step > 0 ? n : n - 1;
    long long a = has_start ? start : (step > 0 ? 0 : n - 1);
    long long z = has_stop ? stop : (step > 0 ? n : -1);
    if (a < 0) a += n;
    if (z < 0 && has_stop) z += n;
    if (a < lo) a = lo;
    if (a > hi) a = hi;
    if (z < lo) z = lo;
    if (z > hi) z = hi;
    long long count = 0;
    if (step > 0) { if (a < z) count = (z - a + step - 1) / step; }
    else { if (z < a) count = (a - z - step - 1) / (-step); }
    PyBytes *r = py_bytes_alloc(count, mutable_);
    long long j = 0;
    if (step > 0) {
        for (long long i = a; i < z; i += step) r->data[j++] = b->data[i];
    } else {
        for (long long i = a; i > z; i += step) r->data[j++] = b->data[i];
    }
    return r;
}
static PYAOT_UNUSED int py_bytes_eq(PyBytes *a, PyBytes *b) {
    return a->len == b->len &&
           (a->len == 0 || memcmp(a->data, b->data, (size_t)a->len) == 0);
}
static PYAOT_UNUSED long long py_bytes_cmp(PyBytes *a, PyBytes *b) {
    long long n = a->len < b->len ? a->len : b->len;
    int c = n ? memcmp(a->data, b->data, (size_t)n) : 0;
    if (c != 0) return c < 0 ? -1 : 1;
    if (a->len == b->len) return 0;
    return a->len < b->len ? -1 : 1;
}
static PYAOT_UNUSED long long py_bytes_find_from(PyBytes *b, PyBytes *sub,
                                                 long long start,
                                                 long long end) {
    long long n = b->len;
    if (start < 0) start += n;
    if (start < 0) start = 0;
    if (end < 0) end += n;
    if (end > n) end = n;
    if (sub->len == 0) return start <= end ? start : -1;
    for (long long i = start; i + sub->len <= end; i++)
        if (memcmp(b->data + i, sub->data, (size_t)sub->len) == 0)
            return i;
    return -1;
}
static PYAOT_UNUSED long long py_bytes_rfind_from(PyBytes *b, PyBytes *sub,
                                                  long long start,
                                                  long long end) {
    long long n = b->len;
    if (start < 0) start += n;
    if (start < 0) start = 0;
    if (end < 0) end += n;
    if (end > n) end = n;
    if (sub->len == 0) return end >= start ? end : -1;
    for (long long i = end - sub->len; i >= start; i--)
        if (memcmp(b->data + i, sub->data, (size_t)sub->len) == 0)
            return i;
    return -1;
}
static PYAOT_UNUSED char *py_bytes_repr(PyBytes *b) {
    /* CPython repr: b'...' or bytearray(b'...'), quote chosen to
       minimise escapes, \t \n \r, printable ASCII as-is. */
    int has_single = 0, has_double = 0;
    for (long long i = 0; i < b->len; i++) {
        if (b->data[i] == '\'') has_single = 1;
        if (b->data[i] == '"') has_double = 1;
    }
    char quote = (has_single && !has_double) ? '"' : '\'';
    size_t cap = (size_t)b->len * 4 + 16;
    char *out = (char *)malloc(cap);
    if (!out) py_die("MemoryError");
    size_t n = 0;
    if (b->mutable_) n += (size_t)sprintf(out + n, "bytearray(");
    out[n++] = 'b';
    out[n++] = quote;
    for (long long i = 0; i < b->len; i++) {
        unsigned char c = b->data[i];
        if (c == (unsigned char)quote || c == '\\') {
            out[n++] = '\\'; out[n++] = (char)c;
        } else if (c == '\t') { out[n++] = '\\'; out[n++] = 't'; }
        else if (c == '\n') { out[n++] = '\\'; out[n++] = 'n'; }
        else if (c == '\r') { out[n++] = '\\'; out[n++] = 'r'; }
        else if (c >= 32 && c < 127) out[n++] = (char)c;
        else n += (size_t)sprintf(out + n, "\\x%02x", c);
    }
    out[n++] = quote;
    if (b->mutable_) out[n++] = ')';
    out[n] = '\0';
    return out;
}
static PYAOT_UNUSED int py_utf8_valid(const unsigned char *s, long long n,
                                      long long *bad_pos) {
    long long i = 0;
    while (i < n) {
        unsigned char c = s[i];
        if (c < 0x80) { i++; continue; }
        int cont;
        unsigned long cp, min_cp;
        if ((c & 0xE0) == 0xC0) { cont = 1; cp = c & 0x1F; min_cp = 0x80; }
        else if ((c & 0xF0) == 0xE0) { cont = 2; cp = c & 0x0F; min_cp = 0x800; }
        else if ((c & 0xF8) == 0xF0) { cont = 3; cp = c & 0x07; min_cp = 0x10000; }
        else { *bad_pos = i; return 0; }
        if (i + cont >= n) { *bad_pos = i; return 0; }
        for (int k = 1; k <= cont; k++) {
            unsigned char cc = s[i + k];
            if ((cc & 0xC0) != 0x80) { *bad_pos = i; return 0; }
            cp = (cp << 6) | (cc & 0x3F);
        }
        if (cp < min_cp || cp > 0x10FFFF ||
            (cp >= 0xD800 && cp <= 0xDFFF)) { *bad_pos = i; return 0; }
        i += cont + 1;
    }
    return 1;
}
static PYAOT_UNUSED char *py_bytes_decode_utf8(PyBytes *b, const char *errors) {
    long long bad = -1;
    if (py_utf8_valid(b->data, b->len, &bad)) {
        char *out = (char *)malloc((size_t)b->len + 1);
        if (!out) py_die("MemoryError");
        memcpy(out, b->data, (size_t)b->len);
        out[b->len] = '\0';
        return out;
    }
    if (errors && strcmp(errors, "ignore") == 0) {
        char *out = (char *)malloc((size_t)b->len + 1);
        if (!out) py_die("MemoryError");
        long long o = 0, i = 0;
        while (i < b->len) {
            long long bad2 = -1;
            if (py_utf8_valid(b->data + i, b->len - i, &bad2)) {
                memcpy(out + o, b->data + i, (size_t)(b->len - i));
                o += b->len - i;
                break;
            }
            memcpy(out + o, b->data + i, (size_t)bad2);
            o += bad2;
            i += bad2 + 1;
        }
        out[o] = '\0';
        return out;
    }
    if (errors && strcmp(errors, "replace") == 0) {
        /* U+FFFD per invalid byte (CPython groups some sequences;
           documented difference). */
        char *out = (char *)malloc((size_t)b->len * 3 + 1);
        if (!out) py_die("MemoryError");
        long long o = 0, i = 0;
        while (i < b->len) {
            long long bad2 = -1;
            if (py_utf8_valid(b->data + i, b->len - i, &bad2)) {
                memcpy(out + o, b->data + i, (size_t)(b->len - i));
                o += b->len - i;
                break;
            }
            memcpy(out + o, b->data + i, (size_t)bad2);
            o += bad2;
            memcpy(out + o, "\xef\xbf\xbd", 3);
            o += 3;
            i += bad2 + 1;
        }
        out[o] = '\0';
        return out;
    }
    char msg[160];
    snprintf(msg, sizeof msg,
             "UnicodeDecodeError: 'utf-8' codec can't decode byte "
             "0x%02x in position %lld: invalid start byte",
             b->data[bad], bad);
    py_die(msg);
    return NULL;
}
static PYAOT_UNUSED PyBytes *py_str_encode_utf8(const char *s) {
    /* pyaot str holds UTF-8 bytes already. */
    return py_bytes_from_cstr(s, 0);
}
static PYAOT_UNUSED char *py_bytes_hex(PyBytes *b) {
    static const char *hex = "0123456789abcdef";
    char *out = (char *)malloc((size_t)b->len * 2 + 1);
    if (!out) py_die("MemoryError");
    for (long long i = 0; i < b->len; i++) {
        out[2 * i] = hex[b->data[i] >> 4];
        out[2 * i + 1] = hex[b->data[i] & 15];
    }
    out[2 * b->len] = '\0';
    return out;
}
static PYAOT_UNUSED char *py_bytes_decode_ascii(PyBytes *b,
                                                const char *errors) {
    char *out = (char *)malloc((size_t)b->len * 3 + 1);
    if (!out) py_die("MemoryError");
    long long o = 0;
    for (long long i = 0; i < b->len; i++) {
        unsigned char c = b->data[i];
        if (c < 128) { out[o++] = (char)c; continue; }
        if (errors && strcmp(errors, "ignore") == 0) continue;
        if (errors && strcmp(errors, "replace") == 0) {
            memcpy(out + o, "\xef\xbf\xbd", 3);
            o += 3;
            continue;
        }
        char msg[160];
        snprintf(msg, sizeof msg,
                 "UnicodeDecodeError: 'ascii' codec can't decode byte "
                 "0x%02x in position %lld: ordinal not in range(128)",
                 c, i);
        py_die(msg);
    }
    out[o] = '\0';
    return out;
}
static PYAOT_UNUSED PyBytes *py_str_encode_ascii(const char *s,
                                                 const char *errors) {
    PyBytes *b = py_bytes_alloc((long long)strlen(s) + 1, 0);
    long long o = 0;
    for (const unsigned char *p = (const unsigned char *)s; *p; p++) {
        if (*p < 128) { b->data[o++] = *p; continue; }
        /* skip one UTF-8 sequence */
        int cont = (*p & 0xE0) == 0xC0 ? 1 : (*p & 0xF0) == 0xE0 ? 2
                   : (*p & 0xF8) == 0xF0 ? 3 : 0;
        if (errors && strcmp(errors, "ignore") == 0) {
            p += cont;
            continue;
        }
        if (errors && strcmp(errors, "replace") == 0) {
            b->data[o++] = '?';
            p += cont;
            continue;
        }
        py_die("UnicodeEncodeError: 'ascii' codec can't encode "
               "character: ordinal not in range(128)");
    }
    b->len = o;
    return b;
}
static PYAOT_UNUSED char *py_bytes_hex_sep(PyBytes *b, PyBytes *sep,
                                           long long bytes_per_sep) {
    if (sep->len != 1)
        py_die("ValueError: sep must be length 1.");
    if (bytes_per_sep == 0) return py_bytes_hex(b);
    long long step = bytes_per_sep < 0 ? -bytes_per_sep : bytes_per_sep;
    long long groups = b->len ? (b->len + step - 1) / step : 0;
    char *out = (char *)malloc((size_t)b->len * 2 + (size_t)groups + 1);
    if (!out) py_die("MemoryError");
    static const char *hex = "0123456789abcdef";
    long long o = 0;
    for (long long i = 0; i < b->len; i++) {
        if (i > 0) {
            int at_boundary = bytes_per_sep > 0
                ? (i % step == 0)
                : ((b->len - i) % step == 0);
            if (at_boundary) out[o++] = (char)sep->data[0];
        }
        out[o++] = hex[b->data[i] >> 4];
        out[o++] = hex[b->data[i] & 15];
    }
    out[o] = '\0';
    return out;
}
static PYAOT_UNUSED int py_hex_val(int c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}
static PYAOT_UNUSED PyBytes *py_bytes_fromhex(const char *s, int mutable_) {
    long long n = (long long)strlen(s);
    PyBytes *b = py_bytes_alloc(n / 2 + 1, mutable_);
    long long o = 0, i = 0;
    int hi = -1;
    for (; i < n; i++) {
        unsigned char c = (unsigned char)s[i];
        if (c == ' ' || c == '\t' || c == '\n' || c == '\r' ||
            c == '\v' || c == '\f')
            continue;
        int v = py_hex_val(c);
        if (v < 0)
            py_die("ValueError: non-hexadecimal number found in "
                   "fromhex() arg");
        if (hi < 0) hi = v;
        else { b->data[o++] = (unsigned char)(hi * 16 + v); hi = -1; }
    }
    if (hi >= 0)
        py_die("ValueError: non-hexadecimal number found in fromhex() arg");
    b->len = o;
    return b;
}
static PYAOT_UNUSED long long py_bytes_count(PyBytes *b, PyBytes *sub,
                                             long long start, long long end) {
    if (sub->len == 0) {
        long long n = b->len;
        if (start < 0) start += n;
        if (start < 0) start = 0;
        if (end < 0) end += n;
        if (end > n) end = n;
        return end >= start ? end - start + 1 : 0;
    }
    long long count = 0, pos = start;
    while (1) {
        long long found = py_bytes_find_from(b, sub, pos, end);
        if (found < 0) break;
        count++;
        pos = found + sub->len;
    }
    return count;
}
static PYAOT_UNUSED int py_bytes_startswith(PyBytes *b, PyBytes *prefix,
                                            long long start, long long end) {
    long long n = b->len;
    if (start < 0) start += n;
    if (start < 0) start = 0;
    if (end < 0) end += n;
    if (end > n) end = n;
    if (start > end) return prefix->len == 0 && start == end;
    if (prefix->len > end - start) return 0;
    return memcmp(b->data + start, prefix->data,
                  (size_t)prefix->len) == 0;
}
static PYAOT_UNUSED int py_bytes_endswith(PyBytes *b, PyBytes *suffix,
                                          long long start, long long end) {
    long long n = b->len;
    if (start < 0) start += n;
    if (start < 0) start = 0;
    if (end < 0) end += n;
    if (end > n) end = n;
    if (suffix->len > end - start) return 0;
    return memcmp(b->data + end - suffix->len, suffix->data,
                  (size_t)suffix->len) == 0;
}
static PYAOT_UNUSED int py_byte_is_space(unsigned char c) {
    return c == ' ' || c == '\t' || c == '\n' || c == '\r' ||
           c == '\v' || c == '\f';
}
static PYAOT_UNUSED PyBytes *py_bytes_strip(PyBytes *b, PyBytes *chars,
                                            int left, int right,
                                            int mutable_) {
    long long a = 0, z = b->len;
    if (left) {
        while (a < z) {
            unsigned char c = b->data[a];
            int strip = chars ? (memchr(chars->data, c,
                                        (size_t)chars->len) != NULL)
                              : py_byte_is_space(c);
            if (!strip) break;
            a++;
        }
    }
    if (right) {
        while (z > a) {
            unsigned char c = b->data[z - 1];
            int strip = chars ? (memchr(chars->data, c,
                                        (size_t)chars->len) != NULL)
                              : py_byte_is_space(c);
            if (!strip) break;
            z--;
        }
    }
    return py_bytes_new(b->data + a, z - a, mutable_);
}
static PYAOT_UNUSED PyBytes *py_bytes_replace(PyBytes *b, PyBytes *old,
                                              PyBytes *new_,
                                              long long count,
                                              int mutable_) {
    PyBytes *r = py_bytes_alloc(b->len + 16, mutable_);
    r->len = 0;
    long long pos = 0, done = 0;
    while (count < 0 || done < count) {
        long long found = py_bytes_find_from(b, old, pos, b->len);
        if (found < 0) break;
        long long chunk = found - pos;
        py_bytes_reserve(r, r->len + chunk + new_->len + 1);
        memcpy(r->data + r->len, b->data + pos, (size_t)chunk);
        r->len += chunk;
        memcpy(r->data + r->len, new_->data, (size_t)new_->len);
        r->len += new_->len;
        pos = found + (old->len ? old->len : 1);
        if (old->len == 0 && found < b->len) {
            py_bytes_reserve(r, r->len + 2);
            r->data[r->len++] = b->data[found];
        }
        done++;
        if (old->len == 0 && found >= b->len) break;
    }
    py_bytes_reserve(r, r->len + (b->len - pos) + 1);
    memcpy(r->data + r->len, b->data + pos, (size_t)(b->len - pos));
    r->len += b->len - pos;
    return r;
}
static PYAOT_UNUSED PyBytes *py_bytes_case(PyBytes *b, int mode,
                                           int mutable_) {
    /* mode: 0 upper, 1 lower, 2 swapcase, 3 capitalize, 4 title */
    PyBytes *r = py_bytes_copy(b, mutable_);
    int prev_alpha = 0;
    for (long long i = 0; i < r->len; i++) {
        unsigned char c = r->data[i];
        int is_alpha = (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z');
        if (mode == 0 && c >= 'a' && c <= 'z') r->data[i] = c - 32;
        else if (mode == 1 && c >= 'A' && c <= 'Z') r->data[i] = c + 32;
        else if (mode == 2 && c >= 'a' && c <= 'z') r->data[i] = c - 32;
        else if (mode == 2 && c >= 'A' && c <= 'Z') r->data[i] = c + 32;
        else if (mode == 3) {
            if (i == 0 && c >= 'a' && c <= 'z') r->data[i] = c - 32;
            else if (i > 0 && c >= 'A' && c <= 'Z') r->data[i] = c + 32;
        } else if (mode == 4) {
            if (!prev_alpha && c >= 'a' && c <= 'z') r->data[i] = c - 32;
            else if (prev_alpha && c >= 'A' && c <= 'Z')
                r->data[i] = c + 32;
        }
        prev_alpha = is_alpha;
    }
    return r;
}
static PYAOT_UNUSED int py_bytes_is(PyBytes *b, int mode) {
    /* 0 isdigit 1 isalpha 2 isalnum 3 isspace 4 islower 5 isupper
       6 isascii 7 istitle */
    if (mode == 6) {
        for (long long i = 0; i < b->len; i++)
            if (b->data[i] >= 128) return 0;
        return 1;
    }
    if (b->len == 0) return 0;
    int has_alpha = 0, has_lower = 0, has_upper = 0;
    int prev_alpha = 0, title_ok = 1;
    for (long long i = 0; i < b->len; i++) {
        unsigned char c = b->data[i];
        int digit = c >= '0' && c <= '9';
        int lower = c >= 'a' && c <= 'z';
        int upper = c >= 'A' && c <= 'Z';
        if (mode == 0 && !digit) return 0;
        if (mode == 1 && !lower && !upper) return 0;
        if (mode == 2 && !digit && !lower && !upper) return 0;
        if (mode == 3 && !py_byte_is_space(c)) return 0;
        if (lower) { has_alpha = 1; has_lower = 1; }
        if (upper) { has_alpha = 1; has_upper = 1; }
        if (mode == 7) {
            if (!prev_alpha && lower) title_ok = 0;
            if (prev_alpha && upper) title_ok = 0;
        }
        prev_alpha = lower || upper;
    }
    if (mode == 4) return has_alpha && !has_upper;
    if (mode == 5) return has_alpha && !has_lower;
    if (mode == 7) return has_alpha && title_ok;
    return 1;
}
static PYAOT_UNUSED PyBytes *py_bytes_pad(PyBytes *b, long long width,
                                          unsigned char fill, int mode,
                                          int mutable_) {
    /* mode: 0 ljust, 1 rjust, 2 center, 3 zfill */
    if (width <= b->len) return py_bytes_copy(b, mutable_);
    long long pad = width - b->len;
    PyBytes *r = py_bytes_alloc(width, mutable_);
    if (mode == 0) {
        memcpy(r->data, b->data, (size_t)b->len);
        memset(r->data + b->len, fill, (size_t)pad);
    } else if (mode == 1) {
        memset(r->data, fill, (size_t)pad);
        memcpy(r->data + pad, b->data, (size_t)b->len);
    } else if (mode == 2) {
        long long left = pad / 2 + (pad & width & 1);
        memset(r->data, fill, (size_t)left);
        memcpy(r->data + left, b->data, (size_t)b->len);
        memset(r->data + left + b->len, fill, (size_t)(pad - left));
    } else {
        long long sign = (b->len > 0 &&
                          (b->data[0] == '+' || b->data[0] == '-')) ? 1 : 0;
        if (sign) r->data[0] = b->data[0];
        memset(r->data + sign, '0', (size_t)pad);
        memcpy(r->data + sign + pad, b->data + sign,
               (size_t)(b->len - sign));
    }
    return r;
}
static PYAOT_UNUSED PyBytes *py_bytes_join(PyBytes *sep, List *parts,
                                           int mutable_) {
    long long total = 0;
    for (long long i = 0; i < parts->len; i++) {
        PyBytes *p = (PyBytes *)parts->data[i].p;
        total += p->len + (i ? sep->len : 0);
    }
    PyBytes *r = py_bytes_alloc(total, mutable_);
    long long o = 0;
    for (long long i = 0; i < parts->len; i++) {
        if (i) {
            memcpy(r->data + o, sep->data, (size_t)sep->len);
            o += sep->len;
        }
        PyBytes *p = (PyBytes *)parts->data[i].p;
        memcpy(r->data + o, p->data, (size_t)p->len);
        o += p->len;
    }
    return r;
}
static PYAOT_UNUSED void py_bytes_append_byte(PyBytes *b, long long v) {
    if (v < 0 || v > 255)
        py_die("ValueError: byte must be in range(0, 256)");
    py_bytes_reserve(b, b->len + 1);
    b->data[b->len++] = (unsigned char)v;
}
static PYAOT_UNUSED long long py_bytes_pop(PyBytes *b, long long i) {
    if (b->len == 0) py_die("IndexError: pop from empty bytearray");
    if (i < 0) i += b->len;
    if (i < 0 || i >= b->len)
        py_die("IndexError: pop index out of range");
    long long v = b->data[i];
    memmove(b->data + i, b->data + i + 1, (size_t)(b->len - i - 1));
    b->len--;
    return v;
}
static PYAOT_UNUSED void py_bytes_insert(PyBytes *b, long long i,
                                         long long v) {
    if (v < 0 || v > 255)
        py_die("ValueError: byte must be in range(0, 256)");
    if (i < 0) i += b->len;
    if (i < 0) i = 0;
    if (i > b->len) i = b->len;
    py_bytes_reserve(b, b->len + 1);
    memmove(b->data + i + 1, b->data + i, (size_t)(b->len - i));
    b->data[i] = (unsigned char)v;
    b->len++;
}
static PYAOT_UNUSED void py_bytes_del_slice(PyBytes *b, long long start,
                                            long long stop, long long step,
                                            int has_start, int has_stop) {
    if (step != 1)
        py_die("ValueError: extended slice deletion is not supported");
    long long n = b->len;
    long long a = has_start ? start : 0;
    long long z = has_stop ? stop : n;
    if (a < 0) a += n;
    if (z < 0) z += n;
    if (a < 0) a = 0;
    if (z > n) z = n;
    if (z <= a) return;
    memmove(b->data + a, b->data + z, (size_t)(n - z));
    b->len -= z - a;
}
static PYAOT_UNUSED void py_bytes_assign_slice(PyBytes *b, long long start,
                                               long long stop,
                                               int has_start, int has_stop,
                                               PyBytes *value) {
    long long n = b->len;
    long long a = has_start ? start : 0;
    long long z = has_stop ? stop : n;
    if (a < 0) a += n;
    if (z < 0) z += n;
    if (a < 0) a = 0;
    if (a > n) a = n;
    if (z < a) z = a;
    if (z > n) z = n;
    long long new_len = n - (z - a) + value->len;
    py_bytes_reserve(b, new_len + 1);
    memmove(b->data + a + value->len, b->data + z, (size_t)(n - z));
    memcpy(b->data + a, value->data, (size_t)value->len);
    b->len = new_len;
}
static PYAOT_UNUSED PyBytes *py_int_to_bytes(long long v, long long length,
                                             int big_endian, int signed_) {
    if (length < 0) py_die("ValueError: length argument must be non-negative");
    if (!signed_ && v < 0)
        py_die("OverflowError: can't convert negative int to unsigned");
    if (length < 8) {
        long long limit = 1LL << (length * 8);
        if (signed_) {
            if (v >= limit / 2 || v < -limit / 2)
                py_die("OverflowError: int too large to convert");
        } else if (v >= limit) {
            py_die("OverflowError: int too large to convert");
        }
    }
    PyBytes *b = py_bytes_alloc(length, 0);
    unsigned long long uv = (unsigned long long)v;
    for (long long i = 0; i < length; i++) {
        int shift = big_endian ? (int)(length - 1 - i) * 8 : (int)i * 8;
        b->data[i] = shift >= 64 ? (v < 0 ? 0xFF : 0)
                                 : (unsigned char)(uv >> shift);
    }
    return b;
}
static PYAOT_UNUSED long long py_int_from_bytes(PyBytes *b, int big_endian,
                                                int signed_) {
    if (b->len > 8) {
        /* allow leading sign-extension bytes */
        unsigned char ext = (signed_ && b->len > 0 &&
                             (big_endian ? (b->data[0] & 0x80)
                                         : (b->data[b->len - 1] & 0x80)))
                                ? 0xFF : 0;
        for (long long i = 0; i < b->len - 8; i++) {
            unsigned char c = big_endian ? b->data[i]
                                         : b->data[b->len - 1 - i];
            if (c != ext)
                py_die("OverflowError: int too large to convert");
        }
    }
    unsigned long long uv = 0;
    long long n = b->len < 8 ? b->len : 8;
    for (long long i = 0; i < n; i++) {
        unsigned char c;
        if (big_endian) c = b->data[b->len - n + i];
        else c = b->data[i];
        if (big_endian) uv = (uv << 8) | c;
        else uv |= (unsigned long long)c << (i * 8);
    }
    if (signed_ && b->len > 0) {
        int neg = big_endian ? (b->data[0] & 0x80)
                             : (b->data[b->len - 1] & 0x80);
        if (neg && b->len < 8)
            uv |= (~0ULL << (b->len * 8));
    }
    return (long long)uv;
}
static PYAOT_UNUSED long long py_hash_bytes(PyBytes *b) {
    unsigned long long h = 1469598103934665603ULL;
    for (long long i = 0; i < b->len; i++) {
        h ^= b->data[i];
        h *= 1099511628211ULL;
    }
    long long r = (long long)h;
    return r == -1 ? -2 : r;
}
static PYAOT_UNUSED List *py_bytes_split(PyBytes *b, PyBytes *sep,
                                         long long maxsplit, int mutable_) {
    List *out = py_list_new();
    if (sep == NULL) {
        long long i = 0, splits = 0;
        while (i < b->len) {
            while (i < b->len && py_byte_is_space(b->data[i])) i++;
            if (i >= b->len) break;
            if (maxsplit >= 0 && splits >= maxsplit) {
                py_list_append_p(out, py_bytes_new(
                    b->data + i, b->len - i, mutable_));
                return out;
            }
            long long start = i;
            while (i < b->len && !py_byte_is_space(b->data[i])) i++;
            py_list_append_p(out, py_bytes_new(
                b->data + start, i - start, mutable_));
            splits++;
        }
        return out;
    }
    if (sep->len == 0) py_die("ValueError: empty separator");
    long long pos = 0, splits = 0;
    while (maxsplit < 0 || splits < maxsplit) {
        long long found = py_bytes_find_from(b, sep, pos, b->len);
        if (found < 0) break;
        py_list_append_p(out, py_bytes_new(
            b->data + pos, found - pos, mutable_));
        pos = found + sep->len;
        splits++;
    }
    py_list_append_p(out, py_bytes_new(b->data + pos, b->len - pos,
                                       mutable_));
    return out;
}
static PYAOT_UNUSED List *py_bytes_rsplit(PyBytes *b, PyBytes *sep,
                                          long long maxsplit,
                                          int mutable_) {
    if (maxsplit < 0) return py_bytes_split(b, sep, -1, mutable_);
    List *out = py_list_new();
    if (sep == NULL) {
        long long i = b->len, splits = 0;
        List *rev = py_list_new();
        while (i > 0) {
            while (i > 0 && py_byte_is_space(b->data[i - 1])) i--;
            if (i <= 0) break;
            if (splits >= maxsplit) {
                py_list_append_p(rev, py_bytes_new(b->data, i, mutable_));
                i = 0;
                break;
            }
            long long end = i;
            while (i > 0 && !py_byte_is_space(b->data[i - 1])) i--;
            py_list_append_p(rev, py_bytes_new(
                b->data + i, end - i, mutable_));
            splits++;
        }
        for (long long j = rev->len - 1; j >= 0; j--)
            py_list_append_p(out, rev->data[j].p);
        return out;
    }
    if (sep->len == 0) py_die("ValueError: empty separator");
    List *rev = py_list_new();
    long long end = b->len, splits = 0;
    while (splits < maxsplit) {
        long long found = py_bytes_rfind_from(b, sep, 0, end);
        if (found < 0) break;
        py_list_append_p(rev, py_bytes_new(
            b->data + found + sep->len, end - found - sep->len, mutable_));
        end = found;
        splits++;
    }
    py_list_append_p(rev, py_bytes_new(b->data, end, mutable_));
    for (long long j = rev->len - 1; j >= 0; j--)
        py_list_append_p(out, rev->data[j].p);
    return out;
}
static PYAOT_UNUSED List *py_bytes_splitlines(PyBytes *b, int keepends,
                                              int mutable_) {
    List *out = py_list_new();
    long long start = 0;
    for (long long i = 0; i < b->len; i++) {
        unsigned char c = b->data[i];
        if (c == '\n' || c == '\r' || c == '\v' || c == '\f' ||
            c == 0x1c || c == 0x1d || c == 0x1e || c == 0x85) {
            long long end = i;
            long long next = i + 1;
            if (c == '\r' && next < b->len && b->data[next] == '\n')
                next++;
            py_list_append_p(out, py_bytes_new(
                b->data + start, (keepends ? next : end) - start,
                mutable_));
            start = next;
            i = next - 1;
        }
    }
    if (start < b->len)
        py_list_append_p(out, py_bytes_new(
            b->data + start, b->len - start, mutable_));
    return out;
}
static PYAOT_UNUSED List *py_bytes_partition(PyBytes *b, PyBytes *sep,
                                             int from_right, int mutable_) {
    if (sep->len == 0) py_die("ValueError: empty separator");
    long long found = from_right
        ? py_bytes_rfind_from(b, sep, 0, b->len)
        : py_bytes_find_from(b, sep, 0, b->len);
    List *out = py_list_new();
    if (found < 0) {
        if (from_right) {
            py_list_append_p(out, py_bytes_alloc(0, mutable_));
            py_list_append_p(out, py_bytes_alloc(0, mutable_));
            py_list_append_p(out, py_bytes_copy(b, mutable_));
        } else {
            py_list_append_p(out, py_bytes_copy(b, mutable_));
            py_list_append_p(out, py_bytes_alloc(0, mutable_));
            py_list_append_p(out, py_bytes_alloc(0, mutable_));
        }
        return out;
    }
    py_list_append_p(out, py_bytes_new(b->data, found, mutable_));
    py_list_append_p(out, py_bytes_copy(sep, mutable_));
    py_list_append_p(out, py_bytes_new(
        b->data + found + sep->len, b->len - found - sep->len, mutable_));
    return out;
}
static PYAOT_UNUSED PyBytes *py_bytes_from_list(List *l, int mutable_) {
    PyBytes *b = py_bytes_alloc(l->len, mutable_);
    for (long long i = 0; i < l->len; i++) {
        long long v = l->data[i].i;
        if (v < 0 || v > 255)
            py_die("ValueError: bytes must be in range(0, 256)");
        b->data[i] = (unsigned char)v;
    }
    return b;
}
static PYAOT_UNUSED PyBytes *py_bytes_expandtabs(PyBytes *b,
                                                 long long tabsize,
                                                 int mutable_) {
    PyBytes *r = py_bytes_alloc(b->len + 16, mutable_);
    r->len = 0;
    long long col = 0;
    for (long long i = 0; i < b->len; i++) {
        unsigned char c = b->data[i];
        if (c == '\t' && tabsize > 0) {
            long long spaces = tabsize - (col % tabsize);
            py_bytes_reserve(r, r->len + spaces + 1);
            memset(r->data + r->len, ' ', (size_t)spaces);
            r->len += spaces;
            col += spaces;
        } else {
            py_bytes_reserve(r, r->len + 2);
            r->data[r->len++] = c;
            col = (c == '\n' || c == '\r') ? 0 : col + 1;
        }
    }
    return r;
}
static PYAOT_UNUSED PyBytes *py_bytes_removeprefix(PyBytes *b,
                                                   PyBytes *prefix,
                                                   int mutable_) {
    if (py_bytes_startswith(b, prefix, 0, b->len))
        return py_bytes_new(b->data + prefix->len,
                            b->len - prefix->len, mutable_);
    return py_bytes_copy(b, mutable_);
}
static PYAOT_UNUSED PyBytes *py_bytes_removesuffix(PyBytes *b,
                                                   PyBytes *suffix,
                                                   int mutable_) {
    if (suffix->len > 0 && py_bytes_endswith(b, suffix, 0, b->len))
        return py_bytes_new(b->data, b->len - suffix->len, mutable_);
    return py_bytes_copy(b, mutable_);
}
/* ---- dict[K, V]: insertion-ordered, linear search. Key kinds:
   0 int, 1 float, 2 str, 3 bool. Value stored in i/f/s/p fields. ---- */
typedef struct {
    char *key;        /* str key, or printed form of int/float/bool key */
    long long ki;
    double kf;
    void *kp;         /* identity key (class instance) */
    long long i;
    double f;
    char *s;
    void *p;
} DictEntry;
typedef struct {
    DictEntry *data;
    long long len;
    long long cap;
    int key_kind;
} Dict;
static PYAOT_UNUSED char *py_str_repr(const char *s) {
    if (!s) return py_strdup("None");
    size_t cap = strlen(s) * 4 + 3, n = 0;
    char *buf = (char *)malloc(cap);
    if (!buf) py_die("MemoryError");
    buf[n++] = '\'';
    for (const unsigned char *p = (const unsigned char *)s; *p; p++) {
        if (*p == '\'' || *p == '\\') { buf[n++] = '\\'; buf[n++] = (char)*p; }
        else if (*p == '\n') { buf[n++] = '\\'; buf[n++] = 'n'; }
        else if (*p == '\t') { buf[n++] = '\\'; buf[n++] = 't'; }
        else if (*p == '\r') { buf[n++] = '\\'; buf[n++] = 'r'; }
        else if (*p < 32 || *p == 127) n += (size_t)sprintf(buf + n, "\\x%02x", *p);
        else buf[n++] = (char)*p;
    }
    buf[n++] = '\'';
    buf[n] = '\0';
    return buf;
}
static PYAOT_UNUSED Dict *py_dict_new_kind(int key_kind) {
    Dict *d = (Dict *)malloc(sizeof(Dict));
    if (!d) py_die("MemoryError");
    d->data = NULL; d->len = 0; d->cap = 0; d->key_kind = key_kind;
    return d;
}
static PYAOT_UNUSED Dict *py_dict_new(void) { return py_dict_new_kind(2); }
static PYAOT_UNUSED long long py_dict_find_s(Dict *d, const char *key) {
    for (long long i = 0; i < d->len; i++)
        if (strcmp(d->data[i].key, key) == 0) return i;
    return -1;
}
static PYAOT_UNUSED long long py_dict_find_i(Dict *d, long long key) {
    for (long long i = 0; i < d->len; i++)
        if (d->data[i].ki == key) return i;
    return -1;
}
static PYAOT_UNUSED long long py_dict_find_f(Dict *d, double key) {
    for (long long i = 0; i < d->len; i++)
        if (d->data[i].kf == key) return i;
    return -1;
}
static PYAOT_UNUSED long long py_dict_find_p(Dict *d, void *key) {
    for (long long i = 0; i < d->len; i++)
        if (d->data[i].kp == key) return i;
    return -1;
}
static PYAOT_UNUSED long long py_dict_find_b(Dict *d, void *key);
static PYAOT_UNUSED long long py_dict_find_entry(Dict *d, DictEntry *e) {
    if (d->key_kind == 0 || d->key_kind == 3)
        return py_dict_find_i(d, e->ki);
    if (d->key_kind == 1) return py_dict_find_f(d, e->kf);
    if (d->key_kind == 4) return py_dict_find_p(d, e->kp);
    if (d->key_kind == 5) return py_dict_find_b(d, e->kp);
    return py_dict_find_s(d, e->key);
}
static PYAOT_UNUSED DictEntry *py_dict_new_entry(Dict *d) {
    if (d->len == d->cap) {
        d->cap = d->cap ? d->cap * 2 : 8;
        d->data = (DictEntry *)realloc(
            d->data, sizeof(DictEntry) * (size_t)d->cap);
        if (!d->data) py_die("MemoryError");
    }
    DictEntry *e = &d->data[d->len++];
    e->key = (char *)""; e->ki = 0; e->kf = 0.0; e->kp = NULL;
    e->i = 0; e->f = 0.0; e->s = (char *)""; e->p = NULL;
    return e;
}
static PYAOT_UNUSED DictEntry *py_dict_slot_s(Dict *d, const char *key) {
    long long i = py_dict_find_s(d, key);
    if (i >= 0) return &d->data[i];
    DictEntry *e = py_dict_new_entry(d);
    e->key = py_strdup(key);
    return e;
}
static PYAOT_UNUSED DictEntry *py_dict_slot_i(Dict *d, long long key) {
    long long i = py_dict_find_i(d, key);
    if (i >= 0) return &d->data[i];
    DictEntry *e = py_dict_new_entry(d);
    e->ki = key;
    e->key = d->key_kind == 3 ? py_strdup(key ? "True" : "False")
                              : py_int_to_str(key);
    return e;
}
static PYAOT_UNUSED DictEntry *py_dict_slot_f(Dict *d, double key) {
    long long i = py_dict_find_f(d, key);
    if (i >= 0) return &d->data[i];
    DictEntry *e = py_dict_new_entry(d);
    e->kf = key;
    e->key = py_float_to_str(key);
    return e;
}
static PYAOT_UNUSED DictEntry *py_dict_slot_p(Dict *d, void *key) {
    long long i = py_dict_find_p(d, key);
    if (i >= 0) return &d->data[i];
    DictEntry *e = py_dict_new_entry(d);
    e->kp = key;
    e->key = py_strdup("<object>");
    return e;
}
static PYAOT_UNUSED void py_dict_key_error(const char *key_repr) {
    size_t n = strlen(key_repr) + 16;
    char *msg = (char *)malloc(n);
    if (!msg) py_die("MemoryError");
    snprintf(msg, n, "KeyError: %s", key_repr);
    py_die(msg);
}
#define PY_DICT_OPS(KSUFFIX, KTYPE, FIND, SLOT, KEYREPR) \
    static PYAOT_UNUSED int py_dict_contains_##KSUFFIX(Dict *d, KTYPE k) { \
        return FIND(d, k) >= 0; \
    } \
    static PYAOT_UNUSED void py_dict_del_##KSUFFIX(Dict *d, KTYPE k) { \
        long long i = FIND(d, k); \
        if (i < 0) py_dict_key_error(KEYREPR); \
        for (long long j = i + 1; j < d->len; j++) \
            d->data[j - 1] = d->data[j]; \
        d->len--; \
    } \
    static PYAOT_UNUSED void py_dict_set_##KSUFFIX##i(Dict *d, KTYPE k, \
                                                      long long v) { \
        SLOT(d, k)->i = v; \
    } \
    static PYAOT_UNUSED void py_dict_set_##KSUFFIX##f(Dict *d, KTYPE k, \
                                                      double v) { \
        SLOT(d, k)->f = v; \
    } \
    static PYAOT_UNUSED void py_dict_set_##KSUFFIX##s(Dict *d, KTYPE k, \
                                                      char *v) { \
        SLOT(d, k)->s = v; \
    } \
    static PYAOT_UNUSED void py_dict_set_##KSUFFIX##p(Dict *d, KTYPE k, \
                                                      void *v) { \
        SLOT(d, k)->p = v; \
    } \
    static PYAOT_UNUSED long long py_dict_get_##KSUFFIX##i(Dict *d, \
                                                           KTYPE k) { \
        long long i = FIND(d, k); \
        if (i < 0) py_dict_key_error(KEYREPR); \
        return d->data[i].i; \
    } \
    static PYAOT_UNUSED double py_dict_get_##KSUFFIX##f(Dict *d, KTYPE k) { \
        long long i = FIND(d, k); \
        if (i < 0) py_dict_key_error(KEYREPR); \
        return d->data[i].f; \
    } \
    static PYAOT_UNUSED char *py_dict_get_##KSUFFIX##s(Dict *d, KTYPE k) { \
        long long i = FIND(d, k); \
        if (i < 0) py_dict_key_error(KEYREPR); \
        return d->data[i].s; \
    } \
    static PYAOT_UNUSED void *py_dict_get_##KSUFFIX##p(Dict *d, KTYPE k) { \
        long long i = FIND(d, k); \
        if (i < 0) py_dict_key_error(KEYREPR); \
        return d->data[i].p; \
    } \
    static PYAOT_UNUSED long long py_dict_getdef_##KSUFFIX##i( \
            Dict *d, KTYPE k, long long def) { \
        long long i = FIND(d, k); \
        return i < 0 ? def : d->data[i].i; \
    } \
    static PYAOT_UNUSED double py_dict_getdef_##KSUFFIX##f( \
            Dict *d, KTYPE k, double def) { \
        long long i = FIND(d, k); \
        return i < 0 ? def : d->data[i].f; \
    } \
    static PYAOT_UNUSED char *py_dict_getdef_##KSUFFIX##s( \
            Dict *d, KTYPE k, char *def) { \
        long long i = FIND(d, k); \
        return i < 0 ? def : d->data[i].s; \
    } \
    static PYAOT_UNUSED void *py_dict_getdef_##KSUFFIX##p( \
            Dict *d, KTYPE k, void *def) { \
        long long i = FIND(d, k); \
        return i < 0 ? def : d->data[i].p; \
    }
PY_DICT_OPS(s, const char *, py_dict_find_s, py_dict_slot_s,
            py_str_repr(k))
PY_DICT_OPS(i, long long, py_dict_find_i, py_dict_slot_i,
            d->key_kind == 3 ? (k ? "True" : "False") : py_int_to_str(k))
PY_DICT_OPS(f, double, py_dict_find_f, py_dict_slot_f, py_float_to_str(k))
PY_DICT_OPS(p, void *, py_dict_find_p, py_dict_slot_p, "<object>")
static PYAOT_UNUSED long long py_dict_find_b(Dict *d, void *key) {
    for (long long i = 0; i < d->len; i++)
        if (py_bytes_eq((PyBytes *)d->data[i].kp, (PyBytes *)key))
            return i;
    return -1;
}
static PYAOT_UNUSED DictEntry *py_dict_slot_b(Dict *d, void *key) {
    long long i = py_dict_find_b(d, key);
    if (i >= 0) return &d->data[i];
    DictEntry *e = py_dict_new_entry(d);
    e->kp = key;
    e->key = py_bytes_repr((PyBytes *)key);
    return e;
}
PY_DICT_OPS(b, void *, py_dict_find_b, py_dict_slot_b,
            py_bytes_repr((PyBytes *)k))
#undef PY_DICT_OPS
static PYAOT_UNUSED void py_dict_clear(Dict *d) { d->len = 0; }
static PYAOT_UNUSED void py_dict_update(Dict *d, Dict *other) {
    if (d->len == 0 && d->key_kind != other->key_kind)
        d->key_kind = other->key_kind;
    for (long long i = 0; i < other->len; i++) {
        DictEntry *src = &other->data[i];
        long long j = py_dict_find_entry(d, src);
        DictEntry *e;
        if (j >= 0) {
            e = &d->data[j];
        } else {
            e = py_dict_new_entry(d);
            e->key = py_strdup(src->key);
            e->ki = src->ki;
            e->kf = src->kf;
            e->kp = src->kp;
        }
        e->i = src->i; e->f = src->f; e->s = src->s; e->p = src->p;
    }
}
static PYAOT_UNUSED Dict *py_dict_copy(Dict *d) {
    Dict *r = py_dict_new_kind(d->key_kind);
    py_dict_update(r, d);
    return r;
}
static PYAOT_UNUSED int py_dict_eq(Dict *a, Dict *b, int kind) {
    if (a->len != b->len) return 0;
    for (long long i = 0; i < a->len; i++) {
        long long j = py_dict_find_entry(b, &a->data[i]);
        if (j < 0) return 0;
        if (kind == 1) { if (a->data[i].f != b->data[j].f) return 0; }
        else if (kind == 2) {
            if (!py_str_eq_nullable(a->data[i].s, b->data[j].s)) return 0;
        }
        else if (kind == 4) { if (a->data[i].p != b->data[j].p) return 0; }
        else if (kind == 5) {
            if (!py_bytes_eq((PyBytes *)a->data[i].p,
                             (PyBytes *)b->data[j].p)) return 0;
        }
        else if (a->data[i].i != b->data[j].i) return 0;
    }
    return 1;
}
static PYAOT_UNUSED char *py_dict_key_repr(Dict *d, DictEntry *e) {
    if (d->key_kind == 2) return py_str_repr(e->key);
    return py_strdup(e->key);
}
static PYAOT_UNUSED char *py_dict_to_str(Dict *d, int kind) {
    size_t cap = 128, n = 0;
    char *buf = (char *)malloc(cap);
    if (!buf) py_die("MemoryError");
    buf[0] = '\0';
    for (long long i = -1; i < d->len; i++) {
        char *piece;
        if (i < 0) {
            piece = py_strdup("{");
        } else {
            char *kr = py_dict_key_repr(d, &d->data[i]);
            char *vr;
            if (kind == 1) vr = py_float_to_str(d->data[i].f);
            else if (kind == 2) vr = py_str_repr(d->data[i].s);
            else if (kind == 3)
                vr = py_strdup(d->data[i].i ? "True" : "False");
            else vr = py_int_to_str(d->data[i].i);
            size_t plen = strlen(kr) + strlen(vr) + 8;
            piece = (char *)malloc(plen);
            if (!piece) py_die("MemoryError");
            snprintf(piece, plen, "%s%s: %s", i ? ", " : "", kr, vr);
        }
        size_t plen = strlen(piece);
        if (n + plen + 2 > cap) {
            while (n + plen + 2 > cap) cap *= 2;
            buf = (char *)realloc(buf, cap);
            if (!buf) py_die("MemoryError");
        }
        memcpy(buf + n, piece, plen + 1); n += plen;
    }
    memcpy(buf + n, "}", 2);
    return buf;
}

/* ---- format-spec mini-language + %-formatting ----
   py_format_value(kind, i, f, s, spec): kind 0 int, 1 float, 2 str,
   3 bool. Implements [[fill]align][sign][#][0][width][grouping]
   [.precision][type] for types s d b o x X e E f F g G % c n. */
static PYAOT_UNUSED char *py_fmt_pad(const char *body, const char *sign,
                                     const char *prefix, char fill,
                                     char align, long long width) {
    long long total = (long long)(strlen(sign) + strlen(prefix)
                                  + strlen(body));
    long long pad = width > total ? width - total : 0;
    char *out = (char *)malloc((size_t)(total + pad) + 1);
    if (!out) py_die("MemoryError");
    char *w = out;
    if (align == '<') {
        w += sprintf(w, "%s%s%s", sign, prefix, body);
        for (long long i = 0; i < pad; i++) *w++ = fill;
    } else if (align == '^') {
        long long left = pad / 2;
        for (long long i = 0; i < left; i++) *w++ = fill;
        w += sprintf(w, "%s%s%s", sign, prefix, body);
        for (long long i = left; i < pad; i++) *w++ = fill;
    } else if (align == '=') {
        w += sprintf(w, "%s%s", sign, prefix);
        for (long long i = 0; i < pad; i++) *w++ = fill;
        w += sprintf(w, "%s", body);
    } else { /* '>' */
        for (long long i = 0; i < pad; i++) *w++ = fill;
        w += sprintf(w, "%s%s%s", sign, prefix, body);
    }
    *w = '\0';
    return out;
}
static PYAOT_UNUSED char *py_fmt_group(const char *digits, char sep,
                                       int every) {
    long long n = (long long)strlen(digits);
    long long groups = n > 0 ? (n - 1) / every : 0;
    char *out = (char *)malloc((size_t)n + (size_t)groups + 1);
    if (!out) py_die("MemoryError");
    char *w = out;
    for (long long i = 0; i < n; i++) {
        if (i > 0 && (n - i) % every == 0) *w++ = sep;
        *w++ = digits[i];
    }
    *w = '\0';
    return out;
}
static PYAOT_UNUSED char *py_format_value(int kind, long long iv,
                                          double fv, const char *sv,
                                          const char *spec) {
    const char *p = spec;
    char fill = ' ', align = 0, sign_opt = '-', grouping = 0, type = 0;
    int alt = 0, zero = 0;
    long long width = 0;
    long long prec = -1;
    if (p[0] && p[1] && strchr("<>=^", p[1])) { fill = p[0]; align = p[1]; p += 2; }
    else if (p[0] && strchr("<>=^", p[0])) { align = p[0]; p++; }
    if (*p == '+' || *p == '-' || *p == ' ') { sign_opt = *p; p++; }
    if (*p == '#') { alt = 1; p++; }
    if (*p == '0' && isdigit((unsigned char)p[1])) { zero = 1; p++; }
    else if (*p == '0' && !p[1]) { zero = 1; p++; }
    while (isdigit((unsigned char)*p)) { width = width * 10 + (*p - '0'); p++; }
    if (*p == ',' || *p == '_') { grouping = *p; p++; }
    if (*p == '.') {
        p++;
        if (!isdigit((unsigned char)*p))
            py_die("ValueError: format specifier missing precision");
        prec = 0;
        while (isdigit((unsigned char)*p)) {
            prec = prec * 10 + (*p - '0'); p++;
        }
    }
    if (*p) { type = *p; p++; }
    if (*p) py_die("ValueError: invalid format specifier");
    if (type == 'n') { type = kind == 1 ? 'g' : 'd'; if (!grouping) grouping = ','; }
    /* bool: empty spec formats like str, any spec like int */
    if (kind == 3 && !spec[0]) {
        kind = 2;
        sv = iv ? "True" : "False";
        type = 's';
    }
    if (kind == 3) kind = 0;
    if (kind == 2) {
        if (type && type != 's')
            py_die("ValueError: unknown format code for str");
        if (sign_opt == '+' || sign_opt == ' ')
            py_die("ValueError: sign not allowed in string format specifier");
        if (alt) py_die("ValueError: alternate form not allowed for str");
        if (align == '=') py_die("ValueError: '=' alignment not allowed for str");
        if (zero && !align) { fill = '0'; align = '>'; }
        const char *body = sv ? sv : "None";
        char *trunc = NULL;
        if (prec >= 0 && (long long)strlen(body) > prec) {
            trunc = (char *)malloc((size_t)prec + 1);
            if (!trunc) py_die("MemoryError");
            memcpy(trunc, body, (size_t)prec);
            trunc[prec] = '\0';
            body = trunc;
        }
        return py_fmt_pad(body, "", "", fill, align ? align : '<', width);
    }
    if (type == 's') py_die("ValueError: 's' format code for number");
    if (kind == 0 && (type == 'e' || type == 'E' || type == 'f'
                      || type == 'F' || type == 'g' || type == 'G'
                      || type == '%')) {
        kind = 1;
        fv = (double)iv;
    }
    if (kind == 0) {
        if (prec >= 0)
            py_die("ValueError: precision not allowed in integer format specifier");
        char digits[80];
        const char *prefix = "";
        int neg = iv < 0;
        unsigned long long mag = neg
            ? (unsigned long long)(-(iv + 1)) + 1 : (unsigned long long)iv;
        if (!type || type == 'd') {
            if (grouping == ',') { /* ok */ }
            snprintf(digits, sizeof digits, "%llu", mag);
        } else if (type == 'b' || type == 'o' || type == 'x' || type == 'X') {
            if (grouping == ',')
                py_die("ValueError: cannot specify ',' with b/o/x");
            int base = type == 'b' ? 2 : type == 'o' ? 8 : 16;
            const char *alpha = type == 'X' ? "0123456789ABCDEF"
                                            : "0123456789abcdef";
            char rev[80];
            int n = 0;
            if (mag == 0) rev[n++] = '0';
            while (mag) { rev[n++] = alpha[mag % (unsigned)base]; mag /= (unsigned)base; }
            for (int i = 0; i < n; i++) digits[i] = rev[n - 1 - i];
            digits[n] = '\0';
            if (alt)
                prefix = type == 'b' ? "0b" : type == 'o' ? "0o"
                         : type == 'x' ? "0x" : "0X";
        } else if (type == 'c') {
            if (iv < 0 || iv > 0x10FFFF)
                py_die("OverflowError: %c arg not in range");
            if (iv < 128) {
                digits[0] = (char)iv; digits[1] = '\0';
            } else {
                /* UTF-8 encode */
                unsigned cp = (unsigned)iv;
                int n = 0;
                if (cp < 0x800) {
                    digits[n++] = (char)(0xC0 | (cp >> 6));
                    digits[n++] = (char)(0x80 | (cp & 0x3F));
                } else if (cp < 0x10000) {
                    digits[n++] = (char)(0xE0 | (cp >> 12));
                    digits[n++] = (char)(0x80 | ((cp >> 6) & 0x3F));
                    digits[n++] = (char)(0x80 | (cp & 0x3F));
                } else {
                    digits[n++] = (char)(0xF0 | (cp >> 18));
                    digits[n++] = (char)(0x80 | ((cp >> 12) & 0x3F));
                    digits[n++] = (char)(0x80 | ((cp >> 6) & 0x3F));
                    digits[n++] = (char)(0x80 | (cp & 0x3F));
                }
                digits[n] = '\0';
            }
            neg = 0;
            if (sign_opt == '+' || sign_opt == ' ')
                py_die("ValueError: sign not allowed with c");
            return py_fmt_pad(digits, "", "", fill, align ? align : '>',
                              width);
        } else {
            py_die("ValueError: unknown format code for int");
        }
        char *body = digits;
        if (grouping) {
            int every = (type == 'b' || type == 'o' || type == 'x'
                         || type == 'X') ? 4 : 3;
            body = py_fmt_group(digits, grouping, every);
        }
        const char *sign = neg ? "-" : sign_opt == '+' ? "+"
                           : sign_opt == ' ' ? " " : "";
        if (zero && !align) { fill = '0'; align = '='; }
        return py_fmt_pad(body, sign, prefix, fill, align ? align : '>',
                          width);
    }
    /* float */
    if (!type) type = prec >= 0 ? 'f' : 'g';
    if (type != 'e' && type != 'E' && type != 'f' && type != 'F'
        && type != 'g' && type != 'G' && type != '%')
        py_die("ValueError: unknown format code for float");
    int neg = signbit(fv) != 0;
    double mag = fabs(fv);
    char body[512];
    if (isnan(fv)) {
        snprintf(body, sizeof body, "%s",
                 (type == 'E' || type == 'F' || type == 'G') ? "NAN" : "nan");
        neg = 0;
    } else if (isinf(fv)) {
        snprintf(body, sizeof body, "%s",
                 (type == 'E' || type == 'F' || type == 'G') ? "INF" : "inf");
    } else {
        long long pr = prec >= 0 ? prec : 6;
        char cspec[32];
        if (type == '%') {
            snprintf(cspec, sizeof cspec, "%%.%lldf", pr);
            snprintf(body, sizeof body, cspec, mag * 100.0);
            size_t bl = strlen(body);
            body[bl] = '%'; body[bl + 1] = '\0';
        } else if (type == 'g' || type == 'G') {
            if (pr == 0) pr = 1;
            snprintf(cspec, sizeof cspec, "%%%s.%lld%c",
                     alt ? "#" : "", pr, type);
            snprintf(body, sizeof body, cspec, mag);
            /* CPython uses e+XX with at least two exponent digits;
               C printf already does. */
        } else {
            snprintf(cspec, sizeof cspec, "%%%s.%lld%c",
                     alt ? "#" : "", pr,
                     type == 'F' ? 'f' : type);
            snprintf(body, sizeof body, cspec, mag);
        }
        if (grouping) {
            /* group integer part */
            char *dot = strchr(body, '.');
            char *exp = strchr(body, 'e');
            if (!exp) exp = strchr(body, 'E');
            char *end_int = dot ? dot : exp ? exp : body + strlen(body);
            /* strip trailing % for grouping calc */
            int pct = body[strlen(body) - 1] == '%';
            if (pct && !dot) end_int = body + strlen(body) - 1;
            long long intlen = end_int - body;
            char intpart[256];
            if (intlen < (long long)sizeof intpart) {
                memcpy(intpart, body, (size_t)intlen);
                intpart[intlen] = '\0';
                char *grouped = py_fmt_group(intpart, grouping, 3);
                char rest[512];
                snprintf(rest, sizeof rest, "%s", end_int);
                snprintf(body, sizeof body, "%s%s", grouped, rest);
            }
        }
    }
    const char *sign = neg ? "-" : sign_opt == '+' ? "+"
                       : sign_opt == ' ' ? " " : "";
    if (zero && !align && !isnan(fv) && !isinf(fv)) { fill = '0'; align = '='; }
    return py_fmt_pad(body, sign, "", fill, align ? align : '>', width);
}
typedef struct { long long i; double f; char *s; } PyVal;
/* %-formatting: kinds per arg: i int, f float, s str-form, r repr-form.
   For %s/%r the caller passes the already-rendered string in .s. */
static PYAOT_UNUSED char *py_percent_format(const char *fmt, long long nargs,
                                            const char *kinds,
                                            PyVal *args) {
    size_t cap = strlen(fmt) + 256, n = 0;
    char *out = (char *)malloc(cap);
    if (!out) py_die("MemoryError");
    out[0] = '\0';
    long long argi = 0;
    for (const char *p = fmt; *p; p++) {
        if (*p != '%') {
            if (n + 2 > cap) { cap *= 2; out = (char *)realloc(out, cap); }
            out[n++] = *p; out[n] = '\0';
            continue;
        }
        p++;
        if (*p == '%') {
            if (n + 2 > cap) { cap *= 2; out = (char *)realloc(out, cap); }
            out[n++] = '%'; out[n] = '\0';
            continue;
        }
        if (!*p) py_die("ValueError: incomplete format");
        /* build an equivalent format spec */
        char spec[64];
        int sn = 0;
        int left = 0, plus = 0, space = 0, zero = 0, alt = 0;
        long long width = -1, prec = -1;
        int have_prec = 0;
        while (*p && strchr("#0- +", *p)) {
            if (*p == '#') alt = 1;
            if (*p == '0') zero = 1;
            if (*p == '-') left = 1;
            if (*p == '+') plus = 1;
            if (*p == ' ') space = 1;
            p++;
        }
        if (*p == '*') {
            if (argi >= nargs) py_die("TypeError: not enough arguments for format string");
            width = args[argi].i; argi++;
            if (width < 0) { left = 1; width = -width; }
            p++;
        } else if (isdigit((unsigned char)*p)) {
            width = 0;
            while (isdigit((unsigned char)*p)) width = width * 10 + (*p++ - '0');
        }
        if (*p == '.') {
            p++; have_prec = 1; prec = 0;
            if (*p == '*') {
                if (argi >= nargs) py_die("TypeError: not enough arguments for format string");
                prec = args[argi].i; argi++;
                if (prec < 0) { have_prec = 0; prec = -1; }
                p++;
            } else {
                while (isdigit((unsigned char)*p)) prec = prec * 10 + (*p++ - '0');
            }
        }
        while (*p == 'h' || *p == 'l' || *p == 'L') p++;
        char conv = *p;
        if (!conv) py_die("ValueError: incomplete format");
        if (!strchr("diouxXeEfFgGcsr a", conv) && conv != 'a')
            py_die("ValueError: unsupported format character");
        if (argi >= nargs)
            py_die("TypeError: not enough arguments for format string");
        PyVal v = args[argi];
        char akind = kinds[argi];
        argi++;
        if (left) spec[sn++] = '<';
        if (plus) spec[sn++] = '+';
        else if (space) spec[sn++] = ' ';
        if (alt) spec[sn++] = '#';
        if (zero && !left) spec[sn++] = '0';
        if (width >= 0) sn += sprintf(spec + sn, "%lld", width);
        char *piece;
        if (conv == 's' || conv == 'r' || conv == 'a') {
            if (have_prec) sn += sprintf(spec + sn, ".%lld", prec);
            spec[sn++] = 's'; spec[sn] = '\0';
            const char *sv = akind == 'i' ? py_int_to_str(v.i)
                             : akind == 'f' ? py_float_to_str(v.f) : v.s;
            piece = py_format_value(2, 0, 0.0, sv, spec);
        } else if (conv == 'c') {
            spec[sn++] = 'c'; spec[sn] = '\0';
            if (akind == 's' || akind == 'r') {
                if (!v.s || strlen(v.s) != 1)
                    py_die("TypeError: %c requires int or char");
                piece = py_format_value(0, (unsigned char)v.s[0], 0.0,
                                        NULL, spec);
            } else {
                piece = py_format_value(0, v.i, 0.0, NULL, spec);
            }
        } else if (strchr("eEfFgG", conv)) {
            if (have_prec) sn += sprintf(spec + sn, ".%lld", prec);
            spec[sn++] = conv; spec[sn] = '\0';
            double dv = akind == 'f' ? v.f : (double)v.i;
            piece = py_format_value(1, 0, dv, NULL, spec);
        } else {
            /* integer conversions; precision = min digits */
            char type = conv == 'i' || conv == 'u' ? 'd' : conv;
            spec[sn++] = type; spec[sn] = '\0';
            long long iv = akind == 'f' ? (long long)v.f : v.i;
            piece = py_format_value(0, iv, 0.0, NULL, spec);
            if (have_prec && prec > 0) {
                /* re-pad digits to precision (sign/prefix aware) */
                char *digits = piece;
                while (*digits == '-' || *digits == '+' || *digits == ' '
                       || (*digits == '0' && (digits[1] == 'x' || digits[1] == 'X')))
                    digits += (*digits == '0') ? 2 : 1;
                long long dlen = (long long)strlen(digits);
                /* count only digit chars at end */
                if (dlen < prec && width < 0) {
                    char *np = (char *)malloc(strlen(piece)
                                              + (size_t)(prec - dlen) + 1);
                    if (!np) py_die("MemoryError");
                    long long pre = digits - piece;
                    memcpy(np, piece, (size_t)pre);
                    memset(np + pre, '0', (size_t)(prec - dlen));
                    strcpy(np + pre + (prec - dlen), digits);
                    piece = np;
                }
            }
            if (conv == 'u' && iv < 0) {
                /* CPython %u of negative prints the negative value */
            }
        }
        size_t plen = strlen(piece);
        if (n + plen + 1 > cap) {
            while (n + plen + 1 > cap) cap *= 2;
            out = (char *)realloc(out, cap);
            if (!out) py_die("MemoryError");
        }
        memcpy(out + n, piece, plen + 1);
        n += plen;
    }
    if (argi < nargs)
        py_die("TypeError: not all arguments converted during string formatting");
    return out;
}

/* msg % tuple(args) where args is a homogeneous list (varargs). */
static PYAOT_UNUSED char *py_percent_format_list(const char *fmt, List *args,
                                                char kind) {
    PyVal *vals = (PyVal *)malloc(sizeof(PyVal) *
                                  (size_t)(args->len ? args->len : 1));
    char *kinds = (char *)malloc((size_t)args->len + 1);
    if (!vals || !kinds) py_die("MemoryError");
    for (long long i = 0; i < args->len; i++) {
        kinds[i] = kind;
        vals[i].i = args->data[i].i;
        vals[i].f = args->data[i].f;
        vals[i].s = args->data[i].s;
    }
    kinds[args->len] = '\0';
    return py_percent_format(fmt, args->len, kinds, vals);
}
static PYAOT_UNUSED char *py_percent_dict(const char *fmt, Dict *d, char value_kind) {
    size_t cap = strlen(fmt) + 256, n = 0;
    char *out = (char *)malloc(cap);
    if (!out) py_die("MemoryError");
    out[0] = '\0';
    for (const char *p = fmt; *p; p++) {
        if (*p != '%') {
            if (n + 2 > cap) { cap *= 2; out = (char *)realloc(out, cap); }
            out[n++] = *p; out[n] = '\0';
            continue;
        }
        const char *start = p;
        p++;
        if (*p == '%') {
            if (n + 2 > cap) { cap *= 2; out = (char *)realloc(out, cap); }
            out[n++] = '%'; out[n] = '\0';
            continue;
        }
        if (*p != '(')
            py_die("TypeError: format requires a mapping");
        const char *close = strchr(p, ')');
        if (!close) py_die("ValueError: incomplete format key");
        char *name = (char *)malloc((size_t)(close - p));
        if (!name) py_die("MemoryError");
        memcpy(name, p + 1, (size_t)(close - p - 1));
        name[close - p - 1] = '\0';
        long long idx = py_dict_find_s(d, name);
        if (idx < 0) py_dict_key_error(py_str_repr(name));
        DictEntry *e = &d->data[idx];
        /* find conversion char */
        const char *q = close + 1;
        while (*q && strchr("#0- +", *q)) q++;
        while (isdigit((unsigned char)*q)) q++;
        if (*q == '.') { q++; while (isdigit((unsigned char)*q)) q++; }
        while (*q == 'h' || *q == 'l' || *q == 'L') q++;
        if (!*q) py_die("ValueError: incomplete format");
        char sub[128];
        size_t sublen = (size_t)(q - start) + 1;
        if (sublen >= sizeof sub) py_die("ValueError: format too long");
        /* rebuild as %<spec> without (name) */
        sub[0] = '%';
        memcpy(sub + 1, close + 1, (size_t)(q - close));
        sub[1 + (q - close)] = '\0';
        PyVal v;
        v.i = e->i; v.f = e->f; v.s = e->s;
        char kind = value_kind == 'b' ? 'i' : value_kind;
        if (kind == 's' && !e->s) e->s = (char *)"";
        char *piece = py_percent_format(sub, 1, &kind, &v);
        size_t plen = strlen(piece);
        if (n + plen + 1 > cap) {
            while (n + plen + 1 > cap) cap *= 2;
            out = (char *)realloc(out, cap);
            if (!out) py_die("MemoryError");
        }
        memcpy(out + n, piece, plen + 1);
        n += plen;
        p = q;
    }
    return out;
}
static PYAOT_UNUSED char *py_type_repr(const char *name) {
    if (!name) return py_strdup("None");
    size_t n = strlen(name) + 16;
    char *out = (char *)malloc(n);
    if (!out) py_die("MemoryError");
    snprintf(out, n, "<class '%s'>", name);
    return out;
}
static PYAOT_UNUSED long long py_int_add(long long a, long long b) {
    long long r;
    if (__builtin_add_overflow(a, b, &r))
        py_die("OverflowError: int overflow (pyaot ints are 64-bit)");
    return r;
}
static PYAOT_UNUSED long long py_int_sub(long long a, long long b) {
    long long r;
    if (__builtin_sub_overflow(a, b, &r))
        py_die("OverflowError: int overflow (pyaot ints are 64-bit)");
    return r;
}
static PYAOT_UNUSED long long py_int_mul(long long a, long long b) {
    long long r;
    if (__builtin_mul_overflow(a, b, &r))
        py_die("OverflowError: int overflow (pyaot ints are 64-bit)");
    return r;
}
static PYAOT_UNUSED long long py_int_neg(long long a) {
    if (a == LLONG_MIN)
        py_die("OverflowError: int overflow (pyaot ints are 64-bit)");
    return -a;
}
static PYAOT_UNUSED char *py_list_to_str(List *l, int kind) {
    size_t cap = 128, n = 0;
    char *buf = (char *)malloc(cap);
    if (!buf) py_die("MemoryError");
    buf[0] = '\0';
    for (long long i = -1; i < l->len; i++) {
        char *piece;
        if (i < 0) {
            piece = py_strdup("[");
        } else {
            char *vr;
            if (kind == 1) vr = py_float_to_str(l->data[i].f);
            else if (kind == 2) vr = py_str_repr(l->data[i].s);
            else if (kind == 3) vr = py_strdup(l->data[i].i ? "True" : "False");
            else vr = py_int_to_str(l->data[i].i);
            size_t plen = strlen(vr) + 4;
            piece = (char *)malloc(plen);
            if (!piece) py_die("MemoryError");
            snprintf(piece, plen, "%s%s", i ? ", " : "", vr);
        }
        size_t plen = strlen(piece);
        if (n + plen + 2 > cap) {
            while (n + plen + 2 > cap) cap *= 2;
            buf = (char *)realloc(buf, cap);
            if (!buf) py_die("MemoryError");
        }
        memcpy(buf + n, piece, plen + 1); n += plen;
    }
    memcpy(buf + n, "]", 2);
    return buf;
}
static PYAOT_UNUSED void py_print_list(List *l, int kind) {
    printf("%s", py_list_to_str(l, kind));
}
static PYAOT_UNUSED char *py_str_upper(const char *s) {
    char *out = py_strdup(s);
    for (char *p = out; *p; p++) if (*p >= 'a' && *p <= 'z') *p -= 32;
    return out;
}
static PYAOT_UNUSED char *py_str_lower(const char *s) {
    char *out = py_strdup(s);
    for (char *p = out; *p; p++) if (*p >= 'A' && *p <= 'Z') *p += 32;
    return out;
}
static PYAOT_UNUSED int py_str_startswith(const char *s, const char *prefix) {
    return strncmp(s, prefix, strlen(prefix)) == 0;
}
static PYAOT_UNUSED int py_str_endswith(const char *s, const char *suffix) {
    size_t n = strlen(s), m = strlen(suffix);
    return n >= m && strcmp(s + n - m, suffix) == 0;
}
static PYAOT_UNUSED long long py_str_find(const char *s, const char *sub) {
    const char *p = strstr(s, sub);
    return p ? (long long)(p - s) : -1;
}
static PYAOT_UNUSED long long py_str_count(const char *s, const char *sub) {
    if (!*sub) return (long long)strlen(s) + 1;
    long long n = 0;
    const char *p = s;
    while ((p = strstr(p, sub)) != NULL) { n++; p += strlen(sub); }
    return n;
}
static PYAOT_UNUSED void py_str_range(long long len, long long *start,
                                      long long *end, int has_end) {
    if (!has_end) *end = len;
    if (*start < 0) { *start += len; if (*start < 0) *start = 0; }
    if (*end < 0) { *end += len; if (*end < 0) *end = 0; }
    if (*end > len) *end = len;
    if (*start > len) *start = len;
}
static PYAOT_UNUSED long long py_str_find_range(const char *s,
                                                const char *sub,
                                                long long start,
                                                long long end,
                                                int has_end, int reverse) {
    long long len = (long long)strlen(s);
    long long slen = (long long)strlen(sub);
    py_str_range(len, &start, &end, has_end);
    if (slen == 0) {
        if (start > end) return -1;
        return reverse ? end : start;
    }
    if (reverse) {
        for (long long i = end - slen; i >= start; i--)
            if (strncmp(s + i, sub, (size_t)slen) == 0) return i;
        return -1;
    }
    for (long long i = start; i + slen <= end; i++)
        if (strncmp(s + i, sub, (size_t)slen) == 0) return i;
    return -1;
}
static PYAOT_UNUSED long long py_str_count_range(const char *s,
                                                 const char *sub,
                                                 long long start,
                                                 long long end,
                                                 int has_end) {
    long long len = (long long)strlen(s);
    long long slen = (long long)strlen(sub);
    py_str_range(len, &start, &end, has_end);
    if (start > end) return 0;
    if (slen == 0) return end - start + 1;
    long long n = 0;
    for (long long i = start; i + slen <= end;) {
        if (strncmp(s + i, sub, (size_t)slen) == 0) { n++; i += slen; }
        else i++;
    }
    return n;
}
static PYAOT_UNUSED int py_str_affix_range(const char *s, const char *affix,
                                           long long start, long long end,
                                           int has_end, int is_prefix) {
    long long len = (long long)strlen(s);
    long long alen = (long long)strlen(affix);
    py_str_range(len, &start, &end, has_end);
    if (end - start < alen) return 0;
    if (is_prefix) return strncmp(s + start, affix, (size_t)alen) == 0;
    return strncmp(s + end - alen, affix, (size_t)alen) == 0;
}
static PYAOT_UNUSED char *py_str_replace(const char *s, const char *old_s,
                                         const char *new_s) {
    if (!*old_s) return py_strdup(s);
    size_t cap = strlen(s) + 1, len = 0;
    char *out = (char *)malloc(cap);
    if (!out) py_die("MemoryError");
    const char *p = s;
    size_t old_len = strlen(old_s), new_len = strlen(new_s);
    while (*p) {
        if (strncmp(p, old_s, old_len) == 0) {
            if (len + new_len + 1 > cap) {
                cap = (len + new_len + 1) * 2;
                out = (char *)realloc(out, cap);
                if (!out) py_die("MemoryError");
            }
            memcpy(out + len, new_s, new_len);
            len += new_len;
            p += old_len;
        } else {
            if (len + 2 > cap) {
                cap *= 2;
                out = (char *)realloc(out, cap);
                if (!out) py_die("MemoryError");
            }
            out[len++] = *p++;
        }
    }
    out[len] = '\0';
    return out;
}
static PYAOT_UNUSED int py_is_space_char(char c) {
    return c == ' ' || c == '\t' || c == '\n' || c == '\r' || c == '\f' || c == '\v';
}
static PYAOT_UNUSED char *py_str_strip(const char *s, const char *chars, int left, int right) {
    const char *start = s;
    const char *end = s + strlen(s);
    if (left) {
        while (*start && (chars ? strchr(chars, *start) != NULL
                                : py_is_space_char(*start))) start++;
    }
    if (right) {
        while (end > start && (chars ? strchr(chars, end[-1]) != NULL
                                     : py_is_space_char(end[-1]))) end--;
    }
    char *out = (char *)malloc((size_t)(end - start) + 1);
    if (!out) py_die("MemoryError");
    memcpy(out, start, (size_t)(end - start));
    out[end - start] = '\0';
    return out;
}
static PYAOT_UNUSED List *py_str_split(const char *s, const char *sep) {
    List *out = py_list_new();
    if (!sep) {
        const char *p = s;
        while (*p) {
            while (*p && py_is_space_char(*p)) p++;
            if (!*p) break;
            const char *start = p;
            while (*p && !py_is_space_char(*p)) p++;
            char *word = (char *)malloc((size_t)(p - start) + 1);
            if (!word) py_die("MemoryError");
            memcpy(word, start, (size_t)(p - start));
            word[p - start] = '\0';
            py_list_append_s(out, word);
        }
        return out;
    }
    if (!*sep) py_die("ValueError: empty separator");
    const char *p = s;
    size_t sep_len = strlen(sep);
    for (;;) {
        const char *hit = strstr(p, sep);
        if (!hit) {
            py_list_append_s(out, py_strdup(p));
            break;
        }
        char *word = (char *)malloc((size_t)(hit - p) + 1);
        if (!word) py_die("MemoryError");
        memcpy(word, p, (size_t)(hit - p));
        word[hit - p] = '\0';
        py_list_append_s(out, word);
        p = hit + sep_len;
    }
    return out;
}
static PYAOT_UNUSED char *py_str_slice_dup(const char *s, long long a,
                                           long long b) {
    char *out = (char *)malloc((size_t)(b - a) + 1);
    if (!out) py_die("MemoryError");
    memcpy(out, s + a, (size_t)(b - a));
    out[b - a] = '\0';
    return out;
}
static PYAOT_UNUSED List *py_str_split_max(const char *s, const char *sep,
                                           long long maxsplit,
                                           int reverse) {
    if (!reverse && maxsplit < 0) return py_str_split(s, sep);
    List *all = py_str_split(s, sep);
    if (maxsplit < 0 || all->len <= maxsplit + 1) return all;
    List *out = py_list_new();
    if (!reverse) {
        for (long long i = 0; i < maxsplit; i++)
            py_list_append_s(out, all->data[i].s);
        /* remainder: rejoin with the separator (or single space for
           whitespace split -- CPython keeps original whitespace run;
           approximated by re-splitting the original below) */
        if (sep) {
            char *joined = py_strdup(all->data[maxsplit].s);
            for (long long i = maxsplit + 1; i < all->len; i++) {
                joined = py_str_concat(joined, sep);
                joined = py_str_concat(joined, all->data[i].s);
            }
            py_list_append_s(out, joined);
        } else {
            const char *cur = s;
            for (long long i = 0; i < maxsplit; i++) {
                while (*cur && py_is_space_char(*cur)) cur++;
                while (*cur && !py_is_space_char(*cur)) cur++;
            }
            while (*cur && py_is_space_char(*cur)) cur++;
            py_list_append_s(out, py_strdup(cur));
        }
        return out;
    }
    long long keep = all->len - maxsplit;
    if (sep) {
        char *joined = py_strdup(all->data[0].s);
        for (long long i = 1; i < keep; i++) {
            joined = py_str_concat(joined, sep);
            joined = py_str_concat(joined, all->data[i].s);
        }
        py_list_append_s(out, joined);
    } else {
        /* whitespace rsplit: first piece is original up to the start
           of the (keep)th-from-end word, trailing space stripped */
        long long total = all->len;
        const char *cur = s + strlen(s);
        for (long long i = 0; i < maxsplit; i++) {
            while (cur > s && py_is_space_char(cur[-1])) cur--;
            while (cur > s && !py_is_space_char(cur[-1])) cur--;
        }
        while (cur > s && py_is_space_char(cur[-1])) cur--;
        (void)total;
        py_list_append_s(out, py_str_slice_dup(s, 0, cur - s));
    }
    for (long long i = keep; i < all->len; i++)
        py_list_append_s(out, all->data[i].s);
    return out;
}
static PYAOT_UNUSED List *py_str_partition(const char *s, const char *sep,
                                           int reverse) {
    if (!*sep) py_die("ValueError: empty separator");
    long long idx = py_str_find_range(s, sep, 0, 0, 0, reverse);
    List *out = py_list_new();
    if (idx < 0) {
        if (reverse) {
            py_list_append_s(out, py_strdup(""));
            py_list_append_s(out, py_strdup(""));
            py_list_append_s(out, py_strdup(s));
        } else {
            py_list_append_s(out, py_strdup(s));
            py_list_append_s(out, py_strdup(""));
            py_list_append_s(out, py_strdup(""));
        }
        return out;
    }
    py_list_append_s(out, py_str_slice_dup(s, 0, idx));
    py_list_append_s(out, py_strdup(sep));
    py_list_append_s(out, py_strdup(s + idx + strlen(sep)));
    return out;
}
static PYAOT_UNUSED List *py_str_splitlines(const char *s, int keepends) {
    List *out = py_list_new();
    long long len = (long long)strlen(s);
    long long start = 0;
    for (long long i = 0; i < len; i++) {
        if (s[i] == '\n' || s[i] == '\r') {
            long long end = i;
            long long next = i + 1;
            if (s[i] == '\r' && next < len && s[next] == '\n') next++;
            py_list_append_s(out, py_str_slice_dup(
                s, start, keepends ? next : end));
            start = next;
            i = next - 1;
        }
    }
    if (start < len)
        py_list_append_s(out, py_str_slice_dup(s, start, len));
    return out;
}
static PYAOT_UNUSED char *py_str_removeprefix(const char *s,
                                              const char *prefix) {
    size_t n = strlen(prefix);
    return py_strdup(strncmp(s, prefix, n) == 0 ? s + n : s);
}
static PYAOT_UNUSED char *py_str_removesuffix(const char *s,
                                              const char *suffix) {
    size_t n = strlen(s), m = strlen(suffix);
    if (m && n >= m && strcmp(s + n - m, suffix) == 0)
        return py_str_slice_dup(s, 0, (long long)(n - m));
    return py_strdup(s);
}
static PYAOT_UNUSED char *py_str_swapcase(const char *s) {
    char *out = py_strdup(s);
    for (char *p = out; *p; p++) {
        if (*p >= 'a' && *p <= 'z') *p -= 32;
        else if (*p >= 'A' && *p <= 'Z') *p += 32;
    }
    return out;
}
static PYAOT_UNUSED char *py_str_join(const char *sep, List *parts) {
    size_t cap = 1;
    for (long long i = 0; i < parts->len; i++)
        cap += strlen(parts->data[i].s) + strlen(sep);
    char *out = (char *)malloc(cap);
    if (!out) py_die("MemoryError");
    out[0] = '\0';
    for (long long i = 0; i < parts->len; i++) {
        if (i) strcat(out, sep);
        strcat(out, parts->data[i].s);
    }
    return out;
}
static PYAOT_UNUSED char *py_str_title(const char *s) {
    char *out = py_strdup(s);
    int prev_alpha = 0;
    for (char *p = out; *p; p++) {
        int alpha = (*p >= 'a' && *p <= 'z') || (*p >= 'A' && *p <= 'Z');
        if (alpha && !prev_alpha && *p >= 'a' && *p <= 'z') *p -= 32;
        if (alpha && prev_alpha && *p >= 'A' && *p <= 'Z') *p += 32;
        prev_alpha = alpha;
    }
    return out;
}
static PYAOT_UNUSED char *py_str_capitalize(const char *s) {
    char *out = py_str_lower(s);
    if (out[0] >= 'a' && out[0] <= 'z') out[0] -= 32;
    return out;
}
static PYAOT_UNUSED int py_str_isdigit(const char *s) {
    if (!*s) return 0;
    for (const char *p = s; *p; p++) if (*p < '0' || *p > '9') return 0;
    return 1;
}
static PYAOT_UNUSED int py_str_isalpha(const char *s) {
    if (!*s) return 0;
    for (const char *p = s; *p; p++)
        if (!((*p >= 'a' && *p <= 'z') || (*p >= 'A' && *p <= 'Z'))) return 0;
    return 1;
}
static PYAOT_UNUSED int py_str_isalnum(const char *s) {
    if (!*s) return 0;
    for (const char *p = s; *p; p++)
        if (!((*p >= 'a' && *p <= 'z') || (*p >= 'A' && *p <= 'Z') ||
              (*p >= '0' && *p <= '9'))) return 0;
    return 1;
}
static PYAOT_UNUSED int py_str_isspace(const char *s) {
    if (!*s) return 0;
    for (const char *p = s; *p; p++) if (!py_is_space_char(*p)) return 0;
    return 1;
}
static PYAOT_UNUSED char *py_str_pad(const char *s, long long width,
                                     const char *fill, int mode) {
    long long n = (long long)strlen(s);
    if (width <= n) return py_strdup(s);
    char f = fill && *fill ? fill[0] : ' ';
    char *out = (char *)malloc((size_t)width + 1);
    if (!out) py_die("MemoryError");
    long long left = mode == 0 ? 0 : mode == 1 ? width - n : (width - n) / 2;
    long long right = width - n - left;
    long long j = 0;
    for (long long i = 0; i < left; i++) out[j++] = f;
    memcpy(out + j, s, (size_t)n);
    j += n;
    for (long long i = 0; i < right; i++) out[j++] = f;
    out[j] = '\0';
    return out;
}
static PYAOT_UNUSED char *py_file_read_all(FILE *f) {
    size_t cap = 4096, len = 0;
    char *buf = (char *)malloc(cap);
    if (!buf) py_die("MemoryError");
    size_t got;
    while ((got = fread(buf + len, 1, cap - len - 1, f)) > 0) {
        len += got;
        if (cap - len - 1 == 0) {
            cap *= 2;
            buf = (char *)realloc(buf, cap);
            if (!buf) py_die("MemoryError");
        }
    }
    buf[len] = '\0';
    return buf;
}
static PYAOT_UNUSED char *py_file_readline(FILE *f) {
    size_t cap = 256, len = 0;
    char *buf = (char *)malloc(cap);
    if (!buf) py_die("MemoryError");
    int ch;
    while ((ch = fgetc(f)) != EOF) {
        if (len + 2 > cap) {
            cap *= 2;
            buf = (char *)realloc(buf, cap);
            if (!buf) py_die("MemoryError");
        }
        buf[len++] = (char)ch;
        if (ch == '\n') break;
    }
    buf[len] = '\0';
    return buf;
}
static PYAOT_UNUSED PyBytes *py_file_read_bytes(FILE *f, long long size) {
    PyBytes *b = py_bytes_alloc(0, 0);
    unsigned char chunk[4096];
    while (size < 0 || b->len < size) {
        size_t want = sizeof chunk;
        if (size >= 0 && size - b->len < (long long)want)
            want = (size_t)(size - b->len);
        size_t got = fread(chunk, 1, want, f);
        if (got == 0) break;
        py_bytes_reserve(b, b->len + (long long)got);
        memcpy(b->data + b->len, chunk, got);
        b->len += (long long)got;
    }
    return b;
}
static PYAOT_UNUSED PyBytes *py_file_readline_bytes(FILE *f) {
    PyBytes *b = py_bytes_alloc(0, 0);
    int ch;
    while ((ch = fgetc(f)) != EOF) {
        py_bytes_append_byte(b, ch);
        if (ch == '\n') break;
    }
    return b;
}
static PYAOT_UNUSED FILE *py_open_file(const char *path, const char *mode) {
    FILE *f = fopen(path, mode);
    if (!f) {
        size_t n = strlen(path) + 40;
        char *msg = (char *)malloc(n);
        if (!msg) py_die("MemoryError");
        snprintf(msg, n, "FileNotFoundError: %s", path);
        py_die(msg);
    }
    return f;
}
static PYAOT_UNUSED char *py_chr(long long n) {
    if (n < 0 || n > 0x10FFFF)
        py_die("ValueError: chr() arg not in range(0x110000)");
    char *s = (char *)malloc(5);
    if (!s) py_die("MemoryError");
    unsigned int cp = (unsigned int)n;
    if (cp < 0x80) { s[0] = (char)cp; s[1] = '\0'; }
    else if (cp < 0x800) {
        s[0] = (char)(0xC0 | (cp >> 6));
        s[1] = (char)(0x80 | (cp & 0x3F)); s[2] = '\0';
    } else if (cp < 0x10000) {
        s[0] = (char)(0xE0 | (cp >> 12));
        s[1] = (char)(0x80 | ((cp >> 6) & 0x3F));
        s[2] = (char)(0x80 | (cp & 0x3F)); s[3] = '\0';
    } else {
        s[0] = (char)(0xF0 | (cp >> 18));
        s[1] = (char)(0x80 | ((cp >> 12) & 0x3F));
        s[2] = (char)(0x80 | ((cp >> 6) & 0x3F));
        s[3] = (char)(0x80 | (cp & 0x3F)); s[4] = '\0';
    }
    return s;
}
static PYAOT_UNUSED long long py_ord(const char *s) {
    const unsigned char *u = (const unsigned char *)s;
    if (!u[0]) py_die("TypeError: ord() expected a character");
    if (u[0] < 0x80) return u[0];
    if ((u[0] & 0xE0) == 0xC0 && u[1])
        return ((u[0] & 0x1F) << 6) | (u[1] & 0x3F);
    if ((u[0] & 0xF0) == 0xE0 && u[1] && u[2])
        return ((u[0] & 0x0F) << 12) | ((u[1] & 0x3F) << 6) | (u[2] & 0x3F);
    if ((u[0] & 0xF8) == 0xF0 && u[1] && u[2] && u[3])
        return ((u[0] & 0x07) << 18) | ((u[1] & 0x3F) << 12) |
               ((u[2] & 0x3F) << 6) | (u[3] & 0x3F);
    return u[0];
}
static PYAOT_UNUSED long long py_str_to_int(const char *s, long long base) {
    if (base != 0 && (base < 2 || base > 36))
        py_die("ValueError: int() base must be >= 2 and <= 36, or 0");
    const char *p = s;
    while (py_is_space_char(*p)) p++;
    int neg = 0;
    if (*p == '+' || *p == '-') { neg = *p == '-'; p++; }
    if (base == 0) {
        base = 10;
        if (p[0] == '0' && (p[1] == 'x' || p[1] == 'X')) base = 16;
        else if (p[0] == '0' && (p[1] == 'o' || p[1] == 'O')) base = 8;
        else if (p[0] == '0' && (p[1] == 'b' || p[1] == 'B')) base = 2;
    }
    if (base == 16 && p[0] == '0' && (p[1] == 'x' || p[1] == 'X')) p += 2;
    else if (base == 8 && p[0] == '0' && (p[1] == 'o' || p[1] == 'O')) p += 2;
    else if (base == 2 && p[0] == '0' && (p[1] == 'b' || p[1] == 'B')) p += 2;
    if (!*p) py_die("ValueError: invalid literal for int()");
    unsigned long long v = 0;
    int any = 0;
    for (; *p; p++) {
        if (*p == '_') continue;
        if (py_is_space_char(*p)) {
            while (py_is_space_char(*p)) p++;
            if (*p) py_die("ValueError: invalid literal for int()");
            break;
        }
        int digit;
        if (*p >= '0' && *p <= '9') digit = *p - '0';
        else if (*p >= 'a' && *p <= 'z') digit = *p - 'a' + 10;
        else if (*p >= 'A' && *p <= 'Z') digit = *p - 'A' + 10;
        else py_die("ValueError: invalid literal for int()");
        if (digit >= base) py_die("ValueError: invalid literal for int()");
        v = v * (unsigned long long)base + (unsigned long long)digit;
        any = 1;
    }
    if (!any) py_die("ValueError: invalid literal for int()");
    return neg ? -(long long)v : (long long)v;
}
static PYAOT_UNUSED char *py_int_base(long long n, int base, const char *prefix) {
    char buf[80];
    if (base == 16) snprintf(buf, sizeof buf, "%s%llx", prefix, n < 0 ? -n : n);
    else if (base == 8) snprintf(buf, sizeof buf, "%s%llo", prefix, n < 0 ? -n : n);
    else {
        char digits[70]; int j = 0;
        unsigned long long v = n < 0 ? (unsigned long long)(-n) : (unsigned long long)n;
        if (v == 0) digits[j++] = '0';
        while (v) { digits[j++] = (char)('0' + (v & 1)); v >>= 1; }
        int k = snprintf(buf, sizeof buf, "%s", prefix);
        while (j > 0) buf[k++] = digits[--j];
        buf[k] = '\0';
    }
    if (n < 0) {
        char out[84];
        snprintf(out, sizeof out, "-%s", buf);
        return py_strdup(out);
    }
    return py_strdup(buf);
}
static PYAOT_UNUSED char *py_set_to_str(List *l, int kind) {
    if (l->len == 0) return py_strdup("set()");
    char *inner = py_list_to_str(l, kind);
    size_t n = strlen(inner);
    char *out = (char *)malloc(n + 1);
    if (!out) py_die("MemoryError");
    out[0] = '{';
    memcpy(out + 1, inner + 1, n - 2);
    out[n - 1] = '}';
    out[n] = '\0';
    return out;
}
/* ---- standard-library shims: sys / os / os.path / time / random /
   uuid / json / base64 ---- */
static int py_argc = 0;
static char **py_argv = NULL;
static PYAOT_UNUSED List *py_sys_argv(void) {
    static List *cached = NULL;
    if (!cached) {
        cached = py_list_new();
        for (int i = 0; i < py_argc; i++)
            py_list_append_s(cached, py_strdup(py_argv[i]));
    }
    return cached;
}
static PYAOT_UNUSED const char *py_sys_byteorder(void) {
    unsigned short one = 1;
    return *(unsigned char *)&one ? "little" : "big";
}
typedef struct { char *buf; size_t len; size_t cap; } PyBuf;
static PYAOT_UNUSED void py_buf_init(PyBuf *b) {
    b->cap = 64; b->len = 0;
    b->buf = (char *)malloc(b->cap);
    if (!b->buf) py_die("MemoryError");
    b->buf[0] = '\0';
}
static PYAOT_UNUSED void py_buf_putn(PyBuf *b, const char *s, size_t n) {
    if (b->len + n + 1 > b->cap) {
        while (b->len + n + 1 > b->cap) b->cap *= 2;
        b->buf = (char *)realloc(b->buf, b->cap);
        if (!b->buf) py_die("MemoryError");
    }
    memcpy(b->buf + b->len, s, n);
    b->len += n;
    b->buf[b->len] = '\0';
}
static PYAOT_UNUSED void py_buf_puts(PyBuf *b, const char *s) {
    py_buf_putn(b, s, strlen(s));
}
static PYAOT_UNUSED void py_buf_putc(PyBuf *b, char c) { py_buf_putn(b, &c, 1); }
static PYAOT_UNUSED void py_os_error(const char *path) {
    int e = errno;
    size_t n = strlen(path) + 128;
    char *msg = (char *)malloc(n);
    if (!msg) py_die("MemoryError");
    snprintf(msg, n, "OSError: [Errno %d] %s: '%s'", e, strerror(e), path);
    py_die(msg);
}
extern char **environ;
static PYAOT_UNUSED char *py_getenv_or(const char *name, const char *def) {
    const char *v = getenv(name);
    return py_strdup(v ? v : def);
}
static PYAOT_UNUSED int py_environ_contains(const char *name) {
    return getenv(name) != NULL;
}
static PYAOT_UNUSED long long py_environ_len(void) {
    long long n = 0;
    if (environ) while (environ[n]) n++;
    return n;
}
static PYAOT_UNUSED char *py_environ_required(const char *name) {
    const char *v = getenv(name);
    if (!v) py_dict_key_error(name);
    return py_strdup(v);
}
static PYAOT_UNUSED char *py_getcwd_str(void) {
    size_t cap = 256;
    for (;;) {
        char *buf = (char *)malloc(cap);
        if (!buf) py_die("MemoryError");
        if (getcwd(buf, cap)) return buf;
        free(buf);
        if (errno != ERANGE) py_os_error(".");
        cap *= 2;
    }
}
static PYAOT_UNUSED long long py_cpu_count(void) {
    long n = sysconf(_SC_NPROCESSORS_ONLN);
    return n > 0 ? (long long)n : 1;
}
static PYAOT_UNUSED List *py_listdir(const char *path) {
    DIR *d = opendir(path);
    if (!d) py_os_error(path);
    List *out = py_list_new();
    struct dirent *ent;
    while ((ent = readdir(d)) != NULL) {
        if (strcmp(ent->d_name, ".") == 0 || strcmp(ent->d_name, "..") == 0)
            continue;
        py_list_append_s(out, py_strdup(ent->d_name));
    }
    closedir(d);
    return out;
}
static PYAOT_UNUSED void py_mkdir_one(const char *path) {
    if (mkdir(path, 0777) != 0) py_os_error(path);
}
static PYAOT_UNUSED void py_makedirs(const char *path, int exist_ok) {
    if (!*path) py_os_error(path);
    char *tmp = py_strdup(path);
    size_t n = strlen(tmp);
    while (n > 1 && tmp[n - 1] == '/') tmp[--n] = '\0';
    for (size_t i = 1; i < n; i++) {
        if (tmp[i] == '/') {
            tmp[i] = '\0';
            if (mkdir(tmp, 0777) != 0 && errno != EEXIST) py_os_error(path);
            tmp[i] = '/';
        }
    }
    if (mkdir(tmp, 0777) != 0) {
        if (!(exist_ok && errno == EEXIST)) py_os_error(path);
        struct stat st;
        if (stat(tmp, &st) != 0 || !S_ISDIR(st.st_mode)) py_os_error(path);
    }
}
static PYAOT_UNUSED void py_remove_file(const char *path) {
    if (unlink(path) != 0) py_os_error(path);
}
static PYAOT_UNUSED void py_rmdir_one(const char *path) {
    if (rmdir(path) != 0) py_os_error(path);
}
static PYAOT_UNUSED void py_rename_path(const char *src, const char *dst) {
    if (rename(src, dst) != 0) py_os_error(src);
}
static PYAOT_UNUSED void py_chdir_path(const char *path) {
    if (chdir(path) != 0) py_os_error(path);
}
/* os.stat()/lstat() subset: 10-tuple of ints (st_mode, st_ino,
   st_dev, st_nlink, st_uid, st_gid, st_size, st_atime, st_mtime,
   st_ctime); CPython returns a stat_result with attributes and
   float times -- documented deviation. */
static PYAOT_UNUSED List *py_os_stat(const char *path, int follow) {
    struct stat st;
    int rc = follow ? stat(path, &st) : lstat(path, &st);
    if (rc != 0) py_os_error(path);
    List *out = py_list_new();
    py_list_append_i(out, (long long)st.st_mode);
    py_list_append_i(out, (long long)st.st_ino);
    py_list_append_i(out, (long long)st.st_dev);
    py_list_append_i(out, (long long)st.st_nlink);
    py_list_append_i(out, (long long)st.st_uid);
    py_list_append_i(out, (long long)st.st_gid);
    py_list_append_i(out, (long long)st.st_size);
    py_list_append_i(out, (long long)st.st_atime);
    py_list_append_i(out, (long long)st.st_mtime);
    py_list_append_i(out, (long long)st.st_ctime);
    return out;
}
/* os.path, POSIX semantics (posixpath) */
static PYAOT_UNUSED char *py_path_join2(const char *a, const char *b) {
    if (b[0] == '/') return py_strdup(b);
    if (!*a) return py_strdup(b);
    PyBuf out; py_buf_init(&out);
    py_buf_puts(&out, a);
    if (a[strlen(a) - 1] != '/') py_buf_putc(&out, '/');
    py_buf_puts(&out, b);
    return out.buf;
}
static PYAOT_UNUSED void py_path_split(const char *p, char **head, char **tail) {
    const char *slash = strrchr(p, '/');
    long long i = slash ? (long long)(slash - p) + 1 : 0;
    char *h = (char *)malloc((size_t)i + 1);
    if (!h) py_die("MemoryError");
    memcpy(h, p, (size_t)i); h[i] = '\0';
    long long hn = i;
    while (hn > 0 && h[hn - 1] == '/') hn--;
    if (hn > 0) h[hn] = '\0';  /* all-slashes head keeps its slashes */
    *head = h;
    *tail = py_strdup(p + i);
}
static PYAOT_UNUSED char *py_path_basename(const char *p) {
    char *h, *t; py_path_split(p, &h, &t); return t;
}
static PYAOT_UNUSED char *py_path_dirname(const char *p) {
    char *h, *t; py_path_split(p, &h, &t); return h;
}
static PYAOT_UNUSED void py_path_splitext(const char *p, char **root, char **ext) {
    const char *slash = strrchr(p, '/');
    long long sep = slash ? (long long)(slash - p) : -1;
    long long dot = -1;
    for (long long i = (long long)strlen(p) - 1; i > sep; i--)
        if (p[i] == '.') { dot = i; break; }
    long long j = sep + 1;
    while (j < (long long)strlen(p) && p[j] == '.') j++;
    if (dot < j) dot = -1;  /* leading dots of the basename don't count */
    if (dot < 0) { *root = py_strdup(p); *ext = py_strdup(""); return; }
    char *r = (char *)malloc((size_t)dot + 1);
    if (!r) py_die("MemoryError");
    memcpy(r, p, (size_t)dot); r[dot] = '\0';
    *root = r;
    *ext = py_strdup(p + dot);
}
static PYAOT_UNUSED int py_path_exists(const char *p) {
    struct stat st; return stat(p, &st) == 0;
}
static PYAOT_UNUSED int py_path_isfile(const char *p) {
    struct stat st; return stat(p, &st) == 0 && S_ISREG(st.st_mode);
}
static PYAOT_UNUSED int py_path_isdir(const char *p) {
    struct stat st; return stat(p, &st) == 0 && S_ISDIR(st.st_mode);
}
static PYAOT_UNUSED long long py_path_getsize(const char *p) {
    struct stat st;
    if (stat(p, &st) != 0) py_os_error(p);
    return (long long)st.st_size;
}
static PYAOT_UNUSED char *py_path_normpath(const char *p) {
    if (!*p) return py_strdup(".");
    int absolute = p[0] == '/';
    int double_slash = absolute && p[1] == '/' && p[2] != '/';
    List *parts = py_list_new();
    const char *cur = p;
    while (*cur) {
        while (*cur == '/') cur++;
        if (!*cur) break;
        const char *start = cur;
        while (*cur && *cur != '/') cur++;
        size_t len = (size_t)(cur - start);
        if (len == 1 && start[0] == '.') continue;
        if (len == 2 && start[0] == '.' && start[1] == '.') {
            if (parts->len > 0 &&
                strcmp(parts->data[parts->len - 1].s, "..") != 0) {
                parts->len--;
                continue;
            }
            if (absolute) continue;
        }
        char *comp = (char *)malloc(len + 1);
        if (!comp) py_die("MemoryError");
        memcpy(comp, start, len); comp[len] = '\0';
        py_list_append_s(parts, comp);
    }
    PyBuf out; py_buf_init(&out);
    if (absolute) py_buf_puts(&out, double_slash ? "//" : "/");
    for (long long i = 0; i < parts->len; i++) {
        if (i) py_buf_putc(&out, '/');
        py_buf_puts(&out, parts->data[i].s);
    }
    if (out.len == 0) py_buf_putc(&out, '.');
    return out.buf;
}
static PYAOT_UNUSED char *py_path_abspath(const char *p) {
    if (p[0] == '/') return py_path_normpath(p);
    char *cwd = py_getcwd_str();
    char *joined = py_path_join2(cwd, p);
    return py_path_normpath(joined);
}
static PYAOT_UNUSED char *py_path_expanduser(const char *p) {
    if (p[0] != '~' || (p[1] != '\0' && p[1] != '/'))
        return py_strdup(p);  /* ~user is not resolved (documented) */
    const char *home = getenv("HOME");
    if (!home || !*home) return py_strdup(p);
    PyBuf out; py_buf_init(&out);
    py_buf_puts(&out, home);
    py_buf_puts(&out, p + 1);
    return out.buf;
}
/* time */
static PYAOT_UNUSED double py_clock_seconds(int which) {
    struct timespec ts;
    clock_gettime(which ? CLOCK_MONOTONIC : CLOCK_REALTIME, &ts);
    return (double)ts.tv_sec + (double)ts.tv_nsec / 1e9;
}
static PYAOT_UNUSED long long py_clock_ns(int which) {
    struct timespec ts;
    clock_gettime(which ? CLOCK_MONOTONIC : CLOCK_REALTIME, &ts);
    return (long long)ts.tv_sec * 1000000000LL + (long long)ts.tv_nsec;
}
static PYAOT_UNUSED void py_sleep_seconds(double seconds) {
    if (seconds < 0) py_die("ValueError: sleep length must be non-negative");
    struct timespec req;
    req.tv_sec = (time_t)seconds;
    req.tv_nsec = (long)((seconds - (double)req.tv_sec) * 1e9);
    while (nanosleep(&req, &req) != 0 && errno == EINTR) { }
}
/* os extras + os.path extras (POSIX semantics) */
static PYAOT_UNUSED char *py_readlink_str(const char *path) {
    size_t cap = 256;
    for (;;) {
        char *buf = (char *)malloc(cap);
        if (!buf) py_die("MemoryError");
        ssize_t n = readlink(path, buf, cap - 1);
        if (n < 0) { free(buf); py_os_error(path); }
        if ((size_t)n < cap - 1) { buf[n] = '\0'; return buf; }
        free(buf); cap *= 2;
    }
}
static PYAOT_UNUSED void py_symlink_path(const char *src, const char *dst) {
    if (symlink(src, dst) != 0) py_os_error(dst);
}
static PYAOT_UNUSED int py_access_path(const char *path, long long mode) {
    return access(path, (int)mode) == 0;
}
static PYAOT_UNUSED void py_chmod_path(const char *path, long long mode) {
    if (chmod(path, (mode_t)mode) != 0) py_os_error(path);
}
static PYAOT_UNUSED void py_utime_path(const char *path, double atime,
                                       double mtime, int has_times) {
    if (!has_times) {
        if (utimensat(AT_FDCWD, path, NULL, 0) != 0) py_os_error(path);
        return;
    }
    struct timespec ts[2];
    ts[0].tv_sec = (time_t)atime;
    ts[0].tv_nsec = (long)((atime - (double)ts[0].tv_sec) * 1e9);
    ts[1].tv_sec = (time_t)mtime;
    ts[1].tv_nsec = (long)((mtime - (double)ts[1].tv_sec) * 1e9);
    if (utimensat(AT_FDCWD, path, ts, 0) != 0) py_os_error(path);
}
static PYAOT_UNUSED double py_path_time(const char *p, int which) {
    struct stat st;
    if (stat(p, &st) != 0) py_os_error(p);
    struct timespec ts = which == 0 ? st.st_mtim
                         : which == 1 ? st.st_atim : st.st_ctim;
    return (double)ts.tv_sec + (double)ts.tv_nsec / 1e9;
}
static PYAOT_UNUSED int py_path_islink(const char *p) {
    struct stat st; return lstat(p, &st) == 0 && S_ISLNK(st.st_mode);
}
static PYAOT_UNUSED char *py_path_realpath(const char *p) {
    char *r = realpath(p, NULL);
    if (r) return r;
    /* CPython realpath(strict=False) resolves as much as exists. */
    return py_path_abspath(p);
}
static PYAOT_UNUSED char *py_path_expandvars(const char *p) {
    PyBuf out; py_buf_init(&out);
    for (size_t i = 0; p[i]; i++) {
        if (p[i] == '$' && p[i + 1] == '{') {
            const char *close = strchr(p + i + 2, '}');
            if (close) {
                size_t n = (size_t)(close - (p + i + 2));
                char *name = (char *)malloc(n + 1);
                memcpy(name, p + i + 2, n); name[n] = '\0';
                const char *v = getenv(name);
                if (v) py_buf_puts(&out, v);
                else py_buf_putn(&out, p + i, n + 3);
                free(name); i += n + 2; continue;
            }
        }
        if (p[i] == '$' && (isalpha((unsigned char)p[i + 1]) ||
                             p[i + 1] == '_')) {
            size_t j = i + 1;
            while (isalnum((unsigned char)p[j]) || p[j] == '_') j++;
            char *name = (char *)malloc(j - i);
            memcpy(name, p + i + 1, j - i - 1); name[j - i - 1] = '\0';
            const char *v = getenv(name);
            if (v) py_buf_puts(&out, v);
            else py_buf_putn(&out, p + i, j - i);
            free(name); i = j - 1; continue;
        }
        py_buf_putc(&out, p[i]);
    }
    return out.buf;
}
static PYAOT_UNUSED List *py_path_components(const char *abs_path) {
    List *parts = py_list_new();
    const char *cur = abs_path;
    while (*cur) {
        while (*cur == '/') cur++;
        if (!*cur) break;
        const char *start = cur;
        while (*cur && *cur != '/') cur++;
        size_t len = (size_t)(cur - start);
        char *comp = (char *)malloc(len + 1);
        memcpy(comp, start, len); comp[len] = '\0';
        py_list_append_s(parts, comp);
    }
    return parts;
}
static PYAOT_UNUSED char *py_path_relpath(const char *path,
                                           const char *start) {
    int path_abs = path[0] == '/', start_abs = start[0] == '/';
    if (path_abs != start_abs)
        py_die("ValueError: Can't mix absolute and relative paths");
    char *pa = py_path_abspath(path);
    char *sa = py_path_abspath(start);
    List *pp = py_path_components(pa);
    List *sp = py_path_components(sa);
    long long common = 0;
    while (common < pp->len && common < sp->len &&
           strcmp(pp->data[common].s, sp->data[common].s) == 0)
        common++;
    PyBuf out; py_buf_init(&out);
    for (long long i = common; i < sp->len; i++) {
        if (out.len) py_buf_putc(&out, '/');
        py_buf_puts(&out, "..");
    }
    for (long long i = common; i < pp->len; i++) {
        if (out.len) py_buf_putc(&out, '/');
        py_buf_puts(&out, pp->data[i].s);
    }
    if (out.len == 0) py_buf_putc(&out, '.');
    return out.buf;
}
static PYAOT_UNUSED char *py_path_commonpath(List *paths) {
    if (!paths || paths->len == 0)
        py_die("ValueError: commonpath() arg is an empty sequence");
    int absolute = paths->data[0].s[0] == '/';
    List *common = py_path_components(
        py_path_normpath(paths->data[0].s));
    /* normpath of a relative path keeps leading ../ components; split
       them back in by re-splitting the normalised string. */
    for (long long k = 1; k < paths->len; k++) {
        const char *p = paths->data[k].s;
        if ((p[0] == '/') != absolute)
            py_die("ValueError: Can't mix absolute and relative paths");
        List *parts = py_path_components(py_path_normpath(p));
        long long n = 0;
        while (n < common->len && n < parts->len &&
               strcmp(common->data[n].s, parts->data[n].s) == 0)
            n++;
        common->len = n;
    }
    PyBuf out; py_buf_init(&out);
    if (absolute) py_buf_putc(&out, '/');
    for (long long i = 0; i < common->len; i++) {
        if (i) py_buf_putc(&out, '/');
        py_buf_puts(&out, common->data[i].s);
    }
    if (out.len == 0) py_buf_putc(&out, '.');
    return out.buf;
}
/* time.struct_time as a 9-tuple of ints (tm_wday Mon=0, tm_yday 1-based) */
static PYAOT_UNUSED List *py_time_tuple(double secs, int utc, int has_secs) {
    time_t t = has_secs ? (time_t)secs : time(NULL);
    struct tm tmv;
    if (utc) gmtime_r(&t, &tmv); else localtime_r(&t, &tmv);
    List *out = py_list_new();
    py_list_append_i(out, tmv.tm_year + 1900);
    py_list_append_i(out, tmv.tm_mon + 1);
    py_list_append_i(out, tmv.tm_mday);
    py_list_append_i(out, tmv.tm_hour);
    py_list_append_i(out, tmv.tm_min);
    py_list_append_i(out, tmv.tm_sec);
    py_list_append_i(out, (tmv.tm_wday + 6) % 7);
    py_list_append_i(out, tmv.tm_yday + 1);
    py_list_append_i(out, tmv.tm_isdst);
    return out;
}
static PYAOT_UNUSED void py_tm_from_list(List *l, struct tm *tmv) {
    memset(tmv, 0, sizeof(*tmv));
    long long v[9] = {1970, 1, 1, 0, 0, 0, 0, 1, -1};
    for (int i = 0; i < 9 && i < l->len; i++) v[i] = l->data[i].i;
    tmv->tm_year = (int)v[0] - 1900; tmv->tm_mon = (int)v[1] - 1;
    tmv->tm_mday = (int)v[2]; tmv->tm_hour = (int)v[3];
    tmv->tm_min = (int)v[4]; tmv->tm_sec = (int)v[5];
    tmv->tm_wday = (int)((v[6] + 1) % 7); tmv->tm_yday = (int)v[7] - 1;
    tmv->tm_isdst = (int)v[8];
}
static PYAOT_UNUSED char *py_time_strftime(const char *fmt, List *l) {
    struct tm tmv; py_tm_from_list(l, &tmv);
    size_t cap = 256;
    for (;;) {
        char *buf = (char *)malloc(cap);
        if (!buf) py_die("MemoryError");
        size_t n = strftime(buf, cap, fmt, &tmv);
        if (n > 0 || cap > 65536) { buf[n] = '\0'; return buf; }
        free(buf); cap *= 2;
    }
}
static PYAOT_UNUSED List *py_time_strptime(const char *s, const char *fmt) {
    struct tm tmv; memset(&tmv, 0, sizeof(tmv));
    tmv.tm_mday = 1; tmv.tm_isdst = -1;
    char *rest = strptime(s, fmt, &tmv);
    if (!rest || *rest)
        py_die("ValueError: time data does not match format");
    /* strptime leaves yday/wday unset on some libcs; normalise via mktime
       in UTC-independent way: recompute from date fields. */
    List *out = py_list_new();
    py_list_append_i(out, tmv.tm_year + 1900);
    py_list_append_i(out, tmv.tm_mon + 1);
    py_list_append_i(out, tmv.tm_mday);
    py_list_append_i(out, tmv.tm_hour);
    py_list_append_i(out, tmv.tm_min);
    py_list_append_i(out, tmv.tm_sec);
    py_list_append_i(out, (tmv.tm_wday + 6) % 7);
    py_list_append_i(out, tmv.tm_yday + 1);
    py_list_append_i(out, tmv.tm_isdst);
    return out;
}
static PYAOT_UNUSED double py_time_mktime(List *l) {
    struct tm tmv; py_tm_from_list(l, &tmv);
    return (double)mktime(&tmv);
}
static PYAOT_UNUSED char *py_time_asctime(List *l, int has_tuple) {
    struct tm tmv;
    if (has_tuple) py_tm_from_list(l, &tmv);
    else { time_t t = time(NULL); localtime_r(&t, &tmv); }
    char buf[64];
    if (!strftime(buf, sizeof buf, "%a %b %e %H:%M:%S %Y", &tmv))
        return py_strdup("");
    return py_strdup(buf);
}
/* random: MT19937 with CPython-compatible seeding/output, so
   seed(n); random()/randint()/uniform()/choice() match CPython. */
static uint32_t py_mt[624];
static int py_mt_index = 625;  /* >624: not seeded yet */
static PYAOT_UNUSED void py_mt_init_genrand(uint32_t s) {
    py_mt[0] = s;
    for (int i = 1; i < 624; i++)
        py_mt[i] = 1812433253U * (py_mt[i - 1] ^ (py_mt[i - 1] >> 30))
                   + (uint32_t)i;
    py_mt_index = 624;
}
static PYAOT_UNUSED void py_mt_init_by_array(const uint32_t *key, int key_length) {
    py_mt_init_genrand(19650218U);
    int i = 1, j = 0;
    int k = key_length > 624 ? key_length : 624;
    for (; k; k--) {
        py_mt[i] = (py_mt[i] ^ ((py_mt[i - 1] ^ (py_mt[i - 1] >> 30)) * 1664525U))
                   + key[j] + (uint32_t)j;
        i++; j++;
        if (i >= 624) { py_mt[0] = py_mt[623]; i = 1; }
        if (j >= key_length) j = 0;
    }
    for (k = 623; k; k--) {
        py_mt[i] = (py_mt[i] ^ ((py_mt[i - 1] ^ (py_mt[i - 1] >> 30)) * 1566083941U))
                   - (uint32_t)i;
        i++;
        if (i >= 624) { py_mt[0] = py_mt[623]; i = 1; }
    }
    py_mt[0] = 0x80000000U;
    py_mt_index = 624;
}
static PYAOT_UNUSED void py_random_seed_ll(long long seed) {
    unsigned long long v = seed < 0
        ? (unsigned long long)(-(seed + 1)) + 1ULL
        : (unsigned long long)seed;
    uint32_t key[2];
    int n = 0;
    if (v == 0) key[n++] = 0;
    while (v) { key[n++] = (uint32_t)(v & 0xffffffffULL); v >>= 32; }
    py_mt_init_by_array(key, n);
}
static PYAOT_UNUSED int py_read_urandom(unsigned char *buf, size_t n) {
    FILE *f = fopen("/dev/urandom", "rb");
    if (!f) return 0;
    size_t got = fread(buf, 1, n, f);
    fclose(f);
    return got == n;
}
static PYAOT_UNUSED void py_random_seed_entropy(void) {
    unsigned char bytes[32];
    uint32_t key[8];
    if (py_read_urandom(bytes, sizeof bytes)) {
        memcpy(key, bytes, sizeof key);
    } else {
        unsigned long long v = (unsigned long long)py_clock_ns(0)
            ^ ((unsigned long long)(unsigned int)getpid() << 32);
        for (int i = 0; i < 8; i++) {
            v = v * 6364136223846793005ULL + 1442695040888963407ULL;
            key[i] = (uint32_t)(v >> 32);
        }
    }
    py_mt_init_by_array(key, 8);
}
static PYAOT_UNUSED uint32_t py_mt_uint32(void) {
    static const uint32_t mag01[2] = {0U, 0x9908b0dfU};
    if (py_mt_index >= 624) {
        if (py_mt_index > 624) py_random_seed_entropy();
        int kk;
        for (kk = 0; kk < 624 - 397; kk++) {
            uint32_t y = (py_mt[kk] & 0x80000000U) | (py_mt[kk + 1] & 0x7fffffffU);
            py_mt[kk] = py_mt[kk + 397] ^ (y >> 1) ^ mag01[y & 1U];
        }
        for (; kk < 623; kk++) {
            uint32_t y = (py_mt[kk] & 0x80000000U) | (py_mt[kk + 1] & 0x7fffffffU);
            py_mt[kk] = py_mt[kk + (397 - 624)] ^ (y >> 1) ^ mag01[y & 1U];
        }
        uint32_t y = (py_mt[623] & 0x80000000U) | (py_mt[0] & 0x7fffffffU);
        py_mt[623] = py_mt[396] ^ (y >> 1) ^ mag01[y & 1U];
        py_mt_index = 0;
    }
    uint32_t y = py_mt[py_mt_index++];
    y ^= y >> 11;
    y ^= (y << 7) & 0x9d2c5680U;
    y ^= (y << 15) & 0xefc60000U;
    y ^= y >> 18;
    return y;
}
static PYAOT_UNUSED double py_random_random(void) {
    uint32_t a = py_mt_uint32() >> 5;
    uint32_t b = py_mt_uint32() >> 6;
    return ((double)a * 67108864.0 + (double)b) * (1.0 / 9007199254740992.0);
}
static PYAOT_UNUSED unsigned long long py_random_getrandbits(int k) {
    if (k <= 0) return 0;
    if (k <= 32) return (unsigned long long)(py_mt_uint32() >> (32 - k));
    unsigned long long result = 0;
    int shift = 0;
    while (k > 0) {
        uint32_t r = py_mt_uint32();
        if (k < 32) r >>= (32 - k);
        result |= (unsigned long long)r << shift;
        shift += 32;
        k -= 32;
    }
    return result;
}
static PYAOT_UNUSED long long py_random_randbelow(long long n) {
    if (n <= 0) py_die("ValueError: randbelow() argument must be positive");
    int k = 0;
    for (unsigned long long v = (unsigned long long)n; v; v >>= 1) k++;
    for (;;) {
        unsigned long long r = py_random_getrandbits(k);
        if (r < (unsigned long long)n) return (long long)r;
    }
}
static PYAOT_UNUSED long long py_random_randint(long long a, long long b) {
    if (b < a) py_die("ValueError: empty range for randint()");
    return a + py_random_randbelow(b - a + 1);
}
static PYAOT_UNUSED long long py_random_randrange(long long start,
                                                  long long stop,
                                                  long long step,
                                                  int has_stop) {
    if (!has_stop) { stop = start; start = 0; }
    if (step == 0) py_die("ValueError: zero step for randrange()");
    long long width;
    if (step > 0) {
        if (start >= stop)
            py_die("ValueError: empty range for randrange()");
        width = (stop - start + step - 1) / step;
    } else {
        if (start <= stop)
            py_die("ValueError: empty range for randrange()");
        width = (start - stop - step - 1) / (-step);
    }
    return start + step * py_random_randbelow(width);
}
static PYAOT_UNUSED long long py_random_choice_index(long long n) {
    if (n <= 0) py_die("IndexError: Cannot choose from an empty sequence");
    return py_random_randbelow(n);
}
static PYAOT_UNUSED void py_random_shuffle(List *l) {
    for (long long i = l->len - 1; i > 0; i--) {
        long long j = py_random_randbelow(i + 1);
        ListEntry e = l->data[i];
        l->data[i] = l->data[j];
        l->data[j] = e;
    }
}
static PYAOT_UNUSED long long py_random_getrandbits_ll(long long k) {
    if (k < 0) py_die("ValueError: number of bits must be non-negative");
    if (k > 63)
        py_die("ValueError: getrandbits() above 63 bits is not supported "
               "in pyaot (64-bit int)");
    return (long long)py_random_getrandbits((int)k);
}
/* uuid */
static PYAOT_UNUSED char *py_uuid4_str(void) {
    unsigned char b[16];
    if (!py_read_urandom(b, sizeof b)) {
        unsigned long long v = (unsigned long long)py_clock_ns(0)
            ^ ((unsigned long long)(unsigned int)getpid() << 32);
        for (int i = 0; i < 16; i++) {
            v = v * 6364136223846793005ULL + 1442695040888963407ULL;
            b[i] = (unsigned char)(v >> 56);
        }
    }
    b[6] = (unsigned char)((b[6] & 0x0f) | 0x40);  /* version 4 */
    b[8] = (unsigned char)((b[8] & 0x3f) | 0x80);  /* variant 10xx */
    char *out = (char *)malloc(37);
    if (!out) py_die("MemoryError");
    snprintf(out, 37,
             "%02x%02x%02x%02x-%02x%02x-%02x%02x-%02x%02x-"
             "%02x%02x%02x%02x%02x%02x",
             b[0], b[1], b[2], b[3], b[4], b[5], b[6], b[7],
             b[8], b[9], b[10], b[11], b[12], b[13], b[14], b[15]);
    return out;
}
/* base64: bytes in/out (b64decode also accepts str) */
static PYAOT_UNUSED char *py_b64encode_str(const char *s, int urlsafe) {
    static const char std_alpha[] =
        "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    static const char url_alpha[] =
        "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_";
    const char *alpha = urlsafe ? url_alpha : std_alpha;
    size_t n = strlen(s);
    PyBuf out; py_buf_init(&out);
    for (size_t i = 0; i < n; i += 3) {
        unsigned int a = (unsigned char)s[i];
        unsigned int b = i + 1 < n ? (unsigned char)s[i + 1] : 0;
        unsigned int c = i + 2 < n ? (unsigned char)s[i + 2] : 0;
        py_buf_putc(&out, alpha[a >> 2]);
        py_buf_putc(&out, alpha[((a & 3) << 4) | (b >> 4)]);
        py_buf_putc(&out, i + 1 < n ? alpha[((b & 15) << 2) | (c >> 6)] : '=');
        py_buf_putc(&out, i + 2 < n ? alpha[c & 63] : '=');
    }
    return out.buf;
}
static PYAOT_UNUSED int py_b64_value(char c, int urlsafe) {
    if (c >= 'A' && c <= 'Z') return c - 'A';
    if (c >= 'a' && c <= 'z') return c - 'a' + 26;
    if (c >= '0' && c <= '9') return c - '0' + 52;
    if (urlsafe && c == '-') return 62;
    if (urlsafe && c == '_') return 63;
    if (!urlsafe && c == '+') return 62;
    if (!urlsafe && c == '/') return 63;
    return -1;
}
static PYAOT_UNUSED char *py_b64decode_str(const char *s, int urlsafe,
                                           int validate) {
    PyBuf clean; py_buf_init(&clean);
    for (const char *p = s; *p; p++) {
        if (py_b64_value(*p, urlsafe) >= 0 || *p == '=') py_buf_putc(&clean, *p);
        else if (validate)
            py_die("ValueError: Only base64 data is allowed");
        /* otherwise CPython discards non-alphabet characters */
    }
    const char *t = clean.buf;
    size_t n = clean.len;
    size_t pad = 0;
    while (pad < n && t[n - 1 - pad] == '=') pad++;
    if (n % 4 != 0 || pad > 2)
        py_die("ValueError: Invalid base64-encoded string: "
               "number of data characters cannot be 1 more than a "
               "multiple of 4 or padding is incorrect");
    for (size_t i = 0; i + pad < n; i++)
        if (t[i] == '=')
            py_die("ValueError: Excess data after padding");
    PyBuf out; py_buf_init(&out);
    for (size_t i = 0; i < n; i += 4) {
        int v[4];
        for (int j = 0; j < 4; j++)
            v[j] = t[i + j] == '=' ? 0 : py_b64_value(t[i + j], urlsafe);
        py_buf_putc(&out, (char)((v[0] << 2) | (v[1] >> 4)));
        if (t[i + 2] != '=') py_buf_putc(&out, (char)(((v[1] & 15) << 4) | (v[2] >> 2)));
        if (t[i + 3] != '=') py_buf_putc(&out, (char)(((v[2] & 3) << 6) | v[3]));
    }
    return out.buf;
}
static PYAOT_UNUSED PyBytes *py_b64encode_bytes(PyBytes *in, int urlsafe) {
    static const char std_alpha[] =
        "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    static const char url_alpha[] =
        "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_";
    const char *alpha = urlsafe ? url_alpha : std_alpha;
    PyBytes *out = py_bytes_alloc(((in->len + 2) / 3) * 4, 0);
    long long o = 0;
    for (long long i = 0; i < in->len; i += 3) {
        unsigned int a = in->data[i];
        unsigned int b = i + 1 < in->len ? in->data[i + 1] : 0;
        unsigned int c = i + 2 < in->len ? in->data[i + 2] : 0;
        out->data[o++] = (unsigned char)alpha[a >> 2];
        out->data[o++] = (unsigned char)alpha[((a & 3) << 4) | (b >> 4)];
        out->data[o++] = (unsigned char)(i + 1 < in->len
            ? alpha[((b & 15) << 2) | (c >> 6)] : '=');
        out->data[o++] = (unsigned char)(i + 2 < in->len
            ? alpha[c & 63] : '=');
    }
    return out;
}
static PYAOT_UNUSED PyBytes *py_b64decode_bytes(PyBytes *in, int urlsafe,
                                                int validate) {
    PyBytes *clean = py_bytes_alloc(in->len, 0);
    long long m = 0;
    for (long long i = 0; i < in->len; i++) {
        unsigned char c = in->data[i];
        if (py_b64_value((char)c, urlsafe) >= 0 || c == '=')
            clean->data[m++] = c;
        else if (validate)
            py_die("ValueError: Only base64 data is allowed");
    }
    clean->len = m;
    long long pad = 0;
    while (pad < m && clean->data[m - 1 - pad] == '=') pad++;
    if (m % 4 != 0 || pad > 2)
        py_die("ValueError: Invalid base64-encoded string: "
               "number of data characters cannot be 1 more than a "
               "multiple of 4 or padding is incorrect");
    for (long long i = 0; i + pad < m; i++)
        if (clean->data[i] == '=')
            py_die("ValueError: Excess data after padding");
    PyBytes *out = py_bytes_alloc((m / 4) * 3, 0);
    long long o = 0;
    for (long long i = 0; i < m; i += 4) {
        int v[4];
        for (int j = 0; j < 4; j++)
            v[j] = clean->data[i + j] == '='
                       ? 0 : py_b64_value((char)clean->data[i + j], urlsafe);
        out->data[o++] = (unsigned char)((v[0] << 2) | (v[1] >> 4));
        if (clean->data[i + 2] != '=')
            out->data[o++] = (unsigned char)(((v[1] & 15) << 4) | (v[2] >> 2));
        if (clean->data[i + 3] != '=')
            out->data[o++] = (unsigned char)(((v[2] & 3) << 6) | v[3]);
    }
    out->len = o;
    return out;
}
/* json */
static PYAOT_UNUSED void py_buf_put_utf8(PyBuf *b, unsigned int cp) {
    if (cp < 0x80) {
        py_buf_putc(b, (char)cp);
    } else if (cp < 0x800) {
        py_buf_putc(b, (char)(0xc0 | (cp >> 6)));
        py_buf_putc(b, (char)(0x80 | (cp & 0x3f)));
    } else if (cp < 0x10000) {
        py_buf_putc(b, (char)(0xe0 | (cp >> 12)));
        py_buf_putc(b, (char)(0x80 | ((cp >> 6) & 0x3f)));
        py_buf_putc(b, (char)(0x80 | (cp & 0x3f)));
    } else {
        py_buf_putc(b, (char)(0xf0 | (cp >> 18)));
        py_buf_putc(b, (char)(0x80 | ((cp >> 12) & 0x3f)));
        py_buf_putc(b, (char)(0x80 | ((cp >> 6) & 0x3f)));
        py_buf_putc(b, (char)(0x80 | (cp & 0x3f)));
    }
}
static PYAOT_UNUSED char *py_json_escape(const char *s, int ensure_ascii) {
    PyBuf out; py_buf_init(&out);
    py_buf_putc(&out, '"');
    const unsigned char *p = (const unsigned char *)s;
    while (*p) {
        unsigned char c = *p;
        switch (c) {
        case '"': py_buf_puts(&out, "\\\""); p++; continue;
        case '\\': py_buf_puts(&out, "\\\\"); p++; continue;
        case '\b': py_buf_puts(&out, "\\b"); p++; continue;
        case '\f': py_buf_puts(&out, "\\f"); p++; continue;
        case '\n': py_buf_puts(&out, "\\n"); p++; continue;
        case '\r': py_buf_puts(&out, "\\r"); p++; continue;
        case '\t': py_buf_puts(&out, "\\t"); p++; continue;
        default: break;
        }
        if (c < 0x20 || (c == 0x7f && ensure_ascii)) {
            char tmp[8];
            snprintf(tmp, sizeof tmp, "\\u%04x", c);
            py_buf_puts(&out, tmp);
            p++;
            continue;
        }
        if (c < 0x80 || !ensure_ascii) {
            py_buf_putc(&out, (char)c);
            p++;
            continue;
        }
        /* ensure_ascii: decode one UTF-8 sequence, emit \uXXXX */
        unsigned int cp; int extra;
        if ((c & 0xe0) == 0xc0) { cp = c & 0x1f; extra = 1; }
        else if ((c & 0xf0) == 0xe0) { cp = c & 0x0f; extra = 2; }
        else if ((c & 0xf8) == 0xf0) { cp = c & 0x07; extra = 3; }
        else { cp = c; extra = 0; }  /* invalid byte: escape as-is */
        int valid = 1;
        for (int i = 1; i <= extra; i++) {
            if ((p[i] & 0xc0) != 0x80) { valid = 0; break; }
            cp = (cp << 6) | (p[i] & 0x3f);
        }
        if (!valid) { cp = c; extra = 0; }
        char tmp[16];
        if (cp < 0x10000) {
            snprintf(tmp, sizeof tmp, "\\u%04x", cp);
        } else {
            cp -= 0x10000;
            snprintf(tmp, sizeof tmp, "\\u%04x\\u%04x",
                     0xd800 + (cp >> 10), 0xdc00 + (cp & 0x3ff));
        }
        py_buf_puts(&out, tmp);
        p += 1 + extra;
    }
    py_buf_putc(&out, '"');
    return out.buf;
}
static PYAOT_UNUSED char *py_json_float(double v) {
    if (isnan(v)) return py_strdup("NaN");
    if (isinf(v)) return py_strdup(v < 0 ? "-Infinity" : "Infinity");
    return py_float_to_str(v);
}
static PYAOT_UNUSED void py_json_error(void) {
    py_die("ValueError: invalid JSON (pyaot json.loads)");
}
static PYAOT_UNUSED void py_json_skip_ws(char **p) {
    while (**p == ' ' || **p == '\t' || **p == '\n' || **p == '\r') (*p)++;
}
static PYAOT_UNUSED int py_json_peek(char **p) {
    py_json_skip_ws(p);
    return (unsigned char)**p;
}
static PYAOT_UNUSED void py_json_expect(char **p, char want) {
    py_json_skip_ws(p);
    if (**p != want) py_json_error();
    (*p)++;
}
static PYAOT_UNUSED int py_json_try_consume(char **p, char want) {
    py_json_skip_ws(p);
    if (**p != want) return 0;
    (*p)++;
    return 1;
}
static PYAOT_UNUSED void py_json_finish(char **p) {
    py_json_skip_ws(p);
    if (**p != '\0') py_json_error();
}
static PYAOT_UNUSED unsigned int py_json_hex4(char **p) {
    unsigned int v = 0;
    for (int i = 0; i < 4; i++) {
        char c = (*p)[i];
        v <<= 4;
        if (c >= '0' && c <= '9') v |= (unsigned int)(c - '0');
        else if (c >= 'a' && c <= 'f') v |= (unsigned int)(c - 'a' + 10);
        else if (c >= 'A' && c <= 'F') v |= (unsigned int)(c - 'A' + 10);
        else py_json_error();
    }
    *p += 4;
    return v;
}
static PYAOT_UNUSED char *py_json_parse_string(char **p) {
    py_json_skip_ws(p);
    if (**p != '"') py_json_error();
    (*p)++;
    PyBuf out; py_buf_init(&out);
    for (;;) {
        unsigned char c = (unsigned char)**p;
        if (c == '\0') py_json_error();
        if (c == '"') { (*p)++; break; }
        if (c < 0x20) py_json_error();
        if (c != '\\') { py_buf_putc(&out, (char)c); (*p)++; continue; }
        (*p)++;
        char e = **p;
        if (e) (*p)++;
        switch (e) {
        case '"': py_buf_putc(&out, '"'); break;
        case '\\': py_buf_putc(&out, '\\'); break;
        case '/': py_buf_putc(&out, '/'); break;
        case 'b': py_buf_putc(&out, '\b'); break;
        case 'f': py_buf_putc(&out, '\f'); break;
        case 'n': py_buf_putc(&out, '\n'); break;
        case 'r': py_buf_putc(&out, '\r'); break;
        case 't': py_buf_putc(&out, '\t'); break;
        case 'u': {
            unsigned int cp = py_json_hex4(p);
            if (cp >= 0xd800 && cp <= 0xdbff
                    && (*p)[0] == '\\' && (*p)[1] == 'u') {
                char *save = *p;
                *p += 2;
                unsigned int lo = py_json_hex4(p);
                if (lo >= 0xdc00 && lo <= 0xdfff)
                    cp = 0x10000 + ((cp - 0xd800) << 10) + (lo - 0xdc00);
                else
                    *p = save;  /* lone surrogate: emit as-is */
            }
            py_buf_put_utf8(&out, cp);
            break;
        }
        default: py_json_error();
        }
    }
    return out.buf;
}
static PYAOT_UNUSED void py_json_parse_literal(char **p, const char *word) {
    py_json_skip_ws(p);
    size_t n = strlen(word);
    if (strncmp(*p, word, n) != 0) py_json_error();
    *p += n;
}
static PYAOT_UNUSED int py_json_parse_bool(char **p) {
    py_json_skip_ws(p);
    if (strncmp(*p, "true", 4) == 0) { *p += 4; return 1; }
    if (strncmp(*p, "false", 5) == 0) { *p += 5; return 0; }
    py_json_error();
    return 0;
}
static PYAOT_UNUSED const char *py_json_scan_number(char **p, int *is_float) {
    py_json_skip_ws(p);
    const char *start = *p;
    const char *q = start;
    *is_float = 0;
    if (*q == '-') q++;
    if (strncmp(q, "Infinity", 8) == 0) { *is_float = 1; *p = (char *)q + 8; return start; }
    if (strncmp(start, "NaN", 3) == 0) { *is_float = 1; *p = (char *)start + 3; return start; }
    if (*q == '0') q++;
    else if (*q >= '1' && *q <= '9') { while (*q >= '0' && *q <= '9') q++; }
    else py_json_error();
    if (*q == '.') {
        *is_float = 1; q++;
        if (!(*q >= '0' && *q <= '9')) py_json_error();
        while (*q >= '0' && *q <= '9') q++;
    }
    if (*q == 'e' || *q == 'E') {
        *is_float = 1; q++;
        if (*q == '+' || *q == '-') q++;
        if (!(*q >= '0' && *q <= '9')) py_json_error();
        while (*q >= '0' && *q <= '9') q++;
    }
    *p = (char *)q;
    return start;
}
static PYAOT_UNUSED long long py_json_parse_int(char **p) {
    int is_float;
    const char *start = py_json_scan_number(p, &is_float);
    if (is_float)
        py_die("ValueError: json.loads target type is int but the JSON "
               "value is not an integer");
    errno = 0;
    long long v = strtoll(start, NULL, 10);
    if (errno == ERANGE)
        py_die("OverflowError: JSON integer out of 64-bit range");
    return v;
}
static PYAOT_UNUSED double py_json_parse_float(char **p) {
    int is_float;
    const char *start = py_json_scan_number(p, &is_float);
    (void)is_float;
    if (strncmp(start, "NaN", 3) == 0) return NAN;
    if (strncmp(start, "Infinity", 8) == 0) return INFINITY;
    if (strncmp(start, "-Infinity", 9) == 0) return -INFINITY;
    return strtod(start, NULL);
}

static PYAOT_UNUSED void py_set_update_from(List *dst, List *src,
                                            int kind) {
    for (long long i = 0; i < src->len; i++)
        py_list_add_unique(dst, kind, src->data[i].i, src->data[i].f,
                           src->data[i].s, src->data[i].p);
}
static PYAOT_UNUSED List *py_str_to_list(const char *s) {
    List *out = py_list_new();
    for (long long i = 0; s && s[i]; i++)
        py_list_append_s(out, py_str_index(s, i));
    return out;
}
static PYAOT_UNUSED List *py_dict_keys_list(Dict *d) {
    List *out = py_list_new();
    for (long long i = 0; i < d->len; i++) {
        if (d->key_kind == 1) py_list_append_f(out, d->data[i].kf);
        else if (d->key_kind == 2) py_list_append_s(out, d->data[i].key);
        else py_list_append_i(out, d->data[i].ki);
    }
    return out;
}
/* ---- re shim: backtracking regex engine (byte-oriented; \w/\d/\s and
   IGNORECASE are ASCII, '.' matches one byte) ---- */
#define PY_RE_I 2
#define PY_RE_M 8
#define PY_RE_S 16
#define PY_RE_X 64
#define PY_RE_A 256
#define PY_RE_U 32
typedef struct PyRePattern PyRePattern;
typedef struct PyReMatch PyReMatch;
enum { RE_CHAR, RE_ANY, RE_CLASS, RE_BOL, RE_EOL, RE_WB, RE_NWB, RE_BOS,
       RE_EOS, RE_SAVE, RE_SPLIT, RE_JMP, RE_MARK, RE_PROGRESS, RE_REPCHAR,
       RE_BACKREF, RE_LOOK, RE_ATOMIC, RE_COND, RE_RET };
typedef struct { int op, a, b, c, d, e; } PyReInstr;
struct PyRePattern {
    char *pattern;
    long long flags;
    int ngroups;
    char **names;          /* ngroups+1 entries, NULL or group name */
    PyReInstr *prog;
    int nprog, capprog;
    unsigned char (*classes)[32];
    int nclasses, capclasses;
    int nmarks;
};
struct PyReMatch {
    PyRePattern *pat;
    char *string;
    long long pos, endpos;
    long long *caps;       /* 2*(ngroups+1), -1 = unmatched */
};
static PYAOT_UNUSED void py_re_error(const char *msg) {
    char buf[512];
    snprintf(buf, sizeof buf, "re.error: %s", msg);
    py_die(py_strdup(buf));
}
static PYAOT_UNUSED int py_re_isword(int c) {
    return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
           (c >= '0' && c <= '9') || c == '_';
}
static PYAOT_UNUSED int py_re_isdigit(int c) { return c >= '0' && c <= '9'; }
static PYAOT_UNUSED int py_re_isspace(int c) {
    return c == ' ' || c == '\t' || c == '\n' || c == '\r' || c == '\f' ||
           c == '\v';
}
static PYAOT_UNUSED int py_re_lower(int c) {
    return (c >= 'A' && c <= 'Z') ? c + 32 : c;
}
static PYAOT_UNUSED void py_re_class_set(unsigned char *bm, int c) {
    bm[(c & 255) >> 3] |= (unsigned char)(1 << (c & 7));
}
static PYAOT_UNUSED int py_re_class_test(const unsigned char *bm, int c) {
    return (bm[(c & 255) >> 3] >> (c & 7)) & 1;
}
static PYAOT_UNUSED void py_re_class_fill(unsigned char *bm, int kind) {
    /* kind: d w s D W S */
    for (int c = 0; c < 256; c++) {
        int m = 0;
        if (kind == 'd' || kind == 'D') m = py_re_isdigit(c);
        else if (kind == 'w' || kind == 'W') m = py_re_isword(c);
        else m = py_re_isspace(c);
        if (kind >= 'A' && kind <= 'Z') m = !m;
        if (m) py_re_class_set(bm, c);
    }
}
/* --- pattern AST --- */
enum { RN_EMPTY, RN_CHAR, RN_ANY, RN_CLASS, RN_BOL, RN_EOL, RN_WB, RN_NWB,
       RN_BOS, RN_EOS, RN_GROUP, RN_ALT, RN_SEQ, RN_REP, RN_BACKREF,
       RN_LOOK, RN_ATOMIC, RN_COND };
typedef struct PyReNode {
    int kind, x, y, z;
    struct PyReNode *a, *b;
    struct PyReNode **kids;
    int nkids, capkids;
    unsigned char cls[32];
} PyReNode;
static PYAOT_UNUSED PyReNode *py_re_node(int kind) {
    PyReNode *n = (PyReNode *)calloc(1, sizeof(PyReNode));
    if (!n) py_die("MemoryError");
    n->kind = kind;
    return n;
}
static PYAOT_UNUSED void py_re_add(PyReNode *parent, PyReNode *kid) {
    if (parent->nkids == parent->capkids) {
        parent->capkids = parent->capkids ? parent->capkids * 2 : 4;
        parent->kids = (PyReNode **)realloc(
            parent->kids, sizeof(PyReNode *) * (size_t)parent->capkids);
        if (!parent->kids) py_die("MemoryError");
    }
    parent->kids[parent->nkids++] = kid;
}
typedef struct {
    const unsigned char *p;
    const unsigned char *start;
    PyRePattern *pat;
    int ngroups;
    int depth;
    int seen_any;   /* any item parsed yet (for global inline flags) */
} PyReParser;
static PYAOT_UNUSED PyReNode *py_re_parse_alt(PyReParser *ps, int flags);
static PYAOT_UNUSED int py_re_parse_flags(PyReParser *ps, int flags,
                                          int *scoped) {
    /* ps->p is after "(?"; parse [flags][-flags] then ':' or ')'.
       Returns new flags; *scoped=1 for (?flags:...). */
    int add = 0, sub = 0, negate = 0, any = 0;
    while (1) {
        int c = *ps->p;
        int bit = 0;
        if (c == 'i') bit = PY_RE_I;
        else if (c == 'm') bit = PY_RE_M;
        else if (c == 's') bit = PY_RE_S;
        else if (c == 'x') bit = PY_RE_X;
        else if (c == 'a') bit = PY_RE_A;
        else if (c == 'u') bit = PY_RE_U;
        else if (c == 'L') py_re_error("bad inline flags: locale flag "
                                       "not supported for str patterns");
        else if (c == '-' && !negate) { negate = 1; ps->p++; continue; }
        else break;
        if (negate) sub |= bit; else add |= bit;
        any = 1;
        ps->p++;
    }
    if (*ps->p == ':') {
        if (!any && !negate) py_re_error("missing flags in (?-:...)");
        ps->p++;
        *scoped = 1;
        return (flags | add) & ~sub;
    }
    if (*ps->p == ')') {
        if (negate) py_re_error("bad inline flags: cannot turn off flags "
                                "globally");
        if (!any) py_re_error("missing flags in (?...)");
        if (ps->seen_any)
            py_re_error("global flags not at the start of the expression");
        ps->p++;
        *scoped = 0;
        return flags | add;
    }
    py_re_error("bad inline flags");
    return flags;
}
static PYAOT_UNUSED int py_re_hexval(int c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}
static PYAOT_UNUSED PyReNode *py_re_char_node(int c, int flags) {
    PyReNode *n = py_re_node(RN_CHAR);
    n->x = c;
    n->y = (flags & PY_RE_I) != 0;
    return n;
}
static PYAOT_UNUSED PyReNode *py_re_codepoint_node(long cp, int flags) {
    if (cp < 128) return py_re_char_node((int)cp, flags);
    /* encode as UTF-8 byte sequence */
    unsigned char buf[4];
    int len;
    if (cp < 0x800) {
        buf[0] = (unsigned char)(0xC0 | (cp >> 6));
        buf[1] = (unsigned char)(0x80 | (cp & 0x3F)); len = 2;
    } else if (cp < 0x10000) {
        buf[0] = (unsigned char)(0xE0 | (cp >> 12));
        buf[1] = (unsigned char)(0x80 | ((cp >> 6) & 0x3F));
        buf[2] = (unsigned char)(0x80 | (cp & 0x3F)); len = 3;
    } else {
        buf[0] = (unsigned char)(0xF0 | (cp >> 18));
        buf[1] = (unsigned char)(0x80 | ((cp >> 12) & 0x3F));
        buf[2] = (unsigned char)(0x80 | ((cp >> 6) & 0x3F));
        buf[3] = (unsigned char)(0x80 | (cp & 0x3F)); len = 4;
    }
    PyReNode *seq = py_re_node(RN_SEQ);
    for (int i = 0; i < len; i++)
        py_re_add(seq, py_re_char_node(buf[i], 0));
    return seq;
}
/* Parse an escape after backslash. in_class: return via *cls_bm merge and
   *single = char value or -1 for class escapes. Outside class returns a
   node (or NULL for class escapes handled by caller via cls_bm). */
static PYAOT_UNUSED PyReNode *py_re_parse_escape(PyReParser *ps, int flags,
                                                 int in_class,
                                                 unsigned char *cls_bm,
                                                 int *single) {
    int c = *ps->p;
    if (!c) py_re_error("bad escape (end of pattern)");
    ps->p++;
    *single = -1;
    if (c == 'd' || c == 'D' || c == 'w' || c == 'W' || c == 's' ||
        c == 'S') {
        unsigned char bm[32] = {0};
        py_re_class_fill(bm, c);
        if (in_class) {
            for (int i = 0; i < 32; i++) cls_bm[i] |= bm[i];
            return NULL;
        }
        PyReNode *n = py_re_node(RN_CLASS);
        memcpy(n->cls, bm, 32);
        n->x = (flags & PY_RE_I) != 0;
        return n;
    }
    if (!in_class) {
        if (c == 'b') return py_re_node(RN_WB);
        if (c == 'B') return py_re_node(RN_NWB);
        if (c == 'A') return py_re_node(RN_BOS);
        if (c == 'Z' || c == 'z') return py_re_node(RN_EOS);
        if (c >= '1' && c <= '9') {
            int idx = c - '0';
            if (idx > ps->ngroups)
                py_re_error("invalid group reference");
            PyReNode *n = py_re_node(RN_BACKREF);
            n->x = idx;
            n->y = (flags & PY_RE_I) != 0;
            return n;
        }
        if (c == 'g') {
            if (*ps->p != '<') py_re_error("bad escape \\g");
            ps->p++;
            const unsigned char *s = ps->p;
            while (*ps->p && *ps->p != '>') ps->p++;
            if (*ps->p != '>') py_re_error("missing >, unterminated name");
            long len = ps->p - s;
            ps->p++;
            int idx = -1;
            if (len > 0 && py_re_isdigit(s[0])) {
                idx = atoi((const char *)s);
                if (idx < 1 || idx > ps->ngroups)
                    py_re_error("invalid group reference");
            } else {
                for (int i = 1; i <= ps->ngroups; i++) {
                    const char *nm = ps->pat->names ? ps->pat->names[i] : NULL;
                    if (nm && (long)strlen(nm) == len &&
                        strncmp(nm, (const char *)s, (size_t)len) == 0)
                        idx = i;
                }
                if (idx < 0) py_re_error("unknown group name");
            }
            PyReNode *n = py_re_node(RN_BACKREF);
            n->x = idx;
            n->y = (flags & PY_RE_I) != 0;
            return n;
        }
    }
    long cp = -1;
    if (c == 'n') cp = '\n';
    else if (c == 'r') cp = '\r';
    else if (c == 't') cp = '\t';
    else if (c == 'f') cp = '\f';
    else if (c == 'v') cp = '\v';
    else if (c == 'a') cp = '\a';
    else if (c == 'b' && in_class) cp = '\b';
    else if (c == 'x') {
        int h1 = py_re_hexval(ps->p[0]), h2 = py_re_hexval(ps->p[1]);
        if (h1 < 0 || h2 < 0) py_re_error("incomplete escape \\x");
        cp = h1 * 16 + h2;
        ps->p += 2;
    } else if (c == 'u' || c == 'U') {
        int digits = c == 'u' ? 4 : 8;
        cp = 0;
        for (int i = 0; i < digits; i++) {
            int h = py_re_hexval(ps->p[i]);
            if (h < 0) py_re_error("incomplete escape \\u");
            cp = cp * 16 + h;
        }
        ps->p += digits;
        if (cp > 0x10FFFF) py_re_error("bad escape \\U: out of range");
    } else if (c == 'N') {
        py_re_error("unsupported escape \\N{...} in pyaot re shim");
    } else if (c >= '0' && c <= '7') {
        cp = c - '0';
        int n = 1;
        while (n < 3 && ps->p[0] >= '0' && ps->p[0] <= '7') {
            cp = cp * 8 + (*ps->p - '0');
            ps->p++;
            n++;
        }
        if (cp > 255) py_re_error("octal escape value out of range");
    } else if ((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
               (c >= '0' && c <= '9')) {
        char buf[64];
        snprintf(buf, sizeof buf, "bad escape \\%c", c);
        py_re_error(buf);
    } else {
        cp = c;  /* escaped punctuation is literal */
    }
    if (in_class) {
        if (cp > 255)
            py_re_error("unsupported non-ASCII character in character "
                        "class in pyaot re shim");
        *single = (int)cp;
        return NULL;
    }
    return py_re_codepoint_node(cp, flags);
}
static PYAOT_UNUSED PyReNode *py_re_parse_class(PyReParser *ps, int flags) {
    /* ps->p after '[' */
    PyReNode *n = py_re_node(RN_CLASS);
    n->x = (flags & PY_RE_I) != 0;
    int negate = 0;
    if (*ps->p == '^') { negate = 1; ps->p++; }
    int first = 1;
    while (1) {
        int c = *ps->p;
        if (!c) py_re_error("unterminated character set");
        if (c == ']' && !first) { ps->p++; break; }
        first = 0;
        int lo;
        if (c == '\\') {
            ps->p++;
            int single;
            py_re_parse_escape(ps, flags, 1, n->cls, &single);
            if (single < 0) continue;  /* class escape merged */
            lo = single;
        } else {
            if (c >= 128)
                py_re_error("unsupported non-ASCII character in "
                            "character class in pyaot re shim");
            lo = c;
            ps->p++;
        }
        if (*ps->p == '-' && ps->p[1] && ps->p[1] != ']') {
            ps->p++;
            int hi;
            if (*ps->p == '\\') {
                ps->p++;
                int single;
                unsigned char bm[32] = {0};
                py_re_parse_escape(ps, flags, 1, bm, &single);
                if (single < 0)
                    py_re_error("bad character range");
                hi = single;
            } else {
                if (*ps->p >= 128)
                    py_re_error("unsupported non-ASCII character in "
                                "character class in pyaot re shim");
                hi = *ps->p;
                ps->p++;
            }
            if (hi < lo) py_re_error("bad character range");
            for (int i = lo; i <= hi; i++) py_re_class_set(n->cls, i);
        } else {
            py_re_class_set(n->cls, lo);
        }
    }
    if (negate)
        for (int i = 0; i < 32; i++) n->cls[i] = (unsigned char)~n->cls[i];
    return n;
}
static PYAOT_UNUSED long py_re_node_width(PyReNode *n) {
    /* fixed width in bytes, or -1 if variable */
    switch (n->kind) {
    case RN_EMPTY: case RN_BOL: case RN_EOL: case RN_WB: case RN_NWB:
    case RN_BOS: case RN_EOS: case RN_LOOK:
        return 0;
    case RN_CHAR: case RN_ANY: case RN_CLASS:
        return 1;
    case RN_GROUP: case RN_ATOMIC:
        return py_re_node_width(n->a);
    case RN_SEQ: {
        long total = 0;
        for (int i = 0; i < n->nkids; i++) {
            long w = py_re_node_width(n->kids[i]);
            if (w < 0) return -1;
            total += w;
        }
        return total;
    }
    case RN_ALT: {
        long w = -2;
        for (int i = 0; i < n->nkids; i++) {
            long kw = py_re_node_width(n->kids[i]);
            if (kw < 0) return -1;
            if (w == -2) w = kw;
            else if (w != kw) return -1;
        }
        return w < 0 ? 0 : w;
    }
    case RN_REP: {
        if (n->x != n->y) return -1;
        long w = py_re_node_width(n->a);
        return w < 0 ? -1 : w * n->x;
    }
    case RN_COND: {
        long wa = py_re_node_width(n->a);
        long wb = n->b ? py_re_node_width(n->b) : 0;
        return (wa >= 0 && wa == wb) ? wa : -1;
    }
    default:
        return -1;
    }
}
static PYAOT_UNUSED void py_re_expect_close(PyReParser *ps) {
    if (*ps->p != ')') py_re_error("missing ), unterminated subpattern");
    ps->p++;
}
static PYAOT_UNUSED PyReNode *py_re_parse_group(PyReParser *ps, int flags) {
    /* ps->p after '(' */
    if (++ps->depth > 200) py_re_error("pattern nesting too deep");
    PyReNode *result;
    if (*ps->p != '?') {
        int idx = ++ps->ngroups;
        PyReNode *inner = py_re_parse_alt(ps, flags);
        py_re_expect_close(ps);
        result = py_re_node(RN_GROUP);
        result->x = idx;
        result->a = inner;
    } else {
        ps->p++;
        int c = *ps->p;
        if (c == ':') {
            ps->p++;
            result = py_re_parse_alt(ps, flags);
            py_re_expect_close(ps);
        } else if (c == 'P') {
            ps->p++;
            if (*ps->p == '<') {
                ps->p++;
                const unsigned char *s = ps->p;
                while (*ps->p && *ps->p != '>') ps->p++;
                if (*ps->p != '>') py_re_error("missing >, unterminated name");
                long len = ps->p - s;
                if (len == 0) py_re_error("missing group name");
                ps->p++;
                int idx = ++ps->ngroups;
                for (int i = 1; i < idx; i++) {
                    const char *nm = ps->pat->names[i];
                    if (nm && (long)strlen(nm) == len &&
                        strncmp(nm, (const char *)s, (size_t)len) == 0)
                        py_re_error("redefinition of group name");
                }
                char *name = (char *)malloc((size_t)len + 1);
                if (!name) py_die("MemoryError");
                memcpy(name, s, (size_t)len);
                name[len] = '\0';
                ps->pat->names[idx] = name;
                PyReNode *inner = py_re_parse_alt(ps, flags);
                py_re_expect_close(ps);
                result = py_re_node(RN_GROUP);
                result->x = idx;
                result->a = inner;
            } else if (*ps->p == '=') {
                ps->p++;
                const unsigned char *s = ps->p;
                while (*ps->p && *ps->p != ')') ps->p++;
                if (*ps->p != ')') py_re_error("missing ), unterminated name");
                long len = ps->p - s;
                ps->p++;
                int idx = -1;
                for (int i = 1; i <= ps->ngroups; i++) {
                    const char *nm = ps->pat->names ? ps->pat->names[i] : NULL;
                    if (nm && (long)strlen(nm) == len &&
                        strncmp(nm, (const char *)s, (size_t)len) == 0)
                        idx = i;
                }
                if (idx < 0) py_re_error("unknown group name");
                result = py_re_node(RN_BACKREF);
                result->x = idx;
                result->y = (flags & PY_RE_I) != 0;
            } else {
                py_re_error("unknown extension ?P");
                result = NULL;
            }
        } else if (c == '=' || c == '!') {
            ps->p++;
            PyReNode *inner = py_re_parse_alt(ps, flags);
            py_re_expect_close(ps);
            result = py_re_node(RN_LOOK);
            result->x = c == '=';
            result->y = 0;
            result->a = inner;
        } else if (c == '<') {
            ps->p++;
            int c2 = *ps->p;
            if (c2 != '=' && c2 != '!')
                py_re_error("unknown extension ?<");
            ps->p++;
            PyReNode *inner = py_re_parse_alt(ps, flags);
            py_re_expect_close(ps);
            long w = py_re_node_width(inner);
            if (w < 0)
                py_re_error("look-behind requires fixed-width pattern");
            result = py_re_node(RN_LOOK);
            result->x = c2 == '=';
            result->y = 1;
            result->z = (int)w;
            result->a = inner;
        } else if (c == '>') {
            ps->p++;
            PyReNode *inner = py_re_parse_alt(ps, flags);
            py_re_expect_close(ps);
            result = py_re_node(RN_ATOMIC);
            result->a = inner;
        } else if (c == '#') {
            while (*ps->p && *ps->p != ')') ps->p++;
            py_re_expect_close(ps);
            result = py_re_node(RN_EMPTY);
        } else if (c == '(') {
            ps->p++;
            const unsigned char *s = ps->p;
            while (*ps->p && *ps->p != ')') ps->p++;
            if (*ps->p != ')') py_re_error("missing ), unterminated name");
            long len = ps->p - s;
            ps->p++;
            int idx = -1;
            if (len > 0 && py_re_isdigit(s[0])) {
                idx = atoi((const char *)s);
                if (idx < 1 || idx > ps->ngroups)
                    py_re_error("invalid group reference");
            } else {
                for (int i = 1; i <= ps->ngroups; i++) {
                    const char *nm = ps->pat->names ? ps->pat->names[i] : NULL;
                    if (nm && (long)strlen(nm) == len &&
                        strncmp(nm, (const char *)s, (size_t)len) == 0)
                        idx = i;
                }
                if (idx < 0) py_re_error("unknown group name");
            }
            PyReNode *inner = py_re_parse_alt(ps, flags);
            py_re_expect_close(ps);
            result = py_re_node(RN_COND);
            result->x = idx;
            if (inner->kind == RN_ALT && inner->nkids == 2) {
                result->a = inner->kids[0];
                result->b = inner->kids[1];
            } else if (inner->kind == RN_ALT) {
                py_re_error("conditional backref with more than two branches");
                result->a = inner;
            } else {
                result->a = inner;
            }
        } else {
            int scoped;
            int new_flags = py_re_parse_flags(ps, flags, &scoped);
            if (scoped) {
                result = py_re_parse_alt(ps, new_flags);
                py_re_expect_close(ps);
            } else {
                /* global flags: apply to the rest of the enclosing
                   sequence; signal via empty node and let caller use
                   ps->pat->flags update through a side channel */
                ps->pat->flags = new_flags;
                result = py_re_node(RN_EMPTY);
                result->x = new_flags;
                result->y = 1;  /* marker: set flags for rest of seq */
            }
        }
    }
    ps->depth--;
    return result;
}
static PYAOT_UNUSED int py_re_parse_brace_quant(PyReParser *ps, int *mn,
                                                int *mx) {
    /* ps->p at '{'; return 1 if a valid {m}, {m,}, {m,n}, {,n} */
    const unsigned char *p = ps->p + 1;
    long a = -1, b = -1;
    if (py_re_isdigit(*p)) {
        a = 0;
        while (py_re_isdigit(*p)) { a = a * 10 + (*p - '0'); p++; }
    }
    if (*p == ',') {
        p++;
        if (py_re_isdigit(*p)) {
            b = 0;
            while (py_re_isdigit(*p)) { b = b * 10 + (*p - '0'); p++; }
        }
    } else {
        b = a;
    }
    if (*p != '}' || (a < 0 && b < 0)) return 0;
    if (a < 0) a = 0;
    if (b >= 0 && b < a) py_re_error("min repeat greater than max repeat");
    if (a > 100000 || b > 100000) py_re_error("repeat count too large");
    *mn = (int)a;
    *mx = (int)b;
    ps->p = p + 1;
    return 1;
}
static PYAOT_UNUSED PyReNode *py_re_parse_seq(PyReParser *ps, int flags) {
    PyReNode *seq = py_re_node(RN_SEQ);
    while (1) {
        int c = *ps->p;
        if (!c || c == '|' || c == ')') break;
        if (flags & PY_RE_X) {
            if (c == ' ' || c == '\t' || c == '\n' || c == '\r' ||
                c == '\f' || c == '\v') { ps->p++; continue; }
            if (c == '#') {
                while (*ps->p && *ps->p != '\n') ps->p++;
                continue;
            }
        }
        if (c == '*' || c == '+' || c == '?')
            py_re_error("nothing to repeat");
        PyReNode *atom;
        int quantifiable = 1;
        if (c == '(') {
            ps->p++;
            atom = py_re_parse_group(ps, flags);
            if (atom->kind == RN_EMPTY && atom->y == 1) {
                flags = atom->x;  /* global inline flags */
                continue;
            }
            if (atom->kind == RN_LOOK) quantifiable = 0;
        } else if (c == '[') {
            ps->p++;
            atom = py_re_parse_class(ps, flags);
        } else if (c == '.') {
            ps->p++;
            atom = py_re_node(RN_ANY);
            atom->x = (flags & PY_RE_S) != 0;
        } else if (c == '^') {
            ps->p++;
            atom = py_re_node(RN_BOL);
            atom->x = (flags & PY_RE_M) != 0;
            quantifiable = 0;
        } else if (c == '$') {
            ps->p++;
            atom = py_re_node(RN_EOL);
            atom->x = (flags & PY_RE_M) != 0;
            quantifiable = 0;
        } else if (c == '\\') {
            ps->p++;
            unsigned char bm[32] = {0};
            int single;
            atom = py_re_parse_escape(ps, flags, 0, bm, &single);
            if (atom->kind == RN_WB || atom->kind == RN_NWB ||
                atom->kind == RN_BOS || atom->kind == RN_EOS)
                quantifiable = 0;
        } else if (c == '{') {
            int mn, mx;
            const unsigned char *save = ps->p;
            if (py_re_parse_brace_quant(ps, &mn, &mx))
                py_re_error("nothing to repeat");
            ps->p = save + 1;
            atom = py_re_char_node('{', flags);
        } else {
            ps->p++;
            atom = py_re_char_node(c, flags);
        }
        ps->seen_any = 1;
        /* quantifier? */
        int mn = -1, mx = -1;
        c = *ps->p;
        if (c == '*') { mn = 0; mx = -1; ps->p++; }
        else if (c == '+') { mn = 1; mx = -1; ps->p++; }
        else if (c == '?') { mn = 0; mx = 1; ps->p++; }
        else if (c == '{') {
            const unsigned char *save = ps->p;
            if (!py_re_parse_brace_quant(ps, &mn, &mx)) {
                ps->p = save;
                mn = -1;
            }
        }
        if (mn >= 0) {
            if (!quantifiable)
                py_re_error("nothing to repeat");
            int greedy = 1;
            if (*ps->p == '?') { greedy = 0; ps->p++; }
            else if (*ps->p == '+') { greedy = 2; ps->p++; }
            int c2 = *ps->p;
            if (c2 == '*' || c2 == '+' || c2 == '?')
                py_re_error("multiple repeat");
            if (c2 == '{') {
                const unsigned char *save = ps->p;
                int m2, x2;
                if (py_re_parse_brace_quant(ps, &m2, &x2))
                    py_re_error("multiple repeat");
                ps->p = save;
            }
            PyReNode *rep = py_re_node(RN_REP);
            rep->x = mn;
            rep->y = mx;
            rep->z = greedy;
            rep->a = atom;
            atom = rep;
        }
        py_re_add(seq, atom);
    }
    if (seq->nkids == 1) return seq->kids[0];
    return seq;
}
static PYAOT_UNUSED PyReNode *py_re_parse_alt(PyReParser *ps, int flags) {
    PyReNode *first = py_re_parse_seq(ps, flags);
    if (*ps->p != '|') return first;
    PyReNode *alt = py_re_node(RN_ALT);
    py_re_add(alt, first);
    while (*ps->p == '|') {
        ps->p++;
        py_re_add(alt, py_re_parse_seq(ps, flags));
    }
    return alt;
}
/* --- compile AST to instructions --- */
static PYAOT_UNUSED int py_re_emit(PyRePattern *pat, int op, int a, int b,
                                   int c, int d, int e) {
    if (pat->nprog >= 200000) py_re_error("pattern too large");
    if (pat->nprog == pat->capprog) {
        pat->capprog = pat->capprog ? pat->capprog * 2 : 64;
        pat->prog = (PyReInstr *)realloc(
            pat->prog, sizeof(PyReInstr) * (size_t)pat->capprog);
        if (!pat->prog) py_die("MemoryError");
    }
    PyReInstr *in = &pat->prog[pat->nprog];
    in->op = op; in->a = a; in->b = b; in->c = c; in->d = d; in->e = e;
    return pat->nprog++;
}
static PYAOT_UNUSED int py_re_add_class(PyRePattern *pat,
                                        const unsigned char *bm) {
    if (pat->nclasses == pat->capclasses) {
        pat->capclasses = pat->capclasses ? pat->capclasses * 2 : 8;
        pat->classes = realloc(pat->classes,
                               sizeof(*pat->classes) * (size_t)pat->capclasses);
        if (!pat->classes) py_die("MemoryError");
    }
    memcpy(pat->classes[pat->nclasses], bm, 32);
    return pat->nclasses++;
}
static PYAOT_UNUSED void py_re_compile_node(PyRePattern *pat, PyReNode *n);
static PYAOT_UNUSED void py_re_compile_rep(PyRePattern *pat, PyReNode *n) {
    /* n is RN_REP; z: 1 greedy, 0 lazy, 2 possessive */
    PyReNode *child = n->a;
    if (child->kind == RN_CHAR || child->kind == RN_ANY ||
        child->kind == RN_CLASS) {
        int cls = child->kind == RN_CLASS
                      ? py_re_add_class(pat, child->cls) : -1;
        py_re_emit(pat, RE_REPCHAR, n->x, n->y, n->z, child->kind,
                   child->kind == RN_CHAR ? child->x : cls);
        /* ci/dotall flag packed into a second instruction slot via e of
           a following marker is wasteful; store in prog via RE_CHAR
           semantics: use d=kind, and flag in instr->e high bit for
           char/class, any uses x. Encode: */
        PyReInstr *in = &pat->prog[pat->nprog - 1];
        if (child->kind == RN_ANY) in->e = child->x;
        else if (child->x || (child->kind == RN_CHAR && child->y))
            in->e |= 1 << 20;
        return;
    }
    if (n->z == 2) {
        /* possessive = atomic(rep greedy) */
        int at = py_re_emit(pat, RE_ATOMIC, 0, 0, 0, 0, 0);
        int jmp = py_re_emit(pat, RE_JMP, 0, 0, 0, 0, 0);
        pat->prog[at].a = pat->nprog;
        PyReNode copy = *n;
        copy.z = 1;
        py_re_compile_rep(pat, &copy);
        py_re_emit(pat, RE_RET, 0, 0, 0, 0, 0);
        pat->prog[jmp].a = pat->nprog;
        return;
    }
    for (int i = 0; i < n->x; i++) py_re_compile_node(pat, child);
    if (n->y < 0) {
        /* star loop over child */
        int mark = pat->nmarks++;
        int split = py_re_emit(pat, RE_SPLIT, 0, 0, 0, 0, 0);
        int body = pat->nprog;
        py_re_emit(pat, RE_MARK, mark, 0, 0, 0, 0);
        py_re_compile_node(pat, child);
        py_re_emit(pat, RE_PROGRESS, mark, split, 0, 0, 0);
        int after = pat->nprog;
        pat->prog[split].a = n->z ? body : after;
        pat->prog[split].b = n->z ? after : body;
    } else {
        int extra = n->y - n->x;
        int splits[1024];
        if (extra > 1024) py_re_error("repeat count too large");
        for (int i = 0; i < extra; i++) {
            splits[i] = py_re_emit(pat, RE_SPLIT, 0, 0, 0, 0, 0);
            pat->prog[splits[i]].a = pat->nprog;      /* body (greedy) */
            pat->prog[splits[i]].b = -1;              /* after, patched */
            if (!n->z) {
                pat->prog[splits[i]].b = pat->nprog;
                pat->prog[splits[i]].a = -1;
            }
            py_re_compile_node(pat, child);
        }
        for (int i = 0; i < extra; i++) {
            if (pat->prog[splits[i]].a == -1)
                pat->prog[splits[i]].a = pat->nprog;
            if (pat->prog[splits[i]].b == -1)
                pat->prog[splits[i]].b = pat->nprog;
        }
    }
}
static PYAOT_UNUSED void py_re_compile_node(PyRePattern *pat, PyReNode *n) {
    switch (n->kind) {
    case RN_EMPTY: break;
    case RN_CHAR: py_re_emit(pat, RE_CHAR, n->x, n->y, 0, 0, 0); break;
    case RN_ANY: py_re_emit(pat, RE_ANY, n->x, 0, 0, 0, 0); break;
    case RN_CLASS:
        py_re_emit(pat, RE_CLASS, py_re_add_class(pat, n->cls), n->x,
                   0, 0, 0);
        break;
    case RN_BOL: py_re_emit(pat, RE_BOL, n->x, 0, 0, 0, 0); break;
    case RN_EOL: py_re_emit(pat, RE_EOL, n->x, 0, 0, 0, 0); break;
    case RN_WB: py_re_emit(pat, RE_WB, 0, 0, 0, 0, 0); break;
    case RN_NWB: py_re_emit(pat, RE_NWB, 0, 0, 0, 0, 0); break;
    case RN_BOS: py_re_emit(pat, RE_BOS, 0, 0, 0, 0, 0); break;
    case RN_EOS: py_re_emit(pat, RE_EOS, 0, 0, 0, 0, 0); break;
    case RN_BACKREF: py_re_emit(pat, RE_BACKREF, n->x, n->y, 0, 0, 0); break;
    case RN_GROUP:
        py_re_emit(pat, RE_SAVE, 2 * n->x, 0, 0, 0, 0);
        py_re_compile_node(pat, n->a);
        py_re_emit(pat, RE_SAVE, 2 * n->x + 1, 0, 0, 0, 0);
        break;
    case RN_SEQ:
        for (int i = 0; i < n->nkids; i++)
            py_re_compile_node(pat, n->kids[i]);
        break;
    case RN_ALT: {
        int jmps[256];
        int nj = 0;
        for (int i = 0; i < n->nkids; i++) {
            if (i + 1 < n->nkids) {
                int split = py_re_emit(pat, RE_SPLIT, 0, 0, 0, 0, 0);
                pat->prog[split].a = pat->nprog;
                py_re_compile_node(pat, n->kids[i]);
                if (nj >= 256) py_re_error("too many alternatives");
                jmps[nj++] = py_re_emit(pat, RE_JMP, 0, 0, 0, 0, 0);
                pat->prog[split].b = pat->nprog;
            } else {
                py_re_compile_node(pat, n->kids[i]);
            }
        }
        for (int i = 0; i < nj; i++) pat->prog[jmps[i]].a = pat->nprog;
        break;
    }
    case RN_REP: py_re_compile_rep(pat, n); break;
    case RN_LOOK: {
        int look = py_re_emit(pat, RE_LOOK, 0, n->x, n->y, n->z, 0);
        int jmp = py_re_emit(pat, RE_JMP, 0, 0, 0, 0, 0);
        pat->prog[look].a = pat->nprog;
        py_re_compile_node(pat, n->a);
        py_re_emit(pat, RE_RET, 0, 0, 0, 0, 0);
        pat->prog[jmp].a = pat->nprog;
        break;
    }
    case RN_ATOMIC: {
        int at = py_re_emit(pat, RE_ATOMIC, 0, 0, 0, 0, 0);
        int jmp = py_re_emit(pat, RE_JMP, 0, 0, 0, 0, 0);
        pat->prog[at].a = pat->nprog;
        py_re_compile_node(pat, n->a);
        py_re_emit(pat, RE_RET, 0, 0, 0, 0, 0);
        pat->prog[jmp].a = pat->nprog;
        break;
    }
    case RN_COND: {
        int cond = py_re_emit(pat, RE_COND, n->x, 0, 0, 0, 0);
        pat->prog[cond].b = pat->nprog;
        py_re_compile_node(pat, n->a);
        int jmp = py_re_emit(pat, RE_JMP, 0, 0, 0, 0, 0);
        pat->prog[cond].c = pat->nprog;
        if (n->b) py_re_compile_node(pat, n->b);
        pat->prog[jmp].a = pat->nprog;
        break;
    }
    }
}
static PYAOT_UNUSED PyRePattern *py_re_compile_uncached(const char *pattern,
                                                        long long flags) {
    PyRePattern *pat = (PyRePattern *)calloc(1, sizeof(PyRePattern));
    if (!pat) py_die("MemoryError");
    pat->pattern = py_strdup(pattern);
    pat->flags = flags;
    pat->names = (char **)calloc(strlen(pattern) + 2, sizeof(char *));
    if (!pat->names) py_die("MemoryError");
    PyReParser ps;
    ps.p = (const unsigned char *)pattern;
    ps.start = ps.p;
    ps.pat = pat;
    ps.ngroups = 0;
    ps.depth = 0;
    ps.seen_any = 0;
    int parse_flags = (int)flags;
    PyReNode *root = py_re_parse_alt(&ps, parse_flags);
    if (*ps.p == ')') py_re_error("unbalanced parenthesis");
    if (*ps.p) py_re_error("bad pattern");
    pat->ngroups = ps.ngroups;
    py_re_emit(pat, RE_SAVE, 0, 0, 0, 0, 0);
    py_re_compile_node(pat, root);
    py_re_emit(pat, RE_SAVE, 1, 0, 0, 0, 0);
    py_re_emit(pat, RE_RET, 0, 0, 0, 0, 0);
    return pat;
}
static PyRePattern *py_re_cache[64];
static int py_re_cache_n = 0;
static PYAOT_UNUSED PyRePattern *py_re_compile(const char *pattern,
                                               long long flags) {
    if (!(flags & PY_RE_A)) flags |= PY_RE_U;  /* str patterns: UNICODE */
    for (int i = 0; i < py_re_cache_n; i++)
        if (py_re_cache[i]->flags == flags &&
            strcmp(py_re_cache[i]->pattern, pattern) == 0)
            return py_re_cache[i];
    PyRePattern *pat = py_re_compile_uncached(pattern, flags);
    if (py_re_cache_n < 64) py_re_cache[py_re_cache_n++] = pat;
    return pat;
}
/* --- matcher --- */
typedef struct {
    PyRePattern *pat;
    const unsigned char *s;
    long long len;         /* endpos: matching sees s[0..len) */
    long long *caps;
    long long *marks;
    long long must_end;    /* -1 or required final pos */
    long long forbid_empty_at;
    long long start_pos;
    long long final_pos;
    long long steps;
} PyReState;
static PYAOT_UNUSED int py_re_match_pc(PyReState *st, int pc, long long pos);
static PYAOT_UNUSED void py_re_save_state(PyReState *st, long long *caps,
                                          long long *marks) {
    memcpy(caps, st->caps,
           sizeof(long long) * (size_t)(2 * (st->pat->ngroups + 1)));
    if (st->pat->nmarks)
        memcpy(marks, st->marks,
               sizeof(long long) * (size_t)st->pat->nmarks);
}
static PYAOT_UNUSED void py_re_restore_state(PyReState *st, long long *caps,
                                             long long *marks) {
    memcpy(st->caps, caps,
           sizeof(long long) * (size_t)(2 * (st->pat->ngroups + 1)));
    if (st->pat->nmarks)
        memcpy(st->marks, marks,
               sizeof(long long) * (size_t)st->pat->nmarks);
}
static PYAOT_UNUSED int py_re_repchar_test(PyReState *st, PyReInstr *in,
                                           int c) {
    int kind = in->d;
    if (kind == RN_ANY) return in->e || c != '\n';
    if (kind == RN_CHAR) {
        int want = in->e & 0xFFFFF;
        if (in->e & (1 << 20))
            return py_re_lower(c) == py_re_lower(want);
        return c == want;
    }
    /* RN_CLASS */
    int cls = in->e & 0xFFFFF;
    if (py_re_class_test(st->pat->classes[cls], c)) return 1;
    if (in->e & (1 << 20)) {
        int other = (c >= 'a' && c <= 'z') ? c - 32
                    : (c >= 'A' && c <= 'Z') ? c + 32 : c;
        return py_re_class_test(st->pat->classes[cls], other);
    }
    return 0;
}
static PYAOT_UNUSED int py_re_match_pc(PyReState *st, int pc, long long pos) {
    if (++st->steps > 200000000LL)
        py_die("RuntimeError: re match step limit exceeded in pyaot "
               "(catastrophic backtracking?)");
    PyReInstr *in = &st->pat->prog[pc];
    switch (in->op) {
    case RE_RET:
        if (st->must_end >= 0 && pos != st->must_end) return 0;
        if (st->forbid_empty_at >= 0 && st->start_pos == st->forbid_empty_at &&
            pos == st->forbid_empty_at)
            return 0;
        st->final_pos = pos;
        return 1;
    case RE_CHAR: {
        if (pos >= st->len) return 0;
        int c = st->s[pos];
        int ok = in->b ? py_re_lower(c) == py_re_lower(in->a) : c == in->a;
        return ok && py_re_match_pc(st, pc + 1, pos + 1);
    }
    case RE_ANY:
        return pos < st->len && (in->a || st->s[pos] != '\n') &&
               py_re_match_pc(st, pc + 1, pos + 1);
    case RE_CLASS: {
        if (pos >= st->len) return 0;
        int c = st->s[pos];
        int ok = py_re_class_test(st->pat->classes[in->a], c);
        if (!ok && in->b) {
            int other = (c >= 'a' && c <= 'z') ? c - 32
                        : (c >= 'A' && c <= 'Z') ? c + 32 : c;
            ok = py_re_class_test(st->pat->classes[in->a], other);
        }
        return ok && py_re_match_pc(st, pc + 1, pos + 1);
    }
    case RE_BOL:
        return (pos == 0 || (in->a && pos > 0 && st->s[pos - 1] == '\n')) &&
               py_re_match_pc(st, pc + 1, pos);
    case RE_EOL:
        return (pos == st->len ||
                (pos == st->len - 1 && st->s[pos] == '\n') ||
                (in->a && pos < st->len && st->s[pos] == '\n')) &&
               py_re_match_pc(st, pc + 1, pos);
    case RE_WB: case RE_NWB: {
        int before = pos > 0 && py_re_isword(st->s[pos - 1]);
        int after = pos < st->len && py_re_isword(st->s[pos]);
        int boundary = before != after;
        return (in->op == RE_WB ? boundary : !boundary) &&
               py_re_match_pc(st, pc + 1, pos);
    }
    case RE_BOS:
        return pos == 0 && py_re_match_pc(st, pc + 1, pos);
    case RE_EOS:
        return pos == st->len && py_re_match_pc(st, pc + 1, pos);
    case RE_SAVE: {
        long long old = st->caps[in->a];
        st->caps[in->a] = pos;
        if (py_re_match_pc(st, pc + 1, pos)) return 1;
        st->caps[in->a] = old;
        return 0;
    }
    case RE_SPLIT: {
        long long *caps = (long long *)malloc(
            sizeof(long long) * (size_t)(2 * (st->pat->ngroups + 1)));
        long long *marks = (long long *)malloc(
            sizeof(long long) * (size_t)(st->pat->nmarks ? st->pat->nmarks : 1));
        if (!caps || !marks) py_die("MemoryError");
        py_re_save_state(st, caps, marks);
        int ok = py_re_match_pc(st, in->a, pos);
        if (!ok) {
            py_re_restore_state(st, caps, marks);
            ok = py_re_match_pc(st, in->b, pos);
        }
        free(caps);
        free(marks);
        return ok;
    }
    case RE_JMP:
        return py_re_match_pc(st, in->a, pos);
    case RE_MARK: {
        long long old = st->marks[in->a];
        st->marks[in->a] = pos;
        if (py_re_match_pc(st, pc + 1, pos)) return 1;
        st->marks[in->a] = old;
        return 0;
    }
    case RE_PROGRESS:
        if (pos == st->marks[in->a]) return 0;
        return py_re_match_pc(st, in->b, pos);
    case RE_REPCHAR: {
        long long count = 0;
        long long maxc = in->b < 0 ? st->len - pos : in->b;
        while (count < maxc && pos + count < st->len &&
               py_re_repchar_test(st, in, st->s[pos + count]))
            count++;
        if (count < in->a) return 0;
        if (in->c == 2)  /* possessive */
            return py_re_match_pc(st, pc + 1, pos + count);
        long long *caps = (long long *)malloc(
            sizeof(long long) * (size_t)(2 * (st->pat->ngroups + 1)));
        long long *marks = (long long *)malloc(
            sizeof(long long) * (size_t)(st->pat->nmarks ? st->pat->nmarks : 1));
        if (!caps || !marks) py_die("MemoryError");
        py_re_save_state(st, caps, marks);
        int ok = 0;
        if (in->c == 1) {
            for (long long k = count; k >= in->a && !ok; k--) {
                py_re_restore_state(st, caps, marks);
                ok = py_re_match_pc(st, pc + 1, pos + k);
            }
        } else {
            for (long long k = in->a; k <= count && !ok; k++) {
                py_re_restore_state(st, caps, marks);
                ok = py_re_match_pc(st, pc + 1, pos + k);
            }
        }
        free(caps);
        free(marks);
        return ok;
    }
    case RE_BACKREF: {
        long long gs = st->caps[2 * in->a], ge = st->caps[2 * in->a + 1];
        if (gs < 0 || ge < 0) return 0;
        long long n = ge - gs;
        if (pos + n > st->len) return 0;
        for (long long i = 0; i < n; i++) {
            int a = st->s[pos + i], b = st->s[gs + i];
            if (in->b ? py_re_lower(a) != py_re_lower(b) : a != b)
                return 0;
        }
        return py_re_match_pc(st, pc + 1, pos + n);
    }
    case RE_LOOK: {
        long long *caps = (long long *)malloc(
            sizeof(long long) * (size_t)(2 * (st->pat->ngroups + 1)));
        long long *marks = (long long *)malloc(
            sizeof(long long) * (size_t)(st->pat->nmarks ? st->pat->nmarks : 1));
        if (!caps || !marks) py_die("MemoryError");
        py_re_save_state(st, caps, marks);
        long long save_must = st->must_end;
        long long save_forbid = st->forbid_empty_at;
        long long save_start = st->start_pos;
        st->forbid_empty_at = -1;
        int ok;
        if (in->c) {  /* lookbehind */
            if (pos < in->d) {
                free(caps); free(marks);
                return 0;
            }
            st->must_end = pos;
            st->start_pos = pos - in->d;
            ok = py_re_match_pc(st, in->a, pos - in->d);
        } else {
            st->must_end = -1;
            st->start_pos = pos;
            ok = py_re_match_pc(st, in->a, pos);
        }
        st->must_end = save_must;
        st->forbid_empty_at = save_forbid;
        st->start_pos = save_start;
        if (in->b) {  /* positive */
            if (!ok) {
                py_re_restore_state(st, caps, marks);
                free(caps); free(marks);
                return 0;
            }
            /* captures from lookaround are kept; atomic: no retry */
            if (py_re_match_pc(st, pc + 1, pos)) {
                free(caps); free(marks);
                return 1;
            }
            py_re_restore_state(st, caps, marks);
            free(caps); free(marks);
            return 0;
        }
        py_re_restore_state(st, caps, marks);
        free(caps); free(marks);
        if (ok) return 0;
        return py_re_match_pc(st, pc + 1, pos);
    }
    case RE_ATOMIC: {
        long long *caps = (long long *)malloc(
            sizeof(long long) * (size_t)(2 * (st->pat->ngroups + 1)));
        long long *marks = (long long *)malloc(
            sizeof(long long) * (size_t)(st->pat->nmarks ? st->pat->nmarks : 1));
        if (!caps || !marks) py_die("MemoryError");
        py_re_save_state(st, caps, marks);
        long long save_must = st->must_end;
        long long save_forbid = st->forbid_empty_at;
        st->must_end = -1;
        st->forbid_empty_at = -1;
        int ok = py_re_match_pc(st, in->a, pos);
        long long end = st->final_pos;
        st->must_end = save_must;
        st->forbid_empty_at = save_forbid;
        if (ok && py_re_match_pc(st, pc + 1, end)) {
            free(caps); free(marks);
            return 1;
        }
        py_re_restore_state(st, caps, marks);
        free(caps); free(marks);
        return 0;
    }
    case RE_COND:
        return py_re_match_pc(st, st->caps[2 * in->a] >= 0 ? in->b : in->c,
                              pos);
    }
    return 0;
}
static PYAOT_UNUSED PyReMatch *py_re_run(PyRePattern *pat, const char *str,
                                         long long pos, long long endpos,
                                         int mode, long long forbid_empty) {
    /* mode: 0 search, 1 match (anchored), 2 fullmatch */
    long long real_len = (long long)strlen(str);
    if (pos < 0) pos = 0;
    if (endpos < 0 || endpos > real_len) endpos = real_len;
    if (pos > endpos) return NULL;
    PyReState st;
    st.pat = pat;
    st.s = (const unsigned char *)str;
    st.len = endpos;
    st.caps = (long long *)malloc(
        sizeof(long long) * (size_t)(2 * (pat->ngroups + 1)));
    st.marks = (long long *)malloc(
        sizeof(long long) * (size_t)(pat->nmarks ? pat->nmarks : 1));
    if (!st.caps || !st.marks) py_die("MemoryError");
    st.must_end = mode == 2 ? endpos : -1;
    st.forbid_empty_at = forbid_empty;
    st.steps = 0;
    long long last_start = mode == 0 ? endpos : pos;
    for (long long start = pos; start <= last_start; start++) {
        for (int i = 0; i < 2 * (pat->ngroups + 1); i++) st.caps[i] = -1;
        for (int i = 0; i < pat->nmarks; i++) st.marks[i] = -1;
        st.start_pos = start;
        st.final_pos = -1;
        if (py_re_match_pc(&st, 0, start)) {
            PyReMatch *m = (PyReMatch *)malloc(sizeof(PyReMatch));
            if (!m) py_die("MemoryError");
            m->pat = pat;
            m->string = py_strdup(str);
            m->pos = pos;
            m->endpos = endpos;
            m->caps = st.caps;
            free(st.marks);
            return m;
        }
    }
    free(st.caps);
    free(st.marks);
    return NULL;
}
static PYAOT_UNUSED PyReMatch *py_re_search(PyRePattern *pat,
                                            const char *str, long long pos,
                                            long long endpos) {
    return py_re_run(pat, str, pos, endpos, 0, -1);
}
static PYAOT_UNUSED PyReMatch *py_re_match(PyRePattern *pat, const char *str,
                                           long long pos, long long endpos) {
    return py_re_run(pat, str, pos, endpos, 1, -1);
}
static PYAOT_UNUSED PyReMatch *py_re_fullmatch(PyRePattern *pat,
                                               const char *str, long long pos,
                                               long long endpos) {
    return py_re_run(pat, str, pos, endpos, 2, -1);
}
static PYAOT_UNUSED int py_re_group_index(PyReMatch *m, const char *name) {
    for (int i = 1; i <= m->pat->ngroups; i++) {
        const char *nm = m->pat->names ? m->pat->names[i] : NULL;
        if (nm && strcmp(nm, name) == 0) return i;
    }
    py_die("IndexError: no such group");
    return -1;
}
static PYAOT_UNUSED char *py_re_group_str(PyReMatch *m, long long idx) {
    if (idx < 0 || idx > m->pat->ngroups)
        py_die("IndexError: no such group");
    long long s = m->caps[2 * idx], e = m->caps[2 * idx + 1];
    if (s < 0 || e < 0) return NULL;  /* None */
    char *out = (char *)malloc((size_t)(e - s) + 1);
    if (!out) py_die("MemoryError");
    memcpy(out, m->string + s, (size_t)(e - s));
    out[e - s] = '\0';
    return out;
}
static PYAOT_UNUSED long long py_re_group_start(PyReMatch *m, long long idx) {
    if (idx < 0 || idx > m->pat->ngroups)
        py_die("IndexError: no such group");
    return m->caps[2 * idx];
}
static PYAOT_UNUSED long long py_re_group_end(PyReMatch *m, long long idx) {
    if (idx < 0 || idx > m->pat->ngroups)
        py_die("IndexError: no such group");
    return m->caps[2 * idx + 1];
}
static PYAOT_UNUSED List *py_re_groups_list(PyReMatch *m, char *def,
                                            int has_def) {
    List *out = py_list_new();
    for (int i = 1; i <= m->pat->ngroups; i++) {
        char *g = py_re_group_str(m, i);
        py_list_append_s(out, g ? g : (has_def ? def : NULL));
    }
    return out;
}
static PYAOT_UNUSED Dict *py_re_groupdict(PyReMatch *m, char *def,
                                          int has_def) {
    Dict *out = py_dict_new();
    for (int i = 1; i <= m->pat->ngroups; i++) {
        const char *nm = m->pat->names ? m->pat->names[i] : NULL;
        if (!nm) continue;
        char *g = py_re_group_str(m, i);
        py_dict_set_ss(out, nm, g ? g : (has_def ? def : NULL));
    }
    return out;
}
static PYAOT_UNUSED Dict *py_re_groupindex(PyRePattern *pat) {
    Dict *out = py_dict_new();
    for (int i = 1; i <= pat->ngroups; i++) {
        const char *nm = pat->names ? pat->names[i] : NULL;
        if (nm) py_dict_set_si(out, nm, i);
    }
    return out;
}
static PYAOT_UNUSED long long py_re_lastindex(PyReMatch *m) {
    long long best = -1, best_end = -1;
    for (int i = 1; i <= m->pat->ngroups; i++) {
        long long e = m->caps[2 * i + 1];
        if (e >= 0 && e >= best_end) { best_end = e; best = i; }
    }
    return best;
}
static PYAOT_UNUSED char *py_re_lastgroup(PyReMatch *m) {
    long long idx = py_re_lastindex(m);
    if (idx < 0) return NULL;
    const char *nm = m->pat->names ? m->pat->names[idx] : NULL;
    return nm ? py_strdup(nm) : NULL;
}
static PYAOT_UNUSED char *py_re_pattern_repr(PyRePattern *pat) {
    char *r = py_str_repr(pat->pattern);
    char flagbuf[128] = "";
    struct { int bit; const char *name; } known[] = {
        {PY_RE_I, "IGNORECASE"}, {PY_RE_M, "MULTILINE"},
        {PY_RE_S, "DOTALL"}, {PY_RE_X, "VERBOSE"}, {PY_RE_A, "ASCII"}};
    for (int i = 0; i < 5; i++) {
        if (pat->flags & known[i].bit) {
            if (flagbuf[0]) strcat(flagbuf, "|");
            strcat(flagbuf, "re.");
            strcat(flagbuf, known[i].name);
        }
    }
    size_t n = strlen(r) + strlen(flagbuf) + 32;
    char *out = (char *)malloc(n);
    if (!out) py_die("MemoryError");
    if (flagbuf[0])
        snprintf(out, n, "re.compile(%s, %s)", r, flagbuf);
    else
        snprintf(out, n, "re.compile(%s)", r);
    return out;
}
static PYAOT_UNUSED char *py_re_match_repr(PyReMatch *m) {
    char *g = py_re_group_str(m, 0);
    char *r = py_str_repr(g ? g : "");
    size_t n = strlen(r) + 96;
    char *out = (char *)malloc(n);
    if (!out) py_die("MemoryError");
    snprintf(out, n, "<re.Match object; span=(%lld, %lld), match=%s>",
             m->caps[0], m->caps[1], r);
    return out;
}
/* Scanner shared by finditer/findall/sub/split: CPython empty-match
   semantics (an empty match is followed by a non-empty match at the
   same position if one exists). */
typedef struct {
    PyRePattern *pat;
    const char *str;
    long long pos, endpos;
    long long forbid_empty;
    int done;
} PyReScanner;
static PYAOT_UNUSED PyReMatch *py_re_scan_next(PyReScanner *sc) {
    if (sc->done) return NULL;
    PyReMatch *m = py_re_run(sc->pat, sc->str, sc->pos, sc->endpos, 0,
                              sc->forbid_empty);
    if (!m) { sc->done = 1; return NULL; }
    if (m->caps[0] == m->caps[1]) {
        sc->pos = m->caps[1];
        sc->forbid_empty = m->caps[1];
    } else {
        sc->pos = m->caps[1];
        sc->forbid_empty = -1;
    }
    return m;
}
static PYAOT_UNUSED List *py_re_finditer(PyRePattern *pat, const char *str,
                                         long long pos, long long endpos) {
    List *out = py_list_new();
    PyReScanner sc = {pat, str, pos, endpos, -1, 0};
    PyReMatch *m;
    while ((m = py_re_scan_next(&sc)) != NULL)
        py_list_append_p(out, m);
    return out;
}
static PYAOT_UNUSED List *py_re_findall(PyRePattern *pat, const char *str,
                                        long long pos, long long endpos,
                                        int mode) {
    /* mode: 0 whole match, 1 group 1, 2 tuples of all groups */
    List *out = py_list_new();
    PyReScanner sc = {pat, str, pos, endpos, -1, 0};
    PyReMatch *m;
    while ((m = py_re_scan_next(&sc)) != NULL) {
        if (mode == 2) {
            List *tup = py_list_new();
            for (int i = 1; i <= pat->ngroups; i++) {
                char *g = py_re_group_str(m, i);
                py_list_append_s(tup, g ? g : py_strdup(""));
            }
            py_list_append_p(out, tup);
        } else {
            char *g = py_re_group_str(m, mode == 1 ? 1 : 0);
            py_list_append_s(out, g ? g : py_strdup(""));
        }
    }
    return out;
}
static PYAOT_UNUSED char *py_re_expand(PyReMatch *m, const char *templ) {
    PyBuf out; py_buf_init(&out);
    const unsigned char *p = (const unsigned char *)templ;
    while (*p) {
        if (*p != '\\') {
            py_buf_putc(&out, (char)*p);
            p++;
            continue;
        }
        p++;
        int c = *p;
        if (!c) py_re_error("bad escape (end of pattern)");
        p++;
        if (c == 'g') {
            if (*p != '<') py_re_error("bad escape \\g");
            p++;
            const unsigned char *s = p;
            while (*p && *p != '>') p++;
            if (*p != '>') py_re_error("missing >, unterminated name");
            long len = p - s;
            p++;
            int idx;
            if (len > 0 && py_re_isdigit(s[0])) {
                char buf[32];
                if (len >= 31) py_re_error("invalid group reference");
                memcpy(buf, s, (size_t)len);
                buf[len] = '\0';
                idx = atoi(buf);
                if (idx < 0 || idx > m->pat->ngroups)
                    py_re_error("invalid group reference");
            } else {
                char *name = (char *)malloc((size_t)len + 1);
                if (!name) py_die("MemoryError");
                memcpy(name, s, (size_t)len);
                name[len] = '\0';
                idx = py_re_group_index(m, name);
            }
            char *g = py_re_group_str(m, idx);
            if (g) py_buf_puts(&out, g);
        } else if (c >= '1' && c <= '9') {
            int idx = c - '0';
            if (idx > m->pat->ngroups)
                py_re_error("invalid group reference");
            char *g = py_re_group_str(m, idx);
            if (g) py_buf_puts(&out, g);
        } else if (c == 'n') py_buf_putc(&out, '\n');
        else if (c == 'r') py_buf_putc(&out, '\r');
        else if (c == 't') py_buf_putc(&out, '\t');
        else if (c == 'f') py_buf_putc(&out, '\f');
        else if (c == 'v') py_buf_putc(&out, '\v');
        else if (c == 'a') py_buf_putc(&out, '\a');
        else if (c == '0') {
            long v = 0;
            int n = 1;
            while (n < 3 && *p >= '0' && *p <= '7') {
                v = v * 8 + (*p - '0');
                p++;
                n++;
            }
            py_buf_putc(&out, (char)v);
        } else if ((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z')) {
            char buf[64];
            snprintf(buf, sizeof buf, "bad escape \\%c", c);
            py_re_error(buf);
        } else {
            py_buf_putc(&out, (char)c);
        }
    }
    return out.buf;
}
static PYAOT_UNUSED char *py_re_sub(PyRePattern *pat, const char *repl,
                                    const char *str, long long count,
                                    long long *nsub) {
    PyBuf out; py_buf_init(&out);
    PyReScanner sc = {pat, str, 0, (long long)strlen(str), -1, 0};
    long long last = 0, done = 0;
    PyReMatch *m;
    while ((count <= 0 || done < count) &&
           (m = py_re_scan_next(&sc)) != NULL) {
        py_buf_putn(&out, str + last, (size_t)(m->caps[0] - last));
        char *expanded = py_re_expand(m, repl);
        py_buf_puts(&out, expanded);
        last = m->caps[1];
        done++;
    }
    py_buf_puts(&out, str + last);
    if (nsub) *nsub = done;
    return out.buf;
}
static PYAOT_UNUSED List *py_re_subn(PyRePattern *pat, const char *repl,
                                     const char *str, long long count) {
    long long n = 0;
    char *result = py_re_sub(pat, repl, str, count, &n);
    List *out = py_list_new();
    py_list_append_s(out, result);
    py_list_append_i(out, n);
    return out;
}
static PYAOT_UNUSED List *py_re_split(PyRePattern *pat, const char *str,
                                      long long maxsplit) {
    List *out = py_list_new();
    PyReScanner sc = {pat, str, 0, (long long)strlen(str), -1, 0};
    long long last = 0, done = 0;
    PyReMatch *m;
    while ((maxsplit <= 0 || done < maxsplit) &&
           (m = py_re_scan_next(&sc)) != NULL) {
        char *piece = (char *)malloc((size_t)(m->caps[0] - last) + 1);
        if (!piece) py_die("MemoryError");
        memcpy(piece, str + last, (size_t)(m->caps[0] - last));
        piece[m->caps[0] - last] = '\0';
        py_list_append_s(out, piece);
        for (int i = 1; i <= pat->ngroups; i++)
            py_list_append_s(out, py_re_group_str(m, i));  /* NULL = None */
        last = m->caps[1];
        done++;
    }
    py_list_append_s(out, py_strdup(str + last));
    return out;
}
static PYAOT_UNUSED char *py_str_substring(const char *s, long long a,
                                           long long b) {
    if (b < a) b = a;
    char *out = (char *)malloc((size_t)(b - a) + 1);
    if (!out) py_die("MemoryError");
    memcpy(out, s + a, (size_t)(b - a));
    out[b - a] = '\0';
    return out;
}
static PYAOT_UNUSED char *py_re_escape(const char *str) {
    PyBuf out; py_buf_init(&out);
    for (const unsigned char *p = (const unsigned char *)str; *p; p++) {
        if (py_re_isword(*p))
            py_buf_putc(&out, (char)*p);
        else {
            py_buf_putc(&out, '\\');
            py_buf_putc(&out, (char)*p);
        }
    }
    return out.buf;
}

/* ---- hashlib shim: md5/sha1/sha224/sha256/sha384/sha512 on str
   (UTF-8 bytes; pyaot has no bytes type yet) ---- */
typedef struct {
    int algo;              /* 0 md5, 1 sha1, 2 sha224, 3 sha256,
                              4 sha384, 5 sha512 */
    uint32_t h32[8];
    uint64_t h64[8];
    unsigned char buf[128];
    size_t buflen;
    uint64_t total;
} PyHash;
static PYAOT_UNUSED int py_hash_blocksize(int algo) {
    return algo >= 4 ? 128 : 64;
}
static PYAOT_UNUSED int py_hash_digestsize(int algo) {
    static const int sizes[] = {16, 20, 28, 32, 48, 64};
    return sizes[algo];
}
static PYAOT_UNUSED const char *py_hash_name(int algo) {
    static const char *names[] = {"md5", "sha1", "sha224", "sha256",
                                  "sha384", "sha512"};
    return names[algo];
}
static PYAOT_UNUSED uint32_t py_rotr32(uint32_t x, int n) {
    return (x >> n) | (x << (32 - n));
}
static PYAOT_UNUSED uint32_t py_rotl32(uint32_t x, int n) {
    return (x << n) | (x >> (32 - n));
}
static PYAOT_UNUSED uint64_t py_rotr64(uint64_t x, int n) {
    return (x >> n) | (x << (64 - n));
}
static PYAOT_UNUSED void py_md5_block(uint32_t *h, const unsigned char *p) {
    static const uint32_t K[64] = {
        0xd76aa478,0xe8c7b756,0x242070db,0xc1bdceee,0xf57c0faf,0x4787c62a,
        0xa8304613,0xfd469501,0x698098d8,0x8b44f7af,0xffff5bb1,0x895cd7be,
        0x6b901122,0xfd987193,0xa679438e,0x49b40821,0xf61e2562,0xc040b340,
        0x265e5a51,0xe9b6c7aa,0xd62f105d,0x02441453,0xd8a1e681,0xe7d3fbc8,
        0x21e1cde6,0xc33707d6,0xf4d50d87,0x455a14ed,0xa9e3e905,0xfcefa3f8,
        0x676f02d9,0x8d2a4c8a,0xfffa3942,0x8771f681,0x6d9d6122,0xfde5380c,
        0xa4beea44,0x4bdecfa9,0xf6bb4b60,0xbebfbc70,0x289b7ec6,0xeaa127fa,
        0xd4ef3085,0x04881d05,0xd9d4d039,0xe6db99e5,0x1fa27cf8,0xc4ac5665,
        0xf4292244,0x432aff97,0xab9423a7,0xfc93a039,0x655b59c3,0x8f0ccc92,
        0xffeff47d,0x85845dd1,0x6fa87e4f,0xfe2ce6e0,0xa3014314,0x4e0811a1,
        0xf7537e82,0xbd3af235,0x2ad7d2bb,0xeb86d391};
    static const int S[64] = {
        7,12,17,22,7,12,17,22,7,12,17,22,7,12,17,22,
        5,9,14,20,5,9,14,20,5,9,14,20,5,9,14,20,
        4,11,16,23,4,11,16,23,4,11,16,23,4,11,16,23,
        6,10,15,21,6,10,15,21,6,10,15,21,6,10,15,21};
    uint32_t w[16];
    for (int i = 0; i < 16; i++)
        w[i] = (uint32_t)p[4*i] | ((uint32_t)p[4*i+1] << 8) |
               ((uint32_t)p[4*i+2] << 16) | ((uint32_t)p[4*i+3] << 24);
    uint32_t a = h[0], b = h[1], c = h[2], d = h[3];
    for (int i = 0; i < 64; i++) {
        uint32_t f;
        int g;
        if (i < 16) { f = (b & c) | (~b & d); g = i; }
        else if (i < 32) { f = (d & b) | (~d & c); g = (5*i + 1) % 16; }
        else if (i < 48) { f = b ^ c ^ d; g = (3*i + 5) % 16; }
        else { f = c ^ (b | ~d); g = (7*i) % 16; }
        f = f + a + K[i] + w[g];
        a = d; d = c; c = b;
        b = b + py_rotl32(f, S[i]);
    }
    h[0] += a; h[1] += b; h[2] += c; h[3] += d;
}
static PYAOT_UNUSED void py_sha1_block(uint32_t *h, const unsigned char *p) {
    uint32_t w[80];
    for (int i = 0; i < 16; i++)
        w[i] = ((uint32_t)p[4*i] << 24) | ((uint32_t)p[4*i+1] << 16) |
               ((uint32_t)p[4*i+2] << 8) | (uint32_t)p[4*i+3];
    for (int i = 16; i < 80; i++)
        w[i] = py_rotl32(w[i-3] ^ w[i-8] ^ w[i-14] ^ w[i-16], 1);
    uint32_t a = h[0], b = h[1], c = h[2], d = h[3], e = h[4];
    for (int i = 0; i < 80; i++) {
        uint32_t f, k;
        if (i < 20) { f = (b & c) | (~b & d); k = 0x5a827999; }
        else if (i < 40) { f = b ^ c ^ d; k = 0x6ed9eba1; }
        else if (i < 60) { f = (b & c) | (b & d) | (c & d); k = 0x8f1bbcdc; }
        else { f = b ^ c ^ d; k = 0xca62c1d6; }
        uint32_t tmp = py_rotl32(a, 5) + f + e + k + w[i];
        e = d; d = c; c = py_rotl32(b, 30); b = a; a = tmp;
    }
    h[0] += a; h[1] += b; h[2] += c; h[3] += d; h[4] += e;
}
static PYAOT_UNUSED void py_sha256_block(uint32_t *h,
                                         const unsigned char *p) {
    static const uint32_t K[64] = {
        0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,
        0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,
        0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,
        0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
        0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,
        0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,
        0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,
        0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
        0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,
        0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,
        0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2};
    uint32_t w[64];
    for (int i = 0; i < 16; i++)
        w[i] = ((uint32_t)p[4*i] << 24) | ((uint32_t)p[4*i+1] << 16) |
               ((uint32_t)p[4*i+2] << 8) | (uint32_t)p[4*i+3];
    for (int i = 16; i < 64; i++) {
        uint32_t s0 = py_rotr32(w[i-15], 7) ^ py_rotr32(w[i-15], 18) ^
                      (w[i-15] >> 3);
        uint32_t s1 = py_rotr32(w[i-2], 17) ^ py_rotr32(w[i-2], 19) ^
                      (w[i-2] >> 10);
        w[i] = w[i-16] + s0 + w[i-7] + s1;
    }
    uint32_t a=h[0],b=h[1],c=h[2],d=h[3],e=h[4],f=h[5],g=h[6],hh=h[7];
    for (int i = 0; i < 64; i++) {
        uint32_t S1 = py_rotr32(e,6) ^ py_rotr32(e,11) ^ py_rotr32(e,25);
        uint32_t ch = (e & f) ^ (~e & g);
        uint32_t t1 = hh + S1 + ch + K[i] + w[i];
        uint32_t S0 = py_rotr32(a,2) ^ py_rotr32(a,13) ^ py_rotr32(a,22);
        uint32_t maj = (a & b) ^ (a & c) ^ (b & c);
        uint32_t t2 = S0 + maj;
        hh=g; g=f; f=e; e=d+t1; d=c; c=b; b=a; a=t1+t2;
    }
    h[0]+=a; h[1]+=b; h[2]+=c; h[3]+=d; h[4]+=e; h[5]+=f; h[6]+=g; h[7]+=hh;
}
static PYAOT_UNUSED void py_sha512_block(uint64_t *h,
                                         const unsigned char *p) {
    static const uint64_t K[80] = {
        0x428a2f98d728ae22ULL,0x7137449123ef65cdULL,0xb5c0fbcfec4d3b2fULL,
        0xe9b5dba58189dbbcULL,0x3956c25bf348b538ULL,0x59f111f1b605d019ULL,
        0x923f82a4af194f9bULL,0xab1c5ed5da6d8118ULL,0xd807aa98a3030242ULL,
        0x12835b0145706fbeULL,0x243185be4ee4b28cULL,0x550c7dc3d5ffb4e2ULL,
        0x72be5d74f27b896fULL,0x80deb1fe3b1696b1ULL,0x9bdc06a725c71235ULL,
        0xc19bf174cf692694ULL,0xe49b69c19ef14ad2ULL,0xefbe4786384f25e3ULL,
        0x0fc19dc68b8cd5b5ULL,0x240ca1cc77ac9c65ULL,0x2de92c6f592b0275ULL,
        0x4a7484aa6ea6e483ULL,0x5cb0a9dcbd41fbd4ULL,0x76f988da831153b5ULL,
        0x983e5152ee66dfabULL,0xa831c66d2db43210ULL,0xb00327c898fb213fULL,
        0xbf597fc7beef0ee4ULL,0xc6e00bf33da88fc2ULL,0xd5a79147930aa725ULL,
        0x06ca6351e003826fULL,0x142929670a0e6e70ULL,0x27b70a8546d22ffcULL,
        0x2e1b21385c26c926ULL,0x4d2c6dfc5ac42aedULL,0x53380d139d95b3dfULL,
        0x650a73548baf63deULL,0x766a0abb3c77b2a8ULL,0x81c2c92e47edaee6ULL,
        0x92722c851482353bULL,0xa2bfe8a14cf10364ULL,0xa81a664bbc423001ULL,
        0xc24b8b70d0f89791ULL,0xc76c51a30654be30ULL,0xd192e819d6ef5218ULL,
        0xd69906245565a910ULL,0xf40e35855771202aULL,0x106aa07032bbd1b8ULL,
        0x19a4c116b8d2d0c8ULL,0x1e376c085141ab53ULL,0x2748774cdf8eeb99ULL,
        0x34b0bcb5e19b48a8ULL,0x391c0cb3c5c95a63ULL,0x4ed8aa4ae3418acbULL,
        0x5b9cca4f7763e373ULL,0x682e6ff3d6b2b8a3ULL,0x748f82ee5defb2fcULL,
        0x78a5636f43172f60ULL,0x84c87814a1f0ab72ULL,0x8cc702081a6439ecULL,
        0x90befffa23631e28ULL,0xa4506cebde82bde9ULL,0xbef9a3f7b2c67915ULL,
        0xc67178f2e372532bULL,0xca273eceea26619cULL,0xd186b8c721c0c207ULL,
        0xeada7dd6cde0eb1eULL,0xf57d4f7fee6ed178ULL,0x06f067aa72176fbaULL,
        0x0a637dc5a2c898a6ULL,0x113f9804bef90daeULL,0x1b710b35131c471bULL,
        0x28db77f523047d84ULL,0x32caab7b40c72493ULL,0x3c9ebe0a15c9bebcULL,
        0x431d67c49c100d4cULL,0x4cc5d4becb3e42b6ULL,0x597f299cfc657e2aULL,
        0x5fcb6fab3ad6faecULL,0x6c44198c4a475817ULL};
    uint64_t w[80];
    for (int i = 0; i < 16; i++) {
        uint64_t v = 0;
        for (int j = 0; j < 8; j++) v = (v << 8) | p[8*i+j];
        w[i] = v;
    }
    for (int i = 16; i < 80; i++) {
        uint64_t s0 = py_rotr64(w[i-15],1) ^ py_rotr64(w[i-15],8) ^
                      (w[i-15] >> 7);
        uint64_t s1 = py_rotr64(w[i-2],19) ^ py_rotr64(w[i-2],61) ^
                      (w[i-2] >> 6);
        w[i] = w[i-16] + s0 + w[i-7] + s1;
    }
    uint64_t a=h[0],b=h[1],c=h[2],d=h[3],e=h[4],f=h[5],g=h[6],hh=h[7];
    for (int i = 0; i < 80; i++) {
        uint64_t S1 = py_rotr64(e,14) ^ py_rotr64(e,18) ^ py_rotr64(e,41);
        uint64_t ch = (e & f) ^ (~e & g);
        uint64_t t1 = hh + S1 + ch + K[i] + w[i];
        uint64_t S0 = py_rotr64(a,28) ^ py_rotr64(a,34) ^ py_rotr64(a,39);
        uint64_t maj = (a & b) ^ (a & c) ^ (b & c);
        uint64_t t2 = S0 + maj;
        hh=g; g=f; f=e; e=d+t1; d=c; c=b; b=a; a=t1+t2;
    }
    h[0]+=a; h[1]+=b; h[2]+=c; h[3]+=d; h[4]+=e; h[5]+=f; h[6]+=g; h[7]+=hh;
}
static PYAOT_UNUSED void py_hash_init(PyHash *hs, int algo) {
    memset(hs, 0, sizeof(PyHash));
    hs->algo = algo;
    if (algo == 0) {
        hs->h32[0]=0x67452301; hs->h32[1]=0xefcdab89;
        hs->h32[2]=0x98badcfe; hs->h32[3]=0x10325476;
    } else if (algo == 1) {
        hs->h32[0]=0x67452301; hs->h32[1]=0xefcdab89; hs->h32[2]=0x98badcfe;
        hs->h32[3]=0x10325476; hs->h32[4]=0xc3d2e1f0;
    } else if (algo == 2) {
        hs->h32[0]=0xc1059ed8; hs->h32[1]=0x367cd507; hs->h32[2]=0x3070dd17;
        hs->h32[3]=0xf70e5939; hs->h32[4]=0xffc00b31; hs->h32[5]=0x68581511;
        hs->h32[6]=0x64f98fa7; hs->h32[7]=0xbefa4fa4;
    } else if (algo == 3) {
        hs->h32[0]=0x6a09e667; hs->h32[1]=0xbb67ae85; hs->h32[2]=0x3c6ef372;
        hs->h32[3]=0xa54ff53a; hs->h32[4]=0x510e527f; hs->h32[5]=0x9b05688c;
        hs->h32[6]=0x1f83d9ab; hs->h32[7]=0x5be0cd19;
    } else if (algo == 4) {
        hs->h64[0]=0xcbbb9d5dc1059ed8ULL; hs->h64[1]=0x629a292a367cd507ULL;
        hs->h64[2]=0x9159015a3070dd17ULL; hs->h64[3]=0x152fecd8f70e5939ULL;
        hs->h64[4]=0x67332667ffc00b31ULL; hs->h64[5]=0x8eb44a8768581511ULL;
        hs->h64[6]=0xdb0c2e0d64f98fa7ULL; hs->h64[7]=0x47b5481dbefa4fa4ULL;
    } else {
        hs->h64[0]=0x6a09e667f3bcc908ULL; hs->h64[1]=0xbb67ae8584caa73bULL;
        hs->h64[2]=0x3c6ef372fe94f82bULL; hs->h64[3]=0xa54ff53a5f1d36f1ULL;
        hs->h64[4]=0x510e527fade682d1ULL; hs->h64[5]=0x9b05688c2b3e6c1fULL;
        hs->h64[6]=0x1f83d9abfb41bd6bULL; hs->h64[7]=0x5be0cd19137e2179ULL;
    }
}
static PYAOT_UNUSED void py_hash_block(PyHash *hs, const unsigned char *p) {
    if (hs->algo == 0) py_md5_block(hs->h32, p);
    else if (hs->algo == 1) py_sha1_block(hs->h32, p);
    else if (hs->algo <= 3) py_sha256_block(hs->h32, p);
    else py_sha512_block(hs->h64, p);
}
static PYAOT_UNUSED void py_hash_update(PyHash *hs, PyBytes *data) {
    const unsigned char *p = data->data;
    size_t n = (size_t)data->len;
    hs->total += n;
    int bs = py_hash_blocksize(hs->algo);
    while (n > 0) {
        size_t take = (size_t)bs - hs->buflen;
        if (take > n) take = n;
        memcpy(hs->buf + hs->buflen, p, take);
        hs->buflen += take;
        p += take;
        n -= take;
        if (hs->buflen == (size_t)bs) {
            py_hash_block(hs, hs->buf);
            hs->buflen = 0;
        }
    }
}
static PYAOT_UNUSED void py_hash_final(PyHash *orig, unsigned char *out) {
    PyHash hs = *orig;
    int bs = py_hash_blocksize(hs.algo);
    uint64_t bits = hs.total * 8;
    unsigned char pad[256];
    size_t padlen = 0;
    pad[padlen++] = 0x80;
    size_t len_bytes = hs.algo >= 4 ? 16 : 8;
    while ((hs.buflen + padlen) % (size_t)bs != (size_t)bs - len_bytes)
        pad[padlen++] = 0;
    if (hs.algo == 0) {
        for (int i = 0; i < 8; i++)
            pad[padlen++] = (unsigned char)(bits >> (8 * i));
    } else {
        if (len_bytes == 16)
            for (int i = 0; i < 8; i++) pad[padlen++] = 0;
        for (int i = 7; i >= 0; i--)
            pad[padlen++] = (unsigned char)(bits >> (8 * i));
    }
    /* feed padding without touching total */
    const unsigned char *p = pad;
    size_t n = padlen;
    while (n > 0) {
        size_t take = (size_t)bs - hs.buflen;
        if (take > n) take = n;
        memcpy(hs.buf + hs.buflen, p, take);
        hs.buflen += take;
        p += take;
        n -= take;
        if (hs.buflen == (size_t)bs) {
            py_hash_block(&hs, hs.buf);
            hs.buflen = 0;
        }
    }
    int digest = py_hash_digestsize(hs.algo);
    if (hs.algo == 0) {
        for (int i = 0; i < 4; i++)
            for (int j = 0; j < 4; j++)
                out[4*i+j] = (unsigned char)(hs.h32[i] >> (8*j));
    } else if (hs.algo <= 3) {
        int words = digest / 4;
        for (int i = 0; i < words; i++)
            for (int j = 0; j < 4; j++)
                out[4*i+j] = (unsigned char)(hs.h32[i] >> (24 - 8*j));
    } else {
        int words = digest / 8;
        for (int i = 0; i < words; i++)
            for (int j = 0; j < 8; j++)
                out[8*i+j] = (unsigned char)(hs.h64[i] >> (56 - 8*j));
    }
}
static PYAOT_UNUSED PyHash *py_hash_new(int algo, PyBytes *data) {
    PyHash *hs = (PyHash *)malloc(sizeof(PyHash));
    if (!hs) py_die("MemoryError");
    py_hash_init(hs, algo);
    if (data) py_hash_update(hs, data);
    return hs;
}
static PYAOT_UNUSED PyHash *py_hash_named(const char *name,
                                          PyBytes *data) {
    static const char *names[] = {"md5", "sha1", "sha224", "sha256",
                                  "sha384", "sha512"};
    for (int i = 0; i < 6; i++)
        if (strcmp(name, names[i]) == 0) return py_hash_new(i, data);
    py_die("ValueError: unsupported hash type in pyaot hashlib shim");
    return NULL;
}
static PYAOT_UNUSED char *py_hash_hexdigest(PyHash *hs) {
    unsigned char digest[64];
    py_hash_final(hs, digest);
    int n = py_hash_digestsize(hs->algo);
    char *out = (char *)malloc((size_t)n * 2 + 1);
    if (!out) py_die("MemoryError");
    static const char *hex = "0123456789abcdef";
    for (int i = 0; i < n; i++) {
        out[2*i] = hex[digest[i] >> 4];
        out[2*i+1] = hex[digest[i] & 15];
    }
    out[2*n] = '\0';
    return out;
}
static PYAOT_UNUSED PyBytes *py_hash_digest_bytes(PyHash *hs) {
    unsigned char digest[64];
    py_hash_final(hs, digest);
    int n = py_hash_digestsize(hs->algo);
    return py_bytes_new(digest, n, 0);
}
static PYAOT_UNUSED PyHash *py_hash_copy(PyHash *hs) {
    PyHash *out = (PyHash *)malloc(sizeof(PyHash));
    if (!out) py_die("MemoryError");
    *out = *hs;
    return out;
}
static PYAOT_UNUSED char *py_hash_repr(PyHash *hs) {
    char buf[128];
    snprintf(buf, sizeof buf, "<%s _hashlib.HASH object @ %p>",
             py_hash_name(hs->algo), (void *)hs);
    return py_strdup(buf);
}
/* ---- warnings shim (warn prints to stderr; filters are no-ops) ---- */
static PYAOT_UNUSED void py_warn(const char *msg, const char *category) {
    fprintf(stderr, "%s: %s\n", category ? category : "UserWarning", msg);
}
"""


def c_escape(s: str) -> str:
    out = []
    for byte in s.encode("utf-8"):
        ch = chr(byte)
        if ch == '"':
            out.append('\\"')
        elif ch == "\\":
            out.append("\\\\")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\t":
            out.append("\\t")
        elif ch == "\r":
            out.append("\\r")
        elif 32 <= byte < 127:
            out.append(ch)
        else:
            out.append(f"\\{byte:03o}")
    return '"' + "".join(out) + '"'


def c_bytes_escape(data: bytes) -> str:
    out = []
    for byte in data:
        if byte == 34:
            out.append('\\"')
        elif byte == 92:
            out.append("\\\\")
        elif 32 <= byte < 127:
            out.append(chr(byte))
        else:
            out.append(f"\\{byte:03o}")
    return '"' + "".join(out) + '"'


def annotation_type(node, owner, compiler=None, module=None):
    """Resolve a type annotation to a pyaot type, or None if absent."""
    if node is None:
        return None
    if isinstance(node, ast.Constant) and node.value is None:
        return "none"
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        # String annotation like "Node" or "dict[str, int]".
        try:
            parsed = ast.parse(node.value, mode="eval").body
        except SyntaxError:
            raise CompileError(f"unsupported type annotation {node.value!r}", node)
        return annotation_type(parsed, owner, compiler, module)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
        # X | Y union annotation: promote, ignoring None.
        lt = annotation_type(node.left, owner, compiler, module)
        rt = annotation_type(node.right, owner, compiler, module)
        if lt in (None, "none", "unknown"):
            return rt
        if rt in (None, "none", "unknown"):
            return lt
        if compiler is not None:
            merged = compiler.promote_type(lt, rt)
            return merged if merged is not None else "unknown"
        merged = promote(lt, rt)
        return merged if merged is not None else "unknown"
    if isinstance(node, ast.Subscript):
        # typing constructs: Optional[X], Union[...], List[X], Dict[K,V],
        # Tuple[...], Callable[...], Annotated[X, ...], Literal[...]
        head = node.value
        head_name = head.id if isinstance(head, ast.Name) else \
            head.attr if isinstance(head, ast.Attribute) else None
        if head_name in ("Optional", "Annotated"):
            inner = node.slice.elts[0] if isinstance(node.slice, ast.Tuple) else node.slice
            return annotation_type(inner, owner, compiler, module)
        if head_name == "Union":
            result = "unknown"
            elts = node.slice.elts if isinstance(node.slice, ast.Tuple) else [node.slice]
            for elt in elts:
                t = annotation_type(elt, owner, compiler, module)
                if t in (None, "none", "unknown"):
                    continue
                if result == "unknown":
                    result = t
                else:
                    merged = compiler.promote_type(result, t) if compiler else promote(result, t)
                    result = merged if merged is not None else "unknown"
            return result
        if head_name in ("List", "Sequence", "Iterable", "Collection"):
            return make_list(annotation_type(node.slice, owner, compiler, module) or "unknown")
        if head_name in ("Dict", "Mapping", "MutableMapping"):
            if isinstance(node.slice, ast.Tuple) and len(node.slice.elts) == 2:
                kt = annotation_type(node.slice.elts[0], owner, compiler,
                                     module)
                vt = annotation_type(node.slice.elts[1], owner, compiler,
                                     module)
                return make_dict(vt or "unknown",
                                 kt if kt in DICT_KEY_TYPES
                                 or is_class(kt) else "str")
            return make_dict("unknown")
        if head_name in ("Tuple", "tuple"):
            if isinstance(node.slice, ast.Tuple):
                if len(node.slice.elts) == 2 and isinstance(
                        node.slice.elts[1], ast.Constant) \
                        and node.slice.elts[1].value is Ellipsis:
                    return make_list(annotation_type(
                        node.slice.elts[0], owner, compiler, module) or "unknown")
                return make_tuple([
                    annotation_type(e, owner, compiler, module) or "unknown"
                    for e in node.slice.elts])
            return make_tuple([
                annotation_type(node.slice, owner, compiler, module) or "unknown"])
        if head_name in ("Pattern",):
            return "re_pattern"
        if head_name in ("Match",):
            return "re_match"
        if head_name in ("Callable", "Literal", "Any", "Type", "ClassVar", "Final"):
            if head_name in ("ClassVar", "Final"):
                return annotation_type(node.slice, owner, compiler, module)
            return "unknown"
        if head_name in ("set", "Set", "FrozenSet", "frozenset"):
            return make_set(annotation_type(node.slice, owner, compiler, module)
                            or "unknown")
    if isinstance(node, ast.Name):
        if node.id in ("Any", "object", "Callable", "Iterable", "Sequence",
                       "Mapping", "MutableMapping", "Collection", "Type",
                       "Self", "Never", "NoReturn"):
            return "unknown"
        if node.id in ("List", "Dict", "Tuple", "Set", "FrozenSet"):
            return {"List": make_list("unknown"), "Dict": make_dict("unknown"),
                    "Set": make_set("unknown"),
                    "FrozenSet": make_set("unknown")}.get(node.id, "unknown")
        if module is not None and node.id in module.from_imports \
                and module.from_imports[node.id][0] == "typing":
            return "unknown"
        if module is not None and node.id in module.from_imports \
                and module.from_imports[node.id][0] == "re":
            return {"Pattern": "re_pattern",
                    "Match": "re_match"}.get(
                        module.from_imports[node.id][1], "unknown")
        if node.id in ANNOTATIONS:
            return ANNOTATIONS[node.id]
        if node.id == "dict":
            return make_dict("unknown")
        if node.id == "list":
            return make_list("unknown")
        if compiler is not None and module is not None:
            key = compiler.resolve_class_name(module, node.id)
            if key:
                return "class:" + key
        raise CompileError(
            f"unsupported type annotation {node.id!r} for {owner}; use int, "
            "float, bool, str, list[int], dict[str, V], or a class name", node)
    if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name):
        if node.value.id == "list":
            elt = annotation_type(node.slice, owner, compiler, module)
            return make_list(elt)
        if node.value.id == "dict":
            if not isinstance(node.slice, ast.Tuple) or len(node.slice.elts) != 2:
                raise CompileError("dict annotation must be dict[str, V]", node)
            kt = annotation_type(node.slice.elts[0], owner, compiler, module)
            vt = annotation_type(node.slice.elts[1], owner, compiler, module)
            if kt not in DICT_KEY_TYPES and not is_class(kt):
                raise CompileError(
                    "dict keys must be int, float, bool, str, or a "
                    "class in pyaot", node)
            return make_dict(vt, kt)
        if node.value.id == "tuple":
            if isinstance(node.slice, ast.Tuple):
                if len(node.slice.elts) == 2 and isinstance(
                        node.slice.elts[1], ast.Constant) \
                        and node.slice.elts[1].value is Ellipsis:
                    return make_list(annotation_type(
                        node.slice.elts[0], owner, compiler, module)
                        or "unknown")
                return make_tuple([
                    annotation_type(e, owner, compiler, module)
                    or "unknown" for e in node.slice.elts])
            return make_tuple([
                annotation_type(node.slice, owner, compiler, module)
                or "unknown"])
        if node.value.id in ("set", "frozenset"):
            return make_set(annotation_type(node.slice, owner, compiler,
                                            module) or "unknown")
    if isinstance(node, ast.Attribute) and compiler is not None and module is not None:
        # helper.ClassName annotation
        if isinstance(node.value, ast.Name) and node.value.id in module.imports:
            mod_name = module.imports[node.value.id]
            if mod_name == "re" and node.attr in ("Pattern", "Match"):
                return "re_pattern" if node.attr == "Pattern" else "re_match"
        chain = resolve_module_attr(node, module, compiler.modules)
        if chain is not None:
            key = f"{compiler.modules[chain[0]].prefix}.{chain[1]}"
            if key in compiler.classes:
                return "class:" + key
    raise CompileError(
        f"unsupported type annotation for {owner}; use int, float, bool, str, "
        "list[int], dict[str, V], or a class name", node)


def target_names(node):
    if isinstance(node, ast.Name):
        return [node.id]
    if isinstance(node, (ast.Tuple, ast.List)):
        names = []
        for elt in node.elts:
            names += target_names(elt)
        return names
    return []


# ---------- match statement lowering ----------
# `match` is lowered to if/elif chains before collection/inference.
# The subject is evaluated once into a temp; each case becomes
#   if <pattern test>: <bindings>; if <guard>: matched=True; <body>
# guarded by a matched-flag so a failed guard moves to the next case
# (and never to another alternative of the same or-pattern).
# Bindings are only executed after the whole pattern test passes, so a
# failed pattern leaves capture names untouched, as in CPython.

def _mk_name(name, node, ctx=None):
    n = ast.Name(id=name, ctx=ctx or ast.Load())
    return ast.copy_location(n, node)


def _mk_const(value, node):
    return ast.copy_location(ast.Constant(value=value), node)


def _mk_call(func_name, args, node):
    return ast.copy_location(ast.Call(
        func=_mk_name(func_name, node), args=args, keywords=[]), node)


def _mk_compare(left, op, right, node):
    return ast.copy_location(ast.Compare(
        left=left, ops=[op], comparators=[right]), node)


def _mk_and(parts, node):
    parts = [p for p in parts if p is not None]
    if not parts:
        return _mk_const(True, node)
    if len(parts) == 1:
        return parts[0]
    return ast.copy_location(
        ast.BoolOp(op=ast.And(), values=parts), node)


def _mk_or(parts, node):
    if len(parts) == 1:
        return parts[0]
    return ast.copy_location(
        ast.BoolOp(op=ast.Or(), values=parts), node)


class _MatchLowerer(ast.NodeTransformer):
    def __init__(self, tree):
        self.counter = 0
        self.used_names = {n.id for n in ast.walk(tree)
                           if isinstance(n, ast.Name)}
        # class name -> positional pattern attribute names, from
        # __match_args__ literal or @dataclass field order (this module)
        self.class_match_args = {}
        for stmt in tree.body:
            if not isinstance(stmt, ast.ClassDef):
                continue
            dec_names = [d.id if isinstance(d, ast.Name) else
                         d.attr if isinstance(d, ast.Attribute) else
                         d.func.id if isinstance(d, ast.Call)
                         and isinstance(d.func, ast.Name) else None
                         for d in stmt.decorator_list]
            fields = []
            match_args = None
            for item in stmt.body:
                if isinstance(item, ast.AnnAssign) \
                        and isinstance(item.target, ast.Name):
                    fields.append(item.target.id)
                if isinstance(item, ast.Assign) and len(item.targets) == 1 \
                        and isinstance(item.targets[0], ast.Name) \
                        and item.targets[0].id == "__match_args__" \
                        and isinstance(item.value, (ast.Tuple, ast.List)) \
                        and all(isinstance(e, ast.Constant)
                                and isinstance(e.value, str)
                                for e in item.value.elts):
                    match_args = [e.value for e in item.value.elts]
            if match_args is not None:
                self.class_match_args[stmt.name] = match_args
            elif "dataclass" in dec_names:
                self.class_match_args[stmt.name] = fields

    def _temp(self, base):
        while True:
            self.counter += 1
            name = f"__pyaot_{base}_{self.counter}"
            if name not in self.used_names:
                self.used_names.add(name)
                return name

    def visit_Match(self, node):
        # Lower nested matches in subject/case bodies first.
        node.subject = self.visit(node.subject)
        for case in node.cases:
            case.body = [self.visit(s) for s in case.body]
            if case.guard is not None:
                case.guard = self.visit(case.guard)
        subj = self._temp("match")
        matched = self._temp("matched")
        stmts = [
            ast.copy_location(ast.Assign(
                targets=[_mk_name(subj, node, ast.Store())],
                value=node.subject), node),
            ast.copy_location(ast.Assign(
                targets=[_mk_name(matched, node, ast.Store())],
                value=_mk_const(False, node)), node),
        ]
        for case in node.cases:
            alternatives = case.pattern.patterns \
                if isinstance(case.pattern, ast.MatchOr) \
                else [case.pattern]
            # capture-name consistency across alternatives (CPython
            # requires the same names; ast.parse already enforces it,
            # but check so the error is ours and clear)
            alt_data = []
            for alt in alternatives:
                test, bindings = self._pattern(
                    alt, lambda node=node: _mk_name(subj, node))
                alt_data.append((test, bindings))
            names0 = {name for name, _ in alt_data[0][1]}
            for _test, bindings in alt_data[1:]:
                if {name for name, _ in bindings} != names0:
                    raise CompileError(
                        "or-pattern alternatives must bind the same names",
                        case.pattern)
            case_stmts = []
            for test, bindings in alt_data:
                inner = [
                    ast.copy_location(ast.Assign(
                        targets=[_mk_name(name, case.pattern, ast.Store())],
                        value=value), case.pattern)
                    for name, value in bindings]
                body = [ast.copy_location(ast.Assign(
                    targets=[_mk_name(matched, node, ast.Store())],
                    value=_mk_const(True, node)), node)] + case.body
                if case.guard is not None:
                    inner.append(ast.copy_location(ast.If(
                        test=case.guard, body=body, orelse=[]), node))
                else:
                    inner.extend(body)
                case_stmts.append((test, inner))
            # if/elif chain over alternatives
            chain = []
            for test, inner in reversed(case_stmts):
                chain = [ast.copy_location(ast.If(
                    test=test, body=inner, orelse=chain), node)]
            stmts.append(ast.copy_location(ast.If(
                test=ast.copy_location(ast.UnaryOp(
                    op=ast.Not(), operand=_mk_name(matched, node)), node),
                body=chain, orelse=[]), node))
        for stmt in stmts:
            ast.fix_missing_locations(stmt)
        return stmts

    def _pattern(self, pat, subj_fn):
        """Return (test expr, [(capture name, value expr), ...]).

        subj_fn() builds a fresh expression for the (sub)subject.
        """
        node = pat
        if isinstance(pat, ast.MatchValue):
            return _mk_compare(subj_fn(), ast.Eq(), pat.value, node), []
        if isinstance(pat, ast.MatchSingleton):
            if pat.value is None:
                return _mk_compare(subj_fn(), ast.Is(),
                                   _mk_const(None, node), node), []
            # True/False: identity, not equality (1 does not match True)
            return _mk_and([
                _mk_call("isinstance", [subj_fn(), _mk_name("bool", node)],
                         node),
                _mk_compare(subj_fn(), ast.Eq(),
                            _mk_const(pat.value, node), node)], node), []
        if isinstance(pat, ast.MatchAs):
            if pat.pattern is None:
                if pat.name is None:
                    return _mk_const(True, node), []
                return _mk_const(True, node), [(pat.name, subj_fn())]
            test, bindings = self._pattern(pat.pattern, subj_fn)
            if pat.name is not None:
                bindings = bindings + [(pat.name, subj_fn())]
            return test, bindings
        if isinstance(pat, ast.MatchOr):
            tests, all_bindings = [], []
            for alt in pat.patterns:
                test, bindings = self._pattern(alt, subj_fn)
                tests.append(test)
                all_bindings.append(bindings)
            names0 = [name for name, _ in all_bindings[0]]
            for bindings in all_bindings[1:]:
                if [name for name, _ in bindings] != names0:
                    raise CompileError(
                        "nested or-pattern alternatives must bind the "
                        "same names in the same positions", pat)
            # Binding values must agree across alternatives (they are
            # all paths from the same subject in the common cases).
            merged = []
            for i, name in enumerate(names0):
                values = [b[i][1] for b in all_bindings]
                dumps = {ast.dump(v) for v in values}
                if len(dumps) != 1:
                    raise CompileError(
                        f"nested or-pattern capture {name!r} binds "
                        "different values in different alternatives; "
                        "not supported in pyaot (use a top-level "
                        "or-pattern)", pat)
                merged.append((name, values[0]))
            return _mk_or(tests, node), merged
        if isinstance(pat, ast.MatchSequence):
            return self._sequence_pattern(pat, subj_fn)
        if isinstance(pat, ast.MatchMapping):
            return self._mapping_pattern(pat, subj_fn)
        if isinstance(pat, ast.MatchClass):
            return self._class_pattern(pat, subj_fn)
        if isinstance(pat, ast.MatchStar):
            raise CompileError(
                "star pattern is only supported inside a sequence pattern",
                pat)
        raise CompileError(
            f"unsupported match pattern: {type(pat).__name__}", pat)

    def _index(self, subj_fn, index, node):
        return ast.copy_location(ast.Subscript(
            value=subj_fn(), slice=_mk_const(index, node),
            ctx=ast.Load()), node)

    def _sequence_pattern(self, pat, subj_fn):
        node = pat
        stars = [i for i, p in enumerate(pat.patterns)
                 if isinstance(p, ast.MatchStar)]
        if len(stars) > 1:
            raise CompileError(
                "multiple star patterns in one sequence pattern", pat)
        tests = [_mk_call(
            "isinstance",
            [subj_fn(), ast.copy_location(ast.Tuple(
                elts=[_mk_name("list", node), _mk_name("tuple", node)],
                ctx=ast.Load()), node)], node)]
        bindings = []
        n = len(pat.patterns)
        if stars:
            star_i = stars[0]
            tests.append(_mk_compare(
                _mk_call("len", [subj_fn()], node), ast.GtE(),
                _mk_const(n - 1, node), node))
        else:
            tests.append(_mk_compare(
                _mk_call("len", [subj_fn()], node), ast.Eq(),
                _mk_const(n, node), node))
        for i, sub in enumerate(pat.patterns):
            if isinstance(sub, ast.MatchStar):
                if sub.name is not None:
                    tail = n - 1 - i
                    upper = None
                    if tail:
                        upper = ast.copy_location(ast.BinOp(
                            left=_mk_call("len", [subj_fn()], node),
                            op=ast.Sub(), right=_mk_const(tail, node)), node)
                    slice_node = ast.copy_location(ast.Slice(
                        lower=_mk_const(i, node), upper=upper, step=None),
                        node)
                    value = ast.copy_location(ast.Subscript(
                        value=subj_fn(), slice=slice_node,
                        ctx=ast.Load()), node)
                    bindings.append((sub.name, value))
                continue
            if stars and i > stars[0]:
                index = i - n  # negative index from the end
            else:
                index = i
            test, sub_bindings = self._pattern(
                sub, lambda index=index: self._index(subj_fn, index, node))
            tests.append(test)
            bindings.extend(sub_bindings)
        return _mk_and(tests, node), bindings

    def _mapping_pattern(self, pat, subj_fn):
        node = pat
        tests = [_mk_call("isinstance",
                          [subj_fn(), _mk_name("dict", node)], node)]
        bindings = []
        key_nodes = []
        for key, sub in zip(pat.keys, pat.patterns):
            key_nodes.append(key)
            tests.append(_mk_compare(
                key, ast.In(), subj_fn(), node))
            test, sub_bindings = self._pattern(
                sub, lambda key=key: ast.copy_location(ast.Subscript(
                    value=subj_fn(), slice=key, ctx=ast.Load()), node))
            tests.append(test)
            bindings.extend(sub_bindings)
        if pat.rest is not None:
            # rest = {k: v for k, v in subj.items() if k not in keys}
            k_name = self._temp("mk")
            v_name = self._temp("mv")
            cond = _mk_and([
                _mk_compare(_mk_name(k_name, node), ast.NotEq(), key, node)
                for key in key_nodes], node)
            comp = ast.copy_location(ast.DictComp(
                key=_mk_name(k_name, node),
                value=_mk_name(v_name, node),
                generators=[ast.copy_location(ast.comprehension(
                    target=ast.copy_location(ast.Tuple(
                        elts=[_mk_name(k_name, node, ast.Store()),
                              _mk_name(v_name, node, ast.Store())],
                        ctx=ast.Store()), node),
                    iter=ast.copy_location(ast.Call(
                        func=ast.copy_location(ast.Attribute(
                            value=subj_fn(), attr="items",
                            ctx=ast.Load()), node),
                        args=[], keywords=[]), node),
                    ifs=[cond] if key_nodes else [],
                    is_async=0), node)]), node)
            bindings.append((pat.rest, comp))
        return _mk_and(tests, node), bindings

    def _class_pattern(self, pat, subj_fn):
        node = pat
        cls = pat.cls
        builtin_names = {"int", "float", "bool", "str", "list", "dict",
                         "set", "tuple", "bytes", "bytearray"}
        if isinstance(cls, ast.Name) and cls.id in builtin_names:
            if pat.kwd_attrs:
                raise CompileError(
                    f"keyword patterns are not supported for builtin "
                    f"class {cls.id!r} in pyaot match", pat)
            if len(pat.patterns) > 1:
                raise CompileError(
                    f"builtin class pattern {cls.id}(...) takes at most "
                    "one positional pattern", pat)
            tests = [_mk_call("isinstance", [subj_fn(), cls], node)]
            bindings = []
            if pat.patterns:
                test, bindings = self._pattern(pat.patterns[0], subj_fn)
                tests.append(test)
            return _mk_and(tests, node), bindings
        tests = [_mk_call("isinstance", [subj_fn(), cls], node)]
        bindings = []
        if pat.patterns:
            cls_name = cls.id if isinstance(cls, ast.Name) else None
            attrs = self.class_match_args.get(cls_name) \
                if cls_name else None
            if attrs is None:
                raise CompileError(
                    "positional class patterns need __match_args__ or "
                    "@dataclass on a class defined in this module; "
                    "use keyword patterns (Cls(attr=pattern)) otherwise",
                    pat)
            if len(pat.patterns) > len(attrs):
                raise CompileError(
                    f"class pattern has {len(pat.patterns)} positional "
                    f"patterns but __match_args__ has {len(attrs)}", pat)
            for attr, sub in zip(attrs, pat.patterns):
                test, sub_bindings = self._pattern(
                    sub, lambda attr=attr: ast.copy_location(
                        ast.Attribute(value=subj_fn(), attr=attr,
                                      ctx=ast.Load()), node))
                tests.append(test)
                bindings.extend(sub_bindings)
        for attr, sub in zip(pat.kwd_attrs, pat.kwd_patterns):
            test, sub_bindings = self._pattern(
                sub, lambda attr=attr: ast.copy_location(
                    ast.Attribute(value=subj_fn(), attr=attr,
                                  ctx=ast.Load()), node))
            tests.append(test)
            bindings.extend(sub_bindings)
        return _mk_and(tests, node), bindings


def _lower_match(tree):
    if any(isinstance(n, ast.Match) for n in ast.walk(tree)):
        tree = _MatchLowerer(tree).visit(tree)
        ast.fix_missing_locations(tree)
    return tree


# ---- closures: nested functions and capturing lambdas ----
# A nested function (or lambda) becomes an instance of a generated
# class __pyaot_closure_N with a __call__ method.  Captured enclosing
# locals live in one-element list cells shared between the enclosing
# function and every closure capturing them, so nonlocal mutation and
# late binding match CPython.  Defaults that reference enclosing
# locals are evaluated at definition time and stored in
# __default_<param> fields; call sites that omit the argument fill it
# from the field (see CodeGenerator.closure_default_overrides).

def _fn_params(node):
    args = node.args
    names = [a.arg for a in args.posonlyargs + args.args]
    if args.vararg:
        names.append(args.vararg.arg)
    names += [a.arg for a in args.kwonlyargs]
    if args.kwarg:
        names.append(args.kwarg.arg)
    return names


def _target_name_set(target):
    names = set()
    for sub in ast.walk(target):
        if isinstance(sub, ast.Name):
            names.add(sub.id)
    return names


def _fn_locals(node):
    """(locals, declared_globals, declared_nonlocals) for a function
    or lambda node.  Comprehension targets are comprehension-local,
    but a walrus inside a comprehension binds here (PEP 572)."""
    locals_ = set(_fn_params(node))
    import_names = set()
    globals_ = set()
    nonlocals_ = set()
    body = node.body if isinstance(node.body, list) else [node.body]

    def visit(n, in_comp=False):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            locals_.add(n.name)
            return
        if isinstance(n, ast.ClassDef):
            locals_.add(n.name)
            return
        if isinstance(n, ast.Lambda):
            return
        if isinstance(n, ast.Global):
            globals_.update(n.names)
            return
        if isinstance(n, ast.Nonlocal):
            nonlocals_.update(n.names)
            return
        if isinstance(n, (ast.ListComp, ast.SetComp, ast.DictComp,
                          ast.GeneratorExp)):
            for gen in n.generators:
                visit(gen.iter, in_comp)
                for cond in gen.ifs:
                    visit(cond, True)
            if isinstance(n, ast.DictComp):
                visit(n.key, True)
                visit(n.value, True)
            else:
                visit(n.elt, True)
            return
        if isinstance(n, ast.NamedExpr) and isinstance(n.target, ast.Name):
            locals_.add(n.target.id)
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) \
                and not in_comp:
            locals_.add(n.id)
        if isinstance(n, ast.ExceptHandler) and n.name:
            locals_.add(n.name)
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            for alias in n.names:
                import_names.add((alias.asname or alias.name).split(".")[0])
        for child in ast.iter_child_nodes(n):
            visit(child, in_comp)

    for stmt in body:
        visit(stmt)
    locals_ -= globals_
    locals_ -= nonlocals_
    locals_ -= import_names - set(_fn_params(node))
    return locals_, globals_, nonlocals_


def _free_vars(node):
    """Names a function/lambda loads from enclosing scopes."""
    locals_, globals_, nonlocals_ = _fn_locals(node)
    free = set(nonlocals_)
    body = node.body if isinstance(node.body, list) else [node.body]

    def visit(n, bound=frozenset()):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            free.update(_free_vars(n) - locals_ - bound)
            return
        if isinstance(n, ast.ClassDef):
            return  # nested classes are rejected elsewhere
        if isinstance(n, (ast.ListComp, ast.SetComp, ast.DictComp,
                          ast.GeneratorExp)):
            inner_bound = set(bound)
            for i, gen in enumerate(n.generators):
                visit(gen.iter, bound if i == 0 else inner_bound)
                inner_bound |= _target_name_set(gen.target)
                for cond in gen.ifs:
                    visit(cond, inner_bound)
            if isinstance(n, ast.DictComp):
                visit(n.key, inner_bound)
                visit(n.value, inner_bound)
            else:
                visit(n.elt, inner_bound)
            return
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
            if n.id not in locals_ and n.id not in bound \
                    and n.id not in globals_:
                free.add(n.id)
            return
        if isinstance(n, ast.AnnAssign):
            visit(n.target, bound)
            if n.value is not None:
                visit(n.value, bound)
            return
        if isinstance(n, ast.AugAssign) and isinstance(n.target, ast.Name):
            if n.target.id not in locals_ and n.target.id not in bound \
                    and n.target.id not in globals_:
                free.add(n.target.id)
        for child in ast.iter_child_nodes(n):
            if isinstance(child, ast.expr) or isinstance(child, ast.stmt) \
                    or isinstance(child, ast.ExceptHandler) \
                    or isinstance(child, ast.withitem) \
                    or isinstance(child, ast.keyword):
                visit(child, bound)

    for stmt in body:
        visit(stmt)
    return free


class _ClosureLowerer:
    def __init__(self, tree):
        self.tree = tree
        self.counter = 0
        self.classes = []
        self.module_names = {
            stmt.name for stmt in tree.body
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef,
                                 ast.ClassDef))}

    def lower(self):
        for stmt in self.tree.body:
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                self.process_function(stmt, {})
            elif isinstance(stmt, ast.ClassDef):
                for sub in stmt.body:
                    if isinstance(sub, (ast.FunctionDef,
                                        ast.AsyncFunctionDef)):
                        self.process_function(sub, {})
            else:
                self.process_module_stmt(stmt)
        # Closure classes first so their method defaults are
        # initialised before module code runs.
        self.tree.body = self.classes + self.tree.body
        ast.fix_missing_locations(self.tree)
        return self.tree

    def process_module_stmt(self, stmt):
        # Lambdas at module level become closure instances (captures
        # of module variables are globals, read at call time).
        key_lambdas = set()
        for sub in ast.walk(stmt):
            if isinstance(sub, ast.Call):
                for kw in sub.keywords:
                    if kw.arg == "key" and isinstance(kw.value, ast.Lambda):
                        key_lambdas.add(id(kw.value))
                if isinstance(sub.func, ast.Name) and sub.func.id in (
                        "map", "filter") and sub.args \
                        and isinstance(sub.args[0], ast.Lambda):
                    key_lambdas.add(id(sub.args[0]))

        def visit(n):
            if id(n) in key_lambdas:
                return n
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                # def inside a compound statement at module level
                inst, _caps = self.make_closure(n, set(), {}, None)
                return ast.Assign(
                    targets=[ast.Name(id=n.name, ctx=ast.Store())],
                    value=inst)
            if isinstance(n, ast.ClassDef):
                return n
            if isinstance(n, ast.Lambda):
                inst, _caps = self.make_closure(n, set(), {}, None)
                return inst
            for field, value in ast.iter_fields(n):
                if isinstance(value, list):
                    setattr(n, field, [visit(v) if isinstance(
                        v, ast.AST) else v for v in value])
                elif isinstance(value, ast.AST):
                    setattr(n, field, visit(value))
            return n
        visit(stmt)

    def process_function(self, fn, capture_fields):
        """Transform nested defs/lambdas in fn's body.  capture_fields
        maps names captured from further out to closure field names
        (access via self.<field>[0])."""
        locals_, globals_, nonlocals_ = _fn_locals(fn)
        nested = []  # (node, parent_list, index) for defs; lambdas via map
        lambda_map = {}

        def collect(n, comp_targets=frozenset()):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                nested.append(n)
                return
            if isinstance(n, ast.ClassDef):
                return
            if isinstance(n, ast.Lambda):
                lambda_map[id(n)] = (n, comp_targets)
                return
            if isinstance(n, (ast.ListComp, ast.SetComp, ast.DictComp,
                              ast.GeneratorExp)):
                targets = set(comp_targets)
                for gen in n.generators:
                    collect(gen.iter, comp_targets)
                    targets |= _target_name_set(gen.target)
                    for cond in gen.ifs:
                        collect(cond, targets)
                if isinstance(n, ast.DictComp):
                    collect(n.key, targets)
                    collect(n.value, targets)
                else:
                    collect(n.elt, targets)
                return
            for child in ast.iter_child_nodes(n):
                collect(child, comp_targets)

        body = fn.body if isinstance(fn.body, list) else [fn.body]
        for stmt in body:
            collect(stmt)

        # Key lambdas (sorted/map/filter/list.sort key=) stay inline;
        # they execute in this scope, so captures read the cell.
        key_lambdas = set()

        def find_keys(n):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef,
                              ast.Lambda, ast.ClassDef)):
                return
            if isinstance(n, ast.Call):
                for kw in n.keywords:
                    if kw.arg == "key" and isinstance(kw.value, ast.Lambda):
                        key_lambdas.add(id(kw.value))
                if isinstance(n.func, ast.Name) and n.func.id in (
                        "map", "filter") and n.args \
                        and isinstance(n.args[0], ast.Lambda):
                    key_lambdas.add(id(n.args[0]))
            for child in ast.iter_child_nodes(n):
                find_keys(child)

        for stmt in body:
            find_keys(stmt)
        for kid in key_lambdas:
            lam = lambda_map.pop(kid, (None, None))[0]
            if lam is not None and (lam.args.defaults
                                    or any(d is not None for d in
                                           lam.args.kw_defaults)
                                    or lam.args.vararg or lam.args.kwarg
                                    or lam.args.kwonlyargs):
                raise CompileError(
                    "key lambda with defaults/*args/**kwargs is not "
                    "supported; assign the lambda to a name first", lam)

        captured_locals = set()
        replacements = {}  # id(node) -> replacement node/expr
        for node in nested:
            inst, caps = self.make_closure(
                node, locals_, capture_fields, fn,
                def_name=node.name)
            captured_locals |= caps
            replacements[id(node)] = ast.Assign(
                targets=[ast.Name(id=node.name, ctx=ast.Store())],
                value=inst)
        for node, comp_targets in lambda_map.values():
            free = _free_vars(node)
            bad = free & comp_targets
            if bad:
                raise CompileError(
                    f"lambda capturing comprehension variable "
                    f"{sorted(bad)[0]!r} is not supported; bind it with "
                    "a default argument (lambda x=x: ...)", node)
            inst, caps = self.make_closure(node, locals_, capture_fields,
                                           fn)
            captured_locals |= caps
            replacements[id(node)] = inst

        if not replacements and not capture_fields:
            return
        # Rewrite accesses to captured locals through their cells.
        cell_names = {name: f"__pyaot_cell_{name}"
                      for name in captured_locals}
        if isinstance(fn.body, list):
            fn.body = [self.rewrite(stmt, cell_names, replacements,
                                    key_lambdas)
                       for stmt in fn.body]
            # Cell initialisation at function entry.
            params = set(_fn_params(fn))
            inits = []
            for name in sorted(captured_locals):
                init_value = (ast.Name(id=name, ctx=ast.Load())
                              if name in params
                              else ast.Constant(value=None))
                inits.append(ast.Assign(
                    targets=[ast.Name(id=cell_names[name],
                                      ctx=ast.Store())],
                    value=ast.List(elts=[init_value], ctx=ast.Load())))
            insert_at = 0
            if fn.body and isinstance(fn.body[0], ast.Expr) \
                    and isinstance(fn.body[0].value, ast.Constant) \
                    and isinstance(fn.body[0].value.value, str):
                insert_at = 1
            fn.body[insert_at:insert_at] = inits
        else:
            fn.body = self.rewrite(fn.body, cell_names, replacements,
                                   key_lambdas)

    def rewrite(self, node, cell_names, replacements, key_lambdas,
                comp_bound=frozenset()):
        if id(node) in replacements:
            repl = replacements[id(node)]
            # Default-value arguments of the instantiation are read
            # in this scope; rewrite captured-local reads in them
            # (cell arguments themselves are left alone).
            if isinstance(repl, ast.Assign) and len(repl.targets) == 1 \
                    and isinstance(repl.targets[0], ast.Name) \
                    and repl.targets[0].id in cell_names:
                repl.targets[0] = ast.Subscript(
                    value=ast.Name(
                        id=cell_names[repl.targets[0].id],
                        ctx=ast.Load()),
                    slice=ast.Constant(value=0), ctx=ast.Store())
            call = repl.value if isinstance(repl, ast.Assign) else repl
            if isinstance(call, ast.Call):
                new_args = []
                for arg in call.args:
                    if isinstance(arg, ast.Name) and arg.id.startswith(
                            "__pyaot_cell_"):
                        new_args.append(arg)
                    elif isinstance(arg, ast.Attribute) and isinstance(
                            arg.value, ast.Name) \
                            and arg.value.id == "self" and arg.attr.startswith(
                                "__pyaot_cell_"):
                        new_args.append(arg)
                    else:
                        new_args.append(self.rewrite(
                            arg, cell_names, replacements, key_lambdas,
                            comp_bound))
                call.args = new_args
            return repl
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef,
                             ast.ClassDef)):
            return node
        if isinstance(node, ast.Lambda):
            if id(node) in key_lambdas:
                bound = comp_bound | set(_fn_params(node))
                node.body = self.rewrite(node.body, cell_names,
                                         replacements, key_lambdas, bound)
                return node
            return node  # already replaced via replacements
        if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp,
                             ast.GeneratorExp)):
            bound = set(comp_bound)
            for i, gen in enumerate(node.generators):
                gen.iter = self.rewrite(
                    gen.iter, cell_names, replacements, key_lambdas,
                    comp_bound if i == 0 else bound)
                bound |= _target_name_set(gen.target)
                gen.ifs = [self.rewrite(c, cell_names, replacements,
                                        key_lambdas, bound)
                           for c in gen.ifs]
            if isinstance(node, ast.DictComp):
                node.key = self.rewrite(node.key, cell_names,
                                        replacements, key_lambdas, bound)
                node.value = self.rewrite(node.value, cell_names,
                                          replacements, key_lambdas, bound)
            else:
                node.elt = self.rewrite(node.elt, cell_names,
                                        replacements, key_lambdas, bound)
            return node
        if isinstance(node, ast.AnnAssign) \
                and isinstance(node.target, ast.Name) \
                and node.target.id in cell_names \
                and node.target.id not in comp_bound:
            if node.value is None:
                return ast.Pass()
            return ast.Assign(
                targets=[ast.Subscript(
                    value=ast.Name(id=cell_names[node.target.id],
                                   ctx=ast.Load()),
                    slice=ast.Constant(value=0), ctx=ast.Store())],
                value=self.rewrite(node.value, cell_names, replacements,
                                   key_lambdas, comp_bound))
        if isinstance(node, ast.NamedExpr) \
                and isinstance(node.target, ast.Name) \
                and node.target.id in cell_names \
                and node.target.id not in comp_bound:
            raise CompileError(
                f"walrus assignment to captured variable "
                f"{node.target.id!r} is not supported", node)
        if isinstance(node, ast.Delete):
            for target in node.targets:
                if isinstance(target, ast.Name) \
                        and target.id in cell_names:
                    raise CompileError(
                        f"del of captured variable {target.id!r} is "
                        "not supported", node)
        if isinstance(node, ast.Name) and node.id in cell_names \
                and node.id not in comp_bound:
            return ast.Subscript(
                value=ast.Name(id=cell_names[node.id], ctx=ast.Load()),
                slice=ast.Constant(value=0), ctx=node.ctx)
        # For/with/except targets that are captured: keep the plain
        # binding, then sync into the cell at the top of the body.
        sync_names = []
        if isinstance(node, (ast.For, ast.AsyncFor)):
            sync_names = [n for n in _target_name_set(node.target)
                          if n in cell_names and n not in comp_bound]
        elif isinstance(node, (ast.With, ast.AsyncWith)):
            for item in node.items:
                if item.optional_vars is not None:
                    sync_names += [n for n in
                                   _target_name_set(item.optional_vars)
                                   if n in cell_names
                                   and n not in comp_bound]
        elif isinstance(node, ast.ExceptHandler) and node.name \
                and node.name in cell_names:
            sync_names = [node.name]
        exempt = comp_bound | set(sync_names)
        for field, value in ast.iter_fields(node):
            bound = exempt if field in ("target", "optional_vars") \
                else comp_bound
            if isinstance(value, list):
                setattr(node, field, [
                    self.rewrite(v, cell_names, replacements, key_lambdas,
                                 bound)
                    if isinstance(v, ast.AST) else v for v in value])
            elif isinstance(value, ast.AST):
                setattr(node, field, self.rewrite(
                    value, cell_names, replacements, key_lambdas, bound))
        if sync_names and getattr(node, "body", None):
            syncs = [ast.Assign(
                targets=[ast.Subscript(
                    value=ast.Name(id=cell_names[name], ctx=ast.Load()),
                    slice=ast.Constant(value=0), ctx=ast.Store())],
                value=ast.Name(id=name, ctx=ast.Load()))
                for name in sync_names]
            node.body = syncs + list(node.body)
        return node

    def make_closure(self, node, enclosing_locals, capture_fields,
                     enclosing_fn, def_name=None):
        """Create closure class for nested def/lambda node; return
        (instantiation expr, captured enclosing locals)."""
        is_def = isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        if is_def:
            for dec in node.decorator_list:
                dec_name = dec.id if isinstance(dec, ast.Name) else \
                    dec.attr if isinstance(dec, ast.Attribute) else None
                if dec_name not in ("lru_cache", "cache"):
                    raise CompileError(
                        f"decorator @{dec_name} on a nested function is "
                        "not supported (only @lru_cache/@cache, ignored)",
                        dec)
        free = _free_vars(node)
        if def_name and def_name in free:
            pass  # recursion: the def name is an enclosing local
        captures = []  # (name, kind) kind: 'local' | 'field'
        for name in sorted(free):
            if name in enclosing_locals:
                captures.append((name, "local"))
            elif name in capture_fields:
                captures.append((name, "field"))
        self.counter += 1
        class_name = f"__pyaot_closure_{self.counter}"
        fields = {}  # capture name -> field name
        for name, _kind in captures:
            fields[name] = f"__pyaot_cell_{name}"

        # Defaults referencing enclosing locals/captures are stored
        # in fields, evaluated at definition time.
        args = node.args
        default_fields = {}  # param -> (field, default expr)
        positional = args.posonlyargs + args.args
        defaulted = positional[len(positional) - len(args.defaults):] \
            if args.defaults else []
        for param, default in zip(defaulted, args.defaults):
            if self._refs_enclosing(default, enclosing_locals,
                                    capture_fields):
                default_fields[param.arg] = (
                    f"__pyaot_default_{param.arg}", default)
        for param, default in zip(args.kwonlyargs, args.kw_defaults):
            if default is not None and self._refs_enclosing(
                    default, enclosing_locals, capture_fields):
                default_fields[param.arg] = (
                    f"__pyaot_default_{param.arg}", default)

        # Process the nested body first (its own nested defs), with
        # pass-through capture fields known.
        if not is_def and not isinstance(node.body, list):
            node.body = [ast.Return(value=node.body)]
        self.process_function(node, fields)

        # Rewrite capture accesses in the body to self.<field>[0]
        # and drop nonlocal declarations for captures.
        if isinstance(node.body, list):
            node.body = [s for s in node.body
                         if not (isinstance(s, ast.Nonlocal)
                                 and set(s.names) <= set(fields))]
            for stmt in node.body:
                if isinstance(stmt, ast.Nonlocal):
                    stmt.names = [n for n in stmt.names
                                  if n not in fields]
            node.body = [self.rewrite_captures(s, fields)
                         for s in node.body]
        else:
            node.body = self.rewrite_captures(node.body, fields)

        # Build __call__ from the nested function/lambda.
        import copy as _copy
        call_args = _copy.deepcopy(args)
        # Replace stored defaults with a placeholder; call sites
        # fill from the field.
        new_defaults = []
        for param, default in zip(defaulted, args.defaults):
            new_defaults.append(
                ast.Constant(value=None)
                if param.arg in default_fields
                else _copy.deepcopy(default))
        call_args.defaults = new_defaults
        call_args.kw_defaults = [
            ast.Constant(value=None)
            if param.arg in default_fields else _copy.deepcopy(d)
            for param, d in zip(args.kwonlyargs, args.kw_defaults)]
        call_args.args = [ast.arg(arg="self")] + call_args.posonlyargs \
            + call_args.args
        call_args.posonlyargs = []
        if is_def:
            call_body = node.body
            returns = node.returns
            is_async = isinstance(node, ast.AsyncFunctionDef)
        else:
            call_body = node.body
            returns = None
            is_async = False
        # Dead-branch assignments pin parameter types from fields.
        prologue = []
        for param, (field, _expr) in default_fields.items():
            prologue.append(ast.If(
                test=ast.Constant(value=False),
                body=[ast.Assign(
                    targets=[ast.Name(id=param, ctx=ast.Store())],
                    value=ast.Attribute(
                        value=ast.Name(id="self", ctx=ast.Load()),
                        attr=field, ctx=ast.Load()))],
                orelse=[]))
        call_fn = (ast.AsyncFunctionDef if is_async
                   else ast.FunctionDef)(
            name="__call__", args=call_args,
            body=prologue + list(call_body), decorator_list=[],
            returns=returns)
        init_params = [ast.arg(arg="self")]
        init_body = []
        for name, _kind in captures:
            init_params.append(ast.arg(arg=fields[name]))
            init_body.append(ast.Assign(
                targets=[ast.Attribute(
                    value=ast.Name(id="self", ctx=ast.Load()),
                    attr=fields[name], ctx=ast.Store())],
                value=ast.Name(id=fields[name], ctx=ast.Load())))
        for param, (field, _expr) in default_fields.items():
            init_params.append(ast.arg(arg=field))
            init_body.append(ast.Assign(
                targets=[ast.Attribute(
                    value=ast.Name(id="self", ctx=ast.Load()),
                    attr=field, ctx=ast.Store())],
                value=ast.Name(id=field, ctx=ast.Load())))
        if not init_body:
            init_body = [ast.Pass()]
        init_fn = ast.FunctionDef(
            name="__init__",
            args=ast.arguments(posonlyargs=[], args=init_params,
                               vararg=None, kwonlyargs=[],
                               kw_defaults=[], kwarg=None, defaults=[]),
            body=init_body, decorator_list=[], returns=None)
        class_node = ast.ClassDef(
            name=class_name, bases=[], keywords=[],
            body=[init_fn, call_fn], decorator_list=[])
        self.classes.append(class_node)

        # Instantiation arguments: cells and default values, read in
        # the enclosing scope (captured locals via their cell name;
        # pass-through captures via self.<field>; defaults rewritten
        # for captured-local reads).
        inst_args = []
        for name, kind in captures:
            if kind == "local":
                inst_args.append(ast.Name(id=f"__pyaot_cell_{name}",
                                          ctx=ast.Load()))
            else:
                inst_args.append(ast.Attribute(
                    value=ast.Name(id="self", ctx=ast.Load()),
                    attr=capture_fields[name], ctx=ast.Load()))
        cell_names = {name: f"__pyaot_cell_{name}"
                      for name, kind in captures if kind == "local"}
        for param, (field, expr) in default_fields.items():
            inst_args.append(self.rewrite_default(
                expr, cell_names, capture_fields))
        inst = ast.Call(
            func=ast.Name(id=class_name, ctx=ast.Load()),
            args=inst_args, keywords=[])
        ast.copy_location(inst, node)
        captured_locals = {name for name, kind in captures
                           if kind == "local"}
        return inst, captured_locals

    def _refs_enclosing(self, expr, enclosing_locals, capture_fields):
        # Any default that reads a variable is evaluated at
        # definition time and stored in a field (CPython semantics);
        # constant defaults stay as method defaults.
        for sub in ast.walk(expr):
            if isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Load) \
                    and sub.id not in self.module_names \
                    and sub.id not in ("True", "False", "None"):
                return True
        return False

    def rewrite_default(self, expr, cell_names, capture_fields):
        import copy as _copy
        expr = _copy.deepcopy(expr)

        def visit(n):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
                if n.id in cell_names:
                    return ast.Subscript(
                        value=ast.Name(id=cell_names[n.id],
                                       ctx=ast.Load()),
                        slice=ast.Constant(value=0), ctx=ast.Load())
                if n.id in capture_fields:
                    return ast.Subscript(
                        value=ast.Attribute(
                            value=ast.Name(id="self", ctx=ast.Load()),
                            attr=capture_fields[n.id], ctx=ast.Load()),
                        slice=ast.Constant(value=0), ctx=ast.Load())
                return n
            if isinstance(n, ast.Lambda):
                return n
            for field, value in ast.iter_fields(n):
                if isinstance(value, list):
                    setattr(n, field, [visit(v) if isinstance(
                        v, ast.AST) else v for v in value])
                elif isinstance(value, ast.AST):
                    setattr(n, field, visit(value))
            return n
        return visit(expr)

    def rewrite_captures(self, node, fields, comp_bound=frozenset()):
        if not fields:
            return node
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef,
                             ast.ClassDef)):
            return node  # nested closures already transformed
        if isinstance(node, ast.Lambda):
            # Only key lambdas remain as Lambda nodes; they execute
            # inline in this scope.
            bound = comp_bound | set(_fn_params(node))
            node.body = self.rewrite_captures(node.body, fields, bound)
            return node
        if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp,
                             ast.GeneratorExp)):
            bound = set(comp_bound)
            for i, gen in enumerate(node.generators):
                gen.iter = self.rewrite_captures(
                    gen.iter, fields, comp_bound if i == 0 else bound)
                bound |= _target_name_set(gen.target)
                gen.ifs = [self.rewrite_captures(c, fields, bound)
                           for c in gen.ifs]
            if isinstance(node, ast.DictComp):
                node.key = self.rewrite_captures(node.key, fields, bound)
                node.value = self.rewrite_captures(node.value, fields,
                                                   bound)
            else:
                node.elt = self.rewrite_captures(node.elt, fields, bound)
            return node
        if isinstance(node, ast.Name) and node.id in fields \
                and node.id not in comp_bound:
            return ast.Subscript(
                value=ast.Attribute(
                    value=ast.Name(id="self", ctx=ast.Load()),
                    attr=fields[node.id], ctx=ast.Load()),
                slice=ast.Constant(value=0), ctx=node.ctx)
        for field, value in ast.iter_fields(node):
            if isinstance(value, list):
                setattr(node, field, [
                    self.rewrite_captures(v, fields, comp_bound)
                    if isinstance(v, ast.AST) else v for v in value])
            elif isinstance(value, ast.AST):
                setattr(node, field, self.rewrite_captures(
                    value, fields, comp_bound))
        return node


def _lower_closures(tree):
    return _ClosureLowerer(tree).lower()


class _ExceptVarRenamer(ast.NodeTransformer):
    """Rename each `except ... as e` binding to a unique name.

    CPython deletes the name at the end of the handler, so each
    handler's binding is a distinct variable; renaming lets pyaot's
    one-static-type-per-variable inference give each its own type
    (e.g. a user exception instance in one handler, str in another).
    """

    def __init__(self):
        self.counter = 0
        self.stack = []  # (old, new)

    def visit_Try(self, node):
        node.body = [self.visit(stmt) for stmt in node.body]
        for handler in node.handlers:
            if handler.type is not None:
                handler.type = self.visit(handler.type)
            if handler.name:
                self.counter += 1
                new = f"__pyaot_exc_{self.counter}_{handler.name}"
                self.stack.append((handler.name, new))
                handler.name = new
                handler.body = [self.visit(stmt)
                                for stmt in handler.body]
                self.stack.pop()
            else:
                handler.body = [self.visit(stmt)
                                for stmt in handler.body]
        node.orelse = [self.visit(stmt) for stmt in node.orelse]
        node.finalbody = [self.visit(stmt) for stmt in node.finalbody]
        return node

    def _shadowed(self, node):
        # Nested function/lambda parameters shadow outer except names.
        params = set()
        args = node.args
        for a in list(args.posonlyargs) + list(args.args) + \
                list(args.kwonlyargs):
            params.add(a.arg)
        if args.vararg:
            params.add(args.vararg.arg)
        if args.kwarg:
            params.add(args.kwarg.arg)
        saved = self.stack
        self.stack = [(o, n) for o, n in saved if o not in params]
        try:
            return self.generic_visit(node)
        finally:
            self.stack = saved

    visit_FunctionDef = _shadowed
    visit_AsyncFunctionDef = _shadowed
    visit_Lambda = _shadowed

    def visit_Name(self, node):
        for old, new in reversed(self.stack):
            if node.id == old:
                node.id = new
                break
        return node


def _rename_except_vars(tree):
    return _ExceptVarRenamer().visit(tree)


class Compiler:
    """A whole program: the entry module plus imported local modules."""

    def __init__(self, source, filename="<input>"):
        self.filename = filename
        self.modules = {}        # module name -> Module ("__main__" = entry)
        self.module_order = []   # Module objects, dependencies first
        self.classes = {}        # class key -> ClassInfo
        self.changed = False
        self.json_loads_targets = {}  # id(json.loads call) -> target type
        self.json_loads_calls = {}    # id(json.loads call) -> call node
        self._loading = []       # module names on the import stack
        self._next_tid = 1
        entry_dir = os.path.dirname(os.path.abspath(filename)) \
            if filename != "<input>" else None
        self.entry_dir = entry_dir
        self.entry = self._load_module("__main__", source, filename)
        self._collect_all()
        self.re_var_groups = {}   # var/attr name -> {ngroups} for patterns
        self.re_match_groups = {} # var/attr name -> {ngroups} for matches
        self._scan_re_info()

    # ---------- module loading / imports ----------
    def _parse(self, source, filename):
        try:
            return ast.parse(source, filename=filename)
        except SyntaxError as e:
            raise CompileError(f"syntax error: {e.msg} (line {e.lineno})") from e

    def _declared_names(self, tree):
        names = set()
        for stmt in tree.body:
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef,
                                 ast.ClassDef)):
                names.add(stmt.name)
            elif isinstance(stmt, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                targets = stmt.targets if isinstance(stmt, ast.Assign) \
                    else [stmt.target]
                for t in targets:
                    names.update(target_names(t))
            elif isinstance(stmt, ast.For):
                names.update(target_names(stmt.target))
        return names

    def _load_module(self, name, source, path):
        """Parse and register a module, then discover its imports.

        Circular imports are allowed: a module already being loaded is
        returned as-is (partially initialized at runtime, like CPython).
        Collection of classes/functions/vars for the whole graph happens
        in _collect_all() after discovery, so compile-time resolution
        sees every declaration regardless of import order; runtime
        defined-ness is tracked separately (see CodeGenerator)."""
        if name in self.modules:
            return self.modules[name]
        # Closure lowering is deferred to _collect_all, after user
        # decorators are inlined (lowering would destroy their shape).
        module = Module(name=name, path=path, tree=_rename_except_vars(
            _lower_match(self._parse(source, path or name))))
        module.declared_names = self._declared_names(module.tree)
        if path and path != "<input>":
            directory = os.path.dirname(os.path.abspath(path))
            if name != "__main__" and "." in name:
                module.package = name if os.path.basename(path) == "__init__.py" \
                    else name.rsplit(".", 1)[0]
            elif os.path.isfile(os.path.join(directory, "__init__.py")):
                # Full package chain: walk up while __init__.py exists.
                parts = []
                cur = directory
                while os.path.isfile(os.path.join(cur, "__init__.py")):
                    parts.append(os.path.basename(cur))
                    parent = os.path.dirname(cur)
                    if parent == cur:
                        break
                    cur = parent
                module.package = ".".join(reversed(parts))
        self.modules[name] = module
        self._loading.append(name)
        try:
            self._discover_imports(module)
        finally:
            self._loading.pop()
        self.module_order.append(module)
        return module

    def _collect_all(self):
        # Imports in nested functions/classes are not supported;
        # imports in top-level functions are (see _discover_imports).
        for module in self.module_order:
            for stmt in module.tree.body:
                if isinstance(stmt, ast.ClassDef):
                    for sub in ast.walk(stmt):
                        if isinstance(sub, (ast.Import, ast.ImportFrom)):
                            raise CompileError(
                                "imports inside a class body are not "
                                "supported; import at module top level "
                                "or in a function", sub)
                elif isinstance(stmt, (ast.FunctionDef,
                                       ast.AsyncFunctionDef)):
                    for sub in ast.walk(stmt):
                        if sub is not stmt and isinstance(
                                sub, (ast.FunctionDef,
                                      ast.AsyncFunctionDef, ast.ClassDef,
                                      ast.Lambda)):
                            for inner in ast.walk(sub):
                                if isinstance(inner, (ast.Import,
                                                      ast.ImportFrom)):
                                    raise CompileError(
                                        "imports inside nested "
                                        "functions/classes are not "
                                        "supported; import at module "
                                        "top level or in a top-level "
                                        "function", inner)
            # A function-level import name must not be used outside
            # its function (it binds through the module namespace).
            top_binds = set()
            for stmt in module.tree.body:
                if isinstance(stmt, (ast.Import, ast.ImportFrom)):
                    for alias in stmt.names:
                        top_binds.add(
                            (alias.asname or alias.name).split(".")[0])
            for bind, owners in module.function_imports.items():
                owner = sorted(owners)[0]
                if bind in top_binds:
                    continue  # also imported at top level: fine
                if bind in module.declared_names:
                    raise CompileError(
                        f"function-level import {bind!r} in {owner}() "
                        "shadows a module-level name; not supported "
                        "in pyaot", module.tree)
                for stmt in module.tree.body:
                    if isinstance(stmt, (ast.FunctionDef,
                                         ast.AsyncFunctionDef)) and \
                            stmt.name in owners:
                        # also: not assigned as a local in the owner
                        for sub in ast.walk(stmt):
                            if isinstance(sub, ast.Name) and \
                                    sub.id == bind and \
                                    isinstance(sub.ctx, ast.Store):
                                raise CompileError(
                                    f"{bind!r} is both imported and "
                                    f"assigned in {stmt.name}(); not "
                                    "supported in pyaot", sub)
                        continue
                    for sub in ast.walk(stmt):
                        if isinstance(sub, ast.Name) and sub.id == bind \
                                and isinstance(sub.ctx, ast.Load):
                            raise CompileError(
                                f"function-level import {bind!r} (in "
                                f"{owner}()) is also used outside that "
                                "function; import it at module top "
                                "level instead", sub)
        # Resolve from-imports; re-export chains may need several passes.
        pending = [m for m in self.module_order if m.pending_from_imports]
        for _ in range(len(pending) + 2):
            progressed = False
            for module in pending:
                if module.pending_from_imports and \
                        self._resolve_from_imports(module, final=False):
                    progressed = True
            if not any(m.pending_from_imports for m in pending):
                break
            if not progressed:
                break
        for module in pending:
            if module.pending_from_imports:
                self._resolve_from_imports(module, final=True)
        for module in self.module_order:
            self._apply_user_decorators(module)
        for module in self.module_order:
            module.tree = _lower_closures(module.tree)
        for module in self.module_order:
            self._collect_class_shells(module)
        for module in self.module_order:
            self._resolve_bases(module)
        self._compute_mros()
        for module in self.module_order:
            self._collect_class_bodies(module)
        for module in self.module_order:
            self._collect_functions(module)
        for module in self.module_order:
            self._collect_module_vars(module)


    # ---------- user decorators (AST transform) ----------
    def _decorator_def(self, module, name):
        """Top-level function node for a decorator name, or None."""
        for stmt in module.tree.body:
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)) \
                    and stmt.name == name:
                return stmt, module
        if name in module.from_imports:
            target, orig = module.from_imports[name]
            dep = self.modules.get(target)
            if dep is not None:
                for stmt in dep.tree.body:
                    if isinstance(stmt, (ast.FunctionDef,
                                         ast.AsyncFunctionDef)) \
                            and stmt.name == orig:
                        return stmt, dep
        return None, None

    @staticmethod
    def _wrapper_of(fn_node):
        """(fn_param, wrapper_node) if fn_node is a plain decorator:
        def dec(fn): def wrapper(...): ...; return wrapper"""
        params = [a.arg for a in fn_node.args.posonlyargs] + \
            [a.arg for a in fn_node.args.args]
        if len(params) != 1 or fn_node.args.vararg or fn_node.args.kwarg \
                or fn_node.args.kwonlyargs:
            return None
        body = [s for s in fn_node.body
                if not (isinstance(s, ast.Expr)
                        and isinstance(s.value, ast.Constant)
                        and isinstance(s.value.value, str))]
        if len(body) != 2:
            return None
        inner, ret = body
        if not isinstance(inner, (ast.FunctionDef, ast.AsyncFunctionDef)):
            return None
        if not (isinstance(ret, ast.Return)
                and isinstance(ret.value, ast.Name)
                and ret.value.id == inner.name):
            return None
        return params[0], inner

    def _apply_user_decorators(self, module):
        """Inline user decorators of the wrapper shape (plain and
        factory with constant arguments) by AST transform: the
        original function is renamed and a wrapper with the original
        name/signature calls it.  Other decorator shapes keep the
        existing clear compile error."""
        import copy as _copy

        def transform(stmt, in_class, class_stmt=None):
            # Apply bottom-up; returns list of statements replacing stmt.
            result = [stmt]
            while stmt.decorator_list:
                dec = stmt.decorator_list[-1]
                dec_name = dec.id if isinstance(dec, ast.Name) else \
                    dec.func.id if isinstance(dec, ast.Call) and \
                    isinstance(dec.func, ast.Name) else None
                if dec_name is None or dec_name in (
                        "staticmethod", "classmethod", "property",
                        "abstractmethod", "lru_cache", "cache",
                        "cached_property"):
                    break
                found, dep_module = self._decorator_def(module, dec_name)
                if found is not None:
                    self._used_decorators = getattr(
                        self, "_used_decorators", set())
                    self._used_decorators.add(
                        (id(dep_module), found.name))
                if found is None and class_stmt is not None:
                    for item in class_stmt.body:
                        if isinstance(item, (ast.FunctionDef,
                                             ast.AsyncFunctionDef)) and \
                                item.name == dec_name:
                            found = item
                            self._used_decorators = getattr(
                                self, "_used_decorators", set())
                            self._used_decorators.add(
                                (id(class_stmt), item.name))
                            break
                if found is None:
                    break
                subst = {}
                if isinstance(dec, ast.Call):
                    # Factory: dec(args) returns the decorator.
                    if dec.keywords:
                        raise CompileError(
                            "decorator factory keyword arguments are "
                            "not supported in pyaot", dec)
                    fparams = [a.arg for a in found.args.posonlyargs] + \
                        [a.arg for a in found.args.args]
                    if len(dec.args) != len(fparams):
                        raise CompileError(
                            f"decorator factory {dec_name!r} takes "
                            f"{len(fparams)} arguments", dec)
                    for param, arg in zip(fparams, dec.args):
                        if not isinstance(arg, ast.Constant):
                            raise CompileError(
                                "decorator factory arguments must be "
                                "constants in pyaot (they are "
                                "substituted into the wrapper)", arg)
                        subst[param] = arg
                    inner_found = None
                    body = [s for s in found.body
                            if not (isinstance(s, ast.Expr)
                                    and isinstance(s.value, ast.Constant)
                                    and isinstance(s.value.value, str))]
                    if len(body) == 2 and isinstance(
                            body[0], (ast.FunctionDef,
                                      ast.AsyncFunctionDef)) and \
                            isinstance(body[1], ast.Return) and \
                            isinstance(body[1].value, ast.Name) and \
                            body[1].value.id == body[0].name:
                        inner_found = body[0]
                    if inner_found is None:
                        raise CompileError(
                            f"decorator factory {dec_name!r} must "
                            "define and return an inner decorator "
                            "function", dec)
                    found = inner_found
                wrapper_info = self._wrapper_of(found)
                if wrapper_info is None:
                    raise CompileError(
                        f"decorator {dec_name!r} is not supported: "
                        "pyaot inlines decorators of the shape "
                        "def dec(fn): def wrapper(...): ...; "
                        "return wrapper (optionally via a factory "
                        "with constant arguments)", dec)
                fn_param, wrapper = wrapper_info
                stmt.decorator_list.pop()
                self._decorator_counter = getattr(
                    self, "_decorator_counter", 0) + 1
                orig_name = (f"__pyaot_undecorated_{stmt.name}_"
                             f"{self._decorator_counter}")
                # Build wrapper with the decorated signature.
                wargs = wrapper.args
                wparams = [a.arg for a in wargs.posonlyargs] + \
                    [a.arg for a in wargs.args]
                forwarding = wargs.vararg is not None
                body = _copy.deepcopy(wrapper.body)
                # Substitute factory constants.
                if subst:
                    class Subst(ast.NodeTransformer):
                        def visit_Name(self, n):
                            if isinstance(n.ctx, ast.Load) and \
                                    n.id in subst:
                                return _copy.deepcopy(subst[n.id])
                            return n
                    body = [Subst().visit(s) for s in body]
                # Replace fn(...) calls with calls to the original.
                target_params = [a.arg for a in stmt.args.posonlyargs] + \
                    [a.arg for a in stmt.args.args]
                kwonly = [a.arg for a in stmt.args.kwonlyargs]

                def orig_call(call):
                    args = []
                    for a in call.args:
                        if isinstance(a, ast.Starred):
                            if forwarding and isinstance(
                                    a.value, ast.Name) and \
                                    a.value.id == wargs.vararg.arg:
                                args += [ast.Name(id=p, ctx=ast.Load())
                                         for p in target_params]
                            else:
                                raise CompileError(
                                    "decorator wrapper must forward "
                                    "*args unchanged", call)
                        else:
                            args.append(a)
                    keywords = []
                    for kw in call.keywords:
                        if kw.arg is None:
                            if forwarding and wargs.kwarg and \
                                    isinstance(kw.value, ast.Name) and \
                                    kw.value.id == wargs.kwarg.arg:
                                keywords += [
                                    ast.keyword(
                                        arg=p,
                                        value=ast.Name(id=p,
                                                       ctx=ast.Load()))
                                    for p in kwonly]
                            else:
                                raise CompileError(
                                    "decorator wrapper must forward "
                                    "**kwargs unchanged", call)
                        else:
                            keywords.append(kw)
                    if in_class:
                        if not args:
                            raise CompileError(
                                "decorator wrapper for a method must "
                                "pass self to the wrapped function",
                                call)
                        func = ast.Attribute(
                            value=args[0], attr=orig_name,
                            ctx=ast.Load())
                        return ast.Call(func=func, args=args[1:],
                                        keywords=keywords)
                    return ast.Call(
                        func=ast.Name(id=orig_name, ctx=ast.Load()),
                        args=args, keywords=keywords)

                class ReplaceFn(ast.NodeTransformer):
                    def visit_Call(self, n):
                        if isinstance(n.func, ast.Name) and \
                                n.func.id == fn_param:
                            n.args = [self.visit(a) for a in n.args]
                            n.keywords = [self.visit(k)
                                          for k in n.keywords]
                            return orig_call(n)
                        self.generic_visit(n)
                        return n

                    def visit_Name(self, n):
                        if isinstance(n.ctx, ast.Load) and \
                                n.id == fn_param:
                            raise CompileError(
                                "decorated function used as a value "
                                "in the wrapper is not supported; "
                                "call it directly", n)
                        return n
                body = [ReplaceFn().visit(s) for s in body]
                if forwarding:
                    if in_class:
                        raise CompileError(
                            "*args/**kwargs decorator wrappers on "
                            "methods are not supported; give the "
                            "wrapper the method's explicit signature",
                            dec)
                    new_args = _copy.deepcopy(stmt.args)
                else:
                    if wparams != target_params:
                        raise CompileError(
                            "decorator wrapper parameters must match "
                            "the decorated function (or use "
                            "*args/**kwargs forwarding)", dec)
                    new_args = _copy.deepcopy(stmt.args)
                wrapper_stmt = ast.FunctionDef(
                    name=stmt.name, args=new_args, body=body,
                    decorator_list=list(stmt.decorator_list),
                    returns=stmt.returns)
                stmt.decorator_list = []
                ast.copy_location(wrapper_stmt, stmt)
                for s in body:
                    ast.fix_missing_locations(s)
                # Rename original, insert wrapper after it.  Remaining
                # decorators apply to the wrapper (stacked).
                stmt.name = orig_name
                result[-1] = stmt
                result.append(wrapper_stmt)
                stmt = wrapper_stmt
            return result

        new_body = []
        for stmt in module.tree.body:
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)) \
                    and stmt.decorator_list:
                new_body += transform(stmt, in_class=False)
            elif isinstance(stmt, ast.ClassDef):
                new_class_body = []
                for item in stmt.body:
                    if isinstance(item, (ast.FunctionDef,
                                         ast.AsyncFunctionDef)) and \
                            item.decorator_list and not any(
                                isinstance(d, ast.Attribute)
                                for d in item.decorator_list):
                        # keep @property.setter etc. untouched
                        names = [d.id if isinstance(d, ast.Name) else
                                 d.func.id if isinstance(d, ast.Call)
                                 and isinstance(d.func, ast.Name) else None
                                 for d in item.decorator_list]
                        if any(n in ("staticmethod", "classmethod",
                                     "property", "abstractmethod")
                               for n in names):
                            new_class_body.append(item)
                        else:
                            new_class_body += transform(
                                item, in_class=True, class_stmt=stmt)
                    else:
                        new_class_body.append(item)
                stmt.body = new_class_body
                new_body.append(stmt)
            else:
                new_body.append(stmt)
        module.tree.body = new_body
        # Remove decorator definitions only used as decorators: their
        # bodies use fn-as-value, which the compiler cannot compile.
        used = getattr(self, "_used_decorators", set())

        def name_loaded_elsewhere(name, skip_stmt):
            for stmt in module.tree.body:
                if stmt is skip_stmt:
                    continue
                for sub in ast.walk(stmt):
                    if isinstance(sub, ast.Name) and sub.id == name \
                            and isinstance(sub.ctx, ast.Load):
                        return True
            return False

        pruned = []
        for stmt in module.tree.body:
            if isinstance(stmt, (ast.FunctionDef,
                                 ast.AsyncFunctionDef)) and \
                    (id(module), stmt.name) in used and \
                    not name_loaded_elsewhere(stmt.name, stmt):
                continue
            if isinstance(stmt, ast.ClassDef):
                stmt.body = [
                    item for item in stmt.body
                    if not (isinstance(item, (ast.FunctionDef,
                                              ast.AsyncFunctionDef))
                            and (id(stmt), item.name) in used)]
            pruned.append(stmt)
        module.tree.body = pruned

    def _find_module_file(self, mod_name, importer):
        parts = mod_name.split(".")
        roots = []
        # Absolute imports resolve from the package root's parent first
        # (so a local g4f/requests/aiohttp.py does not shadow the real
        # aiohttp), then the entry directory (sibling modules), then
        # the importer's own directory.
        if importer.path and importer.path != "<input>" and importer.package:
            root = os.path.dirname(os.path.abspath(importer.path))
            for _ in range(len(importer.package.split("."))):
                root = os.path.dirname(root)
            roots.append(root)
        if self.entry_dir:
            roots.append(os.path.dirname(self.entry_dir))
            roots.append(self.entry_dir)
        if importer.path and importer.path != "<input>" and not importer.package:
            roots.append(os.path.dirname(os.path.abspath(importer.path)))
        seen = set()
        for root in roots:
            if not root or root in seen:
                continue
            seen.add(root)
            candidate = os.path.join(root, *parts) + ".py"
            if os.path.isfile(candidate):
                return candidate
            candidate = os.path.join(root, *parts, "__init__.py")
            if os.path.isfile(candidate):
                return candidate
        return None

    def _import_module(self, mod_name, node, importer):
        """Load a local module (sibling or package) or a shim; return name.

        A module that is already loaded (including one still being
        discovered further up a circular import chain) is returned
        as-is, mirroring CPython's partially-initialized modules."""
        if mod_name in SHIM_SOURCES:
            if mod_name in self.modules:
                return mod_name
            if "." in mod_name:
                self._import_module(mod_name.rsplit(".", 1)[0], node,
                                    importer)
            self._load_module(mod_name, SHIM_SOURCES[mod_name],
                              f"<pyaot-shim:{mod_name}>")
            return mod_name
        if mod_name in SHIM_MODULES:
            return mod_name
        if mod_name in self.modules:
            return mod_name
        candidate = self._find_module_file(mod_name, importer)
        if not candidate:
            raise CompileError(
                f"cannot import {mod_name!r}: no local module file found "
                "(only local modules/packages and the stdlib shims "
                f"{', '.join(sorted(SHIM_MODULES | set(SHIM_SOURCES)))} "
                "are supported; external packages cannot be compiled "
                "by pyaot)", node)
        with open(candidate, "r", encoding="utf-8") as f:
            source = f.read()
        # Importing the entry file under its module name loads a second
        # copy, exactly like CPython (__main__ vs the named module).
        self._load_module(mod_name, source, candidate)
        return mod_name

    def _discover_imports(self, module):
        """Load every module this one imports (top level and inside
        top-level functions) and record import bindings; from-import
        names resolve in _collect_all.  Function-level imports bind
        through the module namespace (checked in _collect_all: the
        name must not be used outside the importing function), but
        the module initialization itself runs at the import
        statement, i.e. at call time."""
        stmts = list(module.tree.body)
        for stmt in module.tree.body:
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for sub in ast.walk(stmt):
                    if isinstance(sub, (ast.Import, ast.ImportFrom)):
                        for alias in sub.names:
                            bind = (alias.asname or alias.name).split(".")[0]
                            module.function_imports.setdefault(
                                bind, set()).add(stmt.name)
                        stmts.append(sub)
        for stmt in stmts:
            if isinstance(stmt, ast.Import):
                for alias in stmt.names:
                    target = self._import_module(alias.name, stmt, module)
                    if alias.asname:
                        bind = alias.asname
                    elif "." in alias.name:
                        # import a.b binds a; load the package too
                        bind = alias.name.split(".")[0]
                        target = self._import_module(bind, stmt, module)
                    else:
                        bind = alias.name
                    if bind in module.imports:
                        if module.imports[bind] == target:
                            continue
                        raise CompileError(f"duplicate import name {bind!r}", stmt)
                    module.imports[bind] = target
            elif isinstance(stmt, ast.ImportFrom):
                if stmt.level:
                    if not module.package:
                        raise CompileError(
                            "relative import in a module that is not part of "
                            "a package (no __init__.py)", stmt)
                    parts = module.package.split(".")
                    if stmt.level - 1 >= len(parts):
                        raise CompileError(
                            "relative import beyond the top-level package", stmt)
                    base = ".".join(parts[:len(parts) - (stmt.level - 1)])
                    mod_name = f"{base}.{stmt.module}" if stmt.module else base
                else:
                    if not stmt.module:
                        raise CompileError("unsupported import form", stmt)
                    mod_name = stmt.module
                target = self._import_module(mod_name, stmt, module)
                module.pending_from_imports.append((stmt, target))
                # `from pkg import sub` may import a submodule: load it
                # now if pkg does not itself declare the name.
                dep = self.modules.get(target)
                for alias in stmt.names:
                    if alias.name == "*":
                        continue
                    if dep is not None and alias.name in dep.declared_names:
                        continue
                    sub_name = f"{target}.{alias.name}"
                    if sub_name in SHIM_SOURCES or \
                            self._find_module_file(sub_name, module):
                        self._import_module(sub_name, stmt, module)

    def _resolve_from_imports(self, module, final):
        """Bind from-import names. Returns True if anything resolved.

        With final=False, names that depend on another module's
        not-yet-resolved re-exports are deferred to a later pass."""
        remaining = []
        progressed = False
        for stmt, target in module.pending_from_imports:
            deferred = False
            for alias in stmt.names:
                if alias.name == "*":
                    raise CompileError("star imports are not supported", stmt)
                bind = alias.asname or alias.name
                if bind in module.imports or bind in module.from_imports:
                    # Same binding repeated (e.g. deferred pass retry)
                    # is fine; a different one is a duplicate.
                    if module.from_imports.get(bind) == (target, alias.name):
                        continue
                    raise CompileError(f"duplicate import name {bind!r}", stmt)
                if target in ("typing", "__future__", "asyncio", "dataclasses"):
                    pass  # shim: names are annotations/no-ops
                elif target == "math":
                    if alias.name not in MATH_FUNCS and alias.name not in MATH_CONSTS:
                        raise CompileError(
                            f"math.{alias.name} is not in the pyaot math shim "
                            f"(supported: {', '.join(sorted(MATH_FUNCS))} and "
                            f"{', '.join(sorted(MATH_CONSTS))})", stmt)
                elif target in SHIM_MODULES:
                    if alias.name in SHIM_SUBMODULES.get(target, {}):
                        module.imports[bind] = \
                            SHIM_SUBMODULES[target][alias.name]
                        progressed = True
                        continue
                    supported = SHIM_FUNCS.get(target, set()) | \
                        set(SHIM_CONSTS.get(target, {}))
                    if target == "re":
                        supported = supported | {"error", "Pattern",
                                                 "Match"}
                    if target == "os":
                        supported = supported | {"environ", "path"}
                    if alias.name not in supported:
                        raise CompileError(
                            f"{target}.{alias.name} is not in the pyaot "
                            f"{target} shim (supported: "
                            f"{', '.join(sorted(supported))})", stmt)
                elif alias.name in self.modules[target].from_imports:
                    # re-exported name: from pkg import name where
                    # pkg/__init__ did from .mod import name
                    module.from_imports[bind] = \
                        self.modules[target].from_imports[alias.name]
                    progressed = True
                    continue
                elif alias.name in self.modules[target].imports:
                    module.imports[bind] = \
                        self.modules[target].imports[alias.name]
                    progressed = True
                    continue
                elif alias.name in self.modules[target].declared_names:
                    pass  # function/class/var declared in target
                elif f"{target}.{alias.name}" in self.modules or \
                        f"{target}.{alias.name}" in SHIM_SOURCES:
                    sub_name = f"{target}.{alias.name}"
                    self._import_module(sub_name, stmt, module)
                    module.imports[bind] = sub_name
                    progressed = True
                    continue
                elif self.modules[target].pending_from_imports and not final:
                    deferred = True
                    continue
                else:
                    raise CompileError(
                        f"cannot import {alias.name!r} from {target!r}: "
                        "no such function, class, or variable", stmt)
                module.from_imports[bind] = (target, alias.name)
                progressed = True
            if deferred:
                remaining.append((stmt, target))
        module.pending_from_imports = remaining
        return progressed

    def resolve_class_name(self, module, name):
        """Class key for a bare name in module, or None."""
        if name in module.classes:
            return f"{module.prefix}.{name}"
        if name in module.from_imports:
            target, orig = module.from_imports[name]
            if target in self.modules and orig in self.modules[target].classes:
                return f"{self.modules[target].prefix}.{orig}"
        return None

    def _collect_class_shells(self, module):
        # Shells first (all modules), so bases/annotations can
        # reference any class in the program, circular imports included.
        for stmt in module.tree.body:
            if not isinstance(stmt, ast.ClassDef):
                continue
            if stmt.name in BUILTINS and not (
                    module.path or "").startswith("<pyaot-shim:"):
                raise CompileError(f"redefining builtin {stmt.name!r} is not supported", stmt)
            if stmt.name in module.classes or stmt.name in module.imports \
                    or stmt.name in module.from_imports:
                raise CompileError(f"duplicate class definition {stmt.name!r}", stmt)
            is_dataclass = False
            for dec in stmt.decorator_list:
                dec_name = dec.id if isinstance(dec, ast.Name) else \
                    dec.attr if isinstance(dec, ast.Attribute) else \
                    dec.func.id if isinstance(dec, ast.Call) and isinstance(dec.func, ast.Name) else \
                    dec.func.attr if isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute) else None
                if dec_name == "dataclass":
                    is_dataclass = True
                else:
                    raise CompileError(
                        "class decorators are not supported except @dataclass", dec)
            if stmt.keywords:
                raise CompileError(
                    "class keywords (e.g. metaclass=) are not supported", stmt)
            key = f"{module.prefix}.{stmt.name}"
            info = ClassInfo(key=key, module=module, name=stmt.name, node=stmt)
            info.is_dataclass = is_dataclass
            info.tid = self._next_tid
            self._next_tid += 1
            module.classes[stmt.name] = info
            self.classes[key] = info
    def _resolve_bases(self, module):
        # Resolve direct base class keys for every class in module.
        for info in list(module.classes.values()):
            stmt = info.node
            for base in stmt.bases:
                base_key = None
                if isinstance(base, ast.Name):
                    if base.id == "object":
                        continue
                    base_key = self.resolve_class_name(module, base.id)
                elif isinstance(base, ast.Attribute):
                    chain = resolve_module_attr(base, module, self.modules)
                    if chain is not None:
                        mod_name, base_attr = chain
                        if base_attr in self.modules[mod_name].classes:
                            base_key = f"{self.modules[mod_name].prefix}.{base_attr}"
                if base_key is None and isinstance(base, ast.Name) \
                        and base.id in EXCEPTIONS:
                    info.is_exception = True
                    if info.exc_base is None:
                        info.exc_base = base.id
                    continue
                if base_key is None:
                    raise CompileError(
                        "base class must be a class defined in this program "
                        "or a builtin exception", base)
                if base_key == info.key:
                    raise CompileError(
                        f"inheritance cycle involving {info.name!r}", stmt)
                if base_key in info.base_keys:
                    raise CompileError(
                        f"duplicate base class {self.classes[base_key].name!r}",
                        base)
                info.base_keys.append(base_key)
    def _collect_class_bodies(self, module):
        # Class variables and methods (bases/MRO already resolved).
        for info in list(module.classes.values()):
            stmt = info.node
            for item in stmt.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    fn = self._make_function(
                        item, module, owner_class=info.key)
                    reg_name = item.name
                    if fn.property_kind:
                        reg_name = f"__pyaot_{fn.property_kind}_{item.name}"
                    if reg_name in info.methods:
                        raise CompileError(
                            f"duplicate method {item.name!r} in class {info.name!r}", item)
                    info.methods[reg_name] = fn
                elif isinstance(item, (ast.Assign, ast.AnnAssign)):
                    targets = item.targets if isinstance(item, ast.Assign) else [item.target]
                    for t in targets:
                        if not isinstance(t, ast.Name):
                            raise CompileError(
                                "class variable target must be a name", item)
                        if info.is_dataclass and isinstance(item, ast.AnnAssign):
                            ann = annotation_type(item.annotation, t.id, self, module)
                            info.fields[t.id] = ann or "unknown"
                            if item.value is not None:
                                info.dataclass_defaults[t.id] = item.value
                            continue
                        info.class_vars.setdefault(t.id, "unknown")
                        if isinstance(item, ast.AnnAssign):
                            ann = annotation_type(item.annotation, t.id, self, module)
                            if ann:
                                info.class_vars[t.id] = ann
                elif isinstance(item, ast.Pass):
                    pass
                elif isinstance(item, ast.Expr) and isinstance(item.value, ast.Constant) \
                        and isinstance(item.value.value, str):
                    pass  # docstring
                else:
                    raise CompileError(
                        f"unsupported construct in class body: "
                        f"{type(item).__name__} (only methods and simple "
                        "class variables are supported)", item)
            self._synthesize_dataclass(info, module)
            self._synthesize_exception(info, module)
            for reg_name, fn in info.methods.items():
                if fn.property_kind:
                    _d, getter = self.find_method(info.key, fn.name)
                    if getter is None or not getter.is_property:
                        raise CompileError(
                            f"@{fn.name}.{fn.property_kind} has no "
                            f"@property {fn.name!r} in class "
                            f"{info.name!r} or its bases", fn.node)

    def _compute_mros(self):
        """C3 linearization for every class; inconsistent MRO and
        inheritance cycles are compile errors (CPython: TypeError)."""
        state = {}  # key -> 1 visiting, 2 done

        def linearize(info):
            if state.get(info.key) == 2:
                return info.mro
            if state.get(info.key) == 1:
                raise CompileError(
                    f"inheritance cycle involving {info.name!r}", info.node)
            state[info.key] = 1
            seqs = [list(linearize(self.classes[b])) for b in info.base_keys]
            seqs.append(list(info.base_keys))
            merged = []
            while True:
                seqs = [s for s in seqs if s]
                if not seqs:
                    break
                for seq in seqs:
                    head = seq[0]
                    if not any(head in other[1:] for other in seqs):
                        merged.append(head)
                        for other in seqs:
                            if other and other[0] == head:
                                other.pop(0)
                        break
                else:
                    raise CompileError(
                        "TypeError: Cannot create a consistent method "
                        f"resolution order (MRO) for bases "
                        f"{', '.join(self.classes[b].name for b in info.base_keys)} "
                        f"of class {info.name!r}", info.node)
            info.mro = [info.key] + merged
            state[info.key] = 2
            return info.mro

        for info in self.classes.values():
            linearize(info)

    def _synthesize_exception(self, info, module):
        # Inherit exception-ness from any user exception base (MRO order).
        for cur in self.class_hierarchy(info.key)[1:]:
            if cur.is_exception:
                info.is_exception = True
                if info.exc_base is None:
                    info.exc_base = cur.exc_base
                break
        if not info.is_exception:
            return
        if "args" not in info.fields and not any(
                "args" in cand.fields
                for cand in self.class_hierarchy(info.key)):
            info.fields["args"] = make_list("str")
        if "__init__" not in info.methods and self.find_method(
                info.key, "__init__")[1] is None:
            node = ast.FunctionDef(
                name="__init__",
                args=ast.arguments(
                    posonlyargs=[],
                    args=[ast.arg(arg="self", annotation=None),
                          ast.arg(arg="message", annotation=None)],
                    vararg=None, kwonlyargs=[], kw_defaults=[],
                    kwarg=None, defaults=[ast.Constant(value="")]),
                body=[ast.Assign(
                    targets=[ast.Attribute(
                        value=ast.Name(id="self", ctx=ast.Load()),
                        attr="args", ctx=ast.Store())],
                    value=ast.List(
                        elts=[ast.Name(id="message", ctx=ast.Load())],
                        ctx=ast.Load()))],
                decorator_list=[], returns=None)
            ast.copy_location(node, info.node)
            for stmt in ast.walk(node):
                if not hasattr(stmt, "lineno"):
                    ast.copy_location(stmt, info.node)
            fn = self._make_function(node, module, owner_class=info.key)
            fn.param_types["message"] = "str"
            info.methods["__init__"] = fn

    def _synthesize_dataclass(self, info, module):
        if not info.is_dataclass:
            return
        fields = list(info.fields.items())
        if "__init__" not in info.methods:
            params = [ast.arg(arg="self", annotation=None)]
            defaults = []
            body = []
            for fname, _ftype in fields:
                params.append(ast.arg(arg=fname, annotation=None))
                if fname in info.dataclass_defaults:
                    defaults.append(info.dataclass_defaults[fname])
                body.append(ast.Assign(
                    targets=[ast.Attribute(
                        value=ast.Name(id="self", ctx=ast.Load()),
                        attr=fname, ctx=ast.Store())],
                    value=ast.Name(id=fname, ctx=ast.Load())))
            node = ast.FunctionDef(
                name="__init__",
                args=ast.arguments(posonlyargs=[], args=params, vararg=None,
                                   kwonlyargs=[], kw_defaults=[],
                                   kwarg=None, defaults=defaults),
                body=body or [ast.Pass()], decorator_list=[], returns=None)
            ast.copy_location(node, info.node)
            for stmt in body:
                ast.copy_location(stmt, info.node)
            fn = self._make_function(node, module, owner_class=info.key)
            for fname, ftype in fields:
                if ftype != "unknown":
                    fn.param_types[fname] = ftype
            info.methods["__init__"] = fn
        if "__repr__" not in info.methods:
            parts = [ast.Constant(value=f"{info.name}(")]
            for i, (fname, _ftype) in enumerate(fields):
                if i:
                    parts.append(ast.Constant(value=", "))
                parts.append(ast.Constant(value=f"{fname}="))
                parts.append(ast.Call(
                    func=ast.Name(id="repr", ctx=ast.Load()),
                    args=[ast.Attribute(
                        value=ast.Name(id="self", ctx=ast.Load()),
                        attr=fname, ctx=ast.Load())],
                    keywords=[]))
            parts.append(ast.Constant(value=")"))
            expr = parts[0]
            for part in parts[1:]:
                expr = ast.BinOp(left=expr, op=ast.Add(), right=part)
            node = ast.FunctionDef(
                name="__repr__",
                args=ast.arguments(
                    posonlyargs=[],
                    args=[ast.arg(arg="self", annotation=None)],
                    vararg=None, kwonlyargs=[], kw_defaults=[],
                    kwarg=None, defaults=[]),
                body=[ast.Return(value=expr)], decorator_list=[], returns=None)
            ast.copy_location(node, info.node)
            fn = self._make_function(node, module, owner_class=info.key)
            fn.return_type = "str"
            info.methods["__repr__"] = fn
            if "__str__" not in info.methods:
                info.methods["__str__"] = fn
        if "__eq__" not in info.methods and fields:
            checks = []
            for fname, _ftype in fields:
                checks.append(ast.Compare(
                    left=ast.Attribute(value=ast.Name(id="self", ctx=ast.Load()),
                                       attr=fname, ctx=ast.Load()),
                    ops=[ast.Eq()],
                    comparators=[ast.Attribute(
                        value=ast.Name(id="other", ctx=ast.Load()),
                        attr=fname, ctx=ast.Load())]))
            expr = checks[0]
            for chk in checks[1:]:
                expr = ast.BoolOp(op=ast.And(), values=[expr, chk])
            node = ast.FunctionDef(
                name="__eq__",
                args=ast.arguments(
                    posonlyargs=[],
                    args=[ast.arg(arg="self", annotation=None),
                          ast.arg(arg="other", annotation=None)],
                    vararg=None, kwonlyargs=[], kw_defaults=[],
                    kwarg=None, defaults=[]),
                body=[ast.Return(value=expr)], decorator_list=[], returns=None)
            ast.copy_location(node, info.node)
            fn = self._make_function(node, module, owner_class=info.key)
            fn.param_types["other"] = "class:" + info.key
            fn.return_type = "bool"
            info.methods["__eq__"] = fn

    def class_hierarchy(self, key):
        """ClassInfo list in C3 MRO order, the class itself first."""
        info = self.classes.get(key)
        if info is None:
            return []
        if not info.mro:
            return [info]
        return [self.classes[k] for k in info.mro]

    def next_in_mro(self, after_key, start_key):
        """Class keys after after_key in start_key's MRO (for super())."""
        mro = self.classes[start_key].mro
        if after_key not in mro:
            return []
        return mro[mro.index(after_key) + 1:]

    def find_method_after(self, after_key, start_key, name):
        """First (defining, method) for name after after_key in MRO."""
        for key in self.next_in_mro(after_key, start_key):
            info = self.classes[key]
            if name in info.methods:
                return info, info.methods[name]
        return None, None

    def is_subclass(self, sub_key, super_key):
        return any(info.key == super_key for info in self.class_hierarchy(sub_key))

    def resolve_exception_name(self, module, name):
        """Class key if name is a user exception class, else None."""
        key = self.resolve_class_name(module, name)
        if key and self.classes[key].is_exception:
            return key
        return None

    def builtin_exc_ancestors(self, name):
        parents = {
            "ZeroDivisionError": {"ArithmeticError"},
            "OverflowError": {"ArithmeticError"},
            "KeyError": {"LookupError"},
            "IndexError": {"LookupError"},
            "FileNotFoundError": {"OSError", "IOError"},
            "PermissionError": {"OSError", "IOError"},
            "TimeoutError": {"OSError", "IOError"},
            "ConnectionError": {"OSError", "IOError"},
            "FileExistsError": {"OSError", "IOError"},
            "IsADirectoryError": {"OSError", "IOError"},
            "NotADirectoryError": {"OSError", "IOError"},
            "BrokenPipeError": {"ConnectionError", "OSError", "IOError"},
            "InterruptedError": {"OSError", "IOError"},
            "ChildProcessError": {"OSError", "IOError"},
            "BlockingIOError": {"OSError", "IOError"},
            "ConnectionResetError": {"ConnectionError", "OSError",
                                     "IOError"},
            "ConnectionAbortedError": {"ConnectionError", "OSError",
                                       "IOError"},
            "ConnectionRefusedError": {"ConnectionError", "OSError",
                                       "IOError"},
            "UnicodeDecodeError": {"UnicodeError", "ValueError"},
            "UnicodeEncodeError": {"UnicodeError", "ValueError"},
            "ModuleNotFoundError": {"ImportError"},
            "IndentationError": {"SyntaxError"},
        }
        out = {name, "Exception", "BaseException"}
        out.update(parents.get(name, set()))
        return out

    def exc_match_names(self, module, name_node):
        """Runtime exception names that an except clause matches."""
        if isinstance(name_node, ast.Name):
            key = self.resolve_exception_name(module, name_node.id)
            if key:
                names = [self.classes[key].name]
                for info in self.classes.values():
                    if info.key != key and info.is_exception \
                            and self.is_subclass(info.key, key):
                        names.append(info.name)
                return names
            if name_node.id in EXCEPTIONS:
                names = [name_node.id]
                for info in self.classes.values():
                    if info.is_exception and info.exc_base and \
                            name_node.id in self.builtin_exc_ancestors(
                                info.exc_base):
                        names.append(info.name)
                return names
        return None

    def has_subclasses(self, key):
        return any(info.key != key and self.is_subclass(info.key, key)
                   for info in self.classes.values())

    def cls_owner_key(self, scope, name):
        """Owner class key if name is the cls param of a classmethod."""
        fn = scope.function if scope is not None else None
        if fn is not None and fn.is_classmethod and fn.params \
                and fn.params[0] == name:
            return fn.owner_class
        return None

    def find_method(self, key, name):
        """(defining ClassInfo, Function) or (None, None)."""
        for info in self.class_hierarchy(key):
            if name in info.methods:
                return info, info.methods[name]
        return None, None

    def field_type(self, key, attr):
        """Field type for key, falling back to subclasses (mixin
        methods accessing fields defined by a sibling base)."""
        fields = self.all_fields(key)
        if attr in fields:
            return fields[attr]
        result = None
        for info in self.classes.values():
            if info.key != key and self.is_subclass(info.key, key):
                sub_fields = self.all_fields(info.key)
                if attr in sub_fields:
                    if result is None:
                        result = sub_fields[attr]
                    else:
                        merged = self.promote_type(result,
                                                   sub_fields[attr])
                        if merged is not None:
                            result = merged
        return result

    def all_fields(self, key):
        """Merged instance fields, base first (own fields shadow by name)."""
        fields = {}
        for info in reversed(self.class_hierarchy(key)):
            for fname, ftype in info.fields.items():
                if fname in fields:
                    merged = self.promote_type(fields[fname], ftype)
                    fields[fname] = merged if merged is not None else ftype
                else:
                    fields[fname] = ftype
        return fields

    def resolve_class_expr(self, module, node):
        """Class key for a class expression (Name or module.Class)."""
        if isinstance(node, ast.Name):
            return self.resolve_class_name(module, node.id)
        if isinstance(node, ast.Attribute):
            chain = resolve_module_attr(node, module, self.modules)
            if chain is not None and chain[1] in self.modules[chain[0]].classes:
                return f"{self.modules[chain[0]].prefix}.{chain[1]}"
        return None

    def super_info(self, scope, node):
        """Resolve a super(...) call.

        Returns (after_key, start_key, self_node, class_arg):
        method lookup starts after after_key in the MRO of the
        instance's actual class (start_key is its static type).
        self_node is None for zero-argument super() (self is the
        enclosing method's first parameter). class_arg is True for
        super(B, SomeClass)."""
        fn = scope.function
        if node.keywords or len(node.args) not in (0, 2):
            raise CompileError(
                "super() takes zero or two arguments in pyaot", node)
        if not node.args:
            if fn is None or fn.owner_class is None or not fn.params:
                raise CompileError(
                    "zero-argument super() is only supported inside a "
                    "method", node)
            return fn.owner_class, fn.owner_class, None, False
        after_key = self.resolve_class_expr(scope.module, node.args[0])
        if after_key is None:
            raise CompileError(
                "super() first argument must be a class defined in "
                "this program", node.args[0])
        arg = node.args[1]
        # super(B, SomeClass) vs super(B, instance): a bare class name
        # that is not shadowed by a variable is the class form.
        shadowed = isinstance(arg, ast.Name) and (
            (fn is not None and (arg.id in fn.all_params
                                 or arg.id in fn.locals))
            or arg.id in scope.module.module_vars)
        if not shadowed:
            cls_key = self.resolve_class_expr(scope.module, arg)
            if cls_key is not None:
                return after_key, cls_key, arg, True
        arg_t = self.expr_type(arg, scope)
        if not is_class(arg_t):
            # cls parameter of a classmethod: typeobj naming the class
            if isinstance(arg, ast.Name):
                cls_key = self.cls_owner_key(scope, arg.id)
                if cls_key:
                    return after_key, cls_key, arg, True
            raise CompileError(
                "super() second argument must be an instance or class",
                arg)
        return after_key, class_key(arg_t), arg, False

    @staticmethod
    def is_super_call(node):
        return isinstance(node, ast.Call) and \
            isinstance(node.func, ast.Name) and node.func.id == "super"

    def super_method(self, scope, node, attr):
        """(after, start, self_node, class_arg, defining, method) for
        super(...).attr, following the MRO; method is a reference
        implementation used for signature checking (the actual
        implementation is chosen at runtime by instance class)."""
        after, start, self_node, class_arg = self.super_info(scope, node)
        defining, method = self.find_method_after(after, start, attr)
        if method is None:
            # The static type may not reach a definition, but a
            # subclass instance can (cooperative MI): use any
            # candidate implementation as the signature reference.
            for info in sorted(self.classes.values(), key=lambda i: i.tid):
                if self.is_subclass(info.key, start):
                    defining, method = self.find_method_after(
                        after, info.key, attr)
                    if method is not None:
                        break
        return after, start, self_node, class_arg, defining, method

    def find_class_var(self, key, name):
        for info in self.class_hierarchy(key):
            if name in info.class_vars:
                return info
        return None

    def find_class_var_after(self, after_key, start_key, name):
        seen_after = False
        for info in self.class_hierarchy(start_key):
            if seen_after and name in info.class_vars:
                return info
            if info.key == after_key:
                seen_after = True
        return None

    def promote_type(self, a, b):
        if is_list(a) and is_list(b):
            merged = self.promote_type(list_elem_type(a), list_elem_type(b))
            return make_list(merged) if merged is not None else None
        if is_dict(a) and is_dict(b):
            ka, kb = dict_key_type(a), dict_key_type(b)
            if ka == "unknown":
                key = kb
            elif kb == "unknown" or ka == kb:
                key = ka
            elif {ka, kb} == {"int", "bool"}:
                key = "int"
            else:
                return None
            merged = self.promote_type(dict_value_type(a),
                                       dict_value_type(b))
            return make_dict(merged, key) if merged is not None else None
        merged = promote(a, b)
        if merged is not None:
            return merged
        if is_class(a) and is_class(b):
            if self.is_subclass(class_key(a), class_key(b)):
                return b
            if self.is_subclass(class_key(b), class_key(a)):
                return a
        return None

    # ---------- functions / module vars ----------
    def _collect_functions(self, module):
        for stmt in module.tree.body:
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if stmt.name in module.functions or stmt.name in module.classes \
                        or stmt.name in module.imports or stmt.name in module.from_imports:
                    raise CompileError(f"duplicate definition {stmt.name!r}", stmt)
                module.functions[stmt.name] = self._make_function(stmt, module)
            elif isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 \
                    and isinstance(stmt.targets[0], ast.Name) \
                    and isinstance(stmt.value, ast.Lambda):
                name = stmt.targets[0].id
                if name in module.functions or name in module.classes \
                        or name in module.imports or name in module.from_imports:
                    raise CompileError(f"duplicate definition {name!r}", stmt)
                module.functions[name] = self._make_lambda(name, stmt.value, module)

    def _make_lambda(self, name, lam, module, c_name=None):
        node = ast.FunctionDef(
            name=name, args=lam.args,
            body=[ast.Return(value=lam.body)],
            decorator_list=[], returns=None)
        ast.copy_location(node, lam)
        ast.copy_location(node.body[0], lam)
        fn = self._make_function(node, module)
        if c_name:
            fn.c_name_override = c_name
        return fn

    def _make_function(self, node, module, owner_class=None):
        if owner_class is None and node.name in BUILTINS and not (
                module.path or "").startswith("<pyaot-shim:"):
            raise CompileError(f"redefining builtin {node.name!r} is not supported", node)
        is_static = is_property = is_classmethod = is_abstract = False
        property_kind = None
        for dec in node.decorator_list:
            dec_name = dec.id if isinstance(dec, ast.Name) else \
                dec.attr if isinstance(dec, ast.Attribute) else None
            if dec_name == "staticmethod" and owner_class is not None:
                is_static = True
            elif dec_name == "classmethod" and owner_class is not None:
                is_classmethod = True
            elif dec_name in ("setter", "deleter") \
                    and owner_class is not None \
                    and isinstance(dec, ast.Attribute) \
                    and isinstance(dec.value, ast.Name):
                if dec.value.id != node.name:
                    raise CompileError(
                        f"@{dec.value.id}.{dec_name} must decorate a "
                        f"method named {dec.value.id!r}", dec)
                property_kind = dec_name
            elif dec_name == "property" and owner_class is not None:
                is_property = True
            elif dec_name == "abstractmethod" and owner_class is not None:
                is_abstract = True
            elif dec_name in ("lru_cache", "cache", "cached_property"):
                if dec_name == "cached_property" and owner_class is not None:
                    is_property = True
                # lru_cache/cache: ignored (correctness preserved for
                # pure functions; no memoisation is performed)
            elif isinstance(dec, ast.Call) and isinstance(dec.func, ast.Name) \
                    and dec.func.id in ("lru_cache", "cache"):
                pass
            elif isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute) \
                    and dec.func.attr in ("lru_cache", "cache"):
                pass
            else:
                raise CompileError(
                    "decorators are not supported except @staticmethod, "
                    "@classmethod, @property (with .setter/.deleter), "
                    "@abstractmethod, and @lru_cache/@cache (ignored)", dec)
        args = node.args
        fn = Function(name=node.name, node=node, module=module,
                      owner_class=owner_class)
        fn.is_static = is_static
        fn.is_abstract = is_abstract
        fn.is_property = is_property
        fn.is_classmethod = is_classmethod
        fn.property_kind = property_kind
        if property_kind and owner_class:
            mod, cls = owner_class.rsplit(".", 1)
            fn.c_name_override = \
                f"fn_{mod}_{cls}_{node.name}__{property_kind}"
        fn.is_async = isinstance(node, ast.AsyncFunctionDef)
        fn.params = [a.arg for a in args.posonlyargs] + [a.arg for a in args.args]
        fn.kwonly = [a.arg for a in args.kwonlyargs]
        fn.vararg = args.vararg.arg if args.vararg else None
        fn.kwarg = args.kwarg.arg if args.kwarg else None
        # defaults align with the last positional params
        positional = list(args.posonlyargs) + list(args.args)
        for a, default in zip(positional[len(positional) - len(args.defaults):],
                              args.defaults):
            fn.defaults[a.arg] = default
        for a, default in zip(args.kwonlyargs, args.kw_defaults):
            if default is not None:
                fn.defaults[a.arg] = default
        if owner_class is not None and not is_static:
            if not fn.params:
                raise CompileError(
                    f"method {node.name!r} must take self as first parameter", node)
            fn.param_types[fn.params[0]] = \
                "typeobj" if is_classmethod else "class:" + owner_class
        all_args = positional + list(args.kwonlyargs)
        if args.vararg:
            all_args.append(args.vararg)
        if args.kwarg:
            all_args.append(args.kwarg)
        for a in all_args:
            ann = annotation_type(a.annotation, a.arg, self, module)
            if ann:
                if owner_class is not None and not is_static \
                        and a.arg == fn.params[0]:
                    pass  # self type is the class, annotation ignored
                elif a.arg == fn.vararg:
                    fn.param_types[a.arg] = ann if is_list(ann) else make_list(ann)
                elif a.arg == fn.kwarg:
                    fn.param_types[a.arg] = ann if is_dict(ann) else make_dict(ann)
                else:
                    fn.param_types[a.arg] = ann
            fn.param_types.setdefault(a.arg, "unknown")
        if owner_class is not None and node.name in (
                "__getattr__", "__setattr__", "__delattr__") \
                and len(fn.params) > 1 \
                and fn.param_types[fn.params[1]] == "unknown":
            fn.param_types[fn.params[1]] = "str"
        if fn.vararg and fn.param_types[fn.vararg] == "unknown":
            fn.param_types[fn.vararg] = make_list("unknown")
        if fn.kwarg and fn.param_types[fn.kwarg] == "unknown":
            fn.param_types[fn.kwarg] = make_dict("unknown")
        fn.return_type = annotation_type(node.returns, "return value",
                                         self, module) or "unknown"
        if owner_class is not None and node.name == "__init__":
            fn.return_type = "void"
        for sub in ast.walk(node):
            if isinstance(sub, ast.Global):
                fn.declared_globals.update(sub.names)
        for sub in ast.walk(node):
            if isinstance(sub, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                targets = sub.targets if isinstance(sub, ast.Assign) else [sub.target]
                for t in targets:
                    for name in target_names(t):
                        if name not in fn.declared_globals and name not in fn.all_params:
                            fn.locals.setdefault(name, "unknown")
            elif isinstance(sub, ast.For):
                for name in target_names(sub.target):
                    if name not in fn.declared_globals and name not in fn.all_params:
                        fn.locals.setdefault(name, "unknown")
            elif isinstance(sub, ast.comprehension):
                for name in target_names(sub.target):
                    if name not in fn.declared_globals and name not in fn.all_params:
                        fn.locals.setdefault(name, "unknown")
            elif isinstance(sub, ast.ExceptHandler) and sub.name:
                if sub.name not in fn.declared_globals and sub.name not in fn.all_params:
                    fn.locals.setdefault(sub.name, "unknown")
            elif isinstance(sub, ast.withitem) and sub.optional_vars is not None:
                for name in target_names(sub.optional_vars):
                    if name not in fn.declared_globals and name not in fn.all_params:
                        fn.locals.setdefault(name, "unknown")
        # lambdas assigned to a local name become separate functions;
        # captures of enclosing locals are not supported.
        for sub in ast.walk(node):
            if isinstance(sub, ast.Assign) and len(sub.targets) == 1 \
                    and isinstance(sub.targets[0], ast.Name) \
                    and isinstance(sub.value, ast.Lambda):
                lname = sub.targets[0].id
                if lname in fn.lambdas:
                    raise CompileError(f"duplicate lambda {lname!r}", sub)
                lam_fn = self._make_lambda(
                    lname, sub.value, module,
                    c_name=f"fn_{module.prefix}_{node.name}_{lname}")
                lam_params = set(lam_fn.all_params)
                for inner in ast.walk(sub.value.body):
                    if isinstance(inner, ast.Name) and isinstance(inner.ctx, ast.Load):
                        if inner.id in fn.locals or inner.id in fn.all_params:
                            if inner.id not in lam_params:
                                raise CompileError(
                                    f"lambda capturing local {inner.id!r} is not "
                                    "supported (no closures)", sub)
                fn.lambdas[lname] = lam_fn
                fn.locals.pop(lname, None)
        # yield -> eager generator: function returns list[elem]
        for sub in ast.walk(node):
            if isinstance(sub, (ast.Yield, ast.YieldFrom)):
                fn.is_generator = True
                break
        if fn.is_generator:
            if owner_class is not None and node.name == "__init__":
                raise CompileError("__init__ cannot contain yield", node)
            if fn.return_type == "unknown":
                fn.return_type = make_list("unknown")
            elif not is_list(fn.return_type):
                fn.return_type = make_list(fn.return_type)
        return fn

    def _collect_module_vars(self, module):
        def visit(node):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                return
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Lambda):
                return
            if isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                for t in targets:
                    for name in target_names(t):
                        module.module_vars.setdefault(name, "unknown")
            elif isinstance(node, ast.For):
                for name in target_names(node.target):
                    module.module_vars.setdefault(name, "unknown")
            elif isinstance(node, ast.comprehension):
                for name in target_names(node.target):
                    module.module_vars.setdefault(name, "unknown")
            elif isinstance(node, ast.ExceptHandler) and node.name:
                module.module_vars.setdefault(node.name, "unknown")
            elif isinstance(node, ast.withitem) and node.optional_vars is not None:
                for name in target_names(node.optional_vars):
                    module.module_vars.setdefault(name, "unknown")
            for child in ast.iter_child_nodes(node):
                visit(child)
        for stmt in module.tree.body:
            visit(stmt)
        for name in module.module_vars:
            if name in module.imports or name in module.from_imports:
                raise CompileError(f"assigning to imported name {name!r} is not supported")
            if name in module.functions or name in module.classes:
                raise CompileError(f"duplicate definition {name!r}")

    def collect(self):
        pass  # loading already collected everything

    def all_functions(self):
        fns = []
        for module in self.module_order:
            fns.extend(module.functions.values())
            for info in module.classes.values():
                fns.extend(info.methods.values())
        # lambdas assigned inside functions (module lambdas are in
        # module.functions already)
        extra = []
        for fn in fns:
            extra.extend(fn.lambdas.values())
        seen, out = set(), []
        for fn in fns + extra:
            if id(fn) not in seen:
                seen.add(id(fn))
                out.append(fn)
        return out


    # ---------- type inference ----------
    def set_type(self, table, name, new_type, node, what="variable"):
        if new_type in (None, "unknown"):
            return
        if new_type == "void":
            raise CompileError(f"cannot assign the result of a void call/None to {what} {name!r}", node)
        old = table.get(name, "unknown")
        merged = self.promote_type(old, new_type)
        if merged is None:
            raise CompileError(
                f"type conflict for {what} {name!r}: {old} vs {new_type} "
                "(pyaot variables have one static type)", node)
        if merged != old:
            table[name] = merged
            self.changed = True

    def var_table(self, scope, name):
        if scope.function is not None:
            if name in scope.function.declared_globals:
                return scope.module.module_vars
            if name in scope.function.all_params:
                return scope.function.param_types
            return scope.function.locals
        return scope.module.module_vars

    def lookup_type(self, scope, name):
        if name in scope.renames:
            return scope.renames[name][1]
        if scope.function is not None:
            fn = scope.function
            if name in fn.all_params:
                return fn.param_types[name]
            if name in fn.locals and name not in fn.declared_globals:
                return fn.locals[name]
        module = scope.module
        if name in module.module_vars:
            return module.module_vars[name]
        if name in module.from_imports:
            target, orig = module.from_imports[name]
            if target == "math":
                return "float" if orig in MATH_CONSTS else "unknown"
            if (target, orig) == ("os", "environ"):
                return "environ"
            if orig in SHIM_CONSTS.get(target, {}):
                return SHIM_CONSTS[target][orig][0]
            if target in SHIM_MODULES:
                return "unknown"
            dep = self.modules[target]
            if orig in dep.module_vars:
                return dep.module_vars[orig]
        return "unknown"

    def infer(self):
        for _ in range(60):
            self.changed = False
            # Overrides inherit parameter/return types from the base
            # method they override (so unannotated handle_* overrides
            # of a shim base class get the base signature).
            for info in self.classes.values():
                if not info.base_keys:
                    continue
                for name, method in info.methods.items():
                    if name == "__init__":
                        continue  # constructors often differ in signature
                    _d, base_method = self.find_method_after(
                        info.key, info.key, name)
                    if base_method is None or base_method is method:
                        continue
                    annotated = {a.arg for a in
                                 list(method.node.args.args)
                                 + list(method.node.args.kwonlyargs)
                                 if a.annotation is not None}
                    for p, q in zip(base_method.all_params[1:],
                                    method.all_params[1:]):
                        if q in annotated:
                            continue
                        t = base_method.param_types.get(p, "unknown")
                        if t != "unknown":
                            self.set_type(method.param_types, q, t,
                                          method.node, what="parameter")
                    if base_method.return_type not in ("unknown", "void") \
                            and method.return_type == "unknown":
                        method.return_type = base_method.return_type
                        self.changed = True
            for module in self.module_order:
                self.infer_stmts(module.tree.body, Scope(module))
            for fn in self.all_functions():
                for param, default in fn.defaults.items():
                    t = self.expr_type(default, Scope(fn.module))
                    self.set_type(fn.param_types, param, t, default,
                                  what="parameter")
                self.infer_stmts(fn.node.body, Scope(fn.module, fn))
            if not self.changed:
                break
        for call_id, call_node in self.json_loads_calls.items():
            if call_id not in self.json_loads_targets:
                raise CompileError(
                    "json.loads() needs a known target type in pyaot: "
                    "annotate the variable, e.g. "
                    "data: dict[str, int] = json.loads(s), assign to an "
                    "already-typed variable, or return it from a function "
                    "with a return annotation", call_node)
        for fn in self.all_functions():
            for p in fn.all_params:
                if fn.param_types[p] == "unknown":
                    fn.param_types[p] = "int"
            if fn.return_type in ("unknown", "none"):
                fn.return_type = "void"
        for info in self.classes.values():
            for fname, ftype in list(info.fields.items()):
                if ftype == "unknown":
                    info.fields[fname] = "int"
            for vname, vtype in list(info.class_vars.items()):
                if vtype == "unknown":
                    info.class_vars[vname] = "int"

    def infer_stmts(self, stmts, scope):
        for stmt in stmts:
            self.infer_stmt(stmt, scope)

    def infer_stmt(self, node, scope):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if scope.function is not None:
                raise CompileError("nested function definitions are not supported", node)
            return  # body inferred in its own scope
        if isinstance(node, ast.ClassDef):
            if scope.function is not None:
                raise CompileError("class definitions inside functions are not supported", node)
            info = scope.module.classes[node.name]
            for item in node.body:
                if isinstance(item, (ast.Assign, ast.AnnAssign)):
                    if info.is_dataclass and isinstance(item, ast.AnnAssign):
                        continue
                    value = item.value
                    if value is not None:
                        if isinstance(item, ast.AnnAssign):
                            self._record_json_loads(
                                value,
                                annotation_type(item.annotation, "variable",
                                                self, scope.module),
                                scope)
                        t = self.expr_type(value, scope)
                        targets = item.targets if isinstance(item, ast.Assign) else [item.target]
                        for target in targets:
                            self.set_type(info.class_vars, target.id, t, item,
                                          what="class variable")
            return
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            return
        if isinstance(node, ast.Assign):
            self.infer_assign(node.targets, node.value, scope, node)
        elif isinstance(node, ast.AnnAssign):
            ann = annotation_type(node.annotation, "variable", self, scope.module)
            if node.value is not None:
                self._record_json_loads(node.value, ann, scope)
            if isinstance(node.target, ast.Name):
                self.set_type(self.var_table(scope, node.target.id),
                              node.target.id, ann, node)
                if node.value is not None:
                    t = self.expr_type(node.value, scope)
                    self.set_type(self.var_table(scope, node.target.id),
                                  node.target.id, t, node)
            elif isinstance(node.target, ast.Attribute):
                if node.value is not None:
                    t = self.expr_type(node.value, scope)
                    self.infer_attribute_assign(node.target, t, scope, node)
                # annotation alone on self.x declares the field type
                self.infer_attribute_assign(node.target, ann, scope, node)
            else:
                raise CompileError("unsupported annotated assignment target", node)
        elif isinstance(node, ast.AugAssign):
            vt = self.expr_type(node.value, scope)
            if isinstance(node.target, ast.Name):
                cur = self.lookup_type(scope, node.target.id)
                if is_dict(cur) and isinstance(node.op, ast.BitOr):
                    if not is_dict(vt) and vt != "unknown":
                        raise CompileError("dict |= needs a dict on the right", node)
                    self.set_type(self.var_table(scope, node.target.id),
                                  node.target.id, vt, node)
                else:
                    result = self.aug_type(cur, node.op, vt, node)
                    self.set_type(self.var_table(scope, node.target.id),
                                  node.target.id, result, node)
            elif isinstance(node.target, ast.Subscript):
                elem = self.check_subscript_target(node.target, scope)
                result = self.aug_type(elem, node.op, vt, node)
                self.infer_subscript_assign(node.target, result, scope, node)
            elif isinstance(node.target, ast.Attribute):
                cur = self.expr_type(node.target, scope)
                result = self.aug_type(cur, node.op, vt, node)
                self.infer_attribute_assign(node.target, result, scope, node)
            else:
                raise CompileError("unsupported augmented assignment target", node)
        elif isinstance(node, (ast.If, ast.While)):
            self.expr_type(node.test, scope)
            self.infer_stmts(node.body, scope)
            self.infer_stmts(node.orelse, scope)
        elif isinstance(node, ast.For):
            self.infer_for(node, scope)
            self.infer_stmts(node.body, scope)
            self.infer_stmts(node.orelse, scope)
        elif isinstance(node, ast.Return):
            if scope.function is None:
                raise CompileError("return outside a function", node)
            if scope.function.owner_class and scope.function.name == "__init__" \
                    and node.value is not None:
                raise CompileError("__init__ must not return a value", node)
            if node.value is not None:
                if scope.function.is_generator:
                    raise CompileError(
                        "return with a value in a generator function is not "
                        "supported (eager yield subset)", node)
                self._record_json_loads(
                    node.value, scope.function.return_type, scope)
                t = self.expr_type(node.value, scope)
                fn = scope.function
                merged = self.promote_type(fn.return_type, t)
                if merged is None:
                    raise CompileError(
                        f"conflicting return types in {fn.name!r}: "
                        f"{fn.return_type} vs {t}", node)
                if merged != fn.return_type:
                    fn.return_type = merged
                    self.changed = True
        elif isinstance(node, ast.Expr):
            self.expr_type(node.value, scope)
        elif isinstance(node, ast.Delete):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    continue
                if isinstance(target, ast.Attribute):
                    obj_t = self.expr_type(target.value, scope)
                    if is_class(obj_t):
                        _d, getter = self.find_method(
                            class_key(obj_t), target.attr)
                        if getter is not None and getter.is_property \
                                and self.find_method(
                                    class_key(obj_t),
                                    f"__pyaot_deleter_{target.attr}")[1] \
                                is None:
                            raise CompileError(
                                f"property {target.attr!r} has no "
                                "deleter", node)
                    continue
                if not isinstance(target, ast.Subscript):
                    raise CompileError(
                        "unsupported del target", node)
                base = self.expr_type(target.value, scope)
                if isinstance(target.slice, ast.Slice):
                    for part in (target.slice.lower, target.slice.upper,
                                 target.slice.step):
                        if part is not None:
                            self.expr_type(part, scope)
                    if not is_list(base) and base not in (
                            "unknown", "bytearray"):
                        raise CompileError(
                            f"cannot del a slice of {base}", node)
                    continue
                idx = self.expr_type(target.slice, scope)
                if is_dict(base):
                    if idx not in (dict_key_type(base), "unknown") and \
                            not (dict_key_type(base) == "int"
                                 and idx == "bool"):
                        raise CompileError(
                            f"dict key must be {dict_key_type(base)}", node)
                elif is_list(base):
                    if idx not in ("int", "bool", "unknown"):
                        raise CompileError("list index must be int", node)
                elif base == "bytearray":
                    pass
                elif base == "bytes":
                    raise CompileError(
                        "'bytes' object does not support item deletion",
                        node)
                elif is_class(base):
                    if self.dunder(base, "__delitem__")[1] is None:
                        raise CompileError(
                            f"cannot del items of {base} (define "
                            "__delitem__ on the class)", node)
                    self.dunder_return(base, "__delitem__", [idx], node)
                elif base != "unknown":
                    raise CompileError(f"cannot del items of {base}", node)
        elif isinstance(node, ast.With):
            for item in node.items:
                t = self.expr_type(item.context_expr, scope)
                if item.optional_vars is not None:
                    if is_class(t):
                        _, enter = self.find_method(class_key(t), "__enter__")
                        enter_t = enter.return_type if enter else t
                    else:
                        enter_t = t
                    if isinstance(item.optional_vars, ast.Name):
                        self.set_type(self.var_table(scope, item.optional_vars.id),
                                      item.optional_vars.id, enter_t, node)
                    else:
                        raise CompileError(
                            "with target must be a single name", node)
            self.infer_stmts(node.body, scope)
        elif isinstance(node, ast.Try):
            self.infer_stmts(node.body, scope)
            for handler in node.handlers:
                if handler.type is not None:
                    names = handler.type.elts if isinstance(
                        handler.type, ast.Tuple) else [handler.type]
                    for name_node in names:
                        ok = isinstance(name_node, ast.Name) and (
                            name_node.id in EXCEPTIONS or
                            self.resolve_exception_name(
                                scope.module, name_node.id) or
                            scope.module.from_imports.get(name_node.id)
                            == ("re", "error"))
                        if isinstance(name_node, ast.Attribute) \
                                and name_node.attr == "error" \
                                and isinstance(name_node.value, ast.Name) \
                                and scope.module.imports.get(
                                    name_node.value.id) == "re":
                            ok = True
                        if not ok:
                            raise CompileError(
                                "except clause must name a builtin or "
                                "user-defined exception class", handler)
                if handler.name:
                    handler_t = "str"
                    if handler.type is not None and isinstance(
                            handler.type, ast.Name):
                        key = self.resolve_exception_name(
                            scope.module, handler.type.id)
                        if key:
                            handler_t = "class:" + key
                    self.set_type(self.var_table(scope, handler.name),
                                  handler.name, handler_t, handler)
                self.infer_stmts(handler.body, scope)
            self.infer_stmts(node.orelse, scope)
            self.infer_stmts(node.finalbody, scope)
        elif isinstance(node, ast.Raise):
            if node.exc is not None:
                exc = node.exc
                if isinstance(exc, ast.Call) and isinstance(exc.func, ast.Name) \
                        and exc.func.id in EXCEPTIONS:
                    for a in exc.args:
                        self.expr_type(a, scope)
                elif isinstance(exc, ast.Name) and exc.id in EXCEPTIONS:
                    pass
                elif isinstance(exc, ast.Call) and isinstance(
                        exc.func, ast.Name) and self.resolve_exception_name(
                        scope.module, exc.func.id):
                    self.expr_type(exc, scope)
                elif isinstance(exc, ast.Name) and \
                        self.resolve_exception_name(scope.module, exc.id):
                    pass
                else:
                    t = self.expr_type(exc, scope)
                    if not (is_class(t) and self.classes[
                            class_key(t)].is_exception):
                        raise CompileError(
                            "raise is only supported for builtin or "
                            "user-defined exception classes, e.g. "
                            "raise ValueError('msg')", node)
        elif isinstance(node, ast.Assert):
            self.expr_type(node.test, scope)
            if node.msg is not None:
                self.expr_type(node.msg, scope)
        elif isinstance(node, (ast.Break, ast.Continue, ast.Pass, ast.Global)):
            pass
        else:
            raise CompileError(
                f"unsupported construct: {type(node).__name__} statement", node)

    def iterable_target_types(self, it, scope, node):
        """Types bound by iterating `it`: [elem] or [a, b] for
        dict.items()/enumerate()/zip()."""
        if isinstance(it, ast.Call) and isinstance(it.func, ast.Attribute) \
                and it.func.attr in ("items", "keys", "values"):
            base = self.expr_type(it.func.value, scope)
            if it.args or it.keywords:
                raise CompileError(f"dict.{it.func.attr}() takes no arguments", it)
            if not is_dict(base) and base != "unknown":
                raise CompileError(f".{it.func.attr}() is only supported on dicts", it)
            value_t = dict_value_type(base) if is_dict(base) else "unknown"
            key_t = dict_key_type(base) if is_dict(base) else "str"
            if it.func.attr == "items":
                return [key_t, value_t]
            return [key_t if it.func.attr == "keys" else value_t]
        if isinstance(it, ast.Call) and isinstance(it.func, ast.Name) \
                and it.func.id == "enumerate":
            if it.keywords or not (1 <= len(it.args) <= 2):
                raise CompileError("enumerate() takes an iterable and optional start", it)
            if len(it.args) == 2:
                self.expr_type(it.args[1], scope)
            inner = self.iterable_target_types(it.args[0], scope, node)
            if len(inner) != 1:
                raise CompileError("enumerate() over pairs is not supported", it)
            return ["int", inner[0]]
        if isinstance(it, ast.Call) and isinstance(it.func, ast.Name) \
                and it.func.id == "zip":
            if it.keywords or len(it.args) != 2:
                raise CompileError("zip() takes exactly two iterables in pyaot", it)
            a = self.iterable_target_types(it.args[0], scope, node)
            b = self.iterable_target_types(it.args[1], scope, node)
            if len(a) != 1 or len(b) != 1:
                raise CompileError("zip() over pairs is not supported", it)
            return [a[0], b[0]]
        # range / plain iterable: reuse for_elem_type logic via a shim
        shim = ast.For(target=ast.Name(id="_", ctx=ast.Store()), iter=it,
                       body=[], orelse=[])
        return [self.for_elem_type(shim, scope)]

    def bind_iter_target(self, target, types, scope, node):
        if len(types) == 1:
            if isinstance(target, (ast.Tuple, ast.List)):
                # unpacking each element (element must be a tuple type)
                elem = types[0]
                if is_tuple(elem):
                    elems = tuple_elem_types(elem)
                    if len(elems) != len(target.elts):
                        raise CompileError("unpacking length mismatch in for target", node)
                    for elt, t in zip(target.elts, elems):
                        self.bind_iter_target(elt, [t], scope, node)
                    return
                raise CompileError(
                    "tuple for-loop target needs dict.items(), enumerate(), "
                    "zip(), or a list of tuples", node)
            if not isinstance(target, ast.Name):
                raise CompileError("for-loop target must be a name", node)
            self.set_type(self.var_table(scope, target.id), target.id, types[0], node)
            return
        if not isinstance(target, (ast.Tuple, ast.List)) \
                or len(target.elts) != len(types) \
                or not all(isinstance(e, ast.Name) for e in target.elts):
            raise CompileError(
                f"for-loop over pairs needs {len(types)} names", node)
        for elt, t in zip(target.elts, types):
            self.set_type(self.var_table(scope, elt.id), elt.id, t, node)

    def infer_generators(self, generators, scope, node):
        for gen in generators:
            if gen.is_async:
                raise CompileError("async comprehensions are not supported", node)
            types = self.iterable_target_types(gen.iter, scope, node)
            self.bind_iter_target(gen.target, types, scope, node)
            for cond in gen.ifs:
                self.expr_type(cond, scope)

    def infer_for(self, node, scope):
        types = self.iterable_target_types(node.iter, scope, node)
        self.bind_iter_target(node.target, types, scope, node)

    def infer_assign_typed(self, target, t, scope, node):
        if isinstance(target, ast.Name):
            self.set_type(self.var_table(scope, target.id), target.id, t, node)
        elif isinstance(target, ast.Attribute):
            self.infer_attribute_assign(target, t, scope, node)
        elif isinstance(target, ast.Subscript):
            self.infer_subscript_assign(target, t, scope, node)
        elif isinstance(target, (ast.Tuple, ast.List)):
            if is_tuple(t):
                elems = tuple_elem_types(t)
                if len(elems) != len(target.elts):
                    raise CompileError(
                        "nested unpacking length mismatch", node)
                for elt, elem_t in zip(target.elts, elems):
                    self.infer_assign_typed(elt, elem_t, scope, node)
                return
            if is_list(t):
                for elt in target.elts:
                    self.infer_assign_typed(elt, list_elem_type(t),
                                            scope, node)
                return
            raise CompileError(f"cannot unpack {t}", node)
        else:
            raise CompileError(
                f"unsupported assignment target: {type(target).__name__}", node)

    def infer_assign(self, targets, value, scope, node):
        if isinstance(value, ast.Lambda):
            return  # collected as a function at collect time
        if len(targets) == 1 and isinstance(targets[0], (ast.Tuple, ast.List)):
            # unpacking: a, b = expr (tuple literal, tuple value, or
            # homogeneous list of matching length is not known statically,
            # so list unpacking checks length at runtime in codegen)
            starred = [i for i, e in enumerate(targets[0].elts)
                       if isinstance(e, ast.Starred)]
            if len(starred) > 1:
                raise CompileError(
                    "multiple starred unpacking targets are not supported",
                    node)
            t = self.expr_type(value, scope)
            if starred:
                si = starred[0]
                before = targets[0].elts[:si]
                after = targets[0].elts[si + 1:]
                if is_tuple(t):
                    elems = tuple_elem_types(t)
                    if len(elems) < len(before) + len(after):
                        raise CompileError(
                            "unpacking assignment length mismatch", node)
                    mid = elems[len(before):len(elems) - len(after)
                                if after else len(elems)]
                    mid_t = "unknown"
                    for e in mid:
                        merged = self.promote_type(mid_t, e)
                        if merged is None:
                            raise CompileError(
                                "starred unpacking of a heterogeneous "
                                "tuple is not supported", node)
                        mid_t = merged
                    for target, elem_t in zip(before, elems):
                        self.infer_assign_typed(target, elem_t, scope, node)
                    self.infer_assign_typed(targets[0].elts[si].value,
                                            make_list(mid_t), scope, node)
                    for target, elem_t in zip(
                            after, elems[len(elems) - len(after):]):
                        self.infer_assign_typed(target, elem_t, scope, node)
                    return
                if is_list(t) or t == "str":
                    elem_t = list_elem_type(t) if is_list(t) else "str"
                    for target in before + after:
                        self.infer_assign_typed(target, elem_t, scope, node)
                    self.infer_assign_typed(targets[0].elts[si].value,
                                            make_list(elem_t), scope, node)
                    return
                if t == "unknown":
                    for target in before + after:
                        self.infer_assign_typed(target, "unknown", scope,
                                                node)
                    self.infer_assign_typed(targets[0].elts[si].value,
                                            make_list("unknown"), scope,
                                            node)
                    return
                raise CompileError(f"cannot unpack {t}", node)
            if is_tuple(t):
                elems = tuple_elem_types(t)
                if len(elems) != len(targets[0].elts):
                    raise CompileError("unpacking assignment length mismatch", node)
                for target, elem_t in zip(targets[0].elts, elems):
                    self.infer_assign_typed(target, elem_t, scope, node)
                return
            if is_list(t):
                for target in targets[0].elts:
                    self.infer_assign_typed(target, list_elem_type(t), scope, node)
                return
            if t == "unknown":
                for target in targets[0].elts:
                    self.infer_assign_typed(target, "unknown", scope, node)
                return
            raise CompileError(f"cannot unpack {t}", node)
        for target in targets:
            if isinstance(target, ast.Name):
                self._record_json_loads(
                    value, self.lookup_type(scope, target.id), scope)
            elif isinstance(target, ast.Attribute):
                try:
                    self._record_json_loads(
                        value, self.attribute_type(target, scope), scope)
                except CompileError:
                    pass
        t = self.expr_type(value, scope)
        for target in targets:
            if isinstance(target, ast.Name):
                if target.id in BUILTINS or target.id in scope.module.functions \
                        or target.id in scope.module.classes \
                        or target.id in scope.module.imports \
                        or target.id in scope.module.from_imports:
                    raise CompileError(f"assigning to {target.id!r} is not supported", node)
                self.set_type(self.var_table(scope, target.id), target.id, t, node)
            elif isinstance(target, ast.Subscript):
                self.check_subscript_target(target, scope)
                self.infer_subscript_assign(target, t, scope, node)
            elif isinstance(target, ast.Attribute):
                self.infer_attribute_assign(target, t, scope, node)
            elif isinstance(target, (ast.Tuple, ast.List)):
                raise CompileError("unsupported unpacking assignment", node)
            else:
                raise CompileError(
                    f"unsupported assignment target: {type(target).__name__}", node)

    def infer_subscript_assign(self, target, value_type, scope, node):
        base_node = target.value
        base = self.expr_type(base_node, scope)
        if base == "bytes":
            raise CompileError(
                "'bytes' object does not support item assignment "
                "(use bytearray)", node)
        if base == "bytearray":
            if isinstance(target.slice, ast.Slice):
                if not (is_bytes_like(value_type)
                        or value_type == "unknown"
                        or (is_list(value_type)
                            and list_elem_type(value_type)
                            in ("int", "bool", "unknown"))):
                    raise CompileError(
                        "bytearray slice assignment needs bytes, "
                        "bytearray, or list[int]", node)
            elif value_type not in ("int", "bool", "unknown"):
                raise CompileError(
                    "bytearray item assignment needs an int", node)
            return
        if is_class(base):
            if isinstance(target.slice, ast.Slice):
                raise CompileError(
                    "slice assignment on a class instance is not "
                    "supported in pyaot (no slice type)", node)
            if self.dunder(base, "__setitem__")[1] is None:
                raise CompileError(
                    f"cannot assign items on {base} (define __setitem__ "
                    "on the class)", node)
            idx_t = self.expr_type(target.slice, scope)
            self.dunder_return(base, "__setitem__", [idx_t, value_type],
                               node)
            return
        if isinstance(target.slice, ast.Slice):
            if is_list(base) and is_list(value_type):
                if isinstance(base_node, ast.Name):
                    self.set_type(self.var_table(scope, base_node.id),
                                  base_node.id, value_type, node)
            return
        if is_list(base):
            if isinstance(base_node, ast.Name):
                self.set_type(self.var_table(scope, base_node.id), base_node.id,
                              make_list(value_type), node)
            elif isinstance(base_node, ast.Attribute):
                self.infer_attribute_assign(base_node, make_list(value_type),
                                            scope, node)
            elif self.promote_type(list_elem_type(base), value_type) is None:
                raise CompileError(
                    f"list element type conflict: {list_elem_type(base)} vs {value_type}",
                    node)
            return
        if base == "unknown" and isinstance(base_node, ast.Attribute):
            return  # field type not known yet; defer to fixpoint
        if is_dict(base) or base == "unknown":
            key_t = dict_key_type(base) if is_dict(base) else "str"
            if isinstance(target.slice, ast.Slice):
                return
            kt = self.expr_type(target.slice, scope)
            if kt in DICT_KEY_TYPES or is_class(kt):
                self.check_hashable(kt, target.slice)
                key_t = kt
            if isinstance(base_node, ast.Name):
                self.set_type(self.var_table(scope, base_node.id),
                              base_node.id,
                              make_dict(value_type, key_t), node)
            elif isinstance(base_node, ast.Attribute):
                self.infer_attribute_assign(
                    base_node, make_dict(value_type, key_t), scope, node)
            return
        raise CompileError(f"cannot assign items on {base}", node)

    def infer_attribute_assign(self, target, value_type, scope, node):
        """self.x = v / obj.x = v / module.x = v / Class.x = v"""
        obj = target.value
        attr = target.attr
        if isinstance(obj, ast.Name):
            module = scope.module
            if obj.id in module.imports:
                mod_name = module.imports[obj.id]
                if mod_name in SHIM_MODULES:
                    raise CompileError(
                        f"cannot assign to {mod_name} attributes", node)
                dep = self.modules[mod_name]
                if attr not in dep.module_vars:
                    raise CompileError(
                        f"module {mod_name!r} has no variable {attr!r}", node)
                self.set_type(dep.module_vars, attr, value_type, node)
                return
            key = self.resolve_class_name(module, obj.id)
            if key:
                info = self.classes[key]
                owner = self.find_class_var(key, attr) or info
                if attr not in owner.class_vars:
                    owner.class_vars[attr] = "unknown"
                    self.changed = True
                self.set_type(owner.class_vars, attr, value_type, node,
                              what="class variable")
                return
        obj_type = self.expr_type(obj, scope)
        if obj_type in ("re_pattern", "re_match", "hash"):
            raise CompileError(
                f"cannot set attribute {attr!r} on {obj_type} "
                "(read-only)", node)
        if is_class(obj_type):
            info = self.classes[class_key(obj_type)]
            _d, getter = self.find_method(info.key, attr)
            if getter is not None and getter.is_property:
                _d2, setter = self.find_method(
                    info.key, f"__pyaot_setter_{attr}")
                if setter is None:
                    raise CompileError(
                        f"property {attr!r} has no setter "
                        f"(define @{attr}.setter)", node)
                if len(setter.all_params) != 2:
                    raise CompileError(
                        f"property setter {attr!r} must take "
                        "(self, value)", node)
                self.set_type(setter.param_types, setter.all_params[1],
                              value_type, node, what="parameter")
                return
            # Assigning defines/updates the instance field on the exact class
            # (inherited field: update the defining class).
            owner = info
            for cand in self.class_hierarchy(info.key):
                if attr in cand.fields:
                    owner = cand
                    break
            if attr not in owner.fields:
                owner.fields[attr] = "unknown"
                self.changed = True
            self.set_type(owner.fields, attr, value_type, node, what="field")
            return
        if obj_type == "unknown":
            return  # may resolve in a later fixpoint round
        raise CompileError(f"cannot set attribute {attr!r} on {obj_type}", node)

    def check_subscript_target(self, node, scope):
        """Validate d[k]/lst[i] target; return element type."""
        if isinstance(node.slice, ast.Slice):
            base = self.expr_type(node.value, scope)
            for part in (node.slice.lower, node.slice.upper,
                         node.slice.step):
                if part is not None:
                    self.expr_type(part, scope)
            if is_list(base) or base == "bytearray":
                return base
            if base == "unknown":
                return "unknown"
            raise CompileError(
                f"slice assignment is only supported on lists and "
                f"bytearray, not {base}", node)
        base = self.expr_type(node.value, scope)
        idx = self.expr_type(node.slice, scope)
        if is_class(base):
            if self.dunder(base, "__getitem__")[1] is not None:
                return self.dunder_return(base, "__getitem__", [idx], node)
            return "unknown"
        if is_list(base):
            if idx not in ("int", "bool", "unknown"):
                raise CompileError("list index must be int", node)
            return list_elem_type(base)
        if is_dict(base):
            if idx not in (dict_key_type(base), "unknown") and not (
                    dict_key_type(base) == "int" and idx == "bool"):
                raise CompileError(
                    f"dict key must be {dict_key_type(base)}, not {idx}",
                    node)
            return dict_value_type(base)
        if is_bytes_like(base):
            return "int"
        if base == "unknown":
            return "unknown"
        raise CompileError(f"only list/dict item assignment is supported, not {base}", node)

    def for_elem_type(self, node, scope):
        it = node.iter
        if isinstance(it, ast.Call) and isinstance(it.func, ast.Name) \
                and it.func.id == "range":
            if it.keywords or not (1 <= len(it.args) <= 3):
                raise CompileError("range() takes 1 to 3 positional arguments", it)
            for a in it.args:
                t = self.expr_type(a, scope)
                if t not in ("int", "bool", "unknown"):
                    raise CompileError("range() arguments must be int", a)
            return "int"
        t = self.expr_type(it, scope)
        if t.startswith("iterator:"):
            return t[len("iterator:"):]
        if is_class(t):
            if self.dunder(t, "__iter__")[1] is not None:
                iter_t = self.dunder_return(t, "__iter__", [], node)
                if is_list(iter_t):
                    return list_elem_type(iter_t)
                if iter_t.startswith("iterator:"):
                    return iter_t[len("iterator:"):]
                if is_class(iter_t) and \
                        self.dunder(iter_t, "__next__")[1] is not None:
                    return self.dunder_return(iter_t, "__next__", [], node)
                if iter_t == "unknown":
                    return "unknown"
                raise CompileError(
                    "__iter__ must return a list or an iterator object "
                    f"with __next__ in pyaot, not {iter_t}", node)
            if self.dunder(t, "__getitem__")[1] is not None:
                return self.dunder_return(t, "__getitem__", ["int"], node)
            raise CompileError(
                f"cannot iterate over {t} (define __iter__ on the class)",
                node)
        if is_list(t):
            return list_elem_type(t)
        if is_bytes_like(t):
            return "int"
        if t == "str":
            return "str"
        if is_dict(t):
            return dict_key_type(t)  # iterating a dict yields keys
        if is_set(t):
            return set_elem_type(t)
        if is_tuple(t):
            elems = tuple_elem_types(t)
            result = "unknown"
            for e in elems:
                merged = self.promote_type(result, e)
                if merged is None:
                    raise CompileError(
                        "iterating a heterogeneous tuple is not supported; "
                        "index it instead", node)
                result = merged
            return result
        if t == "unknown":
            return "unknown"
        raise CompileError(
            f"cannot iterate over {t}; use range(), a list, a string, a dict, "
            "a set, a tuple, or a class with __iter__", node)


    # ---------- operator/protocol dunders ----------
    def check_hashable(self, t, node, what="dict key"):
        """Class instances are identity-hashable unless __eq__ is
        defined without __hash__ (unhashable, as in CPython) or both
        are custom (needs generated hash/eq callbacks: unsupported)."""
        if is_class(t):
            has_eq = self.dunder(t, "__eq__")[1] is not None
            has_hash = self.dunder(t, "__hash__")[1] is not None
            if has_eq and not has_hash:
                raise CompileError(
                    f"unhashable type: {t} defines __eq__ without "
                    "__hash__", node)
            if has_eq and has_hash:
                raise CompileError(
                    f"{what} of type {t} with custom __eq__/__hash__ is "
                    "not supported in pyaot (identity keys only); "
                    "use a scalar key", node)
        elif t == "bytearray":
            raise CompileError("unhashable type: 'bytearray'", node)
        elif is_list(t) or is_dict(t) or is_set(t):
            raise CompileError(f"unhashable type: {t}", node)

    def dunder(self, t, name):
        """(defining ClassInfo, Function) for dunder on class type t."""
        if not is_class(t):
            return None, None
        return self.find_method(class_key(t), name)

    def dunder_for(self, t, name, arg_t):
        """Dunder overload resolution by argument class: a class may
        define e.g. __sub_datetime alongside __sub__ (used by the
        datetime shim, where date-timedelta and date-date return
        different types). Returns (defining, method, actual_name)."""
        if is_class(t) and is_class(arg_t):
            arg_name = self.classes[class_key(arg_t)].name
            overload = f"{name.rstrip('_')}_{arg_name}"
            defining, method = self.find_method(class_key(t), overload)
            if method is not None:
                return defining, method, overload
        defining, method = self.dunder(t, name)
        return defining, method, name

    def infer_dunder_args(self, method, arg_types, node):
        params = method.all_params[1:]
        annotated = {a.arg for a in method.node.args.args
                     if a.annotation is not None}
        for param, arg_t in zip(params, arg_types):
            if param in annotated:
                existing = method.param_types.get(param)
                if existing and "unknown" not in existing \
                        and arg_t != existing:
                    continue  # concrete annotation pins the type
            if param == method.vararg:
                arg_t = make_list(arg_t)
            self.set_type(method.param_types, param, arg_t, node,
                          what="parameter")

    def dunder_applicable(self, method, arg_t, pos=0):
        """Can this dunder be called with an argument of type arg_t?
        A dunder whose parameter type is already known (annotation or
        earlier inference) and incompatible is not applicable, so
        e.g. Vec.__eq__(other: Vec) is skipped for vec == 5, matching
        the usual isinstance-guard outcome (False)."""
        params = method.all_params[1:]
        if pos >= len(params):
            return True
        param_t = method.param_types.get(params[pos], "unknown")
        if param_t == "unknown" or arg_t == "unknown":
            return True
        if is_class(param_t) and is_class(arg_t):
            return self.is_subclass(class_key(arg_t), class_key(param_t))
        if arg_t == "none" and is_class(param_t):
            return True
        return self.promote_type(arg_t, param_t) is not None

    def dunder_return(self, t, name, arg_types, node):
        _defining, method, _actual = self.dunder_for(
            t, name, arg_types[0] if arg_types else "unknown")
        if method is None:
            return None
        self.infer_dunder_args(method, arg_types, node)
        return method.return_type

    def binop_dunder_type(self, lt, op, rt, node):
        """Result type via __add__/__radd__ etc., or None."""
        names = BINOP_DUNDERS.get(type(op))
        if names is None:
            return None
        fwd, refl, _inplace = names
        results = []
        if is_class(lt) and self.dunder_for(lt, fwd, rt)[1] is not None \
                and self.dunder_applicable(
                    self.dunder_for(lt, fwd, rt)[1], rt):
            results.append(self.dunder_return(lt, fwd, [rt], node))
        if is_class(rt) and self.dunder_for(rt, refl, lt)[1] is not None \
                and self.dunder_applicable(
                    self.dunder_for(rt, refl, lt)[1], lt):
            results.append(self.dunder_return(rt, refl, [lt], node))
        if not results:
            return None
        result = results[0]
        for other in results[1:]:
            merged = self.promote_type(result, other)
            if merged is not None:
                result = merged
        return result

    def aug_type(self, lt, op, rt, node):
        names = BINOP_DUNDERS.get(type(op))
        if names is not None and is_class(lt) \
                and self.dunder(lt, names[2])[1] is not None \
                and self.dunder_applicable(
                    self.dunder(lt, names[2])[1], rt):
            return self.dunder_return(lt, names[2], [rt], node)
        return self.binop_type(lt, op, rt, node)

    def binop_type(self, lt, op, rt, node):
        if is_class(lt) or is_class(rt):
            result = self.binop_dunder_type(lt, op, rt, node)
            if result is not None:
                return result
            if is_class(lt):
                names = BINOP_DUNDERS.get(type(op), ("?",))
                raise CompileError(
                    f"unsupported operation {type(op).__name__} on {lt} "
                    f"and {rt} (define {names[0]} on the class)", node)
            # builtin left operand: fall through; its handler errors
            # if the operation is not supported for it either
        if lt == "str" and isinstance(op, ast.Mod):
            return "str"
        if isinstance(op, ast.BitOr) and (is_dict(lt) or is_dict(rt)):
            if lt == "unknown" or rt == "unknown":
                return lt if is_dict(lt) else rt
            merged = self.promote_type(lt, rt)
            if merged is None or not is_dict(merged):
                raise CompileError(f"cannot merge {lt} with {rt} using |", node)
            return merged
        if is_set(lt) or is_set(rt):
            if is_set(lt) and is_set(rt) and isinstance(
                    op, (ast.BitOr, ast.BitAnd, ast.Sub, ast.BitXor)):
                merged = self.promote_type(lt, rt)
                if merged is not None:
                    return merged
            raise CompileError(
                f"unsupported operation {type(op).__name__} on {lt} and {rt} "
                "(set | & - ^ set)", node)
        if is_tuple(lt) or is_tuple(rt):
            if isinstance(op, ast.Add) and is_tuple(lt) and is_tuple(rt):
                return make_tuple(tuple_elem_types(lt) + tuple_elem_types(rt))
            if isinstance(op, ast.Mult) and is_tuple(lt) and rt in ("int", "bool"):
                raise CompileError(
                    "tuple repetition is not supported (length is static)", node)
            raise CompileError(
                f"unsupported operation {type(op).__name__} on {lt} and {rt}", node)
        if lt == "unknown" or rt == "unknown":
            return "unknown"
        if is_bytes_like(lt) or is_bytes_like(rt):
            if isinstance(op, ast.Add) and is_bytes_like(lt) \
                    and is_bytes_like(rt):
                return lt
            if isinstance(op, ast.Mult) and (
                    (is_bytes_like(lt) and rt in ("int", "bool"))
                    or (is_bytes_like(rt) and lt in ("int", "bool"))):
                return lt if is_bytes_like(lt) else rt
            if isinstance(op, ast.Mod) and is_bytes_like(lt):
                raise CompileError(
                    "bytes %-formatting is not supported in pyaot; "
                    "use an f-string and .encode()", node)
            raise CompileError(
                f"unsupported operation {type(op).__name__} on {lt} "
                f"and {rt} (bytes + bytes, bytes * int)", node)
        if lt == "str" or rt == "str":
            if isinstance(op, ast.Mod) and lt == "str":
                return "str"
            if isinstance(op, ast.Add) and lt == rt == "str":
                return "str"
            if isinstance(op, ast.Mult) and {lt, rt} <= {"str", "int", "bool"}:
                return "str"
            raise CompileError(
                f"unsupported operation {type(op).__name__} on {lt} and {rt}", node)
        if is_list(lt) or is_list(rt):
            if isinstance(op, ast.Add) and is_list(lt) and is_list(rt):
                merged = self.promote_type(lt, rt)
                if merged is not None:
                    return merged
            if isinstance(op, ast.Mult) and ((is_list(lt) and rt in ("int", "bool"))
                                              or (is_list(rt) and lt in ("int", "bool"))):
                return lt if is_list(lt) else rt
            raise CompileError(
                f"unsupported operation {type(op).__name__} on {lt} and {rt} "
                "(only list + list and list * int)", node)
        if lt in NUMERIC and rt in NUMERIC:
            if isinstance(op, ast.Div):
                return "float"
            if isinstance(op, ast.Pow):
                return "int" if lt in ("int", "bool") and rt in ("int", "bool") else "float"
            if isinstance(op, (ast.Add, ast.Sub, ast.Mult, ast.FloorDiv, ast.Mod)):
                return promote(lt, rt)
            if isinstance(op, (ast.BitAnd, ast.BitOr, ast.BitXor,
                               ast.LShift, ast.RShift)):
                if lt == "float" or rt == "float":
                    raise CompileError("bitwise operators need int operands", node)
                return "int"
            raise CompileError(
                f"unsupported operator {type(op).__name__} "
                "(supported: + - * / // % ** & | ^ << >> and dict | dict)", node)
        raise CompileError(f"unsupported operands {lt} and {rt}", node)

    def attribute_type(self, node, scope):
        obj, attr = node.value, node.attr
        if self.is_super_call(obj):
            after, start, _sn, _ca, _d, method = \
                self.super_method(scope, obj, attr)
            if method is not None and method.is_property:
                return method.return_type
            owner = self.find_class_var_after(after, start, attr)
            if owner is not None:
                return owner.class_vars[attr]
            fields = self.all_fields(start)
            if attr in fields:
                return fields[attr]
            raise CompileError(
                f"'super' object has no attribute {attr!r}", node)
        shim = shim_attr_chain(node, scope.module)
        if shim is not None and shim[0] != "math":
            mod, name = shim
            if (mod, name) == ("os", "environ"):
                return "environ"
            if name in SHIM_CONSTS.get(mod, {}):
                return SHIM_CONSTS[mod][name][0]
            if name in SHIM_SUBMODULES.get(mod, {}):
                raise CompileError(
                    f"module {mod}.{name} used as a value is not supported "
                    f"(call {mod}.{name}.<function>(...) directly)", node)
            if name in SHIM_FUNCS.get(mod, set()):
                raise CompileError(
                    f"function {mod}.{name} used as a value is not "
                    "supported", node)
            raise CompileError(
                f"{mod}.{name} is not in the pyaot {mod} shim", node)
        chain = resolve_module_attr(node, scope.module, self.modules)
        if chain is not None:
            mod_name, attr = chain
            dep = self.modules[mod_name]
            if attr in dep.module_vars:
                return dep.module_vars[attr]
            if attr in dep.classes:
                raise CompileError(
                    f"class {mod_name}.{attr} used as a value is not supported", node)
            if attr in dep.functions:
                raise CompileError(
                    f"function {mod_name}.{attr} used as a value is not supported", node)
            raise CompileError(f"module {mod_name!r} has no attribute {attr!r}", node)
        if isinstance(obj, ast.Name):
            module = scope.module
            if obj.id in module.imports:
                mod_name = module.imports[obj.id]
                if mod_name == "math":
                    if attr in MATH_CONSTS:
                        return "float"
                    raise CompileError(
                        f"math.{attr} is not a supported constant "
                        f"({', '.join(sorted(MATH_CONSTS))})", node)
                dep = self.modules[mod_name]
                if attr in dep.module_vars:
                    return dep.module_vars[attr]
                if attr in dep.classes:
                    raise CompileError(
                        f"class {mod_name}.{attr} used as a value is not supported", node)
                if attr in dep.functions:
                    raise CompileError(
                        f"function {mod_name}.{attr} used as a value is not supported", node)
                raise CompileError(f"module {mod_name!r} has no attribute {attr!r}", node)
            key = self.resolve_class_name(module, obj.id)
            if key:
                owner = self.find_class_var(key, attr)
                if owner is not None:
                    return owner.class_vars[attr]
                raise CompileError(
                    f"class {obj.id!r} has no class variable {attr!r}", node)
        obj_type = self.expr_type(obj, scope)
        if obj_type == "re_pattern":
            types = {"pattern": "str", "flags": "int", "groups": "int",
                     "groupindex": make_dict("int")}
            if attr in types:
                return types[attr]
            raise CompileError(
                f"pattern has no attribute {attr!r} in pyaot "
                "(pattern, flags, groups, groupindex)", node)
        if obj_type == "re_match":
            types = {"re": "re_pattern", "string": "str", "pos": "int",
                     "endpos": "int", "lastindex": "int",
                     "lastgroup": "str"}
            if attr in types:
                return types[attr]
            raise CompileError(
                f"match has no attribute {attr!r} in pyaot (re, string, "
                "pos, endpos, lastindex, lastgroup)", node)
        if obj_type == "hash":
            types = {"name": "str", "digest_size": "int",
                     "block_size": "int"}
            if attr in types:
                return types[attr]
            raise CompileError(
                f"hash has no attribute {attr!r} in pyaot (name, "
                "digest_size, block_size)", node)
        if obj_type == "typeobj":
            if attr == "__name__":
                return "str"
            if isinstance(obj, ast.Name):
                cls_key = self.cls_owner_key(scope, obj.id)
                if cls_key:
                    owner = self.find_class_var(cls_key, attr)
                    if owner is not None:
                        return owner.class_vars[attr]
            raise CompileError(
                f"type object has no attribute {attr!r} in pyaot "
                "(__name__ only)", node)
        if is_class(obj_type):
            key = class_key(obj_type)
            _, method = self.find_method(key, attr)
            if method is not None and method.is_property:
                return method.return_type
            fields = self.all_fields(key)
            if attr in fields:
                return fields[attr]
            sub_t = self.field_type(key, attr)
            if sub_t is not None:
                return sub_t
            owner = self.find_class_var(key, attr)
            if owner is not None:
                return owner.class_vars[attr]
            _, method = self.find_method(key, attr)
            if method is not None:
                raise CompileError(
                    f"method {attr!r} used as a value is not supported", node)
            _, getattr_method = self.find_method(key, "__getattr__")
            if getattr_method is not None:
                return getattr_method.return_type
            return "unknown"  # field may be discovered in a later round
        if obj_type == "unknown":
            return "unknown"
        raise CompileError(f"{obj_type} has no attribute {attr!r} in pyaot", node)

    def expr_type(self, node, scope):
        if isinstance(node, ast.Constant):
            v = node.value
            if isinstance(v, bool):
                return "bool"
            if isinstance(v, int):
                if not (-(2**63) <= v < 2**63):
                    raise CompileError("int literal out of 64-bit range", node)
                return "int"
            if isinstance(v, float):
                return "float"
            if isinstance(v, str):
                return "str"
            if isinstance(v, bytes):
                return "bytes"
            if v is None:
                return "none"
            raise CompileError(f"unsupported literal: {type(v).__name__}", node)
        if isinstance(node, ast.Name):
            module = scope.module
            if node.id in ("__name__", "__file__") and \
                    node.id not in module.module_vars and \
                    not (scope.function is not None and (
                        node.id in scope.function.all_params
                        or node.id in scope.function.locals)):
                return "str"
            if node.id == "NotImplemented" and not (
                    scope.function is not None and (
                        node.id in scope.function.all_params
                        or node.id in scope.function.locals)) \
                    and node.id not in module.module_vars:
                return "notimpl"
            shadowed = scope.function is not None and (
                node.id in scope.function.all_params
                or node.id in scope.function.locals)
            if not shadowed and node.id in module.functions:
                raise CompileError(
                    f"function {node.id!r} used as a value is not supported", node)
            if not shadowed and (node.id in module.classes
                                 or self.resolve_class_name(module, node.id)):
                raise CompileError(
                    f"class {node.id!r} used as a value is not supported", node)
            if not shadowed and node.id in module.imports:
                raise CompileError(
                    f"module {node.id!r} used as a value is not supported", node)
            if not shadowed and node.id in module.from_imports:
                target, orig = module.from_imports[node.id]
                if target == "math" or (target, orig) == ("os", "environ") \
                        or orig in SHIM_CONSTS.get(target, {}):
                    pass
                elif target in SHIM_MODULES:
                    raise CompileError(
                        f"imported {node.id!r} used as a value is not supported", node)
                elif orig not in self.modules[target].module_vars:
                    raise CompileError(
                        f"imported {node.id!r} used as a value is not supported", node)
            if not shadowed and node.id in (
                    "int", "float", "str", "bool", "list", "dict",
                    "set", "tuple", "bytes", "bytearray", "object"):
                return "typeobj"
            if not shadowed and node.id in BUILTINS:
                raise CompileError(f"builtin {node.id!r} used as a value is not supported", node)
            return self.lookup_type(scope, node.id)
        if isinstance(node, ast.Attribute):
            return self.attribute_type(node, scope)
        if isinstance(node, ast.BinOp):
            lt = self.expr_type(node.left, scope)
            if lt == "str" and isinstance(node.op, ast.Mod) \
                    and isinstance(node.right, ast.Call) \
                    and isinstance(node.right.func, ast.Name) \
                    and node.right.func.id == "tuple" \
                    and len(node.right.args) == 1:
                # msg % tuple(args): spread homogeneous varargs list
                self.expr_type(node.right.args[0], scope)
                return "str"
            rt = self.expr_type(node.right, scope)
            return self.binop_type(lt, node.op, rt, node)
        if isinstance(node, ast.BoolOp):
            types = [self.expr_type(v, scope) for v in node.values]
            result = types[0]
            for t in types[1:]:
                merged = self.promote_type(result, t)
                if merged is None:
                    raise CompileError(
                        f"and/or operands have incompatible types {result} and {t}", node)
                result = merged
            return result
        if isinstance(node, ast.UnaryOp):
            t = self.expr_type(node.operand, scope)
            if isinstance(node.op, ast.Not):
                return "bool"
            if is_class(t):
                dunder_name = {ast.USub: "__neg__", ast.UAdd: "__pos__",
                               ast.Invert: "__invert__"}.get(type(node.op))
                if dunder_name and self.dunder(t, dunder_name)[1] is not None:
                    return self.dunder_return(t, dunder_name, [], node)
                raise CompileError(
                    f"unary {type(node.op).__name__} on {t} is not supported "
                    f"(define {dunder_name} on the class)", node)
            if isinstance(node.op, ast.Invert):
                if t in ("int", "bool", "unknown"):
                    return "int"
                raise CompileError(f"~ on {t} is not supported", node)
            if isinstance(node.op, (ast.USub, ast.UAdd)):
                if t in NUMERIC:
                    return "int" if t == "bool" else t
                if t == "unknown":
                    return "unknown"
                raise CompileError(f"unary +/- on {t} is not supported", node)
            raise CompileError(f"unsupported unary operator {type(node.op).__name__}", node)
        if isinstance(node, ast.Compare):
            types = [self.expr_type(node.left, scope)] + \
                    [self.expr_type(c, scope) for c in node.comparators]
            for op, lt, rt in zip(node.ops, types, types[1:]):
                if isinstance(op, (ast.In, ast.NotIn)):
                    if rt not in ("str", "unknown", "environ") and not is_dict(rt) \
                            and not is_list(rt) and not is_set(rt) and not is_tuple(rt) \
                            and not is_bytes_like(rt) \
                            and not (is_class(rt) and any(
                                self.dunder(rt, d)[1] is not None
                                for d in ("__contains__", "__iter__",
                                          "__getitem__"))):
                        raise CompileError(
                            "in operator needs a list, string, dict, set, tuple, "
                            "or class with __contains__ on the right", node)
                    if is_class(rt) and self.dunder(rt, "__contains__")[1] is not None \
                            and self.dunder_applicable(
                                self.dunder(rt, "__contains__")[1], lt):
                        self.dunder_return(rt, "__contains__", [lt], node)
                    if is_dict(rt) and lt not in (
                            dict_key_type(rt), "unknown") and not (
                            dict_key_type(rt) == "int" and lt == "bool"):
                        raise CompileError(
                            f"dict membership test needs a "
                            f"{dict_key_type(rt)} key", node)
                    if rt == "environ" and lt not in ("str", "unknown"):
                        raise CompileError(
                            "environ membership test needs a str key", node)
                elif isinstance(op, (ast.Eq, ast.NotEq, ast.Is, ast.IsNot)):
                    if isinstance(op, (ast.Is, ast.IsNot)) \
                            and "none" not in (lt, rt) and "unknown" not in (lt, rt):
                        raise CompileError(
                            "is/is not is only supported for None checks", node)
                    if isinstance(op, (ast.Is, ast.IsNot)) \
                            and lt != "unknown" and rt != "unknown" \
                            and self.promote_type(lt, rt) is None:
                        raise CompileError(f"cannot compare {lt} with {rt}", node)
                    # ==/!= between incompatible types is False/True,
                    # as in CPython (also needed for match value patterns)
                    if is_class(lt) and self.dunder(lt, "__eq__")[1] is not None \
                            and self.dunder_applicable(
                                self.dunder(lt, "__eq__")[1], rt):
                        self.dunder_return(lt, "__eq__", [rt], node)
                    if is_class(rt) and self.dunder(rt, "__eq__")[1] is not None \
                            and self.dunder_applicable(
                                self.dunder(rt, "__eq__")[1], lt):
                        self.dunder_return(rt, "__eq__", [lt], node)
                    if isinstance(op, ast.NotEq) and is_class(lt) \
                            and self.dunder(lt, "__ne__")[1] is not None \
                            and self.dunder_applicable(
                                self.dunder(lt, "__ne__")[1], rt):
                        self.dunder_return(lt, "__ne__", [rt], node)
                elif isinstance(op, (ast.Lt, ast.LtE, ast.Gt, ast.GtE)):
                    if is_set(lt) and is_set(rt):
                        continue  # subset/superset comparisons
                    fwd, refl = COMPARE_DUNDERS[type(op)]
                    if is_class(lt) and self.dunder(lt, fwd)[1] is not None \
                            and self.dunder_applicable(
                                self.dunder(lt, fwd)[1], rt):
                        self.dunder_return(lt, fwd, [rt], node)
                        continue
                    if is_class(rt) and self.dunder(rt, refl)[1] is not None \
                            and self.dunder_applicable(
                                self.dunder(rt, refl)[1], lt):
                        self.dunder_return(rt, refl, [lt], node)
                        continue
                    if is_bytes_like(lt) and is_bytes_like(rt):
                        continue
                    if is_dict(lt) or is_dict(rt) or is_class(lt) or is_class(rt) \
                            or is_list(lt) or is_tuple(lt):
                        raise CompileError(
                            f"ordering comparison on {lt} and {rt} is not supported "
                            f"(define {fwd} on the class)", node)
                    if lt != "unknown" and rt != "unknown" and promote(lt, rt) is None:
                        raise CompileError(f"cannot compare {lt} with {rt}", node)
                else:
                    raise CompileError(
                        f"unsupported comparison {type(op).__name__}", node)
            return "bool"
        if isinstance(node, ast.IfExp):
            self.expr_type(node.test, scope)
            bt = self.expr_type(node.body, scope)
            ot = self.expr_type(node.orelse, scope)
            merged = self.promote_type(bt, ot)
            if merged is None:
                raise CompileError(f"conditional expression branches: {bt} vs {ot}", node)
            return merged
        if isinstance(node, ast.Call):
            return self.call_type(node, scope)
        if isinstance(node, ast.NamedExpr):
            t = self.expr_type(node.value, scope)
            if not isinstance(node.target, ast.Name):
                raise CompileError("walrus target must be a name", node)
            self.set_type(self.var_table(scope, node.target.id),
                          node.target.id, t, node)
            return t
        if isinstance(node, ast.List):
            elem_type = "unknown"
            for elt in node.elts:
                if isinstance(elt, ast.Starred):
                    t = self.expr_type(elt.value, scope)
                    t = list_elem_type(t) if is_list(t) else \
                        "str" if t == "str" else \
                        dict_key_type(t) if is_dict(t) else \
                        set_elem_type(t) if is_set(t) else t
                else:
                    t = self.expr_type(elt, scope)
                if t == "void":
                    raise CompileError("list element cannot be a void call/None result", elt)
                merged = self.promote_type(elem_type, t)
                if merged is None:
                    raise CompileError(
                        f"list elements must have one type, found {elem_type} and {t}", elt)
                elem_type = merged
            return make_list(elem_type)
        if isinstance(node, ast.Set):
            elem_type = "unknown"
            for elt in node.elts:
                if isinstance(elt, ast.Starred):
                    t = self.expr_type(elt.value, scope)
                    t = list_elem_type(t) if is_list(t) else \
                        "str" if t == "str" else \
                        set_elem_type(t) if is_set(t) else t
                else:
                    t = self.expr_type(elt, scope)
                merged = self.promote_type(elem_type, t)
                if merged is None:
                    raise CompileError(
                        f"set elements must have one type, found {elem_type} and {t}",
                        elt)
                elem_type = merged
            if is_list(elem_type) or is_dict(elem_type) \
                    or is_tuple(elem_type) or is_set(elem_type):
                raise CompileError(
                    f"set elements of type {elem_type} are not supported "
                    "(int/float/bool/str or identity-hashable instances)",
                    node)
            self.check_hashable(elem_type, node, what="set element")
            return make_set(elem_type)
        if isinstance(node, ast.Tuple):
            elem_types = []
            for elt in node.elts:
                if isinstance(elt, ast.Starred):
                    t = self.expr_type(elt.value, scope)
                    if is_tuple(t):
                        elem_types.extend(tuple_elem_types(t))
                        continue
                    if is_list(t):
                        raise CompileError(
                            "tuple unpacking (*list,) needs a tuple value "
                            "in pyaot (length is static)", elt)
                    raise CompileError(
                        f"cannot unpack {t} in tuple literal", elt)
                t = self.expr_type(elt, scope)
                if t == "void":
                    raise CompileError("tuple element cannot be a void call", elt)
                elem_types.append(t)
            return make_tuple(elem_types)
        if isinstance(node, ast.Dict):
            value_type = "unknown"
            key_type = "unknown"
            for k_node, v_node in zip(node.keys, node.values):
                if k_node is None:
                    t = self.expr_type(v_node, scope)
                    if not is_dict(t) and t != "unknown":
                        raise CompileError(
                            "dict unpacking {**d} needs a dict", v_node)
                    if is_dict(t):
                        merged = promote(value_type, dict_value_type(t))
                        if merged is None:
                            raise CompileError(
                                "dict values must have one type", v_node)
                        value_type = merged
                        km = promote(key_type, dict_key_type(t))
                        if km is None:
                            raise CompileError(
                                "dict keys must have one type", v_node)
                        key_type = km
                    continue
                kt = self.expr_type(k_node, scope)
                if kt not in DICT_KEY_TYPES and kt != "unknown" \
                        and not is_class(kt) and kt != "bytes":
                    raise CompileError(
                        f"dict keys must be int, float, bool, str, or a "
                        f"class instance, not {kt}", k_node)
                self.check_hashable(kt, k_node)
                km = promote(key_type, kt)
                if km is None:
                    raise CompileError(
                        f"dict keys must have one type, found "
                        f"{key_type} and {kt}", k_node)
                key_type = km
                vt = self.expr_type(v_node, scope)
                if vt == "void":
                    raise CompileError(
                        "dict value cannot be a void call", v_node)
                merged = self.promote_type(value_type, vt)
                if merged is None:
                    raise CompileError(
                        f"dict values must have one type, found {value_type} and {vt}",
                        v_node)
                value_type = merged
            return make_dict(value_type,
                             key_type if key_type != "unknown" else "str")
        if isinstance(node, ast.Subscript):
            if isinstance(node.slice, ast.Slice):
                base = self.expr_type(node.value, scope)
                for part in (node.slice.lower, node.slice.upper, node.slice.step):
                    if part is not None:
                        pt = self.expr_type(part, scope)
                        if pt not in ("int", "bool", "unknown"):
                            raise CompileError("slice bounds must be int", part)
                if is_class(base):
                    raise CompileError(
                        "slice subscript on a class instance is not "
                        "supported in pyaot (no slice type to pass to "
                        "__getitem__)", node)
                if is_list(base) or base == "str" or is_bytes_like(base):
                    return base
                if is_tuple(base):
                    elems = tuple_elem_types(base)
                    result = "unknown"
                    for e in elems:
                        merged = self.promote_type(result, e)
                        if merged is None:
                            raise CompileError(
                                "slicing a heterogeneous tuple is not supported", node)
                        result = merged
                    return make_list(result)
                if base == "unknown":
                    return "unknown"
                raise CompileError(f"cannot slice {base}", node)
            base = self.expr_type(node.value, scope)
            idx = self.expr_type(node.slice, scope)
            if base == "environ":
                if idx not in ("str", "unknown"):
                    raise CompileError("os.environ key must be str", node)
                return "str"
            if is_list(base):
                if idx not in ("int", "bool", "unknown"):
                    raise CompileError("list index must be int", node)
                return list_elem_type(base)
            if base == "str":
                if idx not in ("int", "bool", "unknown"):
                    raise CompileError("string index must be int", node)
                return "str"
            if is_bytes_like(base):
                if idx not in ("int", "bool", "unknown"):
                    raise CompileError("bytes index must be int", node)
                return "int"
            if is_dict(base):
                if idx not in (dict_key_type(base), "unknown") and not (
                        dict_key_type(base) == "int" and idx == "bool"):
                    raise CompileError(
                        f"dict key must be {dict_key_type(base)}, "
                        f"not {idx}", node)
                return dict_value_type(base)
            if is_tuple(base):
                elems = tuple_elem_types(base)
                if isinstance(node.slice, ast.Constant) \
                        and isinstance(node.slice.value, int) \
                        and not isinstance(node.slice.value, bool):
                    i = node.slice.value
                    if i < 0:
                        i += len(elems)
                    if not (0 <= i < len(elems)):
                        raise CompileError("tuple index out of range", node)
                    return elems[i]
                result = "unknown"
                for e in elems:
                    merged = self.promote_type(result, e)
                    if merged is None:
                        raise CompileError(
                            "indexing a heterogeneous tuple needs a constant index",
                            node)
                    result = merged
                if idx not in ("int", "bool", "unknown"):
                    raise CompileError("tuple index must be int", node)
                return result
            if base == "re_match":
                if idx not in ("int", "bool", "str", "unknown"):
                    raise CompileError(
                        "match index must be int or str", node)
                return "str"
            if is_set(base):
                raise CompileError("sets are not subscriptable", node)
            if is_class(base):
                if self.dunder(base, "__getitem__")[1] is not None:
                    return self.dunder_return(base, "__getitem__", [idx], node)
                raise CompileError(
                    f"cannot index {base} (define __getitem__ on the class)",
                    node)
            if base == "unknown":
                return "unknown"
            raise CompileError(f"cannot index {base}", node)
        if isinstance(node, (ast.ListComp, ast.SetComp)):
            self.infer_generators(node.generators, scope, node)
            elem_t = self.expr_type(node.elt, scope)
            if isinstance(node, ast.SetComp):
                self.check_hashable(elem_t, node.elt, what="set element")
                return make_set(elem_t)
            return make_list(elem_t)
        if isinstance(node, ast.DictComp):
            self.infer_generators(node.generators, scope, node)
            kt = self.expr_type(node.key, scope)
            if kt not in DICT_KEY_TYPES and kt != "unknown" \
                    and not is_class(kt) and kt != "bytes":
                raise CompileError(
                    "dict comprehension keys must be int, float, bool, "
                    "str, or a class instance", node.key)
            self.check_hashable(kt, node.key)
            vt = self.expr_type(node.value, scope)
            return make_dict(vt, kt if kt != "unknown" else "str")
        if isinstance(node, ast.Await):
            return self.expr_type(node.value, scope)
        if isinstance(node, ast.Yield):
            if scope.function is None or not scope.function.is_generator:
                raise CompileError("yield outside a generator function", node)
            elem_t = self.expr_type(node.value, scope) if node.value else "none"
            fn = scope.function
            merged = self.promote_type(fn.return_type, make_list(elem_t))
            if merged is None:
                raise CompileError(
                    f"conflicting yield types in {fn.name!r}", node)
            if merged != fn.return_type:
                fn.return_type = merged
                self.changed = True
            return "none"
        if isinstance(node, ast.YieldFrom):
            if scope.function is None or not scope.function.is_generator:
                raise CompileError("yield from outside a generator function", node)
            elem_t = self.iterable_target_types(node.value, scope, node)[0]
            fn = scope.function
            merged = self.promote_type(fn.return_type, make_list(elem_t))
            if merged is not None and merged != fn.return_type:
                fn.return_type = merged
                self.changed = True
            return "none"
        if isinstance(node, ast.GeneratorExp):
            raise CompileError(
                "generator expressions are only supported inside "
                "sum()/any()/all()/min()/max()/list()", node)
        if isinstance(node, ast.Lambda):
            raise CompileError(
                "lambda is only supported assigned to a name, or as "
                "sorted(key=...)/map()/filter() argument", node)
        if isinstance(node, ast.JoinedStr):
            for part in node.values:
                if isinstance(part, ast.FormattedValue):
                    self.expr_type(part.value, scope)
                    if part.format_spec is not None:
                        for sub in part.format_spec.values:
                            if isinstance(sub, ast.FormattedValue):
                                self.expr_type(sub.value, scope)
                elif not isinstance(part, ast.Constant):
                    raise CompileError("unsupported f-string part", part)
            return "str"
        raise CompileError(f"unsupported construct: {type(node).__name__} expression", node)

    def map_call_args(self, fn, node, skip_self=False):
        """Map a call's arguments to fn parameters.

        Returns (assigned, vararg_nodes, vararg_starred, kwarg_entries,
        kwarg_starred) where assigned is param -> arg node, vararg_nodes
        are extra positional arg nodes, vararg_starred is a *list/tuple
        node or None, kwarg_entries is [(key, node)], and kwarg_starred
        is a **dict node or None.
        """
        params = fn.params[1:] if skip_self else list(fn.params)
        assigned = {}
        vararg_nodes = []
        vararg_starred = None
        kwarg_entries = []
        kwarg_starred = None
        pos = 0
        for arg in node.args:
            if isinstance(arg, ast.Starred):
                inner = arg.value
                if pos < len(params) and not fn.vararg \
                        and isinstance(inner, (ast.List, ast.Tuple)):
                    for elt in inner.elts:
                        if pos < len(params):
                            assigned[params[pos]] = elt
                            pos += 1
                        else:
                            raise CompileError(
                                f"too many positional arguments in call to {fn.name!r}",
                                node)
                elif fn.vararg:
                    if vararg_starred is not None:
                        raise CompileError(
                            "multiple * unpackings in one call are not supported", node)
                    vararg_starred = inner
                else:
                    raise CompileError(
                        "* unpacking is only supported for literal lists/tuples "
                        f"or functions with *args (in call to {fn.name!r})", node)
            elif pos < len(params):
                assigned[params[pos]] = arg
                pos += 1
            elif fn.vararg:
                vararg_nodes.append(arg)
            else:
                raise CompileError(
                    f"too many positional arguments in call to {fn.name!r} "
                    f"(takes {len(params)})", node)
        for kw in node.keywords:
            if kw.arg is None:
                if isinstance(kw.value, ast.Dict):
                    for k_node, v_node in zip(kw.value.keys, kw.value.values):
                        if not (isinstance(k_node, ast.Constant)
                                and isinstance(k_node.value, str)):
                            raise CompileError("** unpacking keys must be strings", node)
                        key = k_node.value
                        if key in params or key in fn.kwonly:
                            if key in assigned:
                                raise CompileError(
                                    f"multiple values for argument {key!r}", node)
                            assigned[key] = v_node
                        elif fn.kwarg:
                            kwarg_entries.append((key, v_node))
                        else:
                            raise CompileError(
                                f"unexpected keyword argument {key!r} in call to {fn.name!r}",
                                node)
                elif fn.kwarg:
                    if kwarg_starred is not None:
                        raise CompileError(
                            "multiple ** unpackings in one call are not supported", node)
                    kwarg_starred = kw.value
                else:
                    raise CompileError(
                        "** unpacking is only supported for dict literals or "
                        f"functions with **kwargs (in call to {fn.name!r})", node)
            elif kw.arg in params or kw.arg in fn.kwonly:
                if kw.arg in assigned:
                    raise CompileError(f"multiple values for argument {kw.arg!r}", node)
                assigned[kw.arg] = kw.value
            elif fn.kwarg:
                kwarg_entries.append((kw.arg, kw.value))
            else:
                raise CompileError(
                    f"unexpected keyword argument {kw.arg!r} in call to {fn.name!r}",
                    node)
        for param in params + list(fn.kwonly):
            if param not in assigned and param not in fn.defaults:
                raise CompileError(
                    f"missing required argument {param!r} in call to {fn.name!r}", node)
        return assigned, vararg_nodes, vararg_starred, kwarg_entries, kwarg_starred

    def _check_call_args(self, fn, node, scope, skip_self=False):
        assigned, vararg_nodes, vararg_starred, kwarg_entries, kwarg_starred = \
            self.map_call_args(fn, node, skip_self)
        annotated = {a.arg for a in list(fn.node.args.args)
                     + list(fn.node.args.kwonlyargs)
                     if a.annotation is not None}
        for param, arg in assigned.items():
            self._record_json_loads(arg, fn.param_types.get(param), scope)
            t = self.expr_type(arg, scope)
            if param in annotated:
                existing = fn.param_types.get(param)
                if existing and "unknown" not in existing \
                        and t != existing:
                    continue  # concrete annotation pins the type
            self.set_type(fn.param_types, param, t, node, what="parameter")
        if fn.vararg:
            for arg in vararg_nodes:
                t = self.expr_type(arg, scope)
                self.set_type(fn.param_types, fn.vararg, make_list(t), node,
                              what="parameter")
            if vararg_starred is not None:
                t = self.expr_type(vararg_starred, scope)
                if is_list(t):
                    self.set_type(fn.param_types, fn.vararg, t, node,
                                  what="parameter")
                elif t != "unknown":
                    raise CompileError("* unpacking needs a list or tuple", node)
        if fn.kwarg:
            for _key, arg in kwarg_entries:
                t = self.expr_type(arg, scope)
                self.set_type(fn.param_types, fn.kwarg, make_dict(t), node,
                              what="parameter")
            if kwarg_starred is not None:
                t = self.expr_type(kwarg_starred, scope)
                if is_dict(t):
                    self.set_type(fn.param_types, fn.kwarg, t, node,
                                  what="parameter")
                elif t != "unknown":
                    raise CompileError("** unpacking needs a dict", node)

    def _constructor_type(self, key, node, scope):
        info, init = self.find_method(key, "__init__")
        if init is None:
            if node.args or node.keywords:
                raise CompileError(
                    f"class {self.classes[key].name!r} takes no constructor "
                    "arguments (no __init__ defined)", node)
        else:
            self._check_call_args(init, node, scope, skip_self=True)
        return "class:" + key

    def _math_call_type(self, name, node, scope):
        if name not in MATH_FUNCS:
            raise CompileError(f"math.{name} is not in the pyaot math shim", node)
        if node.keywords:
            raise CompileError("keyword arguments to math functions are not supported", node)
        want = 2 if name in ("pow", "atan2") else 1
        if len(node.args) != want:
            raise CompileError(f"math.{name}() takes {want} argument(s)", node)
        for a in node.args:
            t = self.expr_type(a, scope)
            if t not in NUMERIC and t != "unknown":
                raise CompileError(f"math.{name}() arguments must be numeric", a)
        return MATH_FUNCS[name][0]

    # ---------- standard-library shims ----------
    def _shim_arg_types(self, mod, name, node, scope, min_args, max_args,
                        allowed, kwargs_allowed=()):
        """Validate arity/kwargs; return argument types. `allowed` is a
        set of acceptable types per argument (unknown always passes)."""
        if any(isinstance(a, ast.Starred) for a in node.args):
            raise CompileError(
                f"* unpacking in {mod}.{name}() is not supported", node)
        if not (min_args <= len(node.args) <= max_args):
            want = str(min_args) if min_args == max_args else \
                f"{min_args} to {max_args}"
            raise CompileError(
                f"{mod}.{name}() takes {want} argument(s)", node)
        for kw in node.keywords:
            if kw.arg not in kwargs_allowed:
                raise CompileError(
                    f"{mod}.{name}() keyword {kw.arg!r} is not supported",
                    node)
        types = []
        for a in node.args:
            t = self.expr_type(a, scope)
            if allowed is not None and t != "unknown" and t not in allowed:
                raise CompileError(
                    f"{mod}.{name}() argument must be "
                    f"{'/'.join(sorted(allowed))}, not {t}", a)
            types.append(t)
        return types

    def _check_jsonable_type(self, t, node):
        if t in ("int", "float", "bool", "str", "none", "unknown"):
            return
        if is_list(t):
            self._check_jsonable_type(list_elem_type(t), node)
            return
        if is_tuple(t):
            for e in tuple_elem_types(t):
                self._check_jsonable_type(e, node)
            return
        if is_dict(t) and dict_value_type(t) in DICT_VALUES:
            return
        raise CompileError(
            f"json.dumps() of {t} is not supported (int/float/bool/str/"
            "None, list, tuple, dict[str, scalar], and nested literals)",
            node)

    def _check_jsonable_node(self, node, scope):
        """Literal containers may mix value types (unlike pyaot dict/list
        variables), so walk them structurally."""
        if isinstance(node, ast.Dict):
            for k_node, v_node in zip(node.keys, node.values):
                if k_node is None:
                    raise CompileError(
                        "json.dumps() of a {**d} literal is not supported",
                        node)
                if isinstance(k_node, ast.Constant) and (
                        isinstance(k_node.value, (str, int, float, bool))
                        or k_node.value is None):
                    pass  # CPython converts scalar keys to strings
                elif self.expr_type(k_node, scope) not in ("str", "unknown"):
                    raise CompileError(
                        "json.dumps() dict keys must be str (or scalar "
                        "literals)", k_node)
                self._check_jsonable_node(v_node, scope)
            return
        if isinstance(node, (ast.List, ast.Tuple)):
            for elt in node.elts:
                if isinstance(elt, ast.Starred):
                    raise CompileError(
                        "json.dumps() of a starred literal is not "
                        "supported", elt)
                self._check_jsonable_node(elt, scope)
            return
        self._check_jsonable_type(self.expr_type(node, scope), node)

    def _is_json_loads_call(self, node, scope):
        if not isinstance(node, ast.Call):
            return False
        if resolve_shim_chain(node.func, scope.module) == ("json", "loads"):
            return True
        return isinstance(node.func, ast.Name) and \
            scope.module.from_imports.get(node.func.id) == ("json", "loads")

    def _record_json_loads(self, value, target_type, scope):
        """json.loads needs a known static target type; remember it from
        an annotation / typed assignment / return / parameter."""
        if target_type in (None, "unknown", "void"):
            return
        if self._is_json_loads_call(value, scope):
            self.json_loads_targets[id(value)] = target_type

    def _is_shim_call(self, node, module, mod, names):
        if not isinstance(node, ast.Call):
            return False
        if resolve_shim_chain(node.func, module) is not None:
            m, n = resolve_shim_chain(node.func, module)
            return m == mod and n in names
        return isinstance(node.func, ast.Name) and \
            module.from_imports.get(node.func.id, (None, None))[0] == mod \
            and module.from_imports[node.func.id][1] in names

    def _literal_str(self, node):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            return node.value
        return None

    def _re_info_of_pattern_node(self, node, module):
        """ngroups if statically known from a literal / compile(literal)
        / tracked variable, else None. Validates literal patterns."""
        lit = self._literal_str(node)
        if lit is not None:
            return validate_re_pattern(lit, node)[0]
        if self._is_shim_call(node, module, "re", {"compile"}) and node.args:
            return self._re_info_of_pattern_node(node.args[0], module)
        if isinstance(node, ast.Name):
            vals = getattr(self, "re_var_groups", {}).get(node.id)
            if vals and len(vals) == 1:
                return next(iter(vals))
        if isinstance(node, ast.Attribute):
            vals = getattr(self, "re_var_groups", {}).get(node.attr)
            if vals and len(vals) == 1:
                return next(iter(vals))
        return None

    def _re_info_of_match_node(self, node, module):
        if isinstance(node, ast.Name):
            vals = getattr(self, "re_match_groups", {}).get(node.id)
            if vals and len(vals) == 1:
                return next(iter(vals))
        if isinstance(node, ast.Attribute):
            vals = getattr(self, "re_match_groups", {}).get(node.attr)
            if vals and len(vals) == 1:
                return next(iter(vals))
        if isinstance(node, ast.Call):
            if self._is_shim_call(node, module, "re",
                                  {"search", "match", "fullmatch"}) \
                    and node.args:
                return self._re_info_of_pattern_node(node.args[0], module)
            if isinstance(node.func, ast.Attribute) and \
                    node.func.attr in ("search", "match", "fullmatch"):
                return self._re_info_of_pattern_node(node.func.value, module)
        return None

    def _scan_re_info(self):
        for module in self.module_order:
            for node in ast.walk(module.tree):
                targets = []
                value = None
                if isinstance(node, ast.Assign):
                    targets, value = node.targets, node.value
                elif isinstance(node, ast.AnnAssign) and node.value is not None:
                    targets, value = [node.target], node.value
                else:
                    continue
                names = []
                for t in targets:
                    if isinstance(t, ast.Name):
                        names.append(t.id)
                    elif isinstance(t, ast.Attribute):
                        names.append(t.attr)
                if not names:
                    continue
                try:
                    ng = self._re_info_of_pattern_node(value, module)
                except CompileError:
                    ng = None
                if ng is not None and (
                        self._literal_str(value) is not None or
                        self._is_shim_call(value, module, "re", {"compile"})):
                    for nm in names:
                        self.re_var_groups.setdefault(nm, set()).add(ng)
                try:
                    mg = self._re_info_of_match_node(value, module)
                except CompileError:
                    mg = None
                if mg is not None:
                    for nm in names:
                        self.re_match_groups.setdefault(nm, set()).add(mg)

    def _re_call_args(self, name, node, is_method):
        """Extract re call arguments as a dict of AST nodes (or None).
        is_method: pattern object is the receiver, not an argument."""
        positional = list(node.args)
        kwargs = {}
        for kw in node.keywords:
            if kw.arg is None:
                raise CompileError("** unpacking in re call is not "
                                   "supported", node)
            kwargs[kw.arg] = kw.value
        if name == "compile":
            params = ["pattern", "flags"]
        elif name in ("search", "match", "fullmatch", "findall",
                      "finditer"):
            params = (["string", "pos", "endpos"] if is_method
                      else ["pattern", "string", "flags"])
        elif name in ("sub", "subn"):
            params = (["repl", "string", "count"] if is_method
                      else ["pattern", "repl", "string", "count", "flags"])
        elif name == "split":
            params = (["string", "maxsplit"] if is_method
                      else ["pattern", "string", "maxsplit", "flags"])
        elif name == "escape":
            params = ["pattern"]
        else:
            raise CompileError(f"re.{name} is not supported", node)
        if len(positional) > len(params):
            raise CompileError(
                f"re.{name}() takes at most {len(params)} arguments", node)
        out = dict(zip(params, positional))
        for key, value in kwargs.items():
            if key not in params:
                raise CompileError(
                    f"re.{name}() keyword {key!r} is not supported", node)
            if key in out:
                raise CompileError(
                    f"re.{name}() got multiple values for {key!r}", node)
            out[key] = value
        required = {"compile": ["pattern"], "escape": ["pattern"],
                    "search": ["string"], "match": ["string"],
                    "fullmatch": ["string"], "findall": ["string"],
                    "finditer": ["string"], "sub": ["repl", "string"],
                    "subn": ["repl", "string"], "split": ["string"]}[name]
        if not is_method and name != "escape":
            required = ["pattern"] + required
        for key in required:
            if key not in out:
                raise CompileError(
                    f"re.{name}() missing required argument {key!r}", node)
        return out

    def _shim_call_type(self, mod, name, node, scope):
        if mod == "os.environ":
            if name != "get":
                raise CompileError(
                    f"os.environ.{name}() is not supported (only .get(), "
                    "os.environ[name], and `name in os.environ`)", node)
            self._shim_arg_types(mod, name, node, scope, 1, 2,
                                 {"str", "none"})
            if self.expr_type(node.args[0], scope) not in ("str", "unknown"):
                raise CompileError(
                    "os.environ.get() name must be str", node.args[0])
            return "str"
        if name not in SHIM_FUNCS.get(mod, set()):
            supported = sorted(SHIM_FUNCS.get(mod, ()))
            raise CompileError(
                f"{mod}.{name} is not in the pyaot {mod} shim"
                + (f" (supported: {', '.join(supported)})" if supported
                   else " (annotations/no-ops only)"),
                node)
        if mod == "json":
            if name == "dumps":
                if len(node.args) != 1:
                    raise CompileError(
                        "json.dumps() takes one positional argument "
                        "(indent=/separators=/ensure_ascii=/sort_keys= "
                        "as keywords)", node)
                json_dumps_options(node)
                self._check_jsonable_node(node.args[0], scope)
                return "str"
            # loads: result type comes from the recorded target, if any
            self._shim_arg_types(mod, name, node, scope, 1, 1, {"str"})
            self.json_loads_calls[id(node)] = node
            return self.json_loads_targets.get(id(node), "unknown")
        if mod == "os":
            if name == "getenv":
                self._shim_arg_types(mod, name, node, scope, 1, 2,
                                     {"str", "none"})
                if self.expr_type(node.args[0], scope) \
                        not in ("str", "unknown"):
                    raise CompileError(
                        "os.getenv() name must be str", node.args[0])
                return "str"
            if name == "getcwd":
                self._shim_arg_types(mod, name, node, scope, 0, 0, None)
                return "str"
            if name == "listdir":
                self._shim_arg_types(mod, name, node, scope, 0, 1, {"str"})
                return make_list("str")
            if name in ("cpu_count", "getpid"):
                self._shim_arg_types(mod, name, node, scope, 0, 0, None)
                return "int"
            if name == "readlink":
                self._shim_arg_types(mod, name, node, scope, 1, 1, {"str"})
                return "str"
            if name == "symlink":
                self._shim_arg_types(mod, name, node, scope, 2, 2, {"str"})
                return "void"
            if name == "access":
                self._shim_arg_types(mod, name, node, scope, 2, 2, None)
                return "bool"
            if name == "chmod":
                self._shim_arg_types(mod, name, node, scope, 2, 2, None)
                return "void"
            if name == "utime":
                if not (1 <= len(node.args) <= 2):
                    raise CompileError(
                        "os.utime() takes path[, times]", node)
                for a in node.args:
                    self.expr_type(a, scope)
                for kw in node.keywords:
                    if kw.arg not in ("times", "ns"):
                        raise CompileError(
                            f"os.utime() keyword {kw.arg!r} is not "
                            "supported", node)
                    self.expr_type(kw.value, scope)
                return "void"
            if name == "makedirs":
                self._shim_arg_types(mod, name, node, scope, 1, 1, {"str"},
                                     kwargs_allowed=("exist_ok",))
                for kw in node.keywords:
                    t = self.expr_type(kw.value, scope)
                    if t not in ("bool", "int", "unknown"):
                        raise CompileError(
                            "os.makedirs() exist_ok= must be bool", kw.value)
                return "void"
            if name in ("rename", "replace"):
                self._shim_arg_types(mod, name, node, scope, 2, 2, {"str"})
                return "void"
            if name in ("stat", "lstat"):
                self._shim_arg_types(mod, name, node, scope, 1, 1, {"str"})
                return make_tuple(["int"] * 10)
            # mkdir / remove / unlink / rmdir
            self._shim_arg_types(mod, name, node, scope, 1, 1, {"str"})
            return "void"
        if mod == "os.path":
            if name == "join":
                if not node.args:
                    raise CompileError(
                        "os.path.join() takes at least one argument", node)
                self._shim_arg_types(mod, name, node, scope, 1, 99, {"str"})
                return "str"
            if name in ("relpath", "commonpath"):
                self._shim_arg_types(mod, name, node, scope, 1, 2, None)
                return "str"
            self._shim_arg_types(mod, name, node, scope, 1, 1, {"str"})
            if name in ("splitext", "split", "splitdrive"):
                return make_tuple(["str", "str"])
            if name in ("exists", "isfile", "isdir", "islink", "isabs"):
                return "bool"
            if name == "getsize":
                return "int"
            if name in ("getmtime", "getatime", "getctime"):
                return "float"
            return "str"
        if mod == "time":
            if name == "sleep":
                self._shim_arg_types(mod, name, node, scope, 1, 1, NUMERIC)
                return "void"
            if name in ("localtime", "gmtime"):
                self._shim_arg_types(mod, name, node, scope, 0, 1,
                                     NUMERIC | {"none"})
                return make_tuple(["int"] * 9)
            if name == "strftime":
                if not (1 <= len(node.args) <= 2):
                    raise CompileError(
                        "time.strftime() takes format[, tuple]", node)
                for a in node.args:
                    self.expr_type(a, scope)
                return "str"
            if name == "strptime":
                self._shim_arg_types(mod, name, node, scope, 1, 2,
                                     {"str"})
                return make_tuple(["int"] * 9)
            if name == "mktime":
                self._shim_arg_types(mod, name, node, scope, 1, 1, None)
                return "float"
            if name == "ctime":
                self._shim_arg_types(mod, name, node, scope, 0, 1,
                                     NUMERIC | {"none"})
                return "str"
            if name == "asctime":
                self._shim_arg_types(mod, name, node, scope, 0, 1, None)
                return "str"
            self._shim_arg_types(mod, name, node, scope, 0, 0, None)
            return "int" if name.endswith("_ns") else "float"
        if mod == "random":
            if name == "seed":
                self._shim_arg_types(
                    mod, name, node, scope, 0, 1,
                    {"int", "bool", "none"})
                return "void"
            if name == "random":
                self._shim_arg_types(mod, name, node, scope, 0, 0, None)
                return "float"
            if name == "randint":
                self._shim_arg_types(mod, name, node, scope, 2, 2,
                                     {"int", "bool"})
                return "int"
            if name == "uniform":
                self._shim_arg_types(mod, name, node, scope, 2, 2, NUMERIC)
                return "float"
            if name == "randrange":
                self._shim_arg_types(mod, name, node, scope, 1, 3,
                                     {"int", "bool"})
                return "int"
            if name == "getrandbits":
                self._shim_arg_types(mod, name, node, scope, 1, 1,
                                     {"int", "bool"})
                return "int"
            if name == "shuffle":
                types = self._shim_arg_types(mod, name, node, scope, 1, 1,
                                             None)
                if not is_list(types[0]) and types[0] != "unknown":
                    raise CompileError(
                        f"random.shuffle() needs a list, not {types[0]}",
                        node)
                return "void"
            if name == "choice":
                types = self._shim_arg_types(mod, name, node, scope, 1, 1,
                                             None)
                t = types[0]
                if t == "str":
                    return "str"
                if is_list(t):
                    return list_elem_type(t)
                if is_tuple(t):
                    result = "unknown"
                    for e in tuple_elem_types(t):
                        merged = self.promote_type(result, e)
                        if merged is None:
                            raise CompileError(
                                "random.choice() of a heterogeneous tuple "
                                "is not supported", node)
                        result = merged
                    return result
                if t == "unknown":
                    return "unknown"
                raise CompileError(
                    f"random.choice() needs a list, tuple, or str, not {t}",
                    node)
        if mod == "uuid":
            self._shim_arg_types(mod, name, node, scope, 0, 0, None)
            return "str"
        if mod == "sys":
            if name == "exc_info":
                self._shim_arg_types(mod, name, node, scope, 0, 0, None)
                return make_tuple(["str", "str", "str"])
            self._shim_arg_types(
                mod, name, node, scope, 0, 1,
                {"int", "bool", "str", "none"})
            return "void"
        if mod == "base64":
            kwargs = ("validate",) if name == "b64decode" else ()
            allowed = {"bytes", "bytearray", "str"} \
                if name.endswith("b64decode") else {"bytes", "bytearray"}
            self._shim_arg_types(mod, name, node, scope, 1, 1, allowed,
                                 kwargs_allowed=kwargs)
            for kw in node.keywords:
                if not (isinstance(kw.value, ast.Constant)
                        and isinstance(kw.value.value, bool)):
                    raise CompileError(
                        "base64.b64decode() validate= must be a "
                        "True/False literal in pyaot", kw.value)
            return "bytes"
        if mod == "re":
            return self._re_shim_call_type(name, node, scope)
        if mod == "hashlib":
            if name == "new":
                if not (1 <= len(node.args) <= 2):
                    raise CompileError(
                        "hashlib.new() takes name[, data]", node)
                t = self.expr_type(node.args[0], scope)
                if t not in ("str", "unknown"):
                    raise CompileError(
                        "hashlib.new() name must be str", node)
                if len(node.args) > 1:
                    t = self.expr_type(node.args[1], scope)
                    if not (is_bytes_like(t) or t == "unknown"):
                        raise CompileError(
                            "hashlib.new() data must be bytes-like; "
                            "encode str first", node)
                return "hash"
            self._shim_arg_types(mod, name, node, scope, 0, 1,
                                 {"bytes", "bytearray"},
                                 kwargs_allowed=("usedforsecurity",))
            return "hash"
        if mod == "warnings":
            if name == "warn":
                if not (1 <= len(node.args) <= 3):
                    raise CompileError(
                        "warnings.warn() takes message[, category"
                        "[, stacklevel]]", node)
                t = self.expr_type(node.args[0], scope)
                if t not in ("str", "unknown"):
                    raise CompileError(
                        "warnings.warn() message must be str in pyaot",
                        node.args[0])
                for a in node.args[1:]:
                    if not isinstance(a, (ast.Name, ast.Attribute)):
                        self.expr_type(a, scope)
                for kw in node.keywords:
                    if kw.arg not in ("category", "stacklevel",
                                      "source"):
                        raise CompileError(
                            f"warnings.warn() keyword {kw.arg!r} is not "
                            "supported", node)
                    if not isinstance(kw.value, (ast.Name, ast.Attribute)):
                        self.expr_type(kw.value, scope)
                return "void"
            if name == "catch_warnings":
                for a in node.args:
                    self.expr_type(a, scope)
                return "warnings_ctx"
            for a in node.args:
                if not isinstance(a, (ast.Name, ast.Attribute)):
                    self.expr_type(a, scope)
            return "void"
        raise CompileError(f"{mod}.{name}() is not supported", node)

    def _re_check_repl(self, repl_node, scope, node):
        """Validate a re.sub replacement: str template or callable."""
        if isinstance(repl_node, ast.Name):
            fn = None
            if scope.function is not None:
                fn = scope.function.lambdas.get(repl_node.id)
            if fn is None:
                fn = scope.module.functions.get(repl_node.id)
            if fn is not None:
                if fn.params:
                    self.set_type(fn.param_types, fn.params[0],
                                  "re_match", node, what="parameter")
                if fn.return_type not in ("str", "unknown"):
                    raise CompileError(
                        "re.sub() replacement function must return str",
                        repl_node)
                return
        t = self.expr_type(repl_node, scope)
        if t not in ("str", "unknown"):
            raise CompileError(
                "re.sub() repl must be a str template or a function "
                f"taking a match, not {t}", repl_node)

    def _re_shim_call_type(self, name, node, scope):
        args = self._re_call_args(name, node, is_method=False)
        pat_node = args.get("pattern")
        pat_t = self.expr_type(pat_node, scope) if pat_node is not None \
            else None
        if pat_t not in ("str", "re_pattern", "unknown"):
            raise CompileError(
                f"re.{name}() pattern must be str or a compiled pattern, "
                f"not {pat_t}", pat_node)
        ngroups = self._re_info_of_pattern_node(pat_node, scope.module)
        for key in ("flags", "count", "maxsplit"):
            if key in args:
                t = self.expr_type(args[key], scope)
                if t not in ("int", "bool", "unknown"):
                    raise CompileError(
                        f"re.{name}() {key} must be int", args[key])
        if name == "compile":
            if pat_t == "re_pattern":
                raise CompileError(
                    "re.compile() of a compiled pattern is not supported",
                    node)
            return "re_pattern"
        if name == "escape":
            if pat_t not in ("str", "unknown"):
                raise CompileError("re.escape() needs a str", pat_node)
            return "str"
        string_t = self.expr_type(args["string"], scope)
        if string_t not in ("str", "unknown"):
            raise CompileError(
                f"re.{name}() string must be str, not {string_t}",
                args["string"])
        if name in ("search", "match", "fullmatch"):
            return "re_match"
        if name == "finditer":
            return make_list("re_match")
        if name == "findall":
            if ngroups is None:
                raise CompileError(
                    "re.findall() needs a pattern with a statically "
                    "known group count in pyaot (use a literal pattern "
                    "or a variable assigned re.compile(literal))", node)
            if ngroups <= 1:
                return make_list("str")
            return make_list(make_tuple(["str"] * ngroups))
        if name in ("sub", "subn"):
            self._re_check_repl(args["repl"], scope, node)
            return "str" if name == "sub" else make_tuple(["str", "int"])
        if name == "split":
            return make_list("str")
        raise CompileError(f"re.{name}() is not supported", node)

    def call_type(self, node, scope):
        func = node.func
        if isinstance(func, ast.Attribute):
            # obj.attr(...) could be a method call or calling a
            # callable stored in a field; method_call_type handles
            # the method case, fields fall through there too.
            return self.method_call_type(node, scope)
        if not isinstance(func, ast.Name):
            func_t = self.expr_type(func, scope)
            if func_t in ("unknown", "none", "void"):
                for a in node.args:
                    self.expr_type(a, scope)
                return "unknown"
            if is_class(func_t) and self.dunder(func_t, "__call__")[1] is not None:
                _, method = self.dunder(func_t, "__call__")
                self._check_call_args(method, node, scope, skip_self=True)
                return method.return_type
            raise CompileError(
                "unsupported call target (only functions, methods, "
                "classes, and instances with __call__ are callable)",
                node)
        name = func.id
        module = scope.module
        if scope.function is not None and name in scope.function.lambdas:
            fn = scope.function.lambdas[name]
            self._check_call_args(fn, node, scope)
            return fn.return_type
        var_t = self.lookup_type(scope, name)
        cls_key = self.cls_owner_key(scope, name)
        if cls_key:
            return self._constructor_type(cls_key, node, scope)
        if is_class(var_t):
            if self.dunder(var_t, "__call__")[1] is None:
                raise CompileError(
                    f"{var_t} instance is not callable "
                    "(define __call__ on the class)", node)
            _, method = self.dunder(var_t, "__call__")
            self._check_call_args(method, node, scope, skip_self=True)
            return method.return_type
        if name in module.functions:
            fn = module.functions[name]
            self._check_call_args(fn, node, scope)
            return fn.return_type
        key = self.resolve_class_name(module, name)
        if key:
            return self._constructor_type(key, node, scope)
        if name in module.from_imports:
            target, orig = module.from_imports[name]
            if target == "math":
                return self._math_call_type(orig, node, scope)
            if target == "asyncio":
                if orig == "run":
                    return self.expr_type(node.args[0], scope)
                if orig == "sleep":
                    for a in node.args:
                        self.expr_type(a, scope)
                    return "void"
                raise CompileError(f"asyncio.{orig} is not supported", node)
            if target in SHIM_MODULES:
                return self._shim_call_type(target, orig, node, scope)
            dep = self.modules[target]
            if orig in dep.functions:
                fn = dep.functions[orig]
                self._check_call_args(fn, node, scope)
                return fn.return_type
            raise CompileError(f"imported {name!r} is not callable here", node)
        if name not in BUILTINS:
            if var_t == "unknown" and (
                    name in module.module_vars
                    or (scope.function is not None and (
                        name in scope.function.locals
                        or name in scope.function.all_params))):
                for a in node.args:
                    self.expr_type(a, scope)
                return "unknown"
            raise CompileError(f"call to undefined function {name!r}", node)
        return self.builtin_type(name, node, scope)

    def method_call_type(self, node, scope):
        func = node.func
        attr = func.attr
        obj = func.value
        shim = resolve_shim_chain(func, scope.module)
        if shim is not None and shim[0] not in ("math", "asyncio"):
            return self._shim_call_type(shim[0], shim[1], node, scope)
        # super().method(...) / super(B, self).method(...)
        if isinstance(obj, ast.Call) and isinstance(obj.func, ast.Name) \
                and obj.func.id == "super":
            after, start, _sn, _ca, _d, method = \
                self.super_method(scope, obj, attr)
            if method is None:
                if self.classes[after].is_exception and attr == "__init__":
                    for a in node.args:
                        self.expr_type(a, scope)
                    return "void"
                raise CompileError(
                    f"super() object has no method {attr!r} after "
                    f"{self.classes[after].name!r} in the MRO", node)
            self._check_call_args(method, node, scope,
                                  skip_self=not method.is_static)
            return method.return_type
        # Class.static(...) / Class.method(obj, ...)
        if isinstance(obj, ast.Name):
            key = self.resolve_class_name(scope.module, obj.id)
            if key:
                _, method = self.find_method(key, attr)
                if method is None:
                    raise CompileError(
                        f"class {self.classes[key].name!r} has no method {attr!r}",
                        node)
                self._check_call_args(
                    method, node, scope,
                    skip_self=method.is_classmethod)
                return method.return_type
            cls_key = self.cls_owner_key(scope, obj.id)
            if cls_key:
                _, method = self.find_method(cls_key, attr)
                if method is None or not (method.is_static
                                          or method.is_classmethod):
                    raise CompileError(
                        f"cls.{attr}() is only supported for "
                        "@staticmethod/@classmethod in pyaot", node)
                self._check_call_args(
                    method, node, scope,
                    skip_self=method.is_classmethod)
                return method.return_type
        if isinstance(obj, ast.Name) and obj.id in ("bytes", "bytearray") \
                and attr == "fromhex":
            if len(node.args) != 1 or node.keywords:
                raise CompileError("fromhex() takes one string", node)
            t = self.expr_type(node.args[0], scope)
            if t not in ("str", "unknown"):
                raise CompileError("fromhex() argument must be str", node)
            return obj.id
        if isinstance(obj, ast.Name) and obj.id == "int" \
                and attr == "from_bytes":
            if not (1 <= len(node.args) <= 3):
                raise CompileError(
                    "int.from_bytes() takes bytes, byteorder, signed",
                    node)
            t = self.expr_type(node.args[0], scope)
            if not (is_bytes_like(t) or t == "unknown"):
                raise CompileError(
                    "int.from_bytes() argument must be bytes-like", node)
            for a in node.args[1:]:
                self.expr_type(a, scope)
            for kw in node.keywords:
                self.expr_type(kw.value, scope)
            return "int"
        # module.func(...) / module.Class(...) / math.func(...)
        chain = resolve_module_attr(node.func, scope.module, self.modules)
        if chain is not None or (isinstance(obj, ast.Name)
                                 and obj.id in scope.module.imports):
            if chain is not None:
                mod_name, attr = chain
            else:
                mod_name = scope.module.imports[obj.id]
            if mod_name == "math":
                return self._math_call_type(attr, node, scope)
            if mod_name == "asyncio":
                if attr == "run":
                    if len(node.args) != 1:
                        raise CompileError("asyncio.run() takes one argument", node)
                    return self.expr_type(node.args[0], scope)
                if attr == "sleep":
                    for a in node.args:
                        self.expr_type(a, scope)
                    return "void"
                raise CompileError(
                    f"asyncio.{attr} is not supported (only run/sleep, "
                    "executed synchronously)", node)
            dep = self.modules[mod_name]
            if attr in dep.functions:
                fn = dep.functions[attr]
                self._check_call_args(fn, node, scope)
                return fn.return_type
            if attr in dep.classes:
                return self._constructor_type(f"{dep.prefix}.{attr}", node, scope)
            raise CompileError(f"module {mod_name!r} has no function/class {attr!r}", node)
        base = self.expr_type(obj, scope)
        if base == "environ":
            return self._shim_call_type("os.environ", attr, node, scope)
        if is_list(base):
            if attr == "append":
                if len(node.args) != 1 or node.keywords:
                    raise CompileError("list.append() takes exactly one argument", node)
                t = self.expr_type(node.args[0], scope)
                if isinstance(obj, ast.Name):
                    self.set_type(self.var_table(scope, obj.id), obj.id,
                                  make_list(t), node)
                elif isinstance(obj, ast.Attribute):
                    self.infer_attribute_assign(obj, make_list(t), scope, node)
                elif self.promote_type(list_elem_type(base), t) is None:
                    raise CompileError(
                        f"list element type conflict: {list_elem_type(base)} vs {t}", node)
                return "void"
            if attr == "extend":
                if len(node.args) != 1 or node.keywords:
                    raise CompileError("list.extend() takes exactly one argument", node)
                t = self.expr_type(node.args[0], scope)
                if not is_list(t) and t != "unknown":
                    raise CompileError("list.extend() argument must be a list", node)
                if isinstance(obj, ast.Name) and is_list(t):
                    self.set_type(self.var_table(scope, obj.id), obj.id, t, node)
                return "void"
            elem_t = list_elem_type(base)
            if attr == "pop":
                if len(node.args) > 1 or node.keywords:
                    raise CompileError("list.pop() takes at most one argument", node)
                if node.args:
                    self.expr_type(node.args[0], scope)
                return elem_t
            if attr in ("remove", "index", "count"):
                if len(node.args) != 1 or node.keywords:
                    raise CompileError(f"list.{attr}() takes one argument", node)
                self.expr_type(node.args[0], scope)
                return "void" if attr == "remove" else "int"
            if attr == "insert":
                if len(node.args) != 2 or node.keywords:
                    raise CompileError("list.insert() takes index and value", node)
                self.expr_type(node.args[0], scope)
                t = self.expr_type(node.args[1], scope)
                if isinstance(obj, ast.Name):
                    self.set_type(self.var_table(scope, obj.id), obj.id,
                                  make_list(t), node)
                return "void"
            if attr == "sort":
                for kw in node.keywords:
                    if kw.arg == "reverse":
                        self.expr_type(kw.value, scope)
                    elif kw.arg == "key":
                        self.key_function_type(kw.value, elem_t, scope, node)
                    else:
                        raise CompileError(
                            f"list.sort() keyword {kw.arg!r} is not supported", node)
                if node.args:
                    raise CompileError("list.sort() takes no positional arguments", node)
                return "void"
            if attr in ("reverse", "clear"):
                if node.args or node.keywords:
                    raise CompileError(f"list.{attr}() takes no arguments", node)
                return "void"
            if attr == "copy":
                if node.args or node.keywords:
                    raise CompileError("list.copy() takes no arguments", node)
                return base
            raise CompileError(f"unsupported list method .{attr}()", node)
        if base in ("int", "bool") and attr == "to_bytes":
            if len(node.args) > 3:
                raise CompileError(
                    "int.to_bytes() takes length, byteorder, signed",
                    node)
            for a in node.args:
                self.expr_type(a, scope)
            for kw in node.keywords:
                if kw.arg not in ("length", "byteorder", "signed"):
                    raise CompileError(
                        f"int.to_bytes() keyword {kw.arg!r} is not "
                        "supported", node)
                self.expr_type(kw.value, scope)
            return "bytes"
        if base == "str":
            return self.str_method_type(attr, node, scope)
        if is_bytes_like(base):
            return self.bytes_method_type(base, attr, node, scope)
        if is_set(base):
            elem_t = set_elem_type(base)
            if attr in ("add", "remove", "discard"):
                if len(node.args) != 1 or node.keywords:
                    raise CompileError(f"set.{attr}() takes one argument", node)
                t = self.expr_type(node.args[0], scope)
                self.check_hashable(t, node.args[0], what="set element")
                if isinstance(obj, ast.Name):
                    self.set_type(self.var_table(scope, obj.id), obj.id,
                                  make_set(t), node)
                return "void"
            if attr in ("union", "intersection", "difference",
                        "symmetric_difference"):
                if len(node.args) != 1 or node.keywords:
                    raise CompileError(f"set.{attr}() takes one argument", node)
                t = self.expr_type(node.args[0], scope)
                if is_set(t):
                    merged = self.promote_type(base, t)
                    return merged if merged is not None else base
                return base
            if attr in ("issubset", "issuperset", "isdisjoint"):
                if len(node.args) != 1 or node.keywords:
                    raise CompileError(f"set.{attr}() takes one argument", node)
                self.expr_type(node.args[0], scope)
                return "bool"
            if attr == "update":
                if len(node.args) != 1 or node.keywords:
                    raise CompileError("set.update() takes one argument", node)
                self.expr_type(node.args[0], scope)
                return "void"
            if attr == "clear":
                return "void"
            if attr == "copy":
                return base
            raise CompileError(f"unsupported set method .{attr}()", node)
        if is_tuple(base):
            if attr in ("count", "index"):
                if len(node.args) != 1 or node.keywords:
                    raise CompileError(f"tuple.{attr}() takes one argument", node)
                self.expr_type(node.args[0], scope)
                return "int"
            raise CompileError(f"unsupported tuple method .{attr}()", node)
        if base in ("file", "file_bytes"):
            binary = base == "file_bytes"
            if attr in ("read", "readline"):
                for a in node.args:
                    self.expr_type(a, scope)
                return "bytes" if binary else "str"
            if attr == "readlines":
                return make_list("bytes" if binary else "str")
            if attr == "write":
                if len(node.args) != 1:
                    raise CompileError("file.write() takes one argument",
                                       node)
                t = self.expr_type(node.args[0], scope)
                if binary and not (is_bytes_like(t) or t == "unknown"):
                    raise CompileError(
                        "binary file.write() takes bytes-like", node)
                if not binary and t not in ("str", "unknown"):
                    raise CompileError(
                        "text file.write() takes str", node)
                return "int"
            if attr == "close":
                return "void"
            if attr == "flush":
                return "void"
            if attr == "writelines":
                if len(node.args) != 1:
                    raise CompileError(
                        "file.writelines() takes one argument", node)
                self.expr_type(node.args[0], scope)
                return "void"
            if attr == "seek":
                for a in node.args:
                    self.expr_type(a, scope)
                return "int"
            if attr == "tell":
                return "int"
            raise CompileError(f"unsupported file method .{attr}()", node)
        if base == "re_pattern":
            return self._re_pattern_method_type(attr, node, scope, obj)
        if base == "re_match":
            return self._re_match_method_type(attr, node, scope, obj)
        if base == "hash":
            if attr == "update":
                self._shim_arg_types("hashlib", "update", node, scope,
                                     1, 1, {"bytes", "bytearray"})
                return "void"
            if attr in ("hexdigest", "digest"):
                if node.args or node.keywords:
                    raise CompileError(
                        f"hash.{attr}() takes no arguments", node)
                return "str" if attr == "hexdigest" else "bytes"
            if attr == "copy":
                if node.args or node.keywords:
                    raise CompileError("hash.copy() takes no arguments",
                                       node)
                return "hash"
            raise CompileError(
                f"unsupported hash method .{attr}() (update, hexdigest, "
                "digest, copy)", node)
        if base == "warnings_ctx":
            if attr in ("simplefilter", "filterwarnings"):
                for a in node.args:
                    if not isinstance(a, (ast.Name, ast.Attribute)):
                        self.expr_type(a, scope)
                return "void"
            raise CompileError(
                f"unsupported catch_warnings method .{attr}()", node)
        if is_dict(base):
            return self.dict_method_type(base, attr, node, scope)
        if is_class(base):
            _, method = self.find_method(class_key(base), attr)
            if method is None:
                fields = self.all_fields(class_key(base))
                field_t = fields.get(attr, "unknown")
                if is_class(field_t) and \
                        self.dunder(field_t, "__call__")[1] is not None:
                    _, call_m = self.dunder(field_t, "__call__")
                    self._check_call_args(call_m, node, scope,
                                          skip_self=True)
                    return call_m.return_type
                raise CompileError(
                    f"class {self.classes[class_key(base)].name!r} has no method {attr!r}",
                    node)
            self._check_call_args(method, node, scope,
                                  skip_self=not method.is_static)
            return method.return_type
        if base == "unknown":
            for a in node.args:
                self.expr_type(a, scope)
            return "unknown"
        raise CompileError(f"{base} has no method .{attr}() in pyaot", node)

    def _re_pattern_method_type(self, attr, node, scope, obj_node):
        if attr not in ("search", "match", "fullmatch", "findall",
                        "finditer", "sub", "subn", "split"):
            raise CompileError(
                f"unsupported pattern method .{attr}() (search, match, "
                "fullmatch, findall, finditer, sub, subn, split)", node)
        args = self._re_call_args(attr, node, is_method=True)
        string_t = self.expr_type(args["string"], scope)
        if string_t not in ("str", "unknown"):
            raise CompileError(
                f"pattern.{attr}() string must be str, not {string_t}",
                args["string"])
        for key in ("pos", "endpos", "count", "maxsplit"):
            if key in args:
                t = self.expr_type(args[key], scope)
                if t not in ("int", "bool", "unknown"):
                    raise CompileError(
                        f"pattern.{attr}() {key} must be int", args[key])
        if attr in ("search", "match", "fullmatch"):
            return "re_match"
        if attr == "finditer":
            return make_list("re_match")
        if attr == "findall":
            ngroups = self._re_info_of_pattern_node(obj_node, scope.module)
            if ngroups is None:
                raise CompileError(
                    "pattern.findall() needs a pattern with a statically "
                    "known group count in pyaot (assign the pattern from "
                    "re.compile(literal))", node)
            if ngroups <= 1:
                return make_list("str")
            return make_list(make_tuple(["str"] * ngroups))
        if attr in ("sub", "subn"):
            self._re_check_repl(args["repl"], scope, node)
            return "str" if attr == "sub" else make_tuple(["str", "int"])
        return make_list("str")  # split

    def _re_match_method_type(self, attr, node, scope, obj_node):
        if attr == "group":
            if node.keywords:
                raise CompileError("match.group() takes no keywords", node)
            ngroups = self._re_info_of_match_node(obj_node, scope.module)
            for a in node.args:
                t = self.expr_type(a, scope)
                if t not in ("int", "bool", "str", "unknown"):
                    raise CompileError(
                        "match.group() argument must be int or str", a)
                if ngroups is not None and isinstance(a, ast.Constant) \
                        and isinstance(a.value, int) \
                        and not (0 <= a.value <= ngroups):
                    raise CompileError(
                        f"match.group({a.value}): pattern has only "
                        f"{ngroups} group(s)", a)
            if len(node.args) <= 1:
                return "str"
            return make_tuple(["str"] * len(node.args))
        if attr == "groups":
            if len(node.args) > 1 or node.keywords:
                raise CompileError(
                    "match.groups() takes at most one default argument",
                    node)
            if node.args:
                t = self.expr_type(node.args[0], scope)
                if t not in ("str", "none", "unknown"):
                    raise CompileError(
                        "match.groups() default must be str or None",
                        node.args[0])
            ngroups = self._re_info_of_match_node(obj_node, scope.module)
            if ngroups is None:
                raise CompileError(
                    "match.groups() needs a match with a statically "
                    "known group count in pyaot (assign it from "
                    "re.search(literal, ...) or a tracked pattern)", node)
            return make_tuple(["str"] * ngroups)
        if attr == "groupdict":
            if len(node.args) > 1 or node.keywords:
                raise CompileError(
                    "match.groupdict() takes at most one default argument",
                    node)
            if node.args:
                self.expr_type(node.args[0], scope)
            return make_dict("str")
        if attr in ("start", "end"):
            if len(node.args) > 1 or node.keywords:
                raise CompileError(
                    f"match.{attr}() takes at most one group argument",
                    node)
            if node.args:
                t = self.expr_type(node.args[0], scope)
                if t not in ("int", "bool", "str", "unknown"):
                    raise CompileError(
                        f"match.{attr}() argument must be int or str",
                        node.args[0])
            return "int"
        if attr == "span":
            if len(node.args) > 1 or node.keywords:
                raise CompileError(
                    "match.span() takes at most one group argument", node)
            if node.args:
                self.expr_type(node.args[0], scope)
            return make_tuple(["int", "int"])
        if attr == "expand":
            self._shim_arg_types("re", "expand", node, scope, 1, 1,
                                 {"str"})
            return "str"
        raise CompileError(
            f"unsupported match method .{attr}() (group, groups, "
            "groupdict, start, end, span, expand)", node)

    def str_method_type(self, attr, node, scope):
        args = node.args
        def arg_types():
            return [self.expr_type(a, scope) for a in args]
        if attr in ("upper", "lower", "title", "capitalize", "strip",
                    "lstrip", "rstrip"):
            if len(args) > 1 or node.keywords:
                raise CompileError(f"str.{attr}() takes at most one argument", node)
            arg_types()
            return "str"
        if attr in ("split", "rsplit"):
            if len(args) > 2:
                raise CompileError(
                    f"str.{attr}() takes sep and maxsplit", node)
            for kw in node.keywords:
                if kw.arg not in ("sep", "maxsplit"):
                    raise CompileError(
                        f"str.{attr}() keyword {kw.arg!r} is not "
                        "supported", node)
                self.expr_type(kw.value, scope)
            arg_types()
            return make_list("str")
        if attr in ("partition", "rpartition"):
            if len(args) != 1 or node.keywords:
                raise CompileError(f"str.{attr}() takes one separator", node)
            arg_types()
            return make_tuple(["str", "str", "str"])
        if attr == "splitlines":
            if len(args) > 1:
                raise CompileError("str.splitlines() takes keepends", node)
            arg_types()
            for kw in node.keywords:
                self.expr_type(kw.value, scope)
            return make_list("str")
        if attr in ("removeprefix", "removesuffix", "swapcase",
                    "casefold"):
            if attr in ("swapcase", "casefold"):
                if args or node.keywords:
                    raise CompileError(f"str.{attr}() takes no arguments", node)
            elif len(args) != 1 or node.keywords:
                raise CompileError(f"str.{attr}() takes one argument", node)
            arg_types()
            return "str"
        if attr == "join":
            if len(args) != 1 or node.keywords:
                raise CompileError("str.join() takes one list of strings", node)
            t = self.expr_type(args[0], scope)
            if t != "unknown" and t != make_list("str") and not is_tuple(t):
                raise CompileError("str.join() argument must be list[str]", node)
            return "str"
        if attr in ("startswith", "endswith", "isdigit", "isalpha",
                    "isalnum", "isspace", "islower", "isupper"):
            if attr.startswith("is"):
                if args or node.keywords:
                    raise CompileError(f"str.{attr}() takes no arguments", node)
            else:
                if not (1 <= len(args) <= 3) or node.keywords:
                    raise CompileError(
                        f"str.{attr}() takes prefix[, start[, end]]", node)
                arg_types()
            return "bool"
        if attr in ("find", "rfind", "index", "rindex", "count"):
            if not (1 <= len(args) <= 3) or node.keywords:
                raise CompileError(
                    f"str.{attr}() takes sub[, start[, end]]", node)
            arg_types()
            return "int"
        if attr == "replace":
            if len(args) != 2 or node.keywords:
                raise CompileError("str.replace() takes old and new", node)
            arg_types()
            return "str"
        if attr in ("ljust", "rjust", "center", "zfill"):
            if not (1 <= len(args) <= 2) or node.keywords:
                raise CompileError(f"str.{attr}() takes width and optional fill", node)
            arg_types()
            return "str"
        if attr in ("format", "format_map"):
            arg_types()
            for kw in node.keywords:
                self.expr_type(kw.value, scope)
            return "str"
        if attr == "decode":
            raise CompileError(
                "'str' object has no attribute 'decode' "
                "(bytes.decode() decodes to str)", node)
        if attr == "encode":
            if len(args) > 2:
                raise CompileError(
                    "str.encode() takes encoding and optional errors",
                    node)
            enc_node = args[0] if args else None
            for kw in node.keywords:
                if kw.arg == "encoding":
                    enc_node = kw.value
                elif kw.arg != "errors":
                    raise CompileError(
                        f"str.encode() keyword {kw.arg!r} is not "
                        "supported", node)
            if enc_node is not None and not (
                    isinstance(enc_node, ast.Constant)
                    and isinstance(enc_node.value, str)
                    and enc_node.value.lower().replace("_", "-")
                    in ("utf-8", "utf8", "ascii", "us-ascii")):
                raise CompileError(
                    "str.encode() only supports utf-8/ascii in pyaot",
                    enc_node)
            return "bytes"
        if attr == "format":
            raise CompileError(
                "str.format() is not supported; use an f-string", node)
        raise CompileError(f"unsupported str method .{attr}()", node)

    def bytes_method_type(self, base, attr, node, scope):
        args = node.args
        mutable = base == "bytearray"

        def arg_types():
            return [self.expr_type(a, scope) for a in args]

        def check_bytes_arg(t, what="argument"):
            if not (is_bytes_like(t) or t in ("int", "bool", "unknown")):
                raise CompileError(
                    f"{base}.{attr}() {what} must be bytes-like or int, "
                    f"not {t}", node)

        if attr == "decode":
            if len(args) > 2:
                raise CompileError(
                    "bytes.decode() takes encoding and optional errors",
                    node)
            enc_node = args[0] if args else None
            for kw in node.keywords:
                if kw.arg == "encoding":
                    enc_node = kw.value
                elif kw.arg != "errors":
                    raise CompileError(
                        f"bytes.decode() keyword {kw.arg!r} is not "
                        "supported", node)
            if enc_node is not None and not (
                    isinstance(enc_node, ast.Constant)
                    and isinstance(enc_node.value, str)
                    and enc_node.value.lower().replace("_", "-")
                    in ("utf-8", "utf8", "ascii", "us-ascii")):
                raise CompileError(
                    "bytes.decode() only supports utf-8/ascii in pyaot",
                    enc_node)
            return "str"
        if attr == "hex":
            if len(args) > 2 or node.keywords:
                raise CompileError(
                    "bytes.hex() takes optional sep and bytes_per_sep",
                    node)
            arg_types()
            return "str"
        if attr in ("upper", "lower", "title", "capitalize", "swapcase",
                    "expandtabs"):
            if attr == "expandtabs":
                if len(args) > 1 or node.keywords:
                    raise CompileError(
                        "expandtabs() takes optional tabsize", node)
                arg_types()
            elif args or node.keywords:
                raise CompileError(f"{base}.{attr}() takes no arguments",
                                   node)
            return base
        if attr in ("isdigit", "isalpha", "isalnum", "isspace",
                    "islower", "isupper", "isascii", "istitle"):
            if args or node.keywords:
                raise CompileError(f"{base}.{attr}() takes no arguments",
                                   node)
            return "bool"
        if attr in ("strip", "lstrip", "rstrip"):
            if len(args) > 1 or node.keywords:
                raise CompileError(
                    f"{base}.{attr}() takes optional chars", node)
            for t in arg_types():
                if not (is_bytes_like(t) or t in ("none", "unknown")):
                    raise CompileError(
                        f"{base}.{attr}() chars must be bytes-like",
                        node)
            return base
        if attr in ("split", "rsplit"):
            if len(args) > 2:
                raise CompileError(
                    f"{base}.{attr}() takes sep and maxsplit", node)
            types = arg_types()
            if types and not (is_bytes_like(types[0])
                              or types[0] in ("none", "unknown")):
                raise CompileError(
                    f"{base}.{attr}() separator must be bytes-like",
                    node)
            for kw in node.keywords:
                if kw.arg not in ("sep", "maxsplit"):
                    raise CompileError(
                        f"{base}.{attr}() keyword {kw.arg!r} is not "
                        "supported", node)
                self.expr_type(kw.value, scope)
            return make_list(base)
        if attr == "splitlines":
            if len(args) > 1:
                raise CompileError(
                    "splitlines() takes optional keepends", node)
            arg_types()
            for kw in node.keywords:
                if kw.arg != "keepends":
                    raise CompileError(
                        f"splitlines() keyword {kw.arg!r} is not "
                        "supported", node)
                self.expr_type(kw.value, scope)
            return make_list(base)
        if attr == "join":
            if len(args) != 1 or node.keywords:
                raise CompileError("join() takes one iterable", node)
            t = self.expr_type(args[0], scope)
            if is_list(t):
                if not (is_bytes_like(list_elem_type(t))
                        or list_elem_type(t) == "unknown"):
                    raise CompileError(
                        "join() needs a list of bytes-like values", node)
            elif is_tuple(t):
                pass
            elif t != "unknown":
                raise CompileError(
                    "join() needs a list of bytes-like values in pyaot",
                    node)
            return base
        if attr in ("find", "rfind", "index", "rindex", "count"):
            if not (1 <= len(args) <= 3) or node.keywords:
                raise CompileError(
                    f"{base}.{attr}() takes sub and optional start/end",
                    node)
            types = arg_types()
            check_bytes_arg(types[0], "sub")
            return "int"
        if attr in ("startswith", "endswith"):
            if not (1 <= len(args) <= 3) or node.keywords:
                raise CompileError(
                    f"{base}.{attr}() takes prefix and optional "
                    "start/end", node)
            types = arg_types()
            if not (is_bytes_like(types[0]) or is_tuple(types[0])
                    or types[0] == "unknown"):
                raise CompileError(
                    f"{base}.{attr}() argument must be bytes-like or "
                    "a tuple of bytes-like", node)
            return "bool"
        if attr == "replace":
            if len(args) not in (2, 3) or node.keywords:
                raise CompileError(
                    "replace() takes old, new, and optional count", node)
            types = arg_types()
            for t in types[:2]:
                if not (is_bytes_like(t) or t == "unknown"):
                    raise CompileError(
                        "replace() old/new must be bytes-like", node)
            return base
        if attr in ("center", "ljust", "rjust", "zfill"):
            if attr == "zfill":
                if len(args) != 1 or node.keywords:
                    raise CompileError("zfill() takes width", node)
            elif not (1 <= len(args) <= 2) or node.keywords:
                raise CompileError(
                    f"{base}.{attr}() takes width and optional fill",
                    node)
            types = arg_types()
            if len(types) == 2 and not (is_bytes_like(types[1])
                                        or types[1] == "unknown"):
                raise CompileError(
                    f"{base}.{attr}() fill must be a single byte",
                    node)
            return base
        if attr in ("removeprefix", "removesuffix"):
            if len(args) != 1 or node.keywords:
                raise CompileError(f"{attr}() takes one argument", node)
            types = arg_types()
            if not (is_bytes_like(types[0]) or types[0] == "unknown"):
                raise CompileError(
                    f"{attr}() argument must be bytes-like", node)
            return base
        if attr in ("partition", "rpartition"):
            if len(args) != 1 or node.keywords:
                raise CompileError(f"{attr}() takes sep", node)
            types = arg_types()
            if not (is_bytes_like(types[0]) or types[0] == "unknown"):
                raise CompileError(
                    f"{attr}() separator must be bytes-like", node)
            return make_tuple([base, base, base])
        if mutable and attr in ("append", "insert", "extend", "remove",
                                "clear", "reverse", "copy", "pop"):
            if attr == "append":
                if len(args) != 1 or node.keywords:
                    raise CompileError("append() takes one int", node)
                arg_types()
                return "void"
            if attr == "insert":
                if len(args) != 2 or node.keywords:
                    raise CompileError("insert() takes index and int",
                                       node)
                arg_types()
                return "void"
            if attr == "extend":
                if len(args) != 1 or node.keywords:
                    raise CompileError("extend() takes one iterable",
                                       node)
                t = self.expr_type(args[0], scope)
                if not (is_bytes_like(t) or is_list(t)
                        or t == "unknown"):
                    raise CompileError(
                        "bytearray.extend() needs bytes-like or "
                        "list[int]", node)
                return "void"
            if attr == "remove":
                if len(args) != 1 or node.keywords:
                    raise CompileError("remove() takes one int", node)
                arg_types()
                return "void"
            if attr in ("clear", "reverse"):
                if args or node.keywords:
                    raise CompileError(f"{attr}() takes no arguments",
                                       node)
                return "void"
            if attr == "copy":
                if args or node.keywords:
                    raise CompileError("copy() takes no arguments", node)
                return "bytearray"
            if attr == "pop":
                if len(args) > 1 or node.keywords:
                    raise CompileError(
                        "pop() takes optional index", node)
                arg_types()
                return "int"
        raise CompileError(f"unsupported {base} method .{attr}()", node)

    def dict_method_type(self, base, attr, node, scope):
        value_t = dict_value_type(base)
        if attr == "get":
            if len(node.args) not in (1, 2) or node.keywords:
                raise CompileError(
                    "dict.get() takes a key and an optional default", node)
            if len(node.args) == 1:
                return value_t
            kt = self.expr_type(node.args[0], scope)
            if kt not in (dict_key_type(base), "unknown") and not (
                    dict_key_type(base) == "int" and kt == "bool"):
                raise CompileError(
                    f"dict key must be {dict_key_type(base)}",
                    node.args[0])
            dt = self.expr_type(node.args[1], scope)
            merged = self.promote_type(value_t, dt)
            if merged is None:
                raise CompileError(
                    f"dict.get() default type {dt} does not match value type {value_t}",
                    node)
            return merged
        if attr in ("keys", "values", "items"):
            if node.args or node.keywords:
                raise CompileError(f"dict.{attr}() takes no arguments", node)
            if attr == "keys":
                return make_list(dict_key_type(base))
            if attr == "values":
                return make_list(value_t)
            return make_list(make_tuple([dict_key_type(base), value_t]))
        if attr == "update":
            if len(node.args) != 1 or node.keywords:
                raise CompileError("dict.update() takes exactly one dict argument", node)
            t = self.expr_type(node.args[0], scope)
            if not is_dict(t) and t != "unknown":
                raise CompileError("dict.update() argument must be a dict", node)
            if is_dict(t) and promote(value_t, dict_value_type(t)) is None:
                raise CompileError("dict.update() value types do not match", node)
            return "void"
        if attr == "clear":
            if node.args or node.keywords:
                raise CompileError("dict.clear() takes no arguments", node)
            return "void"
        if attr == "copy":
            if node.args or node.keywords:
                raise CompileError("dict.copy() takes no arguments", node)
            return base
        if attr in ("pop", "setdefault"):
            if len(node.args) not in (1, 2) or node.keywords:
                raise CompileError(
                    f"dict.{attr}() takes a key and an optional default",
                    node)
            if len(node.args) == 1:
                if attr == "pop":
                    return value_t
                raise CompileError(
                    "dict.setdefault() needs a default value in pyaot", node)
            kt = self.expr_type(node.args[0], scope)
            if kt not in (dict_key_type(base), "unknown") and not (
                    dict_key_type(base) == "int" and kt == "bool"):
                raise CompileError(
                    f"dict key must be {dict_key_type(base)}",
                    node.args[0])
            dt = self.expr_type(node.args[1], scope)
            merged = promote(value_t, dt)
            if merged is None:
                raise CompileError(
                    f"dict.{attr}() default type {dt} does not match value type {value_t}",
                    node)
            return merged
        raise CompileError(
            f"unsupported dict method .{attr}() (supported: get, keys, values, "
            "items, update, clear, pop, setdefault)", node)

    def key_function_type(self, func_node, elem_t, scope, node):
        """Return type of applying a lambda/function-name to an element."""
        if isinstance(func_node, ast.Lambda):
            if len(func_node.args.args) != 1 or func_node.args.defaults \
                    or func_node.args.vararg or func_node.args.kwarg:
                raise CompileError(
                    "lambda here must take exactly one parameter", func_node)
            param = func_node.args.args[0].arg
            inner = Scope(scope.module, scope.function,
                          renames={**scope.renames, param: ("", elem_t)})
            return self.expr_type(func_node.body, inner)
        if isinstance(func_node, ast.Name):
            if func_node.id == "len":
                return "int"
            if func_node.id == "str":
                return "str"
            if func_node.id in ("int", "float", "abs"):
                return "float" if func_node.id == "float" or elem_t == "float" else "int"
            fn = None
            if scope.function is not None and func_node.id in scope.function.lambdas:
                fn = scope.function.lambdas[func_node.id]
            elif func_node.id in scope.module.functions:
                fn = scope.module.functions[func_node.id]
            if fn is not None:
                if len(fn.params) != 1:
                    raise CompileError(
                        f"function {func_node.id!r} must take one argument here", node)
                self.set_type(fn.param_types, fn.params[0], elem_t, node,
                              what="parameter")
                return fn.return_type
        func_t = self.expr_type(func_node, scope)
        if is_class(func_t) and self.dunder(func_t, "__call__")[1] is not None:
            _d, method = self.dunder(func_t, "__call__")
            params = method.all_params[1:]
            if not params:
                raise CompileError(
                    "callable here must take one argument", node)
            self.infer_dunder_args(method, [elem_t], node)
            return method.return_type
        raise CompileError(
            "expected a lambda or a function name here", func_node)

    def builtin_type(self, name, node, scope):
        args, kwargs = node.args, node.keywords
        if name == "print":
            for a in args:
                t = self.expr_type(a, scope)
                if t == "void":
                    raise CompileError("cannot print the result of a void call/None", a)
            for kw in kwargs:
                if kw.arg not in ("sep", "end", "file", "flush"):
                    raise CompileError(f"print() keyword {kw.arg!r} is not supported (sep/end/file/flush only)", node)
                t = self.expr_type(kw.value, scope)
                if kw.arg in ("sep", "end") and t not in ("str", "unknown", "none"):
                    raise CompileError(f"print() {kw.arg}= must be a string", kw.value)
                if kw.arg == "file" and t not in ("file", "unknown", "none") \
                        and not is_class(t):
                    raise CompileError(
                        "print() file= must be a text file object "
                        "(sys.stdout/sys.stderr/open(...)/StringIO)", kw.value)
            return "void"
        if kwargs and name != "sorted":
            raise CompileError(f"keyword arguments to {name}() are not supported", node)
        if name == "issubclass":
            return "bool"
        if name == "isinstance":
            if len(args) != 2:
                raise CompileError("isinstance() takes exactly two arguments", node)
            self.expr_type(args[0], scope)
            cls_nodes = args[1].elts if isinstance(args[1], ast.Tuple) \
                else [args[1]]
            for cls_node in cls_nodes:
                if isinstance(cls_node, ast.Name) and cls_node.id in (
                        "int", "float", "bool", "str", "list", "dict",
                        "set", "tuple", "object", "bytes", "bytearray"):
                    continue
                if isinstance(cls_node, ast.Name) and \
                        cls_node.id in EXCEPTIONS and \
                        not self.resolve_class_name(scope.module,
                                                    cls_node.id):
                    continue
                key = None
                if isinstance(cls_node, ast.Name):
                    key = self.resolve_class_name(scope.module, cls_node.id)
                elif isinstance(cls_node, ast.Attribute):
                    chain = resolve_module_attr(cls_node, scope.module,
                                                self.modules)
                    if chain is not None and chain[1] in \
                            self.modules[chain[0]].classes:
                        key = f"{self.modules[chain[0]].prefix}.{chain[1]}"
                if key is None:
                    raise CompileError(
                        "isinstance() second argument must be a class "
                        "defined in this program or a builtin type", node)
            return "bool"
        if name == "type":
            if len(args) == 3:
                raise CompileError(
                    "type(name, bases, dict) dynamic class creation needs "
                    "a Python runtime; not supported in pyaot", node)
            if len(args) != 1:
                raise CompileError("type() takes one argument in pyaot", node)
            self.expr_type(args[0], scope)
            return "typeobj"
        if name == "id":
            if len(args) != 1:
                raise CompileError("id() takes one argument", node)
            self.expr_type(args[0], scope)
            return "int"
        if name == "hash":
            if len(args) != 1 or kwargs:
                raise CompileError("hash() takes one argument", node)
            t = self.expr_type(args[0], scope)
            if is_class(t):
                if self.dunder(t, "__hash__")[1] is not None:
                    self.dunder_return(t, "__hash__", [], node)
                    return "int"
                if self.dunder(t, "__eq__")[1] is not None:
                    raise CompileError(
                        f"unhashable type: {t} defines __eq__ without "
                        "__hash__", node)
                return "int"  # identity hash
            if t in ("int", "bool", "float", "str", "none", "unknown",
                     "bytes"):
                return "int"
            if is_tuple(t):
                return "int"
            raise CompileError(f"unhashable type: {t}", node)
        if name == "callable":
            if len(args) != 1 or kwargs:
                raise CompileError("callable() takes one argument", node)
            if isinstance(args[0], ast.Name) and (
                    args[0].id in scope.module.functions
                    or self.resolve_class_name(scope.module, args[0].id)
                    or args[0].id in BUILTINS):
                return "bool"
            t = self.expr_type(args[0], scope)
            return "bool"
        if name == "iter":
            if len(args) != 1 or kwargs:
                raise CompileError("iter() takes one argument in pyaot", node)
            t = self.expr_type(args[0], scope)
            if t == "unknown":
                return "unknown"
            if t.startswith("iterator:"):
                return t
            if is_class(t):
                if self.dunder(t, "__iter__")[1] is None:
                    raise CompileError(
                        f"{t} is not iterable (define __iter__)", node)
                iter_t = self.dunder_return(t, "__iter__", [], node)
                if is_list(iter_t):
                    return "iterator:" + list_elem_type(iter_t)
                return iter_t
            elem_t = self.iterable_target_types(args[0], scope, node)[0]
            return "iterator:" + elem_t
        if name == "next":
            if not (1 <= len(args) <= 2) or kwargs:
                raise CompileError("next() takes an iterator and optional default", node)
            t = self.expr_type(args[0], scope)
            if t == "unknown":
                if len(args) == 2:
                    self.expr_type(args[1], scope)
                return "unknown"
            if t.startswith("iterator:"):
                elem_t = t[len("iterator:"):]
            elif is_class(t) and self.dunder(t, "__next__")[1] is not None:
                elem_t = self.dunder_return(t, "__next__", [], node)
            else:
                raise CompileError(
                    f"next() argument is not an iterator: {t}", node)
            if len(args) == 2:
                default_t = self.expr_type(args[1], scope)
                merged = self.promote_type(elem_t, default_t)
                return merged if merged is not None else elem_t
            return elem_t
        if name in ("getattr", "hasattr", "setattr"):
            need = {"getattr": (2, 3), "hasattr": (2, 2),
                    "setattr": (3, 3)}[name]
            if not (need[0] <= len(args) <= need[1]):
                raise CompileError(f"{name}() argument count", node)
            obj_t = self.expr_type(args[0], scope)
            if not (isinstance(args[1], ast.Constant)
                    and isinstance(args[1].value, str)):
                raise CompileError(
                    f"{name}() needs a literal attribute name in pyaot",
                    args[1])
            attr = args[1].value
            if name == "hasattr":
                return "bool"
            if not is_class(obj_t):
                raise CompileError(
                    f"{name}() is only supported on class instances",
                    node)
            if name == "setattr":
                self.expr_type(args[2], scope)
                return "void"
            fields = self.all_fields(class_key(obj_t))
            if attr in fields:
                result = fields[attr]
            else:
                _, method = self.find_method(class_key(obj_t), attr)
                if method is not None and method.is_property:
                    result = method.return_type
                elif len(args) == 3:
                    result = self.expr_type(args[2], scope)
                    return result
                else:
                    raise CompileError(
                        f"class has no attribute {attr!r}", node)
            if len(args) == 3:
                dt = self.expr_type(args[2], scope)
                merged = self.promote_type(result, dt)
                return merged if merged is not None else result
            return result
        if name in ("bytes", "bytearray"):
            if len(args) == 0 and not kwargs:
                return name
            if len(args) == 1 and not kwargs:
                t = self.expr_type(args[0], scope)
                if t in ("int", "bool", "bytes", "bytearray", "unknown"):
                    return name
                if is_list(t) and list_elem_type(t) in (
                        "int", "bool", "unknown"):
                    return name
                if is_tuple(t):
                    return name
                if is_class(t) or t.startswith("iterator:"):
                    elem_t = self.iterable_target_types(
                        args[0], scope, node)[0]
                    if elem_t in ("int", "bool", "unknown"):
                        return name
                if t == "str":
                    raise CompileError(
                        f"{name}(str) needs an encoding argument, "
                        f"e.g. {name}(s, 'utf-8')", node)
                raise CompileError(
                    f"{name}() argument must be int, bytes, bytearray, "
                    f"or an iterable of ints, not {t}", node)
            if len(args) == 2 and not kwargs:
                t = self.expr_type(args[0], scope)
                enc = args[1]
                if t != "str":
                    raise CompileError(
                        f"{name}(source, encoding) needs a str source",
                        node)
                if not (isinstance(enc, ast.Constant)
                        and isinstance(enc.value, str)
                        and enc.value.lower().replace("_", "-")
                        in ("utf-8", "utf8", "ascii", "us-ascii")):
                    raise CompileError(
                        f"{name}() only supports utf-8/ascii encoding "
                        "in pyaot", enc)
                return name
            raise CompileError(
                f"{name}() takes at most source and encoding", node)
        if name == "list":
            if len(args) == 0:
                return make_list("unknown")
            if len(args) == 1:
                if isinstance(args[0], ast.GeneratorExp):
                    self.infer_generators(args[0].generators, scope, node)
                    return make_list(self.expr_type(args[0].elt, scope))
                t = self.expr_type(args[0], scope)
                if is_list(t) or t == "unknown":
                    return t
                if is_set(t):
                    return make_list(set_elem_type(t))
                if is_tuple(t):
                    result = "unknown"
                    for e in tuple_elem_types(t):
                        merged = self.promote_type(result, e)
                        if merged is None:
                            raise CompileError(
                                "list() of a heterogeneous tuple is not supported",
                                node)
                        result = merged
                    return make_list(result)
                if t == "str":
                    return make_list("str")
                if is_dict(t):
                    return make_list(dict_key_type(t))
                if is_class(t) or t.startswith("iterator:") \
                        or is_bytes_like(t):
                    return make_list(
                        self.iterable_target_types(args[0], scope, node)[0])
            raise CompileError(
                "list() takes no arguments or one iterable", node)
        if name in ("set", "frozenset"):
            if len(args) == 0:
                return make_set("unknown")
            if len(args) == 1:
                t = self.expr_type(args[0], scope)
                if is_set(t) or t == "unknown":
                    return t
                if is_list(t):
                    return make_set(list_elem_type(t))
                if t == "str":
                    return make_set("str")
                if is_dict(t):
                    return make_set(dict_key_type(t))
                if is_class(t) or t.startswith("iterator:"):
                    return make_set(
                        self.iterable_target_types(args[0], scope, node)[0])
            raise CompileError("set() takes no arguments or one iterable", node)
        if name == "tuple":
            if len(args) == 0:
                return make_tuple([])
            if len(args) == 1:
                t = self.expr_type(args[0], scope)
                if is_tuple(t) or t == "unknown":
                    return t
                if is_list(t):
                    raise CompileError(
                        "tuple(list) is not supported (tuple length must be "
                        "static); use a tuple literal", node)
            raise CompileError("tuple() takes no arguments or one tuple", node)
        if name == "dict":
            if len(args) == 0:
                return make_dict("unknown")
            if len(args) == 1:
                t = self.expr_type(args[0], scope)
                if is_dict(t) or t == "unknown":
                    return t
            raise CompileError("dict() takes no arguments or one dict to copy", node)
        if name in ("sum", "any", "all") or (
                name in ("min", "max") and len(args) == 1):
            if len(args) != 1 and not (name == "sum" and len(args) == 2):
                raise CompileError(f"{name}() takes one iterable", node)
            if kwargs:
                raise CompileError(f"keyword arguments to {name}() are not supported",
                                   node)
            if isinstance(args[0], ast.GeneratorExp):
                self.infer_generators(args[0].generators, scope, node)
                elem_t = self.expr_type(args[0].elt, scope)
            else:
                elem_t = self.iterable_target_types(args[0], scope, node)[0]
            if name in ("any", "all"):
                return "bool"
            if name == "sum":
                if elem_t not in NUMERIC and elem_t != "unknown":
                    raise CompileError("sum() needs numeric elements", node)
                if len(args) == 2:
                    start_t = self.expr_type(args[1], scope)
                    merged = promote(elem_t, start_t)
                    return merged if merged is not None else "unknown"
                return "float" if elem_t == "float" else "int"
            return elem_t
        if name == "sorted":
            if len(args) != 1:
                raise CompileError("sorted() takes one iterable", node)
            elem_t = self.iterable_target_types(args[0], scope, node)[0]
            for kw in kwargs:
                if kw.arg == "reverse":
                    self.expr_type(kw.value, scope)
                elif kw.arg == "key":
                    self.key_function_type(kw.value, elem_t, scope, node)
                else:
                    raise CompileError(
                        f"sorted() keyword {kw.arg!r} is not supported", node)
            return make_list(elem_t)
        if name == "reversed":
            if len(args) != 1 or kwargs:
                raise CompileError("reversed() takes one iterable", node)
            t = self.expr_type(args[0], scope)
            if t == "str":
                return "str"
            elem_t = self.iterable_target_types(args[0], scope, node)[0]
            return make_list(elem_t)
        if name in ("map", "filter"):
            if len(args) != 2 or kwargs:
                raise CompileError(f"{name}() takes a function and an iterable", node)
            elem_t = self.iterable_target_types(args[1], scope, node)[0]
            result_t = self.key_function_type(args[0], elem_t, scope, node)
            return make_list(elem_t if name == "filter" else result_t)
        if name in ("chr", "hex", "oct", "bin"):
            if len(args) != 1 or kwargs:
                raise CompileError(f"{name}() takes one int argument", node)
            t = self.expr_type(args[0], scope)
            if t not in ("int", "bool", "unknown"):
                raise CompileError(f"{name}() argument must be int", node)
            return "str"
        if name == "ord":
            if len(args) != 1 or kwargs:
                raise CompileError("ord() takes one string argument", node)
            t = self.expr_type(args[0], scope)
            if t not in ("str", "unknown"):
                raise CompileError("ord() argument must be str", node)
            return "int"
        if name in ("enumerate", "zip"):
            raise CompileError(
                f"{name}() is only supported as a for-loop/comprehension iterable",
                node)
        if name == "open":
            mode_node = args[1] if len(args) > 1 else None
            for kw in kwargs:
                if kw.arg == "mode":
                    mode_node = kw.value
                elif kw.arg != "encoding":
                    raise CompileError(
                        f"open() keyword {kw.arg!r} is not supported "
                        "in pyaot", node)
            if not (1 <= len(args) <= 2):
                raise CompileError("open() takes a path and optional mode", node)
            for a in args:
                t = self.expr_type(a, scope)
                if t not in ("str", "unknown"):
                    raise CompileError("open() arguments must be strings", node)
            for kw in kwargs:
                self.expr_type(kw.value, scope)
            if mode_node is not None and isinstance(mode_node, ast.Constant) \
                    and isinstance(mode_node.value, str) \
                    and "b" in mode_node.value:
                return "file_bytes"
            return "file"
        if name == "input":
            if len(args) > 1 or kwargs:
                raise CompileError("input() takes an optional prompt", node)
            if args:
                self.expr_type(args[0], scope)
            return "str"
        types = [self.expr_type(a, scope) for a in args]
        if name == "range":
            raise CompileError("range() is only supported as a for-loop iterable", node)
        if name == "len":
            if len(args) != 1 or (types[0] not in ("str", "unknown")
                                  and not is_bytes_like(types[0])
                                  and not is_dict(types[0]) and not is_list(types[0])
                                  and not is_set(types[0]) and not is_tuple(types[0])
                                  and not (is_class(types[0]) and self.find_method(
                                      class_key(types[0]), "__len__")[1] is not None)):
                raise CompileError(
                    "len() takes one string, list, dict, set, tuple, or "
                    "class with __len__ argument", node)
            return "int"
        if name in ("int", "float", "str", "bool"):
            if name == "int" and len(args) == 2:
                if types[0] not in ("str", "bytes", "bytearray",
                                    "unknown"):
                    raise CompileError(
                        "int(x, base) needs a str/bytes x", node)
                return "int"
            if len(args) != 1:
                raise CompileError(f"{name}() takes exactly one argument in pyaot", node)
            if types[0] == "void":
                raise CompileError(f"{name}() of a void call", node)
            if name in ("int", "float") and is_class(types[0]):
                dunders = ("__int__", "__index__", "__trunc__") \
                    if name == "int" else ("__float__", "__int__", "__index__")
                for d in dunders:
                    if self.dunder(types[0], d)[1] is not None:
                        self.dunder_return(types[0], d, [], node)
                        return name
                raise CompileError(
                    f"{name}() of {types[0]} needs {dunders[0]} on the class",
                    node)
            if name in ("int", "float") and (is_dict(types[0])
                                             or types[0] == "none"
                                             or is_list(types[0])):
                raise CompileError(f"{name}() of {types[0]} is not supported", node)
            return name
        if name == "repr":
            if len(args) != 1 or types[0] == "void":
                raise CompileError("repr() takes exactly one argument", node)
            return "str"
        if name == "abs":
            if len(args) != 1:
                raise CompileError("abs() takes one argument", node)
            if is_class(types[0]):
                if self.dunder(types[0], "__abs__")[1] is None:
                    raise CompileError(
                        f"abs() of {types[0]} needs __abs__ on the class",
                        node)
                return self.dunder_return(types[0], "__abs__", [], node)
            if types[0] not in NUMERIC | {"unknown"}:
                raise CompileError("abs() takes one numeric argument", node)
            return "int" if types[0] in ("int", "bool") else types[0]
        if name in ("min", "max"):
            if len(args) != 2:
                raise CompileError(f"{name}() takes exactly two arguments in pyaot", node)
            merged = promote(types[0], types[1])
            if merged is None or merged not in NUMERIC | {"str", "unknown"}:
                raise CompileError(f"{name}() arguments must both be numeric or both be strings", node)
            return merged
        if name == "round":
            if len(args) == 1 and types[0] in NUMERIC | {"unknown"}:
                return "int"
            if len(args) == 2 and types[0] in NUMERIC | {"unknown"} \
                    and types[1] in ("int", "bool", "unknown"):
                return "float"
            raise CompileError("round() takes a number and optional int ndigits", node)
        raise CompileError(f"unsupported builtin {name!r}", node)



def _valid_format_spec(spec):
    import re
    return bool(re.fullmatch(r"(\d+)?(\.\d+)?[feg%]?", spec)) and spec != ""


class _FormatMapArgs(dict):
    """kw_args stand-in for format_map: any name resolves via lookup."""

    def __init__(self, lookup):
        super().__init__()
        self._lookup = lookup

    def __contains__(self, key):
        return True

    def __getitem__(self, key):
        return self._lookup(key)


class CodeGenerator:
    def __init__(self, compiler):
        self.c = compiler
        self.lines = []
        self.temp_id = 0
        self.loop_stack = []
        self.try_stack = []  # prev-handler var names, innermost last
        self._extra_decls = []
        # (class key, method name) pairs needing a dispatch function:
        # some strict subclass overrides the method.
        self.dispatches = set()
        for info in compiler.classes.values():
            method_names = set()
            for cand in compiler.class_hierarchy(info.key):
                method_names.update(cand.methods)
            for name in method_names:
                if name == "__init__":
                    continue
                _d, _m = compiler.find_method(info.key, name)
                for sub in compiler.classes.values():
                    if sub.key != info.key \
                            and compiler.is_subclass(sub.key, info.key) \
                            and (name in sub.methods
                                 or (_m is not None
                                     and _m.is_classmethod)):
                        self.dispatches.add((info.key, name))
                        break
        # Field layout for multiple inheritance: each class struct
        # holds its flattened MRO fields, but a base method may run on
        # a derived instance whose field offsets differ. Field access
        # therefore goes through a per-class offset table indexed by
        # _tid and a global slot per field name. Storage type per name
        # is the promoted type across all classes declaring it
        # (void * when incompatible), so offsets are type-consistent.
        self.field_slots = {}
        self.field_storage = {}
        for info in sorted(compiler.classes.values(), key=lambda i: i.tid):
            for fname, ftype in compiler.all_fields(info.key).items():
                if fname not in self.field_slots:
                    self.field_slots[fname] = len(self.field_slots)
                    self.field_storage[fname] = ftype
                else:
                    merged = compiler.promote_type(
                        self.field_storage[fname], ftype)
                    self.field_storage[fname] = merged \
                        if merged is not None else "void *"
        self.super_dispatches = {}  # (after_key, attr, ref c_name) -> ref method
        self.super_var_dispatches = {}  # (after_key, attr) -> type
        self._collect_super_dispatches()

    def field_ref(self, obj_code, attr, ftype):
        slot = self.field_slots[attr]
        return (f"(*({c_type(ftype)} *)py_field_ptr((void *)({obj_code}), "
                f"{slot}))")

    def field_storage_type(self, fname):
        t = self.field_storage.get(fname, "int")
        return "void *" if t == "void *" else c_type(t if t != "unknown" else "int")

    def temp(self, prefix="t"):
        self.temp_id += 1
        return f"_{prefix}{self.temp_id}"

    def emit(self, indent, text=""):
        self.lines.append("    " * indent + text if text else "")

    def extra_decl(self, decl):
        self._extra_decls.append(decl)

    def cast(self, code, from_t, to_t):
        if from_t == "notimpl" and to_t not in (None, "unknown", "notimpl"):
            zero = c_zero(to_t) if to_t != "str" else '""'
            if is_class(to_t) or is_dict(to_t) or is_list(to_t) \
                    or is_set(to_t) or is_tuple(to_t) or to_t in (
                        "str", "re_pattern", "re_match", "hash", "file",
                        "warnings_ctx") or to_t.startswith("iterator:"):
                zero = f"({c_type(to_t)})NULL"
            return f"((void)({code}), {zero})"
        if from_t == "none" and to_t not in (None, "unknown", "none"):
            if is_class(to_t) or is_dict(to_t) or is_list(to_t) \
                    or is_set(to_t) or is_tuple(to_t) or to_t in (
                        "str", "re_pattern", "re_match", "hash", "file",
                        "warnings_ctx"):
                return f"({c_type(to_t)})NULL"
            return "0"
        if from_t == to_t or to_t in (None, "unknown") or from_t == "unknown":
            return code
        if is_class(to_t) and (is_class(from_t) or from_t == "void *"):
            return f"({c_type(to_t)})({code})"
        if (is_class(to_t) or is_list(to_t) or is_dict(to_t)
                or is_set(to_t) or is_tuple(to_t)) \
                and from_t in NUMERIC:
            return f"({c_type(to_t)})(uintptr_t)({code})"
        if (is_class(to_t) or is_list(to_t) or is_dict(to_t)
                or is_set(to_t) or is_tuple(to_t)) and from_t == "str":
            return f"({c_type(to_t)})(void *)({code})"
        if to_t == "float" and from_t in NUMERIC:
            return f"(double)({code})"
        if to_t == "int" and from_t in NUMERIC:
            return f"(long long)({code})"
        if to_t == "bool" and from_t in NUMERIC:
            return f"(({code}) != 0)"
        return code

    # ---------- names ----------
    def c_name(self, scope, name, node):
        if name in scope.renames:
            return scope.renames[name][0]
        c = self.c
        if scope.function is not None:
            fn = scope.function
            if name in fn.all_params or (name in fn.locals
                                     and name not in fn.declared_globals):
                return f"v_{name}"
        module = scope.module
        if name in module.module_vars:
            return f"g_{module.prefix}_{name}"
        if name in module.from_imports:
            target, orig = module.from_imports[name]
            if target not in SHIM_MODULES \
                    and orig in c.modules[target].module_vars:
                # Snapshot taken at import time (CPython binding).
                return f"g_{module.prefix}_{name}"
        raise CompileError(f"undefined name {name!r}", node)

    def declared_type(self, scope, name, node):
        t = self.c.lookup_type(scope, name)
        if t == "unknown":
            raise CompileError(
                f"cannot infer the type of {name!r}; add an annotation "
                f"like `{name}: int = ...`", node)
        return t

    def target_type(self, target, scope, node):
        if isinstance(target, ast.Name):
            return self.declared_type(scope, target.id, target)
        if isinstance(target, ast.Attribute):
            return self.c.attribute_type(target, scope)
        if isinstance(target, ast.Subscript):
            return self.c.check_subscript_target(target, scope)
        return "unknown"

    # ---------- program ----------
    def generate(self):
        c = self.c
        self.lines.append("/* Generated by pyaot from Python source. */")
        self.lines.append(C_RUNTIME)
        # Class structs, bases first (fields are a common prefix, so a
        # derived pointer can be cast to a base pointer).
        infos = sorted(c.classes.values(),
                       key=lambda i: len(c.class_hierarchy(i.key)))
        for info in infos:
            self.lines.append(f"struct {info.struct_name} {{")
            self.lines.append("    int _tid;")
            for fname, ftype in c.all_fields(info.key).items():
                self.lines.append(
                    f"    {self.field_storage_type(fname)} f_{fname};")
            self.lines.append("};")
        if infos:
            self.lines.append("")
            nslots = max(1, len(self.field_slots))
            max_tid = max(i.tid for i in infos)
            self.lines.append(
                f"static const int py_field_offsets[{max_tid + 1}]"
                f"[{nslots}] = {{")
            by_tid = {i.tid: i for i in infos}
            for tid in range(max_tid + 1):
                info = by_tid.get(tid)
                cells = []
                for fname, slot in sorted(self.field_slots.items(),
                                          key=lambda kv: kv[1]):
                    if info is not None and fname in c.all_fields(info.key):
                        cells.append(
                            f"(int)offsetof(struct {info.struct_name}, "
                            f"f_{fname})")
                    else:
                        cells.append("0")
                self.lines.append("    {" + ", ".join(cells or ["0"]) + "},")
            self.lines.append("};")
            self.lines.append(
                "static PYAOT_UNUSED void *py_field_ptr(void *obj, int slot) {")
            self.lines.append(
                "    return (char *)obj + "
                "py_field_offsets[*(int *)obj][slot];")
            self.lines.append("}")
            self.lines.append("")
        # Globals: module variables and class variables, plus
        # circular-import state: per-module init state (0 unstarted,
        # 1 initializing/partial, 2 done) and per-name defined flags
        # so partial-initialization reads raise like CPython.
        for module in c.module_order:
            self.lines.append(
                f"static int g_init_state_{module.prefix} = 0;")
            for name in list(module.module_vars) + list(module.functions) \
                    + list(module.classes):
                self.lines.append(
                    f"static int g_def_{module.prefix}_{name} = 0;")
            for bind, (target, orig) in module.from_imports.items():
                if target in c.modules and \
                        orig in c.modules[target].module_vars:
                    t = c.modules[target].module_vars[orig]
                    if t == "unknown":
                        t = "int"
                    init = '""' if t == "str" else c_zero(t)
                    self.lines.append(
                        f"static {c_type(t)} g_{module.prefix}_{bind} "
                        f"= {init};")
            for name, t in module.module_vars.items():
                if t == "unknown":
                    raise CompileError(
                        f"cannot infer the type of variable {name!r} in "
                        f"module {module.name!r}; add an annotation")
                init = '""' if t == "str" else c_zero(t)
                self.lines.append(
                    f"static {c_type(t)} g_{module.prefix}_{name} = {init};")
            for info in module.classes.values():
                for vname, vtype in info.class_vars.items():
                    init = '""' if vtype == "str" else c_zero(vtype)
                    self.lines.append(
                        f"static {c_type(vtype)} "
                        f"g_{module.prefix}_{info.name}_{vname} = {init};")
        for fn in c.all_functions():
            for param in fn.defaults:
                t = fn.param_types[param]
                init = '""' if t == "str" else c_zero(t)
                self.lines.append(
                    f"static {c_type(t)} g_default_{fn.c_name}_{param} = {init};")
        self.lines.append("")
        # Prototypes.
        for info in infos:
            self.lines.append(self.constructor_signature(info) + ";")
        for key, name in sorted(self.dispatches):
            self.lines.append(self.dispatch_signature(key, name) + ";")
        for (after, attr, _cn), method in sorted(
                self.super_dispatches.items()):
            self.lines.append(
                self.super_dispatch_signature(after, attr, method) + ";")
        for (after, attr), t in sorted(self.super_var_dispatches.items()):
            self.lines.append(
                self.super_var_signature(after, attr, t) + ";")
        for info in infos:
            for attr in sorted(self._visible_class_vars(info.key)):
                self.lines.append(
                    self.classvar_signature(info, attr) + ";")
        for fn in c.all_functions():
            self.lines.append(self.signature(fn) + ";")
        for module in c.module_order:
            self.lines.append(f"static void init_{module.prefix}(void);")
        self.lines.append("")
        for info in infos:
            self.gen_constructor(info)
            self.lines.append("")
        for key, name in sorted(self.dispatches):
            self.gen_dispatch(key, name)
            self.lines.append("")
        for (after, attr, _cn), method in sorted(
                self.super_dispatches.items()):
            self.gen_super_dispatch(after, attr, method)
        for (after, attr), t in sorted(self.super_var_dispatches.items()):
            self.gen_super_var_dispatch(after, attr, t)
        for info in infos:
            for attr in sorted(self._visible_class_vars(info.key)):
                self.gen_classvar_dispatch(info, attr)
            self.lines.append("")
        for fn in c.all_functions():
            self.gen_function(fn)
            self.lines.append("")
        for module in c.module_order:
            self.gen_module_init(module)
            self.lines.append("")
        self.lines.append("int main(int argc, char **argv) {")
        self.emit(1, "py_argc = argc; py_argv = argv;")
        self.emit(1, f"init_{c.entry.prefix}();")
        self.emit(1, "return 0;")
        self.lines.append("}")
        return "\n".join(self.lines) + "\n"

    def signature(self, fn):
        params = ", ".join(
            f"{c_type(fn.param_types[p])} v_{p}" for p in fn.all_params) or "void"
        return f"static PYAOT_UNUSED {c_type(fn.return_type)} {fn.c_name}({params})"

    def constructor_signature(self, info):
        _, init = self.c.find_method(info.key, "__init__")
        if init is None:
            params = "void"
        else:
            params = ", ".join(
                f"{c_type(init.param_types[p])} v_{p}"
                for p in init.all_params[1:]) or "void"
        return (f"static PYAOT_UNUSED struct {info.struct_name} *"
                f"new_{info.module.prefix}_{info.name}({params})")

    def gen_constructor(self, info):
        c = self.c
        defining, init = c.find_method(info.key, "__init__")
        self.lines.append(self.constructor_signature(info) + " {")
        abstract = []
        seen = set()
        for klass in c.class_hierarchy(info.key):
            for mname in klass.methods:
                if mname in seen:
                    continue
                seen.add(mname)
                _d, impl = c.find_method(info.key, mname)
                if impl is not None and impl.is_abstract:
                    abstract.append(mname)
        if abstract:
            names = ", ".join(f"'{n}'" for n in sorted(abstract))
            noun = "method" if len(abstract) == 1 else "methods"
            msg = (f"TypeError: Can't instantiate abstract class "
                   f"{info.name} without an implementation for "
                   f"abstract {noun} {names}")
            self.emit(1, f"py_die({c_escape(msg)});")
        self.emit(1, f"struct {info.struct_name} *self = "
                     f"(struct {info.struct_name} *)calloc(1, sizeof *self);")
        self.emit(1, 'if (!self) py_die("MemoryError");')
        self.emit(1, f"self->_tid = {info.tid};")
        for fname, ftype in c.all_fields(info.key).items():
            if ftype == "str":
                self.emit(1, f'self->f_{fname} = "";')
            elif is_list(ftype):
                self.emit(1, f"self->f_{fname} = py_list_new();")
            elif is_dict(ftype):
                self.emit(1, f"self->f_{fname} = "
                         f"py_dict_new_kind({dict_key_kind(dict_key_type(ftype))});")
        if init is not None:
            args = ", ".join(
                [f"(struct {defining.struct_name} *)self"] +
                [f"v_{p}" for p in init.all_params[1:]])
            self.emit(1, f"{init.c_name}({args});")
        self.emit(1, "return self;")
        self.lines.append("}")

    def dispatch_signature(self, key, name):
        info = self.c.classes[key]
        _, method = self.c.find_method(key, name)
        params = [f"struct {info.struct_name} *v_self"]
        if method.is_classmethod:
            params.append("char *v_cls")
        params += [
            f"{c_type(method.param_types[p])} v_{p}" for p in method.all_params[1:]]
        return (f"static PYAOT_UNUSED {c_type(method.return_type)} "
                f"dispatch_{info.module.prefix}_{info.name}_{name}"
                f"({', '.join(params)})")

    def dispatch_args(self, method, impl, self_arg):
        rest = impl.all_params if impl.is_static else impl.all_params[1:]
        args = list(self_arg)
        for p, q in zip(method.all_params[1:], rest):
            args.append(self.cast(f"v_{p}", method.param_types[p],
                                  impl.param_types[q]))
        # Override may add extra parameters with defaults
        # (e.g. datetime.isoformat(sep, timespec) over date's).
        for q in rest[len(method.all_params) - 1:]:
            if q in impl.defaults:
                code, t = self.gen_expr(impl.defaults[q],
                                        Scope(impl.module))
                args.append(self.cast(code, t, impl.param_types[q]))
            else:
                args.append(c_zero(impl.param_types[q]))
        return ", ".join(args)

    def gen_dispatch(self, key, name):
        c = self.c
        info = c.classes[key]
        _, method = c.find_method(key, name)
        self.lines.append(self.dispatch_signature(key, name) + " {")
        self.emit(1, "switch (v_self->_tid) {")
        for sub in c.classes.values():
            if sub.key == key or not c.is_subclass(sub.key, key):
                continue
            defining, impl = c.find_method(sub.key, name)
            if defining is None:
                continue
            if defining.key == key and not impl.is_classmethod:
                continue
            # Only emit a case for the class that defines the override;
            # subclasses inheriting it share the defining class's tid
            # check via their own case below.
            if impl.is_classmethod:
                self_arg = [c_escape(sub.name)]
            elif impl.is_static:
                self_arg = []
            else:
                self_arg = [f"(struct {defining.struct_name} *)v_self"]
            args = self.dispatch_args(method, impl, self_arg)
            call = f"{impl.c_name}({args})"
            if method.return_type != "void":
                call = "return " + self.cast(call, impl.return_type,
                                              method.return_type)
            self.emit(1, f"case {sub.tid}: {call};"
                         + ("" if method.return_type != "void" else " return;"))
        self.emit(1, "default: break;")
        self.emit(1, "}")
        defining, impl = c.find_method(key, name)
        if impl.is_classmethod:
            self_arg = ["v_cls"]
        elif impl.is_static:
            self_arg = []
        else:
            self_arg = [f"(struct {defining.struct_name} *)v_self"]
        args = self.dispatch_args(method, impl, self_arg)
        call = f"{impl.c_name}({args})"
        if method.return_type != "void":
            self.emit(1, f"return {self.cast(call, impl.return_type, method.return_type)};")
        else:
            self.emit(1, f"{call};")
        self.lines.append("}")

    def _collect_super_dispatches(self):
        """Scan method bodies for super(...).attr(...) calls and
        register a runtime dispatch per (after-class, attr, signature).
        Cooperative MI needs the actual instance class's MRO, so the
        implementation cannot always be chosen statically."""
        c = self.c
        scopes = [(Scope(fn.module, fn), fn.node)
                  for fn in c.all_functions()]
        scopes += [(Scope(m), m.tree) for m in c.module_order]
        for scope, root in scopes:
            for node in ast.walk(root):
                if isinstance(node, ast.Attribute) and \
                        isinstance(node.value, ast.Call) and \
                        isinstance(node.value.func, ast.Name) and \
                        node.value.func.id == "super":
                    try:
                        after, start, _sn, _ca, _d, method = \
                            c.super_method(scope, node.value, node.attr)
                    except CompileError:
                        continue
                    if method is not None and method.is_property:
                        key = (after, node.attr, method.c_name)
                        self.super_dispatches[key] = method
                    else:
                        owner = c.find_class_var_after(
                            after, start, node.attr)
                        if owner is not None:
                            self.super_var_dispatches[
                                (after, node.attr)] = \
                                owner.class_vars[node.attr]
                    continue
                if not isinstance(node, ast.Call) \
                        or not isinstance(node.func, ast.Attribute):
                    continue
                obj = node.func.value
                if not (isinstance(obj, ast.Call)
                        and isinstance(obj.func, ast.Name)
                        and obj.func.id == "super"):
                    continue
                try:
                    after, _start, _sn, _ca, _d, method = \
                        c.super_method(scope, obj, node.func.attr)
                except CompileError:
                    continue  # reported during inference/codegen
                if method is None:
                    continue
                key = (after, node.func.attr, method.c_name)
                self.super_dispatches[key] = method

    def super_dispatch_name(self, after, attr, method):
        info = self.c.classes[after]
        return (f"superdispatch_{info.module.prefix}_{info.name}_"
                f"{attr}_{method.c_name}")

    def super_dispatch_signature(self, after, attr, method):
        params = ["void *v_self", "char *v_cls"]
        params += [f"{c_type(method.param_types[p])} v_{p}"
                   for p in method.all_params[1:]]
        return (f"static PYAOT_UNUSED {c_type(method.return_type)} "
                f"{self.super_dispatch_name(after, attr, method)}"
                f"({', '.join(params)})")

    def gen_super_dispatch(self, after, attr, method):
        c = self.c
        self.lines.append(
            self.super_dispatch_signature(after, attr, method) + " {")
        self.emit(1, "(void)v_cls;")
        self.emit(1, "switch (v_self ? *(int *)v_self : 0) {")
        for sub in sorted(c.classes.values(), key=lambda i: i.tid):
            if after not in sub.mro:
                continue
            defining, impl = c.find_method_after(after, sub.key, attr)
            if impl is None:
                continue
            if impl.is_classmethod:
                self_arg = [c_escape(sub.name)]
            elif impl.is_static:
                self_arg = []
            else:
                self_arg = [f"(struct {defining.struct_name} *)v_self"]
            args = self.dispatch_args(method, impl, self_arg)
            call = f"{impl.c_name}({args})"
            if method.return_type != "void":
                call = "return " + self.cast(call, impl.return_type,
                                              method.return_type)
                self.emit(1, f"case {sub.tid}: {call};")
            else:
                self.emit(1, f"case {sub.tid}: {call}; return;")
        self.emit(1, "default: break;")
        self.emit(1, "}")
        msg = (f"AttributeError: 'super' object has no attribute "
               f"{attr!r}")
        self.emit(1, f"py_die({c_escape(msg)});")
        if method.return_type != "void":
            self.emit(1, f"return {c_zero(method.return_type)};")
        self.lines.append("}")

    def super_var_signature(self, after, attr, t):
        info = self.c.classes[after]
        return (f"static PYAOT_UNUSED {c_type(t)} "
                f"supervar_{info.module.prefix}_{info.name}_{attr}"
                f"(void *v_self)")

    def gen_super_var_dispatch(self, after, attr, t):
        c = self.c
        self.lines.append(self.super_var_signature(after, attr, t) + " {")
        self.emit(1, "switch (v_self ? *(int *)v_self : 0) {")
        for sub in sorted(c.classes.values(), key=lambda i: i.tid):
            if after not in sub.mro:
                continue
            owner = c.find_class_var_after(after, sub.key, attr)
            if owner is None:
                continue
            code = f"g_{owner.module.prefix}_{owner.name}_{attr}"
            self.emit(1, f"case {sub.tid}: return "
                         f"{self.cast(code, owner.class_vars[attr], t)};")
        self.emit(1, "default: break;")
        self.emit(1, "}")
        msg = f"AttributeError: 'super' object has no attribute {attr!r}"
        self.emit(1, f"py_die({c_escape(msg)});")
        self.emit(1, f"return {c_zero(t)};")
        self.lines.append("}")

    def _visible_class_vars(self, key):
        names = {}
        for info in self.c.class_hierarchy(key):
            for attr, t in info.class_vars.items():
                names.setdefault(attr, t)
        return names

    def classvar_signature(self, info, attr):
        t = self._visible_class_vars(info.key)[attr]
        return (f"static PYAOT_UNUSED {c_type(t)} "
                f"classvar_{info.module.prefix}_{info.name}_{attr}"
                f"(void *v_self)")

    def gen_classvar_dispatch(self, info, attr):
        c = self.c
        t = self._visible_class_vars(info.key)[attr]
        self.lines.append(self.classvar_signature(info, attr) + " {")
        self.emit(1, "switch (v_self ? *(int *)v_self : 0) {")
        for sub in sorted(c.classes.values(), key=lambda i: i.tid):
            if not c.is_subclass(sub.key, info.key):
                continue
            owner = c.find_class_var(sub.key, attr)
            if owner is None:
                continue
            code = f"g_{owner.module.prefix}_{owner.name}_{attr}"
            self.emit(1, f"case {sub.tid}: return "
                         f"{self.cast(code, owner.class_vars[attr], t)};")
        self.emit(1, "default: break;")
        self.emit(1, "}")
        owner = c.find_class_var(info.key, attr)
        code = f"g_{owner.module.prefix}_{owner.name}_{attr}"
        self.emit(1, f"return {self.cast(code, owner.class_vars[attr], t)};")
        self.lines.append("}")

    def gen_function(self, fn):
        scope = Scope(fn.module, fn)
        body_lines = self._capture_body(lambda: self.gen_stmts(fn.node.body, scope, 1))
        self.lines.append(self.signature(fn) + " {")
        for name, t in fn.locals.items():
            if t == "unknown":
                raise CompileError(
                    f"cannot infer the type of local {name!r} in {fn.name}(); "
                    "add an annotation", fn.node)
            if is_list(t) or is_set(t) or is_tuple(t):
                init = "py_list_new()"
            elif is_dict(t):
                init = f"py_dict_new_kind({dict_key_kind(dict_key_type(t))})"
            elif t == "str":
                init = '""'
            else:
                init = c_zero(t)
            self.emit(1, f"{c_type(t)} v_{name} = {init};")
            self.emit(1, f"(void)v_{name};")
        for param in fn.all_params:
            self.emit(1, f"(void)v_{param};")
        for decl in self._extra_decls:
            self.emit(1, decl)
            m = re.search(r"\*?(\w+);$", decl)
            if m:
                self.emit(1, f"(void){m.group(1)};")
        self._extra_decls = []
        if fn.is_generator:
            self.emit(1, "List *_gen_result = py_list_new();")
        self.lines.extend(body_lines)
        if fn.is_generator:
            self.emit(1, "return _gen_result;")
        elif fn.return_type != "void":
            self.emit(1, f"return {c_zero(fn.return_type)};")
        self.lines.append("}")

    def _capture_body(self, gen):
        saved, self.lines = self.lines, []
        saved_decls, self._extra_decls = self._extra_decls, []
        try:
            gen()
            return self.lines
        finally:
            body, self.lines = self.lines, saved
            self._captured_body = body
            decls, self._extra_decls = self._extra_decls, saved_decls
            self._extra_decls.extend(decls)

    def gen_module_init(self, module):
        scope = Scope(module)
        body = list(module.tree.body)
        body_lines = self._capture_body(lambda: self.gen_stmts(body, scope, 1))
        self.lines.append(f"static void init_{module.prefix}(void) {{")
        # Re-entrant like CPython: importing a partially initialized
        # module returns it as-is; a failed init resets state so a
        # later import retries (CPython removes it from sys.modules).
        self.emit(1, f"if (g_init_state_{module.prefix} != 0) return;")
        self.emit(1, f"g_init_state_{module.prefix} = 1;")
        self.emit(1, "{")
        self.emit(2, "jmp_buf _init_buf;")
        self.emit(2, "jmp_buf *_init_prev = py_handler;")
        self.emit(2, "py_handler = &_init_buf;")
        self.emit(2, "if (setjmp(_init_buf) != 0) {")
        self.emit(3, "py_handler = _init_prev;")
        self.emit(3, f"g_init_state_{module.prefix} = 0;")
        self.emit(3, "py_die_obj(py_exc_msg, py_exc_obj);")
        self.emit(2, "}")
        for name, t in module.module_vars.items():
            if is_list(t):
                self.emit(1, f"if (!g_{module.prefix}_{name}) "
                             f"g_{module.prefix}_{name} = py_list_new();")
            elif is_dict(t):
                self.emit(1, f"if (!g_{module.prefix}_{name}) "
                             f"g_{module.prefix}_{name} = "
                             f"py_dict_new_kind({dict_key_kind(dict_key_type(t))});")
        for decl in self._extra_decls:
            self.emit(1, decl)
            m = re.search(r"\*?(\w+);$", decl)
            if m:
                self.emit(1, f"(void){m.group(1)};")
        self._extra_decls = []
        for line in body_lines:
            self.lines.append("    " + line if line else line)
        self.emit(2, "py_handler = _init_prev;")
        self.emit(1, "}")
        self.emit(1, f"g_init_state_{module.prefix} = 2;")
        self.lines.append("}")

    def defined_check(self, module, name, error):
        """C expression fragment: die with error if module.name is
        not yet defined (partial initialization)."""
        return (f"(g_def_{module.prefix}_{name} ? 0 : "
                f"(py_die({c_escape(error)}), 0))")

    # ---------- statements ----------
    def gen_stmts(self, stmts, scope, indent):
        for stmt in stmts:
            self.gen_stmt(stmt, scope, indent)

    def gen_block(self, stmts, scope, indent):
        if not stmts:
            self.emit(indent, ";")
        else:
            self.gen_stmts(stmts, scope, indent)

    def gen_stmt(self, node, scope, indent):
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Yield):
            fn = scope.function
            elem_t = list_elem_type(fn.return_type)
            suffix = list_suffix(elem_t)
            if node.value.value is None:
                code, t = "NULL", "none"
            else:
                code, t = self.gen_expr(node.value.value, scope)
            value = self.cast(code, t, elem_t)
            if suffix == "p":
                value = f"(void *)({value})"
            self.emit(indent, f"py_list_append_{suffix}(_gen_result, {value});")
        elif isinstance(node, ast.Expr) and isinstance(node.value, ast.YieldFrom):
            code, t = self.gen_expr(node.value.value, scope)
            if is_list(t) or is_set(t) or is_tuple(t):
                self.emit(indent, f"py_list_extend(_gen_result, {code});")
            elif t == "str":
                tmp, idx = self.temp("str"), self.temp("i")
                self.emit(indent, "{")
                self.emit(indent + 1, f"char *{tmp} = {code};")
                self.emit(indent + 1,
                          f"for (long long {idx} = 0; {tmp}[{idx}] != '\\0'; {idx}++)")
                self.emit(indent + 2,
                          f"py_list_append_s(_gen_result, py_str_index({tmp}, {idx}));")
                self.emit(indent, "}")
            else:
                raise CompileError(f"yield from {t} is not supported", node)
        elif isinstance(node, ast.Expr):
            self.gen_expr_stmt(node.value, scope, indent)
        elif isinstance(node, ast.Assign):
            self.gen_assign(node.targets, node.value, scope, indent, node)
        elif isinstance(node, ast.AnnAssign):
            if node.value is not None:
                self.gen_assign([node.target], node.value, scope, indent, node)
        elif isinstance(node, ast.AugAssign):
            self.gen_aug_assign(node, scope, indent)
        elif isinstance(node, ast.If):
            code, t = self.gen_expr(node.test, scope)
            self.emit(indent, f"if ({self.truthy(code, t)}) {{")
            self.gen_block(node.body, scope, indent + 1)
            if node.orelse:
                self.emit(indent, "} else {")
                self.gen_block(node.orelse, scope, indent + 1)
            self.emit(indent, "}")
        elif isinstance(node, ast.While):
            self.gen_loop(node, scope, indent, kind="while")
        elif isinstance(node, ast.For):
            self.gen_loop(node, scope, indent, kind="for")
        elif isinstance(node, ast.Return):
            fn = scope.function
            if node.value is None or (isinstance(node.value, ast.Constant)
                                      and node.value.value is None):
                for prev in reversed(self.try_stack):
                    self.emit(indent, f"py_handler = {prev};")
                if fn is not None and fn.is_generator:
                    self.emit(indent, "return _gen_result;")
                elif fn is not None and fn.return_type != "void":
                    self.emit(indent, f"return {c_zero(fn.return_type)};")
                else:
                    self.emit(indent, "return;")
            else:
                code, t = self.gen_expr(node.value, scope)
                if fn is not None:
                    code = self.cast(code, t, fn.return_type)
                if self.try_stack:
                    tmp = self.temp("ret")
                    ret_t = fn.return_type if fn is not None else t
                    self.emit(indent, "{")
                    self.emit(indent + 1, f"{c_type(ret_t)} {tmp} = {code};")
                    for prev in reversed(self.try_stack):
                        self.emit(indent + 1, f"py_handler = {prev};")
                    self.emit(indent + 1, f"return {tmp};")
                    self.emit(indent, "}")
                else:
                    self.emit(indent, f"return {code};")
        elif isinstance(node, ast.Break):
            if not self.loop_stack:
                raise CompileError("break outside a loop", node)
            flag = self.loop_stack[-1]
            if flag:
                self.emit(indent, f"{flag} = 0;")
            for prev in reversed(self.try_stack):
                self.emit(indent, f"py_handler = {prev};")
            self.emit(indent, "break;")
        elif isinstance(node, ast.Continue):
            if not self.loop_stack:
                raise CompileError("continue outside a loop", node)
            for prev in reversed(self.try_stack):
                self.emit(indent, f"py_handler = {prev};")
            self.emit(indent, "continue;")
        elif isinstance(node, ast.Delete):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    t = self.declared_type(scope, target.id, target)
                    self.emit(
                        indent,
                        f"{self.c_name(scope, target.id, target)} = "
                        f"{c_zero(t)};")
                    if target.id in scope.module.module_vars and (
                            scope.function is None
                            or target.id in
                            scope.function.declared_globals):
                        self.emit(
                            indent,
                            f"g_def_{scope.module.prefix}_{target.id} = 0;")
                elif isinstance(target, ast.Attribute):
                    obj_code, obj_t = self.gen_expr(target.value, scope)
                    if is_class(obj_t) and self.c.find_method(
                            class_key(obj_t),
                            f"__pyaot_deleter_{target.attr}")[1] is not None:
                        call = self.method_call_code_args(
                            obj_code, obj_t,
                            f"__pyaot_deleter_{target.attr}", [])
                        self.emit(indent, f"{call};")
                    else:
                        lvalue, t = self.attribute_lvalue(target, scope)
                        self.emit(indent, f"{lvalue} = {c_zero(t)};")
                elif isinstance(target.slice, ast.Slice):
                    base, _bt = self.gen_expr(target.value, scope)
                    if _bt == "bytearray":
                        sl = target.slice

                        def bound_ba2(part):
                            if part is None:
                                return "0", "0"
                            c0, _t0 = self.gen_expr(part, scope)
                            return c0, "1"
                        start, has_start = bound_ba2(sl.lower)
                        stop, has_stop = bound_ba2(sl.upper)
                        step = self.gen_expr(sl.step, scope)[0] \
                            if sl.step else "1"
                        self.emit(
                            indent,
                            f"py_bytes_del_slice({base}, {start}, "
                            f"{stop}, {step}, {has_start}, {has_stop});")
                        continue
                    sl = target.slice
                    def bound2(part):
                        if part is None:
                            return "0", "0"
                        c0, _t0 = self.gen_expr(part, scope)
                        return c0, "1"
                    start, has_start = bound2(sl.lower)
                    stop, has_stop = bound2(sl.upper)
                    step = self.gen_expr(sl.step, scope)[0] \
                        if sl.step else "1"
                    self.emit(
                        indent,
                        f"py_list_del_slice({base}, {start}, {stop}, "
                        f"{step}, {has_start}, {has_stop});")
                else:
                    base, bt = self.gen_expr(target.value, scope)
                    idx, idx_t = self.gen_expr(target.slice, scope)
                    if is_class(bt):
                        call = self.dunder_call_code(
                            base, bt, "__delitem__", [idx], [idx_t],
                            "void", None, node, what="item deletion")
                        self.emit(indent, f"{call};")
                    elif is_list(bt):
                        self.emit(indent,
                                  f"py_list_remove_at({base}, {idx});")
                    elif bt == "bytearray":
                        self.emit(indent,
                                  f"(void)py_bytes_pop({base}, {idx});")
                    else:
                        ks = dict_key_suffix(dict_key_type(bt))
                        self.emit(indent,
                                  f"py_dict_del_{ks}({base}, {key_arg(idx, dict_key_type(bt))});")
        elif isinstance(node, ast.With):
            self.gen_with(node, scope, indent)
        elif isinstance(node, ast.Try):
            self.gen_try(node, scope, indent)
        elif isinstance(node, ast.Raise):
            if node.exc is None:
                self.emit(indent, "py_die_obj(py_exc_msg, py_exc_obj);")
            else:
                exc = node.exc
                user_key = None
                if isinstance(exc, ast.Call) and isinstance(
                        exc.func, ast.Name):
                    user_key = self.c.resolve_exception_name(
                        scope.module, exc.func.id)
                elif isinstance(exc, ast.Name):
                    user_key = self.c.resolve_exception_name(
                        scope.module, exc.id)
                if user_key:
                    info = self.c.classes[user_key]
                    if isinstance(exc, ast.Call):
                        code, t = self.gen_expr(exc, scope)
                    else:
                        empty = ast.Call(func=exc, args=[], keywords=[])
                        ast.copy_location(empty, exc)
                        code, t = self.gen_expr(empty, scope)
                    tmp = self.temp("exc")
                    self.extra_decl(f"{c_type(t)} {tmp};")
                    msg = self.to_str(tmp, t, node)
                    self.emit(indent, "{")
                    self.emit(indent + 1, f"{tmp} = {code};")
                    self.emit(
                        indent + 1,
                        f"py_die_obj({msg}[0] ? py_str_concat("
                        f"{c_escape(info.name + ': ')}, {msg}) "
                        f": {c_escape(info.name)}, {tmp});")
                    self.emit(indent, "}")
                elif isinstance(exc, ast.Call) and isinstance(
                        exc.func, ast.Name) \
                        and exc.func.id in EXCEPTIONS:
                    name = exc.func.id
                    if exc.args:
                        code, t = self.gen_expr(exc.args[0], scope)
                        msg = self.to_str(code, t, exc.args[0])
                        self.emit(indent,
                                  f'py_die(py_str_concat("{name}: ", {msg}));')
                    else:
                        self.emit(indent, f'py_die("{name}");')
                elif isinstance(exc, ast.Name) and exc.id in EXCEPTIONS:
                    self.emit(indent, f'py_die("{exc.id}");')
                else:
                    code, t = self.gen_expr(exc, scope)
                    if not (is_class(t) and self.c.classes[
                            class_key(t)].is_exception):
                        raise CompileError(
                            "raise needs an exception instance", node)
                    info = self.c.classes[class_key(t)]
                    tmp = self.temp("exc")
                    self.extra_decl(f"{c_type(t)} {tmp};")
                    msg = self.to_str(tmp, t, node)
                    name_code = c_escape(info.name)
                    for sub in self.c.classes.values():
                        if sub.key != info.key and sub.is_exception \
                                and self.c.is_subclass(sub.key, info.key):
                            name_code = (
                                f"({tmp}->_tid == {sub.tid} ? "
                                f"{c_escape(sub.name)} : {name_code})")
                    self.emit(indent, "{")
                    self.emit(indent + 1, f"{tmp} = {code};")
                    self.emit(
                        indent + 1,
                        f"py_die_obj({msg}[0] ? py_str_concat("
                        f"py_str_concat({name_code}, \": \"), {msg}) "
                        f": {name_code}, {tmp});")
                    self.emit(indent, "}")
        elif isinstance(node, ast.Assert):
            code, t = self.gen_expr(node.test, scope)
            if node.msg is not None:
                msg_code, msg_t = self.gen_expr(node.msg, scope)
                msg = self.to_str(msg_code, msg_t, node.msg)
                self.emit(indent,
                          f'if (!{self.truthy(code, t)}) '
                          f'py_die(py_str_concat("AssertionError: ", {msg}));')
            else:
                self.emit(indent,
                          f'if (!{self.truthy(code, t)}) py_die("AssertionError");')
        elif isinstance(node, (ast.Pass, ast.Global)):
            self.emit(indent, ";")
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            self.gen_import(node, scope, indent)
        elif isinstance(node, ast.ClassDef):
            # Bases are evaluated at definition time: with circular
            # imports a not-yet-defined base raises like CPython.
            for base in node.bases:
                bkey = self.c.resolve_class_expr(scope.module, base)
                if bkey is not None:
                    binfo = self.c.classes[bkey]
                    if isinstance(base, ast.Attribute):
                        msg = (f"AttributeError: partially initialized "
                               f"module {binfo.module.name!r} has no "
                               f"attribute {binfo.name!r} (most likely "
                               f"due to a circular import)")
                    else:
                        msg = f"NameError: name {base.id!r} is not defined"
                    self.emit(indent,
                              f"if (!g_def_{binfo.module.prefix}_{binfo.name}) "
                              f"py_die({c_escape(msg)});")
            # Execute class-variable assignments in module order.
            info = scope.module.classes[node.name]
            for method in info.methods.values():
                self.gen_defaults(method, scope, indent)
            for item in node.body:
                if info.is_dataclass and isinstance(item, ast.AnnAssign):
                    continue
                if isinstance(item, (ast.Assign, ast.AnnAssign)) \
                        and item.value is not None:
                    targets = item.targets if isinstance(item, ast.Assign) \
                        else [item.target]
                    code, t = self.gen_expr(item.value, scope)
                    for target in targets:
                        vt = info.class_vars[target.id]
                        self.emit(indent,
                                  f"g_{scope.module.prefix}_{info.name}_{target.id} "
                                  f"= {self.cast(code, t, vt)};")
            self.emit(indent,
                      f"g_def_{scope.module.prefix}_{info.name} = 1;")
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if scope.function is not None:
                raise CompileError("nested function definitions are not supported", node)
            fn = scope.module.functions.get(node.name)
            if fn is not None:
                self.gen_defaults(fn, scope, indent)
                self.emit(indent,
                          f"g_def_{scope.module.prefix}_{node.name} = 1;")
            self.emit(indent, ";")
        else:
            raise CompileError(
                f"unsupported construct: {type(node).__name__} statement", node)

    def gen_import(self, node, scope, indent):
        """Execute an import statement: initialize target modules in
        statement order (re-entrant for circular imports), check
        from-imported names are defined yet (ImportError if the
        target is only partially initialized, like CPython), and
        snapshot from-imported variables."""
        c = self.c
        module = scope.module
        if isinstance(node, ast.Import):
            for alias in node.names:
                # import a.b.c initializes a, then a.b, then a.b.c
                parts = alias.name.split(".")
                for i in range(1, len(parts) + 1):
                    name = ".".join(parts[:i])
                    if name in c.modules:
                        self.emit(indent,
                                  f"init_{c.modules[name].prefix}();")
            return
        # ImportFrom: recompute the target module name.
        if node.level:
            parts = module.package.split(".")
            base = ".".join(parts[:len(parts) - (node.level - 1)])
            mod_name = f"{base}.{node.module}" if node.module else base
        else:
            mod_name = node.module
        if mod_name in c.modules:
            self.emit(indent, f"init_{c.modules[mod_name].prefix}();")
        for alias in node.names:
            if alias.name == "*":
                continue
            bind = alias.asname or alias.name
            if bind in module.imports:
                sub = module.imports[bind]
                if sub in c.modules:
                    self.emit(indent, f"init_{c.modules[sub].prefix}();")
                continue
            if bind not in module.from_imports:
                continue  # shim annotation/no-op name
            target, orig = module.from_imports[bind]
            if target not in c.modules:
                continue
            dep = c.modules[target]
            if orig in dep.module_vars or orig in dep.functions \
                    or orig in dep.classes:
                msg = (f"ImportError: cannot import name {orig!r} from "
                       f"partially initialized module {target!r} "
                       f"(most likely due to a circular import)")
                self.emit(indent,
                          f"if (!g_def_{dep.prefix}_{orig}) "
                          f"py_die({c_escape(msg)});")
            if orig in dep.module_vars:
                t = dep.module_vars[orig]
                self.emit(indent,
                          f"g_{module.prefix}_{bind} = "
                          f"{self.cast(f'g_{dep.prefix}_{orig}', t, t)};")

    def gen_with(self, node, scope, indent):
        # Sequential enter/body/exit. If the body raises, __exit__/close
        # is not called (documented limitation).
        closers = []
        for item in node.items:
            code, t = self.gen_expr(item.context_expr, scope)
            tmp = self.temp("ctx")
            self.emit(indent, "{")
            self.emit(indent + 1, f"{c_type(t)} {tmp} = {code};")
            indent += 1
            if is_class(t):
                _, enter = self.c.find_method(class_key(t), "__enter__")
                _, exit_m = self.c.find_method(class_key(t), "__exit__")
                value_code, value_t = (self.method_call_code(tmp, t, "__enter__", None),
                                       enter.return_type) if enter else (tmp, t)
                if exit_m is not None:
                    closers.append(
                        f"(void){self.method_call_code(tmp, t, '__exit__', None)};")
            elif t in ("file", "file_bytes"):
                value_code, value_t = tmp, t
                closers.append(f"(void)fclose({tmp});")
            else:
                value_code, value_t = tmp, t
            if item.optional_vars is not None:
                self.assign_to(item.optional_vars, value_code, value_t,
                               scope, indent, node)
        self.gen_block(node.body, scope, indent)
        for closer in reversed(closers):
            self.emit(indent, closer)
        for _ in node.items:
            indent -= 1
            self.emit(indent, "}")

    def gen_try(self, node, scope, indent):
        if node.finalbody:
            for part in node.body + [h.body for h in node.handlers]:
                stmts = part if isinstance(part, list) else [part]
                for stmt in stmts:
                    for sub in ast.walk(stmt):
                        if isinstance(sub, (ast.Return, ast.Break, ast.Continue)):
                            raise CompileError(
                                "return/break/continue inside try/finally is "
                                "not supported (finally would be skipped)", sub)
        buf, prev = self.temp("jmp"), self.temp("prev")
        self.emit(indent, "{")
        self.emit(indent + 1, f"jmp_buf {buf};")
        self.emit(indent + 1, f"jmp_buf *{prev} = py_handler;")
        self.emit(indent + 1, f"py_handler = &{buf};")
        self.emit(indent + 1, f"if (setjmp({buf}) == 0) {{")
        self.try_stack.append(prev)
        try:
            self.gen_block(node.body, scope, indent + 2)
        finally:
            self.try_stack.pop()
        self.emit(indent + 2, f"py_handler = {prev};")
        if node.orelse:
            self.gen_block(node.orelse, scope, indent + 2)
        self.emit(indent + 1, "} else {")
        self.emit(indent + 2, f"py_handler = {prev};")
        if not node.handlers:
            self.emit(indent + 2, "py_die(py_exc_msg);")
        for i, handler in enumerate(node.handlers):
            if handler.type is None:
                cond = "1"
            else:
                names = handler.type.elts if isinstance(
                    handler.type, ast.Tuple) else [handler.type]
                parts = []
                for n in names:
                    if isinstance(n, ast.Attribute) or \
                            scope.module.from_imports.get(
                                getattr(n, "id", "")) == ("re", "error"):
                        parts.append('py_exc_matches("re.error")')
                    else:
                        match_names = self.c.exc_match_names(
                            scope.module, n) or [n.id]
                        parts.extend(
                            f'py_exc_matches("{m}")' for m in match_names)
                cond = " || ".join(parts)
            keyword = "if" if i == 0 else "else if"
            self.emit(indent + 2, f"{keyword} ({cond}) {{")
            if handler.name:
                var_c = self.c_name(scope, handler.name, handler)
                handler_t = self.c.lookup_type(scope, handler.name)
                if is_class(handler_t):
                    self.emit(
                        indent + 3,
                        f"{var_c} = ({c_type(handler_t)})py_exc_obj;")
                else:
                    self.emit(indent + 3,
                              f"{var_c} = py_strdup(py_exc_str());")
                if scope.function is None and handler.name in \
                        scope.module.module_vars:
                    self.emit(
                        indent + 3,
                        f"g_def_{scope.module.prefix}_{handler.name} = 1;")
            self.gen_block(handler.body, scope, indent + 3)
            self.emit(indent + 2, "}")
        if node.handlers:
            self.emit(indent + 2, "else { py_die(py_exc_msg); }")
        self.emit(indent + 1, "}")
        if node.finalbody:
            self.gen_block(node.finalbody, scope, indent + 1)
        self.emit(indent, "}")

    def gen_defaults(self, fn, scope, indent):
        for param, default in fn.defaults.items():
            code, t = self.gen_expr(default, scope)
            self.emit(indent, f"g_default_{fn.c_name}_{param} = "
                              f"{self.cast(code, t, fn.param_types[param])};")

    def closure_default_overrides(self, obj_code, obj_type, method):
        """For a closure instance, omitted arguments whose defaults
        captured enclosing locals are filled from __pyaot_default_*
        fields instead of the placeholder global default."""
        if not is_class(obj_type):
            return {}
        info = self.c.classes[class_key(obj_type)]
        if not info.name.startswith("__pyaot_closure_"):
            return {}
        fields = self.c.all_fields(class_key(obj_type))
        overrides = {}
        for param in method.all_params[1:]:
            field = f"__pyaot_default_{param}"
            if field in fields:
                overrides[param] = self.field_ref(obj_code, field, fields[field])
        return overrides

    def closure_call_code(self, obj_code, obj_type, method, node, scope):
        """Call __call__ on a closure/callable instance, filling
        captured defaults from fields with correct evaluation order."""
        overrides = self.closure_default_overrides(obj_code, obj_type,
                                                  method)
        if overrides and "(" in obj_code:
            tmp = self.temp("closure")
            self.extra_decl(f"{c_type(obj_type)} {tmp};")
            overrides = self.closure_default_overrides(tmp, obj_type,
                                                      method)
            call_args = self.build_call_codes(
                method, node, scope, skip_self=True,
                default_overrides=overrides)
            call = self.method_call_code_args(tmp, obj_type, "__call__",
                                              call_args)
            return f"({{ {tmp} = {obj_code}; {call}; }})"
        call_args = self.build_call_codes(
            method, node, scope, skip_self=True,
            default_overrides=overrides)
        return self.method_call_code_args(obj_code, obj_type, "__call__",
                                          call_args)

    def build_call_codes(self, fn, node, scope, skip_self=False,
                         default_overrides=None):
        """C argument codes for a call to fn, in signature order."""
        assigned, vararg_nodes, vararg_starred, kwarg_entries, kwarg_starred = \
            self.c.map_call_args(fn, node, skip_self)
        codes = {}
        for param, arg in assigned.items():
            code, t = self.gen_expr(arg, scope)
            if fn.param_types[param] == "str" and t in (
                    "int", "float", "bool"):
                code = self.to_str(code, t, arg)
                t = "str"
            codes[param] = self.cast(code, t, fn.param_types[param])
        for param in fn.params[1:] if skip_self else fn.params:
            if param not in codes:
                codes[param] = (default_overrides or {}).get(
                    param, f"g_default_{fn.c_name}_{param}")
        for param in fn.kwonly:
            if param not in codes:
                codes[param] = (default_overrides or {}).get(
                    param, f"g_default_{fn.c_name}_{param}")
        ordered = [codes[p] for p in (fn.params[1:] if skip_self else fn.params)]
        if fn.vararg:
            elem_t = list_elem_type(fn.param_types[fn.vararg])
            suffix = list_suffix(elem_t)
            tmp = self.temp("args")
            self.extra_decl(f"List *{tmp};")
            parts = [f"({tmp} = py_list_new())"]
            for arg in vararg_nodes:
                code, t = self.gen_expr(arg, scope)
                value = self.cast(code, t, elem_t)
                if suffix == "p":
                    value = f"(void *)({value})"
                parts.append(f"py_list_append_{suffix}({tmp}, {value})")
            if vararg_starred is not None:
                code, t = self.gen_expr(vararg_starred, scope)
                if is_list(t):
                    parts.append(f"py_list_extend({tmp}, {code})")
                else:
                    raise CompileError("* unpacking needs a list or tuple", node)
            parts.append(tmp)
            ordered.append("(" + ", ".join(parts) + ")")
        ordered.extend(codes[p] for p in fn.kwonly)
        if fn.kwarg:
            value_t = dict_value_type(fn.param_types[fn.kwarg])
            suffix = {"float": "f", "str": "s"}.get(value_t, "i")
            tmp = self.temp("kwargs")
            self.extra_decl(f"Dict *{tmp};")
            parts = [f"({tmp} = py_dict_new())"]
            for key, arg in kwarg_entries:
                code, t = self.gen_expr(arg, scope)
                parts.append(f"py_dict_set_s{suffix}({tmp}, {c_escape(key)}, "
                             f"{self.cast(code, t, value_t)})")
            if kwarg_starred is not None:
                code, t = self.gen_expr(kwarg_starred, scope)
                parts.append(f"py_dict_update({tmp}, {code})")
            parts.append(tmp)
            ordered.append("(" + ", ".join(parts) + ")")
        return ordered

    def _elem_code(self, list_code, idx_code, elem_t):
        field = list_field(elem_t)
        code = f"{list_code}->data[{idx_code}].{field}"
        if field == "p":
            code = f"({c_type(elem_t)}){code}"
        return code

    def _bind_target_str(self, target, types, value_codes, scope, node):
        """C statements binding iteration target(s) to value codes."""
        if len(types) == 1 and isinstance(target, (ast.Tuple, ast.List)):
            # unpack a tuple element
            tmp = self.temp("elem")
            stmts = [f"List *{tmp} = {value_codes[0]};"]
            elems = tuple_elem_types(types[0])
            for i, (elt, elem_t) in enumerate(zip(target.elts, elems)):
                suffix = list_suffix(elem_t)
                code = f"py_list_get_{suffix}({tmp}, {i})"
                if suffix == "p":
                    code = f"({c_type(elem_t)}){code}"
                stmts.append(self._bind_target_str(elt, [elem_t], [code], scope, node))
            return " ".join(stmts)
        if len(types) == 1:
            if not isinstance(target, ast.Name):
                raise CompileError("iteration target must be a name", node)
            var_c = self.c_name(scope, target.id, target)
            stmt = f"{var_c} = {value_codes[0]};"
            if target.id in scope.module.module_vars and \
                    target.id not in scope.renames and (
                        scope.function is None
                        or target.id in scope.function.declared_globals):
                stmt += f" g_def_{scope.module.prefix}_{target.id} = 1;"
            return stmt
        stmts = []
        for elt, t, code in zip(target.elts, types, value_codes):
            stmts.append(self._bind_target_str(elt, [t], [code], scope, node))
        return " ".join(stmts)

    def loop_str(self, it, target, types, scope, inner, node):
        """C statements iterating `it`, binding target, running inner."""
        c = self.c
        if isinstance(it, ast.Call) and isinstance(it.func, ast.Name) \
                and it.func.id == "enumerate":
            counter = self.temp("count")
            start = self.gen_expr(it.args[1], scope)[0] if len(it.args) == 2 else "0"
            first = target.elts[0]
            first_c = self.c_name(scope, first.id, first)
            inner2 = f"{first_c} = {counter}++; "
            if first.id in scope.module.module_vars and \
                    first.id not in scope.renames and (
                        scope.function is None
                        or first.id in scope.function.declared_globals):
                inner2 += f"g_def_{scope.module.prefix}_{first.id} = 1; "
            inner2 += inner
            body = self.loop_str(it.args[0], target.elts[1], types[1:],
                                 scope, inner2, node)
            return f"{{ long long {counter} = {start}; {body} }}"
        if isinstance(it, ast.Call) and isinstance(it.func, ast.Name) \
                and it.func.id == "zip":
            codes = []
            for arg in it.args:
                code, t = self.gen_expr(arg, scope)
                if t == "str":
                    codes.append((code, t, "str"))
                elif is_list(t) or is_set(t) or is_tuple(t):
                    codes.append((code, t, "list"))
                else:
                    raise CompileError(
                        "zip() operands must be lists/sets/tuples/strings", node)
            tmp_a, tmp_b, idx = self.temp("zip"), self.temp("zip"), self.temp("i")
            decls = []
            lens = []
            values = []
            for (code, t, kind), tmp, elem_t in zip(codes, (tmp_a, tmp_b), types):
                if kind == "str":
                    decls.append(f"char *{tmp} = {code};")
                    lens.append(f"((long long)strlen({tmp}))")
                    values.append(f"py_str_index({tmp}, {idx})")
                else:
                    decls.append(f"List *{tmp} = {code};")
                    lens.append(f"{tmp}->len")
                    values.append(self._elem_code(tmp, idx, elem_t))
            bind = self._bind_target_str(target, types, values, scope, node)
            return ("{ " + " ".join(decls) +
                    f" for (long long {idx} = 0; {idx} < {lens[0]} && {idx} < {lens[1]}; {idx}++) "
                    f"{{ {bind} {inner} }} }}")
        if isinstance(it, ast.Call) and isinstance(it.func, ast.Name) \
                and it.func.id == "range":
            codes = [self.gen_expr(a, scope)[0] for a in it.args]
            start, end, step = (["0", codes[0], "1"] if len(codes) == 1 else
                                [codes[0], codes[1], "1"] if len(codes) == 2 else codes)
            t_end, t_step, t_var = self.temp("end"), self.temp("step"), self.temp("range")
            bind = self._bind_target_str(target, types, [t_var], scope, node)
            return (f"{{ long long {t_end} = {end}; long long {t_step} = {step}; "
                    f'if ({t_step} == 0) py_die("ValueError: range() arg 3 must not be zero"); '
                    f"for (volatile long long {t_var} = {start}; "
                    f"{t_step} > 0 ? {t_var} < {t_end} : {t_var} > {t_end}; "
                    f"{t_var} += {t_step}) {{ {bind} {inner} }} }}")
        view = None
        iter_node = it
        if isinstance(it, ast.Call) and isinstance(it.func, ast.Attribute) \
                and it.func.attr in ("keys", "values", "items"):
            view = it.func.attr
            iter_node = it.func.value
        code, t = self.gen_expr(iter_node, scope)
        tmp, idx = self.temp("iter"), self.temp("i")
        if is_list(t) or is_set(t) or is_tuple(t):
            elem_t = types[0]
            value = self._elem_code(tmp, idx, elem_t)
            bind = self._bind_target_str(target, types, [value], scope, node)
            return (f"{{ List *{tmp} = {code}; "
                    f"for (long long {idx} = 0; {idx} < {tmp}->len; {idx}++) "
                    f"{{ {bind} {inner} }} }}")
        if is_bytes_like(t):
            bind = self._bind_target_str(
                target, types, [f"{tmp}->data[{idx}]"], scope, node)
            return (f"{{ PyBytes *{tmp} = {code}; "
                    f"for (long long {idx} = 0; {idx} < {tmp}->len; "
                    f"{idx}++) {{ {bind} {inner} }} }}")
        if t == "str":
            bind = self._bind_target_str(
                target, types, [f"py_str_index({tmp}, {idx})"], scope, node)
            return (f"{{ char *{tmp} = {code}; "
                    f"for (long long {idx} = 0; {tmp}[{idx}] != '\\0'; {idx}++) "
                    f"{{ {bind} {inner} }} }}")
        if is_dict(t):
            value_t = dict_value_type(t)
            field = dict_suffix(value_t)
            key_field = dict_key_field(dict_key_type(t))
            value_code = f"{tmp}->data[{idx}].{field}"
            if field == "p":
                value_code = f"({c_type(value_t)}){value_code}"
            key_code = f"{tmp}->data[{idx}].{key_field}"
            if is_class(dict_key_type(t)):
                key_code = f"({c_type(dict_key_type(t))}){key_code}"
            if view == "items":
                values = [key_code, value_code]
            elif view == "values":
                values = [value_code]
            else:
                values = [key_code]
            bind = self._bind_target_str(target, types, values, scope, node)
            return (f"{{ Dict *{tmp} = {code}; "
                    f"for (long long {idx} = 0; {idx} < {tmp}->len; {idx}++) "
                    f"{{ {bind} {inner} }} }}")
        if t.startswith("iterator:"):
            elem_t = types[0]
            suffix = list_suffix(elem_t)
            entry = f"py_iter_next_entry({tmp})"
            value = f"{entry}->{suffix}"
            if suffix == "p":
                value = f"({c_type(elem_t)}){value}"
            bind = self._bind_target_str(target, types, [value], scope, node)
            return (f"{{ PyIter *{tmp} = {code}; while (1) {{ "
                    f"jmp_buf _buf{tmp}; jmp_buf *_prev{tmp} = py_handler; "
                    f"py_handler = &_buf{tmp}; "
                    f"if (setjmp(_buf{tmp}) != 0) {{ "
                    f"py_handler = _prev{tmp}; "
                    f"if (py_exc_matches(\"StopIteration\")) break; "
                    f"py_die(py_exc_msg); }} "
                    f"{bind} py_handler = _prev{tmp}; {inner} }} }}")
        if is_class(t):
            if c.find_method(class_key(t), "__iter__")[1] is not None:
                _d, iter_m = c.find_method(class_key(t), "__iter__")
                iter_code = self.method_call_code(code, t, "__iter__",
                                                  None)
                if is_list(iter_m.return_type):
                    elem_t = types[0]
                    value = self._elem_code(tmp, idx, elem_t)
                    bind = self._bind_target_str(target, types, [value],
                                                 scope, node)
                    return (f"{{ List *{tmp} = {iter_code}; "
                            f"for (long long {idx} = 0; "
                            f"{idx} < {tmp}->len; {idx}++) "
                            f"{{ {bind} {inner} }} }}")
                if is_class(iter_m.return_type) and c.find_method(
                        class_key(iter_m.return_type), "__next__")[1] is not None:
                    it_t = iter_m.return_type
                    next_call = self.method_call_code(tmp, it_t,
                                                      "__next__", None)
                    bind = self._bind_target_str(target, types,
                                                 [next_call], scope, node)
                    return (f"{{ {c_type(it_t)} {tmp} = {iter_code}; "
                            f"while (1) {{ "
                            f"jmp_buf _buf{tmp}; "
                            f"jmp_buf *_prev{tmp} = py_handler; "
                            f"py_handler = &_buf{tmp}; "
                            f"if (setjmp(_buf{tmp}) != 0) {{ "
                            f"py_handler = _prev{tmp}; "
                            f"if (py_exc_matches(\"StopIteration\")) break; "
                            f"py_die(py_exc_msg); }} "
                            f"{bind} py_handler = _prev{tmp}; "
                            f"{inner} }} }}")
                if iter_m.return_type.startswith("iterator:"):
                    elem_t = types[0]
                    suffix = list_suffix(elem_t)
                    entry = f"py_iter_next_entry({tmp})"
                    value = f"{entry}->{suffix}"
                    if suffix == "p":
                        value = f"({c_type(elem_t)}){value}"
                    bind = self._bind_target_str(target, types, [value],
                                                 scope, node)
                    return (f"{{ PyIter *{tmp} = {iter_code}; while (1) {{ "
                            f"jmp_buf _buf{tmp}; "
                            f"jmp_buf *_prev{tmp} = py_handler; "
                            f"py_handler = &_buf{tmp}; "
                            f"if (setjmp(_buf{tmp}) != 0) {{ "
                            f"py_handler = _prev{tmp}; "
                            f"if (py_exc_matches(\"StopIteration\")) break; "
                            f"py_die(py_exc_msg); }} "
                            f"{bind} py_handler = _prev{tmp}; "
                            f"{inner} }} }}")
                raise CompileError(
                    "__iter__ must return a list or an iterator object "
                    "with __next__ in pyaot", node)
            if c.find_method(class_key(t), "__getitem__")[1] is not None:
                get_call = self.method_call_code_args(
                    tmp, t, "__getitem__", [idx])
                bind = self._bind_target_str(target, types, [get_call],
                                             scope, node)
                return (f"{{ {c_type(t)} {tmp} = {code}; "
                        f"for (long long {idx} = 0; ; {idx}++) {{ "
                        f"jmp_buf _buf{tmp}; "
                        f"jmp_buf *_prev{tmp} = py_handler; "
                        f"py_handler = &_buf{tmp}; "
                        f"if (setjmp(_buf{tmp}) != 0) {{ "
                        f"py_handler = _prev{tmp}; "
                        f"if (py_exc_matches(\"IndexError\")) break; "
                        f"py_die(py_exc_msg); }} "
                        f"{bind} py_handler = _prev{tmp}; {inner} }} }}")
            raise CompileError(
                f"cannot iterate over {t} (define __iter__)", node)
        raise CompileError(f"cannot iterate over {t}", node)

    def gen_generators_str(self, generators, scope, inner, node):
        """Wrap inner statement in nested loops/conditions for generators."""
        result = inner
        for gen in reversed(generators):
            conds = ""
            for cond in gen.ifs:
                code, t = self.gen_expr(cond, scope)
                conds += f"if (!{self.truthy(code, t)}) continue; "
            types = self.c.iterable_target_types(gen.iter, scope, node)
            result = self.loop_str(gen.iter, gen.target, types, scope,
                                   conds + result, node)
        return result

    def materialize_list(self, node, scope):
        """(C code, elem type) for a list copy of an iterable expression."""
        if isinstance(node, ast.GeneratorExp):
            elem_t = self.c.expr_type(
                ast.ListComp(elt=node.elt, generators=node.generators), scope)
            elem_t = list_elem_type(elem_t)
            tmp = self.temp("list")
            suffix = list_suffix(elem_t)
            code, t = self.gen_expr(node.elt, scope)
            value = self.cast(code, t, elem_t)
            if suffix == "p":
                value = f"(void *)({value})"
            inner = f"py_list_append_{suffix}({tmp}, {value});"
            loop = self.gen_generators_str(node.generators, scope, inner, node)
            return f"({{ List *{tmp} = py_list_new(); {loop} {tmp}; }})", elem_t
        code, t = self.gen_expr(node, scope)
        if is_list(t) or is_set(t):
            elem_t = list_elem_type(t) if is_list(t) else set_elem_type(t)
            return f"py_list_copy({code})", elem_t
        if is_tuple(t):
            elem_t = self.c.iterable_target_types(node, scope, node)[0]
            return f"py_list_copy({code})", elem_t
        if is_bytes_like(t):
            tmp, idx = self.temp("list"), self.temp("i")
            code2 = ("({ " + f"PyBytes *_b{tmp} = {code}; "
                     f"List *{tmp} = py_list_new(); "
                     f"for (long long {idx} = 0; {idx} < _b{tmp}->len; "
                     f"{idx}++) py_list_append_i({tmp}, "
                     f"_b{tmp}->data[{idx}]); {tmp}; }})")
            return code2, "int"
        if t == "str":
            tmp, idx = self.temp("list"), self.temp("i")
            code2 = ("({ " + f"char *_s{tmp} = {code}; List *{tmp} = py_list_new(); "
                     f"for (long long {idx} = 0; _s{tmp}[{idx}] != '\\0'; {idx}++) "
                     f"py_list_append_s({tmp}, py_str_index(_s{tmp}, {idx})); {tmp}; }})")
            return code2, "str"
        if is_dict(t):
            key_t = dict_key_type(t)
            field = dict_key_field(key_t)
            tmp, idx = self.temp("list"), self.temp("i")
            code2 = ("({ " + f"Dict *_d{tmp} = {code}; List *{tmp} = py_list_new(); "
                     f"for (long long {idx} = 0; {idx} < _d{tmp}->len; {idx}++) "
                     f"py_list_append_{list_suffix(key_t)}"
                     f"({tmp}, _d{tmp}->data[{idx}].{field}); {tmp}; }})")
            return code2, key_t
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) \
                and node.func.id == "range":
            tmp = self.temp("list")
            var = ast.Name(id=f"_range{tmp}", ctx=ast.Store())
            inner_scope = Scope(scope.module, scope.function,
                                renames={**scope.renames, var.id: (var.id, "int")})
            loop = self.loop_str(node, var, ["int"], inner_scope,
                                 f"py_list_append_i({tmp}, {var.id});", node)
            return (f"({{ List *{tmp} = py_list_new(); long long {var.id} = 0; "
                    f"{loop} {tmp}; }})"), "int"
        if is_class(t) or t.startswith("iterator:"):
            elem_t = self.c.iterable_target_types(node, scope, node)[0]
            tmp = self.temp("list")
            var = ast.Name(id=f"_elem{tmp}", ctx=ast.Store())
            inner_scope = Scope(scope.module, scope.function,
                                renames={**scope.renames,
                                         var.id: (var.id, elem_t)})
            suffix = list_suffix(elem_t)
            value = var.id
            if suffix == "p":
                value = f"(void *)({value})"
            loop = self.loop_str(node, var, [elem_t], inner_scope,
                                 f"py_list_append_{suffix}({tmp}, {value});",
                                 node)
            return (f"({{ List *{tmp} = py_list_new(); "
                    f"{c_type(elem_t)} {var.id} = "
                    f"{c_zero(elem_t) if elem_t != 'str' else chr(34)+chr(34)}; "
                    f"(void){var.id}; {loop} {tmp}; }})"), elem_t
        raise CompileError(f"cannot materialize {t} as a list", node)

    def key_code(self, func_node, elem_code, elem_t, scope, node):
        """(C code, type) applying lambda/function-name to elem_code."""
        if isinstance(func_node, ast.Lambda):
            param = func_node.args.args[0].arg
            inner = Scope(scope.module, scope.function,
                          renames={**scope.renames, param: (elem_code, elem_t)})
            return self.gen_expr(func_node.body, inner)
        if isinstance(func_node, ast.Name):
            if func_node.id == "len":
                if elem_t == "str":
                    return f"((long long)strlen({elem_code}))", "int"
                return f"({elem_code}->len)", "int"
            if func_node.id == "str":
                return self.to_str(elem_code, elem_t, node), "str"
            if func_node.id == "int":
                return f"((long long)({elem_code}))", "int"
            if func_node.id == "float":
                return f"((double)({elem_code}))", "float"
            if func_node.id == "abs":
                if elem_t == "float":
                    return f"fabs({elem_code})", "float"
                return f"llabs({elem_code})", "int"
            fn = None
            if scope.function is not None and func_node.id in scope.function.lambdas:
                fn = scope.function.lambdas[func_node.id]
            elif func_node.id in scope.module.functions:
                fn = scope.module.functions[func_node.id]
            if fn is not None:
                arg = self.cast(elem_code, elem_t, fn.param_types[fn.params[0]])
                return f"{fn.c_name}({arg})", fn.return_type
        obj_code, obj_t = self.gen_expr(func_node, scope)
        if is_class(obj_t) and self.c.find_method(
                class_key(obj_t), "__call__")[1] is not None:
            _d, method = self.c.find_method(class_key(obj_t), "__call__")
            params = method.all_params[1:]
            overrides = self.closure_default_overrides(obj_code, obj_t,
                                                      method)
            codes = []
            for i, param in enumerate(params):
                if i == 0:
                    codes.append(self.cast(
                        elem_code, elem_t, method.param_types[param]))
                elif param in overrides:
                    codes.append(overrides[param])
                elif param in method.defaults:
                    codes.append(f"g_default_{method.c_name}_{param}")
                else:
                    raise CompileError(
                        "callable here must take one argument "
                        "(plus defaults)", node)
            return (self.method_call_code_args(obj_code, obj_t,
                                               "__call__", codes),
                    method.return_type)
        raise CompileError("expected a lambda or a function name here", func_node)

    def gen_loop(self, node, scope, indent, kind):
        flag = self.temp("else") if node.orelse else None
        if flag:
            self.emit(indent, f"int {flag} = 1;")
        if kind == "while":
            code, t = self.gen_expr(node.test, scope)
            self.emit(indent, f"while ({self.truthy(code, t)}) {{")
            self.loop_stack.append(flag)
            self.gen_block(node.body, scope, indent + 1)
            self.loop_stack.pop()
            self.emit(indent, "}")
        else:
            self.gen_for(node, scope, indent, flag)
        if node.orelse:
            self.emit(indent, f"if ({flag}) {{")
            self.gen_block(node.orelse, scope, indent + 1)
            self.emit(indent, "}")

    def gen_for(self, node, scope, indent, flag):
        types = self.c.iterable_target_types(node.iter, scope, node)
        self.loop_stack.append(flag)
        try:
            body_lines = self._capture_body(
                lambda: self.gen_block(node.body, scope, 0))
        finally:
            self.loop_stack.pop()
        inner = "\n".join(body_lines)
        code = self.loop_str(node.iter, node.target, types, scope, inner, node)
        for line in code.split("\n"):
            self.emit(indent, line)

    def gen_assign(self, targets, value, scope, indent, node):
        if isinstance(value, ast.Lambda):
            fn = None
            if scope.function is not None and len(targets) == 1 \
                    and isinstance(targets[0], ast.Name):
                fn = scope.function.lambdas.get(targets[0].id)
            if fn is None and len(targets) == 1 and isinstance(targets[0], ast.Name):
                fn = scope.module.functions.get(targets[0].id)
            if fn is not None:
                self.gen_defaults(fn, scope, indent)
                if scope.function is None:
                    self.emit(indent,
                              f"g_def_{scope.module.prefix}_{fn.name} = 1;")
            self.emit(indent, ";")
            return
        if len(targets) == 1 and isinstance(targets[0], (ast.Tuple, ast.List)) \
                and not isinstance(value, ast.Tuple):
            code, t = self.gen_expr(value, scope)
            if t == "str":
                code, t = f"py_str_to_list({code})", make_list("str")
            if not (is_tuple(t) or is_list(t)):
                raise CompileError(f"cannot unpack {t}", node)
            tmp = self.temp("unpack")
            elts = targets[0].elts
            starred = [i for i, e in enumerate(elts)
                       if isinstance(e, ast.Starred)]
            self.emit(indent, "{")
            self.emit(indent + 1, f"List *{tmp} = {code};")
            if starred:
                si = starred[0]
                need = len(elts) - 1
                self.emit(indent + 1,
                          f'if ({tmp}->len < {need}) '
                          'py_die("ValueError: not enough values to '
                          'unpack");')
                elems = tuple_elem_types(t) if is_tuple(t) else None
                def elem_at(i, elem_t):
                    suffix = list_suffix(elem_t)
                    ec = f"py_list_get_{suffix}({tmp}, {i})"
                    if suffix == "p":
                        ec = f"({c_type(elem_t)}){ec}"
                    return ec
                for i in range(si):
                    elem_t = elems[i] if elems else list_elem_type(t)
                    self.assign_to(elts[i], elem_at(i, elem_t), elem_t,
                                   scope, indent + 1, node)
                mid_t = "unknown"
                if elems:
                    mid = elems[si:len(elems) - (len(elts) - si - 1)
                                if len(elts) - si - 1 else len(elems)]
                    for e in mid:
                        mid_t = self.c.promote_type(mid_t, e) or e
                else:
                    mid_t = list_elem_type(t)
                after_n = len(elts) - si - 1
                self.assign_to(
                    elts[si].value,
                    f"py_list_slice({tmp}, {si}, {tmp}->len - {after_n}, "
                    f"1, 1, 1)",
                    make_list(mid_t), scope, indent + 1, node)
                for j in range(after_n):
                    elem_t = elems[len(elems) - after_n + j] if elems \
                        else list_elem_type(t)
                    self.assign_to(
                        elts[si + 1 + j],
                        elem_at(f"{tmp}->len - {after_n - j}", elem_t),
                        elem_t, scope, indent + 1, node)
            else:
                self.emit(indent + 1,
                          f'if ({tmp}->len != {len(elts)}) '
                          'py_die("ValueError: unpacking length mismatch");')
                elems = tuple_elem_types(t) if is_tuple(t) else \
                    [list_elem_type(t)] * len(elts)
                for i, (target, elem_t) in enumerate(zip(elts, elems)):
                    suffix = list_suffix(elem_t)
                    elem_code = f"py_list_get_{suffix}({tmp}, {i})"
                    if suffix == "p":
                        elem_code = f"({c_type(elem_t)}){elem_code}"
                    self.assign_to(target, elem_code, elem_t, scope,
                                   indent + 1, node)
            self.emit(indent, "}")
            return
        if isinstance(value, ast.Tuple) and len(targets) == 1 \
                and isinstance(targets[0], (ast.Tuple, ast.List)):
            target_elts = targets[0].elts
            temps = []
            self.emit(indent, "{")
            for elt in value.elts:
                code, t = self.gen_expr(elt, scope)
                tmp = self.temp()
                self.emit(indent + 1, f"{c_type(t)} {tmp} = {code};")
                temps.append((tmp, t))
            for target, (tmp, t) in zip(target_elts, temps):
                self.assign_to(target, tmp, t, scope, indent + 1, node)
            self.emit(indent, "}")
            return
        code, t = self.gen_expr(value, scope)
        if len(targets) > 1:
            tmp = self.temp()
            self.emit(indent, "{")
            self.emit(indent + 1, f"{c_type(t)} {tmp} = {code};")
            for target in targets:
                self.assign_to(target, tmp, t, scope, indent + 1, node)
            self.emit(indent, "}")
        else:
            self.assign_to(targets[0], code, t, scope, indent, node)

    def attribute_lvalue(self, target, scope):
        """(C lvalue code, type) for an attribute target/read."""
        obj, attr = target.value, target.attr
        chain = resolve_module_attr(target, scope.module, self.c.modules)
        if chain is not None:
            mod_name, attr = chain
            dep = self.c.modules[mod_name]
            if attr in dep.module_vars:
                return f"g_{dep.prefix}_{attr}", dep.module_vars[attr]
            raise CompileError(
                f"module {mod_name!r} has no variable {attr!r}", target)
        if isinstance(obj, ast.Name):
            module = scope.module
            if obj.id in module.imports:
                mod_name = module.imports[obj.id]
                if mod_name in SHIM_MODULES:
                    raise CompileError(
                        f"cannot assign to {mod_name} attributes", target)
                dep = self.c.modules[mod_name]
                if attr in dep.module_vars:
                    return f"g_{dep.prefix}_{attr}", dep.module_vars[attr]
                raise CompileError(f"module {mod_name!r} has no variable {attr!r}", target)
            key = self.c.resolve_class_name(module, obj.id)
            if key:
                owner = self.c.find_class_var(key, attr)
                if owner is None:
                    raise CompileError(
                        f"class {obj.id!r} has no class variable {attr!r}", target)
                return (f"g_{owner.module.prefix}_{owner.name}_{attr}",
                        owner.class_vars[attr])
        code, t = self.gen_expr(obj, scope)
        if is_class(t):
            key = class_key(t)
            fields = self.c.all_fields(key)
            if attr in fields:
                return self.field_ref(code, attr, fields[attr]), fields[attr]
            sub_t = self.c.field_type(key, attr)
            if sub_t is not None:
                return self.field_ref(code, attr, sub_t), sub_t
            owner = self.c.find_class_var(key, attr)
            if owner is not None:
                return (f"g_{owner.module.prefix}_{owner.name}_{attr}",
                        owner.class_vars[attr])
            raise CompileError(
                f"class {self.c.classes[key].name!r} has no attribute {attr!r} "
                "(fields must be assigned somewhere in the program, "
                "usually in __init__)", target)
        raise CompileError(f"{t} has no attribute {attr!r} in pyaot", target)

    def assign_to(self, target, code, t, scope, indent, node):
        if isinstance(target, (ast.Tuple, ast.List)):
            tmp = self.temp("unpack")
            self.emit(indent, "{")
            self.emit(indent + 1, f"List *{tmp} = {code};")
            elems = tuple_elem_types(t) if is_tuple(t) else \
                [list_elem_type(t)] * len(target.elts)
            for i, (elt, elem_t) in enumerate(zip(target.elts, elems)):
                suffix = list_suffix(elem_t)
                elem_code = f"py_list_get_{suffix}({tmp}, {i})"
                if suffix == "p":
                    elem_code = f"({c_type(elem_t)}){elem_code}"
                self.assign_to(elt, elem_code, elem_t, scope,
                               indent + 1, node)
            self.emit(indent, "}")
        elif isinstance(target, ast.Name):
            target_t = self.declared_type(scope, target.id, target)
            self.emit(indent, f"{self.c_name(scope, target.id, target)} "
                              f"= {self.cast(code, t, target_t)};")
            if target.id in scope.module.module_vars and \
                    target.id not in scope.renames and (
                        scope.function is None
                        or target.id in scope.function.declared_globals):
                self.emit(indent,
                          f"g_def_{scope.module.prefix}_{target.id} = 1;")
        elif isinstance(target, ast.Attribute):
            # property setter?
            if not (isinstance(target.value, ast.Name) and (
                    target.value.id in scope.module.imports
                    or self.c.resolve_class_name(scope.module,
                                                 target.value.id))):
                obj_code, obj_t = self.gen_expr(target.value, scope)
                if is_class(obj_t):
                    _d, getter = self.c.find_method(
                        class_key(obj_t), target.attr)
                    if getter is not None and getter.is_property:
                        _d2, setter = self.c.find_method(
                            class_key(obj_t),
                            f"__pyaot_setter_{target.attr}")
                        if setter is None:
                            raise CompileError(
                                f"property {target.attr!r} has no "
                                "setter", node)
                        param_t = setter.param_types[setter.all_params[1]]
                        call = self.method_call_code_args(
                            obj_code, obj_t,
                            f"__pyaot_setter_{target.attr}",
                            [self.cast(code, t, param_t)])
                        self.emit(indent, f"{call};")
                        return
            lvalue, target_t = self.attribute_lvalue(target, scope)
            self.emit(indent, f"{lvalue} = {self.cast(code, t, target_t)};")
            chain = resolve_module_attr(target, scope.module, self.c.modules)
            if chain is not None and chain[1] in \
                    self.c.modules[chain[0]].module_vars:
                dep = self.c.modules[chain[0]]
                self.emit(indent, f"g_def_{dep.prefix}_{chain[1]} = 1;")
            elif isinstance(target.value, ast.Name) and \
                    target.value.id in scope.module.imports:
                dep_name = scope.module.imports[target.value.id]
                if dep_name in self.c.modules and target.attr in \
                        self.c.modules[dep_name].module_vars:
                    dep = self.c.modules[dep_name]
                    self.emit(indent,
                              f"g_def_{dep.prefix}_{target.attr} = 1;")
        elif isinstance(target, ast.Subscript):
            base, bt = self.gen_expr(target.value, scope)
            if isinstance(target.slice, ast.Slice):
                if bt == "bytearray":
                    sl = target.slice
                    if sl.step is not None:
                        raise CompileError(
                            "bytearray extended slice assignment is "
                            "not supported in pyaot", node)

                    def bound_ba(part):
                        if part is None:
                            return "0", "0"
                        c0, _t0 = self.gen_expr(part, scope)
                        return c0, "1"
                    start, has_start = bound_ba(sl.lower)
                    stop, has_stop = bound_ba(sl.upper)
                    value = code
                    if is_list(t):
                        value = f"py_bytes_from_list({code}, 0)"
                    self.emit(
                        indent,
                        f"py_bytes_assign_slice({base}, {start}, {stop}, "
                        f"{has_start}, {has_stop}, {value});")
                    return
                if not is_list(bt):
                    raise CompileError(
                        f"slice assignment is only supported on lists "
                        f"and bytearray, not {bt}", node)
                sl = target.slice
                def bound(part):
                    if part is None:
                        return "0", "0"
                    c0, _t0 = self.gen_expr(part, scope)
                    return c0, "1"
                start, has_start = bound(sl.lower)
                stop, has_stop = bound(sl.upper)
                step = self.gen_expr(sl.step, scope)[0] if sl.step \
                    else "1"
                values = code
                if t == "str":
                    values = f"py_str_to_list({code})"
                self.emit(
                    indent,
                    f"py_list_slice_assign({base}, {start}, {stop}, "
                    f"{step}, {has_start}, {has_stop}, {values});")
                return
            idx, idx_t = self.gen_expr(target.slice, scope)
            if bt == "bytearray":
                self.emit(indent,
                          f"py_bytes_set({base}, {idx}, {code});")
            elif is_class(bt):
                if self.c.find_method(class_key(bt), "__setitem__")[1] is None:
                    raise CompileError(
                        f"cannot assign items on {bt} "
                        "(define __setitem__)", node)
                call = self.dunder_call_code(
                    base, bt, "__setitem__", [idx, code], [idx_t, t],
                    "void", None, node, what="item assignment")
                self.emit(indent, f"{call};")
            elif is_list(bt):
                elem_t = list_elem_type(bt)
                suffix = list_suffix(elem_t)
                value = self.cast(code, t, elem_t)
                if suffix == "p":
                    value = f"(void *)({value})"
                self.emit(indent, f"py_list_set_{suffix}({base}, {idx}, {value});")
            elif is_dict(bt):
                value_t = dict_value_type(bt)
                suffix = dict_suffix(value_t)
                ks = dict_key_suffix(dict_key_type(bt))
                value = self.cast(code, t, value_t)
                if suffix == "p":
                    value = f"(void *)({value})"
                self.emit(indent,
                          f"py_dict_set_{ks}{suffix}({base}, "
                          f"{key_arg(idx, dict_key_type(bt))}, {value});")
            else:
                raise CompileError(f"cannot assign items on {bt}", node)
        else:
            raise CompileError(
                f"unsupported assignment target: {type(target).__name__}", node)

    def gen_aug_assign(self, node, scope, indent):
        rhs, rt = self.gen_expr(node.value, scope)
        if isinstance(node.target, ast.Name):
            name = node.target.id
            lt = self.declared_type(scope, name, node.target)
            lhs = self.c_name(scope, name, node.target)
            if lt == "bytearray" and isinstance(node.op, ast.Add):
                value = rhs
                if is_list(rt):
                    value = f"py_bytes_from_list({rhs}, 0)"
                self.emit(indent,
                          f"py_bytes_extend_inplace({lhs}, {value});")
                return
            if is_dict(lt) and isinstance(node.op, ast.BitOr):
                self.emit(indent, f"py_dict_update({lhs}, {rhs});")
                return
            new = self.aug_code(lhs, lt, node.op, rhs, rt, node)
            self.emit(indent, f"{lhs} = {self.cast(new, self.c.aug_type(lt, node.op, rt, node), lt)};")
        elif isinstance(node.target, ast.Attribute):
            obj_code, obj_t = (None, "unknown")
            if not (isinstance(node.target.value, ast.Name) and (
                    node.target.value.id in scope.module.imports
                    or self.c.resolve_class_name(
                        scope.module, node.target.value.id))):
                obj_code, obj_t = self.gen_expr(node.target.value, scope)
            if is_class(obj_t):
                _d, getter = self.c.find_method(
                    class_key(obj_t), node.target.attr)
                if getter is not None and getter.is_property:
                    tmp = self.temp("obj")
                    self.extra_decl(f"{c_type(obj_t)} {tmp};")
                    cur = self.method_call_code(
                        tmp, obj_t, node.target.attr, None)
                    lt = getter.return_type
                    new = self.aug_code(cur, lt, node.op, rhs, rt, node)
                    new_t = self.c.aug_type(lt, node.op, rt, node)
                    _d2, setter = self.c.find_method(
                        class_key(obj_t),
                        f"__pyaot_setter_{node.target.attr}")
                    if setter is None:
                        raise CompileError(
                            f"property {node.target.attr!r} has no "
                            "setter", node)
                    param_t = setter.param_types[setter.all_params[1]]
                    call = self.method_call_code_args(
                        tmp, obj_t, f"__pyaot_setter_{node.target.attr}",
                        [self.cast(new, new_t, param_t)])
                    self.emit(indent, "{")
                    self.emit(indent + 1, f"{tmp} = {obj_code};")
                    self.emit(indent + 1, f"{call};")
                    self.emit(indent, "}")
                    return
            lvalue, lt = self.attribute_lvalue(node.target, scope)
            # Attribute lvalue may contain a call; evaluate object once.
            if "py_field_ptr(" in lvalue and "(" in lvalue.split("py_field_ptr(")[1].split(",")[0]:
                obj_code, obj_t = self.gen_expr(node.target.value, scope)
                tmp = self.temp("obj")
                self.extra_decl(f"{c_type(obj_t)} {tmp};")
                self.emit(indent, "{")
                self.emit(indent + 1, f"{tmp} = {obj_code};")
                lvalue2 = self.field_ref(tmp, node.target.attr, lt)
                new = self.aug_code(lvalue2, lt, node.op, rhs, rt, node)
                self.emit(indent + 1, f"{lvalue2} = {self.cast(new, self.c.aug_type(lt, node.op, rt, node), lt)};")
                self.emit(indent, "}")
            else:
                new = self.aug_code(lvalue, lt, node.op, rhs, rt, node)
                self.emit(indent, f"{lvalue} = {self.cast(new, self.c.aug_type(lt, node.op, rt, node), lt)};")
        elif isinstance(node.target, ast.Subscript):
            base, bt = self.gen_expr(node.target.value, scope)
            idx, _ = self.gen_expr(node.target.slice, scope)
            if is_list(bt):
                elem_t = list_elem_type(bt)
                suffix = list_suffix(elem_t)
                t_list, t_idx = self.temp("list"), self.temp("idx")
                self.emit(indent, "{")
                self.emit(indent + 1, f"List *{t_list} = {base};")
                self.emit(indent + 1, f"long long {t_idx} = {idx};")
                cur = f"py_list_get_{suffix}({t_list}, {t_idx})"
                if suffix == "p":
                    cur = f"({c_type(elem_t)}){cur}"
                new = self.aug_code(cur, elem_t, node.op, rhs, rt, node)
                new_t = self.c.aug_type(elem_t, node.op, rt, node)
                value = self.cast(new, new_t, elem_t)
                if suffix == "p":
                    value = f"(void *)({value})"
                self.emit(indent + 1, f"py_list_set_{suffix}({t_list}, {t_idx}, {value});")
                self.emit(indent, "}")
            elif is_dict(bt):
                value_t = dict_value_type(bt)
                suffix = dict_suffix(value_t)
                ks = dict_key_suffix(dict_key_type(bt))
                t_dict, t_key = self.temp("dict"), self.temp("key")
                self.emit(indent, "{")
                self.emit(indent + 1, f"Dict *{t_dict} = {base};")
                self.emit(indent + 1,
                          f"{c_type(dict_key_type(bt))} {t_key} = {idx};")
                cur = f"py_dict_get_{ks}{suffix}({t_dict}, {key_arg(t_key, dict_key_type(bt))})"
                if suffix == "p":
                    cur = f"({c_type(value_t)}){cur}"
                new = self.aug_code(cur, value_t, node.op, rhs, rt, node)
                value = self.cast(
                    new, self.c.aug_type(value_t, node.op, rt, node),
                    value_t)
                if suffix == "p":
                    value = f"(void *)({value})"
                self.emit(indent + 1,
                          f"py_dict_set_{ks}{suffix}({t_dict}, "
                          f"{key_arg(t_key, dict_key_type(bt))}, {value});")
                self.emit(indent, "}")
            elif is_class(bt):
                if self.c.find_method(class_key(bt), "__getitem__")[1] is None \
                        or self.c.find_method(
                            class_key(bt), "__setitem__")[1] is None:
                    raise CompileError(
                        f"cannot augmented-assign items on {bt} "
                        "(define __getitem__/__setitem__)", node)
                elem_t = self.c.check_subscript_target(node.target, scope)
                t_obj, t_idx = self.temp("obj"), self.temp("idx")
                self.emit(indent, "{")
                self.emit(indent + 1, f"{c_type(bt)} {t_obj} = {base};")
                idx_t = self.c.expr_type(node.target.slice, scope)
                self.emit(indent + 1,
                          f"{c_type(idx_t)} {t_idx} = {idx};")
                cur = self.dunder_call_code(
                    t_obj, bt, "__getitem__", [t_idx], [idx_t], elem_t,
                    None, node, what="indexing")
                new = self.aug_code(cur, elem_t, node.op, rhs, rt, node)
                new_t = self.c.aug_type(elem_t, node.op, rt, node)
                call = self.dunder_call_code(
                    t_obj, bt, "__setitem__",
                    [t_idx, self.cast(new, new_t, elem_t)],
                    [idx_t, elem_t], "void", None, node,
                    what="item assignment")
                self.emit(indent + 1, f"{call};")
                self.emit(indent, "}")
            else:
                raise CompileError(f"cannot augmented-assign items on {bt}", node)
        else:
            raise CompileError("unsupported augmented assignment target", node)

    def gen_expr_stmt(self, node, scope, indent):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) \
                and node.func.id == "print":
            self.gen_print(node, scope, indent)
            return
        code, t = self.gen_expr(node, scope)
        if t == "void":
            self.emit(indent, f"{code};")
        else:
            self.emit(indent, f"(void)({code});")

    def gen_print(self, node, scope, indent):
        sep_code, end_code = c_escape(" "), c_escape("\n")
        file_node = None
        flush_code = None
        for kw in node.keywords:
            if kw.arg == "file":
                file_node = kw.value
                continue
            code, t = self.gen_expr(kw.value, scope)
            if kw.arg == "sep":
                sep_code = code if t != "none" else c_escape(" ")
            elif kw.arg == "end":
                end_code = code if t != "none" else c_escape("\n")
            elif kw.arg == "flush":
                flush_code = self.truthy(code, t)
        # Evaluate all arguments first (CPython order), then print.
        evaluated = []
        for arg in node.args:
            code, t = self.gen_expr(arg, scope)
            tmp = self.temp("print")
            self.emit(indent, "{")
            self.emit(indent + 1, f"{c_type(t)} {tmp} = {code};")
            evaluated.append((tmp, t, arg))
        file_code, file_t = "stdout", "file"
        if file_node is not None:
            fc, ft = self.gen_expr(file_node, scope)
            if ft != "none":
                ftmp = self.temp("pfile")
                self.emit(indent, "{")
                self.emit(indent + 1, f"{c_type(ft)} {ftmp} = {fc};")
                evaluated.append(None)  # marker for the extra brace
                file_code, file_t = ftmp, ft
        pieces = []
        for i, (code, t, arg) in enumerate(
                [e for e in evaluated if e is not None]):
            if i:
                pieces.append(sep_code)
            pieces.append(self.to_str(code, t, arg))
        pieces.append(end_code)
        if is_class(file_t):
            for piece in pieces:
                call = self.method_call_code_args(
                    file_code, file_t, "write", [piece])
                self.emit(indent + 1, f"(void)({call});")
            if flush_code is not None:
                call = self.method_call_code_args(
                    file_code, file_t, "flush", [])
                self.emit(indent + 1,
                          f"if ({flush_code}) (void)({call});")
        else:
            for piece in pieces:
                self.emit(indent + 1,
                          f'fprintf({file_code}, "%s", {piece});')
            if flush_code is not None:
                self.emit(indent + 1,
                          f"if ({flush_code}) fflush({file_code});")
        for _ in evaluated:
            self.emit(indent, "}")

    def truthy(self, code, t):
        if t == "notimpl" or t.startswith("iterator:"):
            return f"(({code}), 1)"
        if t == "environ":
            return f"(({code}), py_environ_len() != 0)"
        if t in NUMERIC:
            return f"({code} != 0)"
        if t == "str":
            return f"py_str_truthy({code})"
        if is_bytes_like(t):
            return f"(({code})->len != 0)"
        if is_list(t) or is_dict(t) or is_set(t) or is_tuple(t):
            return f"({code}->len != 0)"
        if t in ("re_match", "re_pattern", "hash"):
            return f"(({code}) != NULL)"
        if is_class(t):
            _, bool_m = self.c.find_method(class_key(t), "__bool__")
            if bool_m is not None:
                return self.method_call_code(code, t, "__bool__", None)
            _, len_m = self.c.find_method(class_key(t), "__len__")
            if len_m is not None:
                return (f"({self.method_call_code(code, t, '__len__', None)}"
                        f" != 0)")
            return f"(({code}), 1)"
        if t in ("file", "file_bytes"):
            return f"(({code}), 1)"
        if t == "typeobj":
            return f"(({code}) != NULL)"
        if t == "none":
            return f"(({code}), 0)"
        raise CompileError(f"value of type {t} has no truth value in pyaot")

    def to_str(self, code, t, node=None):
        if t == "notimpl":
            return f'(({code}), "NotImplemented")'
        if t.startswith("iterator:"):
            return f'(({code}), "<iterator>")'
        if t == "none":
            return f'(({code}), "None")'
        if is_bytes_like(t):
            return f"py_bytes_repr({code})"
        if t == "str":
            return f"py_str_or_none({code})"
        if t == "re_pattern":
            return f"py_re_pattern_repr({code})"
        if t == "re_match":
            return f"py_re_match_repr({code})"
        if t == "hash":
            return f"py_hash_repr({code})"
        if t == "typeobj":
            return f"py_type_repr({code})"
        if t == "int":
            return f"py_int_to_str({code})"
        if t == "float":
            return f"py_float_to_str({code})"
        if t == "bool":
            return f'(({code}) ? "True" : "False")'
        if is_list(t) or is_set(t):
            elem_t = list_elem_type(t) if is_list(t) else set_elem_type(t)
            if elem_t in ("int", "float", "bool", "str", "unknown"):
                fn = "py_list_to_str" if is_list(t) else "py_set_to_str"
                return f"{fn}({code}, {dict_kind(elem_t)})"
            tmp, idx, out = (self.temp("list"), self.temp("i"),
                             self.temp("out"))
            self.extra_decl(f"List *{tmp};")
            self.extra_decl(f"long long {idx};")
            self.extra_decl(f"char *{out};")
            elem_code = f"({c_type(elem_t)}){tmp}->data[{idx}].p"
            open_b, close_b = ("[", "]") if is_list(t) else ("{", "}")
            empty = '""' if is_list(t) else '"set()"'
            piece = (f"py_str_concat({idx} ? \", \" : \"\", "
                     f"{self.to_repr(elem_code, elem_t, node)})")
            return (f"({{ {tmp} = {code}; "
                    f"if ({tmp}->len == 0) {out} = py_strdup({empty if is_set(t) else chr(34)+'[]'+chr(34)}); "
                    f"else {{ {out} = py_strdup(\"{open_b}\"); "
                    f"for ({idx} = 0; {idx} < {tmp}->len; {idx}++) "
                    f"{out} = py_str_concat({out}, {piece}); "
                    f"{out} = py_str_concat({out}, \"{close_b}\"); }} "
                    f"{out}; }})")
        if is_tuple(t):
            elems = tuple_elem_types(t)
            tmp = self.temp("tuple")
            self.extra_decl(f"List *{tmp};")
            parts = [f"({tmp} = {code})", c_escape("(")]
            for i, elem_t in enumerate(elems):
                if i:
                    parts.append(c_escape(", "))
                suffix = list_suffix(elem_t)
                elem_code = f"py_list_get_{suffix}({tmp}, {i})"
                if suffix == "p":
                    elem_code = f"({c_type(elem_t)}){elem_code}"
                parts.append(self.to_repr(elem_code, elem_t, node))
            if len(elems) == 1:
                parts.append(c_escape(","))
            parts.append(c_escape(")"))
            result = parts[1]
            for part in parts[2:]:
                result = f"py_str_concat({result}, {part})"
            return f"({parts[0]}, {result})"
        if is_dict(t):
            value_t = dict_value_type(t)
            if value_t in ("int", "float", "bool", "str", "unknown") \
                    and not is_class(dict_key_type(t)):
                return (f"py_dict_to_str({code}, "
                        f"{dict_kind(value_t)})")
            tmp, idx, out = (self.temp("dict"), self.temp("i"),
                             self.temp("out"))
            self.extra_decl(f"Dict *{tmp};")
            self.extra_decl(f"long long {idx};")
            self.extra_decl(f"char *{out};")
            field = dict_suffix(value_t)
            value_code = f"{tmp}->data[{idx}].{field}"
            if field == "p":
                value_code = f"({c_type(value_t)}){value_code}"
            key_t = dict_key_type(t)
            if is_class(key_t):
                key_repr = self.to_repr(
                    f"({c_type(key_t)}){tmp}->data[{idx}].kp", key_t, node)
            else:
                key_repr = (f"py_dict_key_repr({tmp}, "
                            f"&{tmp}->data[{idx}])")
            piece = (f"py_str_concat({idx} ? \", \" : \"\", "
                     f"py_str_concat({key_repr}, py_str_concat(\": \", "
                     f"{self.to_repr(value_code, value_t, node)})))")
            return (f"({{ {tmp} = {code}; {out} = py_strdup(\"{{\"); "
                    f"for ({idx} = 0; {idx} < {tmp}->len; {idx}++) "
                    f"{out} = py_str_concat({out}, {piece}); "
                    f"py_str_concat({out}, \"}}\"); }})")
        if is_class(t):
            key = class_key(t)
            defining, method = self.c.find_method(key, "__str__")
            if method is None:
                if self.c.find_method(key, "__repr__")[1] is not None:
                    return self.method_call_code(code, t, "__repr__", None)
                if self.c.classes[key].is_exception:
                    tmp = self.temp("exc")
                    self.extra_decl(f"{c_type(t)} {tmp};")
                    return (f"({{ {tmp} = {code}; "
                            f"{tmp}->f_args && {tmp}->f_args->len > 0 "
                            f"? py_list_get_s({tmp}->f_args, 0) "
                            f": py_strdup(\"\"); }})")
                raise CompileError(
                    f"cannot print/str() a {self.c.classes[key].name!r} instance: "
                    "define __str__ or __repr__ in the class", node)
            return self.method_call_code(code, t, "__str__", None)
        raise CompileError(f"cannot convert {t} to str", node)

    def to_repr(self, code, t, node=None):
        if is_bytes_like(t):
            return f"py_bytes_repr({code})"
        if t == "notimpl":
            return f'(({code}), "NotImplemented")'
        if t.startswith("iterator:"):
            return f'(({code}), "<iterator>")'
        if t == "str":
            tmp = self.temp("repr")
            self.extra_decl(f"char *{tmp};")
            return (f"({{ {tmp} = {code}; {tmp} == NULL ? \"None\" "
                    f": py_str_repr({tmp}); }})")
        if is_class(t):
            key = class_key(t)
            _, method = self.c.find_method(key, "__repr__")
            if method is not None:
                return self.method_call_code(code, t, "__repr__", None)
            if self.c.classes[key].is_exception:
                msg = self.to_str(code, t, node)
                name = self.c.classes[key].name
                tmp = self.temp("excmsg")
                self.extra_decl(f"char *{tmp};")
                return (f"({{ {tmp} = {msg}; {tmp}[0] ? "
                        f"py_str_concat({c_escape(name + '(')}, "
                        f"py_str_concat(py_str_repr({tmp}), \")\")) "
                        f": {c_escape(name + '()')}; }})")
            # Fall back to __str__ (CPython would use a default object repr
            # with an address; documented difference).
            return self.to_str(code, t, node)
        return self.to_str(code, t, node)


    def list_search_code(self, list_code, elem_t, value_code, value_t,
                         mode, node):
        """contains/index/count/remove on a list whose elements use
        __eq__ (class elements); mode in contains/index/count/remove."""
        tmp, idx, found = self.temp("list"), self.temp("i"), self.temp("found")
        elem_code = f"({c_type(elem_t)}){tmp}->data[{idx}].p"
        eq = self.compare_code(elem_code, elem_t, ast.Eq(),
                               value_code, value_t, node)
        if mode == "count":
            return (f"({{ List *{tmp} = {list_code}; long long {found} = 0; "
                    f"for (long long {idx} = 0; {idx} < {tmp}->len; {idx}++) "
                    f"if ({eq}) {found}++; {found}; }})")
        if mode == "contains":
            return (f"({{ List *{tmp} = {list_code}; int {found} = 0; "
                    f"for (long long {idx} = 0; {idx} < {tmp}->len; {idx}++) "
                    f"if ({eq}) {{ {found} = 1; break; }} {found}; }})")
        # index / remove: die if not found
        die = 'py_die("ValueError: value is not in list")' \
            if mode == "index" else \
            'py_die("ValueError: list.remove(x): x not in list")'
        body = f"{found} = {idx}; break;"
        result = found if mode == "index" else \
            f"(py_list_remove_at({tmp}, {found}), (void)0)"
        return (f"({{ List *{tmp} = {list_code}; long long {found} = -1; "
                f"for (long long {idx} = 0; {idx} < {tmp}->len; {idx}++) "
                f"if ({eq}) {{ {body} }} "
                f"if ({found} < 0) {die}; {result}; }})")

    def aug_code(self, lc, lt, op, rc, rt, node):
        """Code for `lhs op= rhs` value: __iadd__ etc. if defined,
        else the binary operation."""
        names = BINOP_DUNDERS.get(type(op))
        if names is not None and is_class(lt) and self.c.find_method(
                class_key(lt), names[2])[1] is not None \
                and self.c.dunder_applicable(
                    self.c.find_method(class_key(lt), names[2])[1], rt):
            result = self.c.aug_type(lt, op, rt, node)
            fallback = self.binop_code(lc, lt, op, rc, rt, node) \
                if self.c.find_method(class_key(lt), names[0])[1] is not None \
                or (is_class(rt) and self.c.find_method(
                    class_key(rt), names[1])[1] is not None) else None
            return self.dunder_call_code(
                lc, lt, names[2], [rc], [rt], result, fallback, node,
                what=type(op).__name__ + "=")
        return self.binop_code(lc, lt, op, rc, rt, node)

    def binop_code(self, lc, lt, op, rc, rt, node):
        result = self.c.binop_type(lt, op, rt, node)
        names = BINOP_DUNDERS.get(type(op))
        if names is not None and (is_class(lt) or is_class(rt)):
            fwd, refl, _inplace = names
            left_name = self.c.dunder_for(lt, fwd, rt)[2] \
                if is_class(lt) else fwd
            right_name = self.c.dunder_for(rt, refl, lt)[2] \
                if is_class(rt) else refl
            left = (lc, lt, left_name, [rc], [rt]) \
                if is_class(lt) and self.c.find_method(
                    class_key(lt), left_name)[1] is not None and \
                self.c.dunder_applicable(
                    self.c.find_method(class_key(lt), left_name)[1],
                    rt) else None
            right = (rc, rt, right_name, [lc], [lt]) \
                if is_class(rt) and self.c.find_method(
                    class_key(rt), right_name)[1] is not None and \
                self.c.dunder_applicable(
                    self.c.find_method(class_key(rt), right_name)[1],
                    lt) else None
            if left is not None or right is not None:
                # Reflected-first when right type is a proper subclass
                # of left type and overrides the reflected method.
                order = [left, right]
                if left is not None and right is not None \
                        and self.c.is_subclass(class_key(rt), class_key(lt)) \
                        and class_key(rt) != class_key(lt):
                    defining, _m = self.c.find_method(class_key(rt), refl)
                    if defining is not None and \
                            defining.key != class_key(lt):
                        order = [right, left]
                order = [o for o in order if o is not None]
                code = None
                for obj_code, obj_t, attr, arg_codes, arg_types in \
                        reversed(order):
                    code = self.dunder_call_code(
                        obj_code, obj_t, attr, arg_codes, arg_types,
                        result, code, node,
                        what=type(op).__name__)
                return code
        if isinstance(op, ast.BitOr) and is_dict(result):
            tmp = self.temp("dict")
            self.extra_decl(f"Dict *{tmp};")
            return (f"({tmp} = py_dict_copy({lc}), "
                    f"py_dict_update({tmp}, {rc}), {tmp})")
        if is_bytes_like(lt) and is_bytes_like(rt) \
                and isinstance(op, ast.Add):
            mutable = 1 if lt == "bytearray" else 0
            return f"py_bytes_concat({lc}, {rc}, {mutable})"
        if isinstance(op, ast.Mult) and (is_bytes_like(lt)
                                          or is_bytes_like(rt)):
            b_code, n_code = (lc, rc) if is_bytes_like(lt) else (rc, lc)
            mutable = 1 if (lt if is_bytes_like(lt) else rt) \
                == "bytearray" else 0
            return f"py_bytes_repeat({b_code}, {n_code}, {mutable})"
        if lt == "str" and rt == "str" and isinstance(op, ast.Add):
            return f"py_str_concat({lc}, {rc})"
        if isinstance(op, ast.Mult) and "str" in (lt, rt):
            s, n = (lc, rc) if lt == "str" else (rc, lc)
            return f"py_str_repeat({s}, {n})"
        if is_set(lt) and is_set(rt):
            kind = dict_kind(set_elem_type(result))
            fn = {ast.BitOr: "py_set_union", ast.BitAnd: "py_set_intersection",
                  ast.Sub: "py_set_difference"}.get(type(op))
            if fn:
                return f"{fn}({lc}, {rc}, {kind})"
            # symmetric difference: (a-b)|(b-a)
            return (f"py_set_union(py_set_difference({lc}, {rc}, {kind}), "
                    f"py_set_difference({rc}, {lc}, {kind}), {kind})")
        if is_tuple(lt) and is_tuple(rt):
            return f"py_list_concat({lc}, {rc})"
        if is_list(lt) and is_list(rt):
            return f"py_list_concat({lc}, {rc})"
        if isinstance(op, ast.Mult) and (is_list(lt) or is_list(rt)):
            list_code, n_code = (lc, rc) if is_list(lt) else (rc, lc)
            return f"py_list_repeat({list_code}, {n_code})"
        if isinstance(op, ast.Div):
            return f"py_div_d({lc}, {rc})"
        if isinstance(op, ast.FloorDiv):
            fn = "py_floordiv_d" if result == "float" else "py_floordiv_ll"
            return f"{fn}({lc}, {rc})"
        if isinstance(op, ast.Mod):
            fn = "py_mod_d" if result == "float" else "py_mod_ll"
            return f"{fn}({lc}, {rc})"
        if isinstance(op, ast.Pow):
            if result == "int":
                return f"py_pow_ll({lc}, {rc})"
            return f"pow({lc}, {rc})"
        if result == "int" and isinstance(op, (ast.Add, ast.Sub, ast.Mult)):
            fn = {ast.Add: "py_int_add", ast.Sub: "py_int_sub",
                  ast.Mult: "py_int_mul"}[type(op)]
            return f"{fn}({lc}, {rc})"
        symbol = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*",
                  ast.BitAnd: "&", ast.BitOr: "|", ast.BitXor: "^",
                  ast.LShift: "<<", ast.RShift: ">>"}[type(op)]
        return f"({lc} {symbol} {rc})"

    def compare_code(self, lc, lt, op, rc, rt, node):
        if isinstance(op, (ast.Eq, ast.NotEq)) \
                and lt not in ("unknown", "none") \
                and rt not in ("unknown", "none") \
                and self.c.promote_type(lt, rt) is None \
                and not (is_class(lt) and self.c.find_method(
                    class_key(lt), "__eq__")[1] is not None) \
                and not (is_class(rt) and self.c.find_method(
                    class_key(rt), "__eq__")[1] is not None) \
                and not (is_bytes_like(lt) and is_bytes_like(rt)):
            # Incompatible types compare unequal, as in CPython.
            result = "0" if isinstance(op, ast.Eq) else "1"
            return f"(({lc}), ({rc}), {result})"
        if isinstance(op, (ast.Eq, ast.NotEq)) and (is_class(lt)
                                                    or is_class(rt)):
            fwd, refl = COMPARE_DUNDERS[type(op)]
            has_left = is_class(lt) and self.c.find_method(
                class_key(lt), fwd)[1] is not None and \
                self.c.dunder_applicable(
                    self.c.find_method(class_key(lt), fwd)[1], rt)
            has_right = is_class(rt) and self.c.find_method(
                class_key(rt), refl)[1] is not None and \
                self.c.dunder_applicable(
                    self.c.find_method(class_key(rt), refl)[1], lt)
            # __ne__ may default to negated __eq__
            if isinstance(op, ast.NotEq) and not has_left and not has_right:
                eq_left = is_class(lt) and self.c.find_method(
                    class_key(lt), "__eq__")[1] is not None and \
                    self.c.dunder_applicable(
                        self.c.find_method(class_key(lt), "__eq__")[1], rt)
                eq_right = is_class(rt) and self.c.find_method(
                    class_key(rt), "__eq__")[1] is not None and \
                    self.c.dunder_applicable(
                        self.c.find_method(class_key(rt), "__eq__")[1], lt)
                if not eq_left and not eq_right:
                    if is_class(lt) and is_class(rt):
                        ident = f"((void *)({lc}) == (void *)({rc}))"
                    else:
                        ident = f"((void)({lc}), (void)({rc}), 0)"
                    return f"(!{ident})"
            elif not has_left and not has_right:
                if is_class(lt) and is_class(rt):
                    return f"((void *)({lc}) == (void *)({rc}))"
                return f"((void)({lc}), (void)({rc}), 0)"
        if type(op) in COMPARE_DUNDERS and (is_class(lt) or is_class(rt)):
            fwd, refl = COMPARE_DUNDERS[type(op)]
            # __ne__ defaults to negated __eq__
            if isinstance(op, ast.NotEq) and not (
                    is_class(lt) and self.c.find_method(
                        class_key(lt), "__ne__")[1] is not None
                    and self.c.dunder_applicable(
                        self.c.find_method(class_key(lt), "__ne__")[1], rt)
                    ) and not (
                    is_class(rt) and self.c.find_method(
                        class_key(rt), "__ne__")[1] is not None
                    and self.c.dunder_applicable(
                        self.c.find_method(class_key(rt), "__ne__")[1], lt)):
                if (is_class(lt) and self.c.find_method(
                        class_key(lt), "__eq__")[1] is not None
                        and self.c.dunder_applicable(
                            self.c.find_method(class_key(lt), "__eq__")[1],
                            rt)) or (
                        is_class(rt) and self.c.find_method(
                            class_key(rt), "__eq__")[1] is not None
                        and self.c.dunder_applicable(
                            self.c.find_method(class_key(rt), "__eq__")[1],
                            lt)):
                    eq_code = self.compare_code(lc, lt, ast.Eq(), rc, rt,
                                                node)
                    return f"(!{eq_code})"
            left = (lc, lt, fwd, [rc], [rt]) \
                if is_class(lt) and self.c.find_method(
                    class_key(lt), fwd)[1] is not None and \
                self.c.dunder_applicable(
                    self.c.find_method(class_key(lt), fwd)[1], rt) else None
            right = (rc, rt, refl, [lc], [lt]) \
                if is_class(rt) and self.c.find_method(
                    class_key(rt), refl)[1] is not None and \
                self.c.dunder_applicable(
                    self.c.find_method(class_key(rt), refl)[1], lt) else None
            if left is not None or right is not None:
                order = [left, right]
                if left is not None and right is not None \
                        and self.c.is_subclass(class_key(rt), class_key(lt)) \
                        and class_key(rt) != class_key(lt):
                    defining, _m = self.c.find_method(class_key(rt), refl)
                    if defining is not None and \
                            defining.key != class_key(lt):
                        order = [right, left]
                order = [o for o in order if o is not None]
                if isinstance(op, (ast.Eq, ast.NotEq)):
                    # Both NotImplemented: identity fallback
                    if is_class(lt) or is_class(rt):
                        ident = f"((void *)({lc}) == (void *)({rc}))" \
                            if is_class(lt) and is_class(rt) else "0"
                    else:
                        ident = "0"
                    code = ident if isinstance(op, ast.Eq) \
                        else f"(!{ident})"
                else:
                    code = None
                for obj_code, obj_t, attr, arg_codes, arg_types in \
                        reversed(order):
                    code = self.dunder_call_code(
                        obj_code, obj_t, attr, arg_codes, arg_types,
                        "bool", code, node, what="comparison")
                return f"({code} != 0)"
        if lt == "typeobj" and rt == "typeobj" \
                and isinstance(op, (ast.Eq, ast.NotEq, ast.Is, ast.IsNot)):
            eq = f"(strcmp({lc}, {rc}) == 0)"
            return eq if isinstance(op, (ast.Eq, ast.Is)) else f"(!{eq})"
        if isinstance(op, (ast.In, ast.NotIn)):
            if is_class(rt) and self.c.find_method(
                    class_key(rt), "__contains__")[1] is not None \
                    and self.c.dunder_applicable(
                        self.c.find_method(class_key(rt),
                                           "__contains__")[1], lt):
                code = self.dunder_call_code(
                    rc, rt, "__contains__", [lc], [lt], "bool", None,
                    node, what="in")
                code = f"({code} != 0)"
            elif is_class(rt) and self.c.find_method(
                    class_key(rt), "__iter__")[1] is not None:
                _d, iter_m = self.c.find_method(class_key(rt), "__iter__")
                iter_code = self.method_call_code(rc, rt, "__iter__", None)
                if is_list(iter_m.return_type):
                    elem_t = list_elem_type(iter_m.return_type)
                    if is_class(elem_t) and self.c.find_method(
                            class_key(elem_t), "__eq__")[1] is not None:
                        tmp, idx, found = (self.temp("iter"),
                                           self.temp("i"),
                                           self.temp("found"))
                        elem_code = (f"({c_type(elem_t)})"
                                     f"{tmp}->data[{idx}].p")
                        eq = self.compare_code(lc, lt, ast.Eq(),
                                               elem_code, elem_t, node)
                        code = (f"({{ List *{tmp} = {iter_code}; "
                                f"int {found} = 0; "
                                f"for (long long {idx} = 0; "
                                f"{idx} < {tmp}->len; {idx}++) "
                                f"if ({eq}) {{ {found} = 1; break; }} "
                                f"{found}; }})")
                    else:
                        suffix = list_suffix(elem_t)
                        value = f"(void *)({lc})" if suffix == "p" else lc
                        code = (f"py_list_contains_{suffix}"
                                f"({iter_code}, {value})")
                elif is_class(iter_m.return_type) and self.c.find_method(
                        class_key(iter_m.return_type), "__next__")[1] is not None:
                    it_t = iter_m.return_type
                    _d2, next_m = self.c.find_method(class_key(it_t),
                                                     "__next__")
                    elem_t = next_m.return_type
                    tmp, found, elem = (self.temp("it"), self.temp("found"),
                                        self.temp("elem"))
                    eq = self.compare_code(lc, lt, ast.Eq(), elem, elem_t,
                                           node)
                    next_call = self.method_call_code(tmp, it_t,
                                                      "__next__", None)
                    code = (
                        f"({{ {c_type(it_t)} {tmp} = {iter_code}; "
                        f"int {found} = 0; "
                        f"{c_type(elem_t)} {elem} = {c_zero(elem_t)}; "
                        f"while (1) {{ jmp_buf _buf{found}; "
                        f"jmp_buf *_prev{found} = py_handler; "
                        f"py_handler = &_buf{found}; "
                        f"if (setjmp(_buf{found}) == 0) {{ "
                        f"{elem} = {next_call}; "
                        f"py_handler = _prev{found}; }} else {{ "
                        f"py_handler = _prev{found}; "
                        f"if (py_exc_matches(\"StopIteration\")) break; "
                        f"py_die(py_exc_msg); }} "
                        f"if ({eq}) {{ {found} = 1; break; }} }} "
                        f"{found}; }})")
                else:
                    raise CompileError(
                        "__iter__ must return a list or iterator object "
                        "for `in` in pyaot", node)
            elif is_class(rt) and self.c.find_method(
                    class_key(rt), "__getitem__")[1] is not None:
                _d, get_m = self.c.find_method(class_key(rt),
                                               "__getitem__")
                elem_t = get_m.return_type
                tmp, idx, found, elem = (self.temp("obj"), self.temp("i"),
                                         self.temp("found"),
                                         self.temp("elem"))
                eq = self.compare_code(lc, lt, ast.Eq(), elem, elem_t,
                                       node)
                get_call = self.method_call_code_args(
                    tmp, rt, "__getitem__", [idx])
                code = (
                    f"({{ {c_type(rt)} {tmp} = {rc}; "
                    f"int {found} = 0; "
                    f"{c_type(elem_t)} {elem} = {c_zero(elem_t)}; "
                    f"for (long long {idx} = 0; ; {idx}++) {{ "
                    f"jmp_buf _buf{found}; "
                    f"jmp_buf *_prev{found} = py_handler; "
                    f"py_handler = &_buf{found}; "
                    f"if (setjmp(_buf{found}) == 0) {{ "
                    f"{elem} = {get_call}; "
                    f"py_handler = _prev{found}; }} else {{ "
                    f"py_handler = _prev{found}; "
                    f"if (py_exc_matches(\"IndexError\")) break; "
                    f"py_die(py_exc_msg); }} "
                    f"if ({eq}) {{ {found} = 1; break; }} }} "
                    f"{found}; }})")
            elif is_list(rt):
                elem_t = list_elem_type(rt)
                if elem_t == "bytes" and lt == "bytes":
                    code = (f"py_list_contains_kind({rc}, 5, 0, 0.0, "
                            f"\"\", (void *)({lc}))")
                elif is_class(elem_t) and self.c.find_method(
                        class_key(elem_t), "__eq__")[1] is not None:
                    code = self.list_search_code(rc, elem_t, lc, lt,
                                                 "contains", node)
                else:
                    suffix = list_suffix(elem_t)
                    value = f"(void *)({lc})" if suffix == "p" else lc
                    code = f"py_list_contains_{suffix}({rc}, {value})"
            elif is_bytes_like(rt):
                if lt in ("int", "bool"):
                    tmp = self.temp("byte")
                    self.extra_decl(f"long long {tmp};")
                    sub = (f"({{ {tmp} = {lc}; "
                           f"py_bytes_new((const unsigned char *)"
                           f"&{tmp}, 1, 0); }})")
                    code = (f"(py_bytes_find_from({rc}, {sub}, 0, "
                            f"({rc})->len) >= 0)")
                else:
                    code = (f"(py_bytes_find_from({rc}, {lc}, 0, "
                            f"({rc})->len) >= 0)")
            elif rt == "str":
                code = f"(strstr({rc}, {lc}) != NULL)"
            elif rt == "environ":
                code = f"(({rc}), py_environ_contains({lc}))"
            elif is_dict(rt):
                ks = dict_key_suffix(dict_key_type(rt))
                code = f"py_dict_contains_{ks}({rc}, {key_arg(lc, dict_key_type(rt))})"
            elif is_set(rt):
                if set_elem_type(rt) == "bytes" and lt == "bytes":
                    code = (f"py_list_contains_kind({rc}, 5, 0, 0.0, "
                            f"\"\", (void *)({lc}))")
                else:
                    suffix = list_suffix(set_elem_type(rt))
                    value = f"(void *)({lc})" if suffix == "p" else lc
                    code = f"py_list_contains_{suffix}({rc}, {value})"
            elif is_tuple(rt):
                elems = tuple_elem_types(rt)
                checks = []
                tmp = self.temp("tuple")
                self.extra_decl(f"List *{tmp};")
                for i, elem_t in enumerate(elems):
                    if self.c.promote_type(lt, elem_t) is None and lt != "unknown":
                        continue
                    suffix = list_suffix(elem_t)
                    elem_code = f"py_list_get_{suffix}({tmp}, {i})"
                    if suffix == "p":
                        elem_code = f"({c_type(elem_t)}){elem_code}"
                    checks.append(self.compare_code(
                        lc, lt, ast.Eq(), elem_code, elem_t, node))
                code = f"({tmp} = {rc}, ({' || '.join(checks) if checks else '0'}))"
            else:
                raise CompileError(
                    "in operator needs a list, string, dict, set, or tuple "
                    "on the right", node)
            return f"(!{code})" if isinstance(op, ast.NotIn) else code
        if lt == "none" and rt == "none":
            code = f"(({lc}), ({rc}), 1)"
            return f"(!{code})" if isinstance(op, (ast.NotEq, ast.IsNot)) else code
        if lt == "none" or rt == "none":
            other_code, other_t = (rc, rt) if lt == "none" else (lc, lt)
            if is_class(other_t) or is_dict(other_t) or is_list(other_t) \
                    or is_set(other_t) or is_tuple(other_t) or other_t in (
                        "str", "re_pattern", "re_match", "hash", "file",
                        "bytes", "bytearray", "typeobj"):
                code = f"({other_code} == NULL)"
            else:
                code = f"(({other_code}), 0)"
            return f"(!{code})" if isinstance(op, (ast.NotEq, ast.IsNot)) else code
        if is_set(lt) and is_set(rt):
            kind = dict_kind(set_elem_type(self.c.promote_type(lt, rt)))
            if isinstance(op, (ast.Eq, ast.NotEq)):
                code = f"py_set_eq_kind({lc}, {rc}, {kind})"
                return f"(!{code})" if isinstance(op, ast.NotEq) else code
            # subset/superset via difference emptiness
            if isinstance(op, (ast.LtE, ast.Lt)):
                code = f"(py_set_difference({lc}, {rc}, {kind})->len == 0)"
                if isinstance(op, ast.Lt):
                    code = f"({code} && ({lc})->len < ({rc})->len)"
                return code
            code = f"(py_set_difference({rc}, {lc}, {kind})->len == 0)"
            if isinstance(op, ast.Gt):
                code = f"({code} && ({lc})->len > ({rc})->len)"
            return code
        if (is_list(lt) and is_list(rt)) or (is_tuple(lt) and is_tuple(rt)):
            if is_tuple(lt):
                ea, eb = tuple_elem_types(lt), tuple_elem_types(rt)
                if len(ea) != len(eb):
                    return f"(({lc}), ({rc}), 0)" if isinstance(op, ast.Eq) \
                        else f"(({lc}), ({rc}), 1)"
                tmp_l, tmp_r = self.temp("tuple"), self.temp("tuple")
                self.extra_decl(f"List *{tmp_l};")
                self.extra_decl(f"List *{tmp_r};")
                checks = []
                for i, (x, y) in enumerate(zip(ea, eb)):
                    sx, sy = list_suffix(x), list_suffix(y)
                    cx = f"py_list_get_{sx}({tmp_l}, {i})"
                    cy = f"py_list_get_{sy}({tmp_r}, {i})"
                    if sx == "p":
                        cx = f"({c_type(x)}){cx}"
                    if sy == "p":
                        cy = f"({c_type(y)}){cy}"
                    checks.append(self.compare_code(cx, x, ast.Eq(), cy, y, node))
                code = (f"({tmp_l} = {lc}, {tmp_r} = {rc}, "
                        f"({' && '.join(checks) if checks else '1'}))")
                return f"(!{code})" if isinstance(op, ast.NotEq) else code
            elem_t = list_elem_type(self.c.promote_type(lt, rt))
            kind = dict_kind(elem_t) if elem_t in (
                "int", "float", "str", "bool", "bytes") else 3
            code = f"py_list_eq_kind({lc}, {rc}, {kind})"
            return f"(!{code})" if isinstance(op, ast.NotEq) else code
        if is_dict(lt) and is_dict(rt):
            vt = dict_value_type(self.c.promote_type(lt, rt))
            kind = dict_kind(vt) if vt in (
                "int", "float", "str", "bool", "bytes") else 4
            code = f"py_dict_eq({lc}, {rc}, {kind})"
            return f"(!{code})" if isinstance(op, ast.NotEq) else code
        symbol = {ast.Eq: "==", ast.NotEq: "!=", ast.Is: "==",
                  ast.IsNot: "!=", ast.Lt: "<",
                  ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">="}[type(op)]
        if is_bytes_like(lt) and is_bytes_like(rt):
            if isinstance(op, (ast.Eq, ast.Is)):
                return f"py_bytes_eq({lc}, {rc})"
            if isinstance(op, (ast.NotEq, ast.IsNot)):
                return f"(!py_bytes_eq({lc}, {rc}))"
            return f"(py_bytes_cmp({lc}, {rc}) {symbol} 0)"
        if lt == "str" and rt == "str":
            if isinstance(op, (ast.Eq, ast.Is)):
                return f"py_str_eq_nullable({lc}, {rc})"
            if isinstance(op, (ast.NotEq, ast.IsNot)):
                return f"(!py_str_eq_nullable({lc}, {rc}))"
            return f"(py_str_cmp_nullable({lc}, {rc}) {symbol} 0)"
        if is_class(lt) and is_class(rt):
            if isinstance(op, (ast.Eq, ast.NotEq)):
                _, eq = self.c.find_method(class_key(lt), "__eq__")
                if eq is not None:
                    tmp = self.temp("obj")
                    self.extra_decl(f"{c_type(lt)} {tmp};")
                    call = self.method_call_code(tmp, lt, "__eq__", None)
                    # method_call_code with None fills defaults; rebuild with rc
                    defining, method = self.c.find_method(class_key(lt), "__eq__")
                    call = (f"{method.c_name}((struct {defining.struct_name} *)({tmp}), "
                            f"(struct {defining.struct_name} *)({rc}))")
                    code = f"({tmp} = {lc}, {tmp} == NULL ? ({rc} == NULL) : {call})"
                    return f"(!{code})" if isinstance(op, ast.NotEq) else code
            return f"((void *)({lc}) {symbol} (void *)({rc}))"
        return f"({lc} {symbol} {rc})"

    def method_call_code(self, obj_code, obj_type, attr, node, scope=None):
        key = class_key(obj_type)
        defining, method = self.c.find_method(key, attr)
        if method is None:
            raise CompileError(
                f"class {self.c.classes[key].name!r} has no method {attr!r}", node)
        if isinstance(node, ast.Call):
            overrides = self.closure_default_overrides(
                obj_code, obj_type, method) if attr == "__call__" else {}
            codes = self.build_call_codes(
                method, node, scope, skip_self=not method.is_static,
                default_overrides=overrides)
            if method.is_classmethod:
                codes = [c_escape(self.c.classes[key].name)] + codes
        else:
            codes = [f"g_default_{method.c_name}_{p}"
                     if p in method.defaults else c_zero(method.param_types[p])
                     for p in method.all_params[1:]]
        return self.method_call_code_args(obj_code, obj_type, attr, codes)

    def method_call_code_args(self, obj_code, obj_type, attr, codes):
        """Call method attr on obj with pre-built argument C codes
        (already cast to the method's parameter types by caller, or
        raw codes cast here when lengths match the parameters)."""
        key = class_key(obj_type)
        defining, method = self.c.find_method(key, attr)
        if method is None:
            raise CompileError(
                f"class {self.c.classes[key].name!r} has no method {attr!r}")
        params = method.all_params[1:]
        if len(codes) < len(params):
            codes = list(codes) + [
                f"g_default_{method.c_name}_{p}"
                if p in method.defaults else c_zero(method.param_types[p])
                for p in params[len(codes):]]
        if (key, attr) in self.dispatches:
            info = self.c.classes[key]
            return (f"dispatch_{info.module.prefix}_{info.name}_{attr}"
                    f"({', '.join([obj_code] + list(codes))})")
        if method.is_static or method.is_classmethod:
            return f"{method.c_name}({', '.join(codes)})"
        args = [f"(struct {defining.struct_name} *)({obj_code})"] + list(codes)
        return f"{method.c_name}({', '.join(args)})"

    def dunder_call_code(self, obj_code, obj_type, attr, arg_codes,
                         arg_types, result_t, fallback_code, node,
                         what="operation"):
        """Call a dunder, honouring NotImplemented: if the method
        returns NotImplemented (py_notimpl_flag), evaluate
        fallback_code instead (reflected op), or raise TypeError
        when fallback_code is None."""
        _defining, method = self.c.find_method(class_key(obj_type), attr)
        params = method.all_params[1:]
        codes = []
        for i, (code, t) in enumerate(zip(arg_codes, arg_types)):
            param_t = method.param_types[params[i]] \
                if i < len(params) else t
            codes.append(self.cast(code, t, param_t))
        call = self.method_call_code_args(obj_code, obj_type, attr, codes)
        call = self.cast(call, method.return_type, result_t)
        if result_t == "void":
            return call
        tmp = self.temp("dunder")
        if fallback_code is None:
            fallback = (f'py_die("TypeError: unsupported operand type(s) '
                        f'for {what}"), {c_zero(result_t) if result_t != "str" else chr(34)+chr(34)}')
        else:
            fallback = fallback_code
        return (f"({{ {c_type(result_t)} {tmp}; py_notimpl_flag = 0; "
                f"{tmp} = {call}; "
                f"py_notimpl_flag ? ({fallback}) : {tmp}; }})")

    def gen_expr(self, node, scope):
        """Return (C code, type)."""
        c = self.c
        if isinstance(node, ast.Constant):
            v = node.value
            if isinstance(v, bool):
                return ("1" if v else "0"), "bool"
            if isinstance(v, int):
                return f"{v}LL", "int"
            if isinstance(v, float):
                if math.isnan(v):
                    return "NAN", "float"
                if math.isinf(v):
                    return ("INFINITY" if v > 0 else "-INFINITY"), "float"
                return repr(v), "float"
            if isinstance(v, str):
                return c_escape(v), "str"
            if isinstance(v, bytes):
                return (f"py_bytes_new((const unsigned char *)"
                        f"{c_bytes_escape(v)}, {len(v)}, 0)"), "bytes"
            if v is None:
                return "NULL", "none"
            raise CompileError(f"unsupported literal: {type(v).__name__}", node)
        if isinstance(node, ast.NamedExpr):
            code, t = self.gen_expr(node.value, scope)
            target_t = self.declared_type(scope, node.target.id,
                                          node.target)
            name = self.c_name(scope, node.target.id, node.target)
            flag = ""
            if node.target.id in scope.module.module_vars and \
                    node.target.id not in scope.renames and (
                        scope.function is None
                        or node.target.id in
                        scope.function.declared_globals):
                flag = (f"g_def_{scope.module.prefix}_"
                        f"{node.target.id} = 1; ")
            return (f"({{ {name} = {self.cast(code, t, target_t)}; "
                    f"{flag}{name}; }})"), target_t
        if isinstance(node, ast.Name):
            module = scope.module
            if node.id in ("__name__", "__file__") and \
                    node.id not in module.module_vars and \
                    not (scope.function is not None and (
                        node.id in scope.function.all_params
                        or node.id in scope.function.locals)):
                if node.id == "__name__":
                    return c_escape(module.name), "str"
                return c_escape(module.path or ""), "str"
            if node.id == "NotImplemented" and \
                    c.lookup_type(scope, node.id) == "unknown" and \
                    node.id not in module.functions:
                return "(py_notimpl_flag = 1, 0LL)", "notimpl"
            shadowed = scope.function is not None and (
                node.id in scope.function.all_params
                or (node.id in scope.function.locals
                    and node.id not in scope.function.declared_globals))
            if node.id in module.from_imports and not shadowed \
                    and node.id not in module.module_vars:
                target, orig = module.from_imports[node.id]
                if target == "math" and orig in MATH_CONSTS:
                    return MATH_CONSTS[orig], "float"
                if (target, orig) == ("os", "environ"):
                    return "NULL", "environ"
                if orig in SHIM_CONSTS.get(target, {}):
                    t, code = SHIM_CONSTS[target][orig]
                    return code, t
            if not shadowed and node.id in (
                    "int", "float", "str", "bool", "list", "dict",
                    "set", "tuple", "bytes", "bytearray", "object") \
                    and node.id not in module.module_vars \
                    and node.id not in module.from_imports:
                return c_escape(node.id), "typeobj"
            t = self.declared_type(scope, node.id, node)
            code = self.c_name(scope, node.id, node)
            if not shadowed and node.id in module.module_vars \
                    and node.id not in scope.renames:
                check = self.defined_check(
                    module, node.id,
                    f"NameError: name {node.id!r} is not defined")
                code = f"({check}, {code})"
            return code, t
        if isinstance(node, ast.Attribute) and \
                isinstance(node.value, ast.Call) and \
                isinstance(node.value.func, ast.Name) and \
                node.value.func.id == "super":
            fn = scope.function
            after, start, self_node, class_arg, _d, method = \
                c.super_method(scope, node.value, node.attr)
            if self_node is None:
                self_code = f"v_{fn.params[0]}"
                cls_code = c_escape(c.classes[fn.owner_class].name) \
                    if not fn.is_classmethod else f"v_{fn.params[0]}"
                if fn.is_classmethod:
                    self_code = "NULL"
            elif class_arg:
                if isinstance(self_node, ast.Name) and \
                        c.cls_owner_key(scope, self_node.id):
                    cls_code = f"v_{self_node.id}"
                else:
                    cls_code = c_escape(c.classes[start].name)
                self_code = "NULL"
            else:
                self_code, _st = self.gen_expr(self_node, scope)
                cls_code = c_escape(c.classes[start].name)
            if method is not None and method.is_property:
                name = self.super_dispatch_name(after, node.attr, method)
                return (f"{name}((void *)({self_code}), {cls_code})",
                        method.return_type)
            owner = c.find_class_var_after(after, start, node.attr)
            if owner is not None:
                info = c.classes[after]
                return (f"supervar_{info.module.prefix}_{info.name}_"
                        f"{node.attr}((void *)({self_code}))",
                        owner.class_vars[node.attr])
            fields = c.all_fields(start)
            if node.attr in fields and self_code != "NULL":
                return (self.field_ref(self_code, node.attr,
                                       fields[node.attr]),
                        fields[node.attr])
            raise CompileError(
                f"'super' object has no attribute {node.attr!r}", node)
        if isinstance(node, ast.Attribute):
            # math.pi / os.sep / sys.argv etc. are reads, not lvalues
            if isinstance(node.value, ast.Name) \
                    and scope.module.imports.get(node.value.id) == "math":
                if node.attr in MATH_CONSTS:
                    return MATH_CONSTS[node.attr], "float"
                raise CompileError(f"math.{node.attr} is not a supported constant", node)
            shim = shim_attr_chain(node, scope.module)
            if shim is not None:
                mod, name = shim
                if (mod, name) == ("os", "environ"):
                    return "NULL", "environ"
                if name in SHIM_CONSTS.get(mod, {}):
                    t, code = SHIM_CONSTS[mod][name]
                    return code, t
                raise CompileError(
                    f"{mod}.{name} used as a value is not supported", node)
            obj_t0 = None
            if resolve_module_attr(node, scope.module, c.modules) is None \
                    and not (isinstance(node.value, ast.Name)
                    and (node.value.id in scope.module.imports
                         or c.resolve_class_name(scope.module,
                                                 node.value.id))):
                obj_t0 = c.expr_type(node.value, scope)
            if obj_t0 in ("re_pattern", "re_match", "hash", "typeobj"):
                obj_code, _ = self.gen_expr(node.value, scope)
                if obj_t0 == "re_pattern":
                    code = {"pattern": f"({obj_code})->pattern",
                            "flags": f"({obj_code})->flags",
                            "groups": f"((long long)({obj_code})->ngroups)",
                            "groupindex":
                                f"py_re_groupindex({obj_code})"}[node.attr]
                    t = {"pattern": "str", "flags": "int",
                         "groups": "int",
                         "groupindex": make_dict("int")}[node.attr]
                    return code, t
                if obj_t0 == "typeobj":
                    if node.attr == "__name__":
                        return obj_code, "str"
                    if isinstance(node.value, ast.Name):
                        cls_key = c.cls_owner_key(scope, node.value.id)
                        if cls_key:
                            owner = c.find_class_var(cls_key, node.attr)
                            if owner is not None:
                                code = (f"g_{owner.module.prefix}_"
                                        f"{owner.name}_{node.attr}")
                                for info in c.classes.values():
                                    if info.key != cls_key and \
                                            c.is_subclass(info.key,
                                                          cls_key) and \
                                            node.attr in info.class_vars:
                                        code = (
                                            f"(strcmp(v_{node.value.id}, "
                                            f"{c_escape(info.name)}) == 0 "
                                            f"? g_{info.module.prefix}_"
                                            f"{info.name}_{node.attr} "
                                            f": {code})")
                                return code, owner.class_vars[node.attr]
                    return obj_code, "str"  # __name__ is the stored name
                if obj_t0 == "re_match":
                    code = {"re": f"({obj_code})->pat",
                            "string": f"({obj_code})->string",
                            "pos": f"({obj_code})->pos",
                            "endpos": f"({obj_code})->endpos",
                            "lastindex":
                                f"py_re_lastindex({obj_code})",
                            "lastgroup":
                                f"py_re_lastgroup({obj_code})"}[node.attr]
                    t = {"re": "re_pattern", "string": "str",
                         "pos": "int", "endpos": "int",
                         "lastindex": "int",
                         "lastgroup": "str"}[node.attr]
                    return code, t
                code = {"name": f"py_strdup(py_hash_name(({obj_code})->algo))",
                        "digest_size":
                            f"((long long)py_hash_digestsize(({obj_code})->algo))",
                        "block_size":
                            f"((long long)py_hash_blocksize(({obj_code})->algo))"
                        }[node.attr]
                t = "str" if node.attr == "name" else "int"
                return code, t
            # @property read: obj.attr calls the getter
            if resolve_module_attr(node, scope.module, c.modules) is None \
                    and not (isinstance(node.value, ast.Name)
                    and (node.value.id in scope.module.imports
                         or c.resolve_class_name(scope.module, node.value.id))):
                obj_code, obj_t = self.gen_expr(node.value, scope)
                if is_class(obj_t):
                    _, method = c.find_method(class_key(obj_t), node.attr)
                    if method is not None and method.is_property:
                        return (self.method_call_code(obj_code, obj_t, node.attr, None),
                                method.return_type)
                    if node.attr not in c.all_fields(class_key(obj_t)):
                        owner = c.find_class_var(class_key(obj_t),
                                                 node.attr)
                        if owner is not None:
                            info = c.classes[class_key(obj_t)]
                            return (f"classvar_{info.module.prefix}_"
                                    f"{info.name}_{node.attr}"
                                    f"((void *)({obj_code}))",
                                    owner.class_vars[node.attr])
                    if node.attr not in c.all_fields(class_key(obj_t)) \
                            and c.find_class_var(
                                class_key(obj_t), node.attr) is None:
                        _, ga = c.find_method(class_key(obj_t),
                                              "__getattr__")
                        if ga is not None:
                            return (self.method_call_code_args(
                                obj_code, obj_t, "__getattr__",
                                [c_escape(node.attr)]),
                                ga.return_type)
            lvalue, t = self.attribute_lvalue(node, scope)
            if t == "unknown":
                raise CompileError(
                    f"cannot infer the type of attribute {node.attr!r}", node)
            chain = resolve_module_attr(node, scope.module, c.modules)
            dep = None
            if chain is not None and chain[1] in \
                    c.modules[chain[0]].module_vars:
                dep = c.modules[chain[0]]
            elif isinstance(node.value, ast.Name) and \
                    node.value.id in scope.module.imports:
                dep_name = scope.module.imports[node.value.id]
                if dep_name in c.modules and node.attr in \
                        c.modules[dep_name].module_vars:
                    dep = c.modules[dep_name]
            if dep is not None:
                check = self.defined_check(
                    dep, node.attr,
                    f"AttributeError: partially initialized module "
                    f"{dep.name!r} has no attribute {node.attr!r} "
                    f"(most likely due to a circular import)")
                lvalue = f"({check}, {lvalue})"
            return lvalue, t
        if isinstance(node, ast.BinOp):
            lc, lt = self.gen_expr(node.left, scope)
            if lt == "str" and isinstance(node.op, ast.Mod):
                return self.percent_code(lc, node, scope), "str"
            rc, rt = self.gen_expr(node.right, scope)
            return self.binop_code(lc, lt, node.op, rc, rt, node), \
                c.binop_type(lt, node.op, rt, node)
        if isinstance(node, ast.BoolOp):
            codes = [self.gen_expr(v, scope) for v in node.values]
            result_t = c.expr_type(node, scope)
            tmp = self.temp("boolop")
            code, t = codes[0]
            parts = [f"{c_type(result_t)} {tmp} = "
                     f"{self.cast(code, t, result_t)};"]
            for next_code, next_t in codes[1:]:
                next_code = self.cast(next_code, next_t, result_t)
                if isinstance(node.op, ast.And):
                    parts.append(
                        f"if ({self.truthy(tmp, result_t)}) "
                        f"{tmp} = {next_code};")
                else:
                    parts.append(
                        f"if (!{self.truthy(tmp, result_t)}) "
                        f"{tmp} = {next_code};")
            return "({ " + " ".join(parts) + f" {tmp}; }})", result_t
        if isinstance(node, ast.UnaryOp):
            code, t = self.gen_expr(node.operand, scope)
            if isinstance(node.op, ast.Not):
                return f"(!{self.truthy(code, t)})", "bool"
            if is_class(t):
                dunder_name = {ast.USub: "__neg__", ast.UAdd: "__pos__",
                               ast.Invert: "__invert__"}[type(node.op)]
                result_t = c.expr_type(node, scope)
                return (self.dunder_call_code(
                    code, t, dunder_name, [], [], result_t, None, node,
                    what="unary operation"), result_t)
            if isinstance(node.op, ast.USub):
                if t in ("int", "bool"):
                    return f"py_int_neg({code})", "int"
                return f"(-{code})", t
            if isinstance(node.op, ast.UAdd):
                return f"(+{code})", ("int" if t == "bool" else t)
            if isinstance(node.op, ast.Invert):
                return f"(~{code})", "int"
            raise CompileError(f"unsupported unary operator {type(node.op).__name__}", node)
        if isinstance(node, ast.Compare):
            operands = [self.gen_expr(node.left, scope)] + \
                       [self.gen_expr(x, scope) for x in node.comparators]
            parts = []
            for op, (lc, lt), (rc, rt) in zip(node.ops, operands, operands[1:]):
                parts.append(self.compare_code(lc, lt, op, rc, rt, node))
            return "(" + " && ".join(parts) + ")", "bool"
        if isinstance(node, ast.IfExp):
            tc, tt = self.gen_expr(node.test, scope)
            bc, bt = self.gen_expr(node.body, scope)
            oc, ot = self.gen_expr(node.orelse, scope)
            result_t = c.promote_type(bt, ot)
            return (f"({self.truthy(tc, tt)} ? {self.cast(bc, bt, result_t)} "
                    f": {self.cast(oc, ot, result_t)})"), result_t
        if isinstance(node, ast.List):
            result_t = c.expr_type(node, scope)
            elem_t = list_elem_type(result_t)
            suffix = list_suffix(elem_t)
            tmp = self.temp("list")
            parts = [f"({tmp} = py_list_new())"]
            self.extra_decl(f"List *{tmp};")
            for elt in node.elts:
                if isinstance(elt, ast.Starred):
                    code, t = self.gen_expr(elt.value, scope)
                    if is_list(t) or is_tuple(t) or is_set(t):
                        parts.append(f"py_list_extend({tmp}, {code})")
                    elif t == "str":
                        stmp, idx = self.temp("str"), self.temp("i")
                        self.extra_decl(f"char *{stmp};")
                        self.extra_decl(f"long long {idx};")
                        parts.append(
                            f"({stmp} = {code}, "
                            f"py_list_extend({tmp}, py_str_to_list({stmp})))")
                    elif is_dict(t):
                        parts.append(
                            f"py_list_extend({tmp}, py_dict_keys_list({code}))")
                    else:
                        raise CompileError(
                            f"cannot unpack {t} in list literal", elt)
                    continue
                code, t = self.gen_expr(elt, scope)
                value = self.cast(code, t, elem_t)
                if suffix == "p":
                    value = f"(void *)({value})"
                parts.append(f"py_list_append_{suffix}({tmp}, {value})")
            parts.append(tmp)
            return "(" + ", ".join(parts) + ")", result_t
        if isinstance(node, ast.Set):
            result_t = c.expr_type(node, scope)
            elem_t = set_elem_type(result_t)
            kind = dict_kind(elem_t)
            tmp = self.temp("set")
            self.extra_decl(f"List *{tmp};")
            parts = [f"({tmp} = py_list_new())"]
            for elt in node.elts:
                if isinstance(elt, ast.Starred):
                    code, t = self.gen_expr(elt.value, scope)
                    src = code
                    if t == "str":
                        src = f"py_str_to_list({code})"
                    stmp, idx = self.temp("src"), self.temp("i")
                    self.extra_decl(f"List *{stmp};")
                    self.extra_decl(f"long long {idx};")
                    parts.append(
                        f"({stmp} = {src}, "
                        f"py_set_update_from({tmp}, {stmp}, {kind}))")
                    continue
                code, t = self.gen_expr(elt, scope)
                value = self.cast(code, t, elem_t)
                args = {"int": f"{value}, 0.0, \"\", NULL",
                        "bool": f"{value}, 0.0, \"\", NULL",
                        "float": f"0, {value}, \"\", NULL",
                        "str": f"0, 0.0, {value}, NULL"}.get(
                            elem_t, f"0, 0.0, \"\", (void *)({value})")
                parts.append(f"py_list_add_unique({tmp}, {kind}, {args})")
            parts.append(tmp)
            return "(" + ", ".join(parts) + ")", result_t
        if isinstance(node, ast.Tuple):
            result_t = c.expr_type(node, scope)
            tmp = self.temp("tuple")
            self.extra_decl(f"List *{tmp};")
            parts = [f"({tmp} = py_list_new())"]
            elem_types = tuple_elem_types(result_t)
            pos = 0
            for elt in node.elts:
                if isinstance(elt, ast.Starred):
                    code, t = self.gen_expr(elt.value, scope)
                    parts.append(f"py_list_extend({tmp}, {code})")
                    pos += len(tuple_elem_types(t))
                    continue
                elem_t = elem_types[pos]
                pos += 1
                code, t = self.gen_expr(elt, scope)
                suffix = list_suffix(elem_t)
                value = self.cast(code, t, elem_t)
                if suffix == "p":
                    value = f"(void *)({value})"
                parts.append(f"py_list_append_{suffix}({tmp}, {value})")
            parts.append(tmp)
            return "(" + ", ".join(parts) + ")", result_t
        if isinstance(node, ast.Dict):
            result_t = c.expr_type(node, scope)
            value_t = dict_value_type(result_t)
            suffix = dict_suffix(value_t)
            ks = dict_key_suffix(dict_key_type(result_t))
            tmp = self.temp("dict")
            self.extra_decl(f"Dict *{tmp};")
            parts = [f"({tmp} = py_dict_new_kind("
                     f"{dict_key_kind(dict_key_type(result_t))}))"]
            for k_node, v_node in zip(node.keys, node.values):
                if k_node is None:
                    vc, _vt = self.gen_expr(v_node, scope)
                    parts.append(f"py_dict_update({tmp}, {vc})")
                    continue
                kc, _ = self.gen_expr(k_node, scope)
                vc, vt = self.gen_expr(v_node, scope)
                value = self.cast(vc, vt, value_t)
                if suffix == "p":
                    value = f"(void *)({value})"
                parts.append(f"py_dict_set_{ks}{suffix}({tmp}, "
                             f"{key_arg(kc, dict_key_type(result_t))}, "
                             f"{value})")
            parts.append(tmp)
            return "(" + ", ".join(parts) + ")", result_t
        if isinstance(node, ast.Subscript):
            base, bt = self.gen_expr(node.value, scope)
            if isinstance(node.slice, ast.Slice):
                sl = node.slice
                def bound(part):
                    if part is None:
                        return "0", "0"
                    code, _t = self.gen_expr(part, scope)
                    return code, "1"
                start, has_start = bound(sl.lower)
                stop, has_stop = bound(sl.upper)
                step = self.gen_expr(sl.step, scope)[0] if sl.step else "1"
                if bt == "str":
                    return (f"py_str_slice({base}, {start}, {stop}, {step}, "
                            f"{has_start}, {has_stop})"), "str"
                if is_bytes_like(bt):
                    mutable = 1 if bt == "bytearray" else 0
                    return (f"py_bytes_slice({base}, {start}, {stop}, "
                            f"{step}, {has_start}, {has_stop}, "
                            f"{mutable})"), bt
                result_t = c.expr_type(node, scope)
                return (f"py_list_slice({base}, {start}, {stop}, {step}, "
                        f"{has_start}, {has_stop})"), result_t
            idx, _ = self.gen_expr(node.slice, scope)
            if bt == "environ":
                return f"py_environ_required({idx})", "str"
            if is_tuple(bt):
                result_t = c.expr_type(node, scope)
                suffix = list_suffix(result_t)
                code = f"py_list_get_{suffix}({base}, {idx})"
                if suffix == "p":
                    code = f"({c_type(result_t)}){code}"
                return code, result_t
            if is_list(bt):
                elem_t = list_elem_type(bt)
                suffix = list_suffix(elem_t)
                code = f"py_list_get_{suffix}({base}, {idx})"
                if suffix == "p":
                    code = f"({c_type(elem_t)}){code}"
                return code, elem_t
            if bt == "str":
                return f"py_str_index({base}, {idx})", "str"
            if is_bytes_like(bt):
                return f"py_bytes_index({base}, {idx})", "int"
            if is_dict(bt):
                value_t = dict_value_type(bt)
                suffix = dict_suffix(value_t)
                ks = dict_key_suffix(dict_key_type(bt))
                code = f"py_dict_get_{ks}{suffix}({base}, {key_arg(idx, dict_key_type(bt))})"
                if suffix == "p":
                    code = f"({c_type(value_t)}){code}"
                return code, value_t
            if is_class(bt):
                if c.find_method(class_key(bt), "__getitem__")[1] is None:
                    raise CompileError(
                        f"cannot index {bt} (define __getitem__)", node)
                result_t = c.expr_type(node, scope)
                idx_t = c.expr_type(node.slice, scope)
                return (self.dunder_call_code(
                    base, bt, "__getitem__", [idx], [idx_t], result_t,
                    None, node, what="indexing"), result_t)
            if bt == "re_match":
                idx_t = c.expr_type(node.slice, scope)
                if idx_t == "str":
                    return (f"py_re_group_str({base}, "
                            f"py_re_group_index({base}, {idx}))"), "str"
                return f"py_re_group_str({base}, {idx})", "str"
            raise CompileError(f"cannot index {bt}", node)
        if isinstance(node, (ast.ListComp, ast.SetComp)):
            result_t = c.expr_type(node, scope)
            elem_t = list_elem_type(result_t) if is_list(result_t) \
                else set_elem_type(result_t)
            tmp = self.temp("comp")
            code, t = self.gen_expr(node.elt, scope)
            value = self.cast(code, t, elem_t)
            if isinstance(node, ast.SetComp):
                kind = dict_kind(elem_t)
                args = {"float": f"0, {value}, \"\", NULL",
                        "str": f"0, 0.0, {value}, NULL",
                        "int": f"{value}, 0.0, \"\", NULL",
                        "bool": f"{value}, 0.0, \"\", NULL"}.get(
                            elem_t, f"0, 0.0, \"\", (void *)({value})")
                inner = f"py_list_add_unique({tmp}, {kind}, {args});"
            else:
                suffix = list_suffix(elem_t)
                if suffix == "p":
                    value = f"(void *)({value})"
                inner = f"py_list_append_{suffix}({tmp}, {value});"
            loop = self.gen_generators_str(node.generators, scope, inner, node)
            return f"({{ List *{tmp} = py_list_new(); {loop} {tmp}; }})", result_t
        if isinstance(node, ast.DictComp):
            result_t = c.expr_type(node, scope)
            value_t = dict_value_type(result_t)
            suffix = dict_suffix(value_t)
            ks = dict_key_suffix(dict_key_type(result_t))
            tmp = self.temp("comp")
            kc, _kt = self.gen_expr(node.key, scope)
            vc, vt = self.gen_expr(node.value, scope)
            value = self.cast(vc, vt, value_t)
            if suffix == "p":
                value = f"(void *)({value})"
            inner = (f"py_dict_set_{ks}{suffix}({tmp}, "
                     f"{key_arg(kc, dict_key_type(result_t))}, {value});")
            loop = self.gen_generators_str(node.generators, scope, inner, node)
            return (f"({{ Dict *{tmp} = py_dict_new_kind("
                    f"{dict_key_kind(dict_key_type(result_t))}); "
                    f"{loop} {tmp}; }})"), result_t
        if isinstance(node, ast.Await):
            return self.gen_expr(node.value, scope)
        if isinstance(node, ast.JoinedStr):
            code = 'py_strdup("")'
            for part in node.values:
                if isinstance(part, ast.Constant):
                    if part.value:
                        code = f"py_str_concat({code}, {c_escape(part.value)})"
                else:
                    vc, vt = self.gen_expr(part.value, scope)
                    if part.conversion in (114, 97):  # !r / !a
                        vc, vt = self.to_repr(vc, vt, part), "str"
                    elif part.conversion == 115:  # !s
                        vc, vt = self.to_str(vc, vt, part), "str"
                    if part.format_spec is not None:
                        spec_code = 'py_strdup("")'
                        for sub in part.format_spec.values:
                            if isinstance(sub, ast.Constant):
                                if sub.value:
                                    spec_code = (
                                        f"py_str_concat({spec_code}, "
                                        f"{c_escape(sub.value)})")
                            else:
                                sc, st = self.gen_expr(sub.value, scope)
                                spec_code = (
                                    f"py_str_concat({spec_code}, "
                                    f"{self.to_str(sc, st, sub)})")
                        vc = self.format_value(vc, vt, spec_code, part)
                    elif part.conversion == -1:
                        vc = self.to_str(vc, vt, part)
                    code = f"py_str_concat({code}, {vc})"
            return code, "str"
        if isinstance(node, ast.Call):
            return self.gen_call(node, scope)
        raise CompileError(f"unsupported construct: {type(node).__name__} expression", node)

    def format_value(self, code, t, spec_code, node):
        """Format `code` (type t) with a C string expression spec."""
        if t == "int":
            return f"py_format_value(0, {code}, 0.0, NULL, {spec_code})"
        if t == "bool":
            return f"py_format_value(3, {code}, 0.0, NULL, {spec_code})"
        if t == "float":
            return f"py_format_value(1, 0, {code}, NULL, {spec_code})"
        if t == "str":
            return f"py_format_value(2, 0, 0.0, {code}, {spec_code})"
        if is_class(t):
            # object.__format__ default: format str(self) as str
            return (f"py_format_value(2, 0, 0.0, "
                    f"{self.to_str(code, t, node)}, {spec_code})")
        raise CompileError(
            f"format spec not supported for {t} values in pyaot", node)

    def gen_call_hash(self, code, t, node):
        if is_class(t) and self.c.find_method(
                class_key(t), "__hash__")[1] is not None:
            return self.method_call_code(code, t, "__hash__", None), "int"
        if t in ("int", "bool"):
            return f"py_hash_int({code})", "int"
        if t == "float":
            return f"py_hash_float({code})", "int"
        if t == "str":
            return f"py_hash_str({code})", "int"
        if t == "bytes":
            return f"py_hash_bytes({code})", "int"
        if t == "none":
            return f"(({code}), py_hash_int(0))", "int"
        return f"py_hash_ptr((void *)({code}))", "int"

    def gen_call(self, node, scope):
        c = self.c
        func = node.func
        if isinstance(func, ast.Attribute):
            return self.gen_method_call(node, scope)
        if not isinstance(func, ast.Name):
            func_code, func_t = self.gen_expr(func, scope)
            if is_class(func_t) and c.find_method(
                    class_key(func_t), "__call__")[1] is not None:
                _d, method = c.find_method(class_key(func_t), "__call__")
                return (self.closure_call_code(func_code, func_t, method,
                                               node, scope),
                        method.return_type)
            raise CompileError("unsupported call target", node)
        name = func.id
        module = scope.module
        if scope.function is not None and name in scope.function.lambdas:
            fn = scope.function.lambdas[name]
            call_args = self.build_call_codes(fn, node, scope)
            return f"{fn.c_name}({', '.join(call_args)})", fn.return_type
        if name == "issubclass":
            def cls_key_of(n):
                if isinstance(n, ast.Name):
                    return c.resolve_class_name(module, n.id)
                chain = resolve_module_attr(n, module, c.modules)
                if chain is not None:
                    return f"{c.modules[chain[0]].prefix}.{chain[1]}"
                return None
            sub_key = cls_key_of(node.args[0])
            if sub_key is None or sub_key not in c.classes:
                raise CompileError(
                    "issubclass() first argument must be a class "
                    "defined in this program", node)
            sup_nodes = node.args[1].elts \
                if isinstance(node.args[1], ast.Tuple) else [node.args[1]]
            result = 0
            for sup_node in sup_nodes:
                if isinstance(sup_node, ast.Name) and \
                        sup_node.id == "object":
                    result = 1
                    continue
                if isinstance(sup_node, ast.Name) and sup_node.id in (
                        "int", "float", "bool", "str", "list", "dict",
                        "set", "tuple", "bytes", "bytearray") and \
                        not c.resolve_class_name(module, sup_node.id):
                    continue
                if isinstance(sup_node, ast.Name) and \
                        sup_node.id in EXCEPTIONS and \
                        not c.resolve_class_name(module, sup_node.id):
                    info = c.classes[sub_key]
                    if info.is_exception and info.exc_base and \
                            sup_node.id in c.builtin_exc_ancestors(
                                info.exc_base):
                        result = 1
                    continue
                sup_key = cls_key_of(sup_node)
                if sup_key is None or sup_key not in c.classes:
                    raise CompileError(
                        "issubclass() second argument must be a class "
                        "defined in this program", node)
                if c.is_subclass(sub_key, sup_key):
                    result = 1
            return str(result), "bool"
        if name == "isinstance":
            obj_code, obj_t = self.gen_expr(node.args[0], scope)
            cls_nodes = node.args[1].elts \
                if isinstance(node.args[1], ast.Tuple) else [node.args[1]]
            checks = []
            tmp = None
            for cls_node in cls_nodes:
                if isinstance(cls_node, ast.Name) and cls_node.id in (
                        "int", "float", "bool", "str", "list", "dict",
                        "set", "tuple", "object", "bytes", "bytearray"):
                    bn = cls_node.id
                    match = (
                        bn == "object"
                        or (bn == "bytes" and obj_t == "bytes")
                        or (bn == "bytearray" and obj_t == "bytearray")
                        or (bn == "int" and obj_t in ("int", "bool"))
                        or (bn == "float" and obj_t == "float")
                        or (bn == "bool" and obj_t == "bool")
                        or (bn == "str" and obj_t == "str")
                        or (bn == "list" and is_list(obj_t))
                        or (bn == "dict" and is_dict(obj_t))
                        or (bn == "set" and is_set(obj_t))
                        or (bn == "tuple" and is_tuple(obj_t)))
                    checks.append("1" if match else "0")
                    continue
                if isinstance(cls_node, ast.Name) and \
                        cls_node.id in EXCEPTIONS and \
                        not c.resolve_class_name(module, cls_node.id):
                    if not is_class(obj_t):
                        checks.append("0")
                        continue
                    if tmp is None:
                        tmp = self.temp("obj")
                        self.extra_decl(f"{c_type(obj_t)} {tmp};")
                    tids = [str(info.tid) for info in c.classes.values()
                            if info.is_exception and info.exc_base and
                            cls_node.id in c.builtin_exc_ancestors(
                                info.exc_base)]
                    checks.append("(" + " || ".join(
                        f"{tmp}->_tid == {tid}" for tid in tids) + ")"
                        if tids else "0")
                    continue
                if isinstance(cls_node, ast.Name):
                    key = c.resolve_class_name(module, cls_node.id)
                else:
                    chain = resolve_module_attr(cls_node, module, c.modules)
                    key = f"{c.modules[chain[0]].prefix}.{chain[1]}"
                if not is_class(obj_t):
                    checks.append("0")
                    continue
                if tmp is None:
                    tmp = self.temp("obj")
                    self.extra_decl(f"{c_type(obj_t)} {tmp};")
                tids = [str(info.tid) for info in c.classes.values()
                        if c.is_subclass(info.key, key)]
                checks.append("(" + " || ".join(
                    f"{tmp}->_tid == {tid}" for tid in tids) + ")"
                    if tids else "0")
            joined = " || ".join(checks) or "0"
            if tmp is not None:
                return f"({tmp} = {obj_code}, ({joined}))", "bool"
            return f"((void)({obj_code}), ({joined}))", "bool"
        if name == "type":
            code, t = self.gen_expr(node.args[0], scope)
            if is_class(t):
                # dynamic class name via tid
                tmp = self.temp("obj")
                self.extra_decl(f"{c_type(t)} {tmp};")
                cases = []
                for info in c.classes.values():
                    if c.is_subclass(info.key, class_key(t)):
                        cases.append(
                            f"{tmp}->_tid == {info.tid} ? "
                            f"{c_escape(info.name)}")
                expr = " : ".join(cases + [c_escape(
                    c.classes[class_key(t)].name)])
                return f"({tmp} = {code}, ({expr}))", "typeobj"
            type_name = {"int": "int", "float": "float", "bool": "bool",
                         "str": "str", "none": "NoneType",
                         "bytes": "bytes", "bytearray": "bytearray",
                         "re_pattern": "Pattern", "re_match": "Match",
                         "hash": "HASH"}.get(t)
            if type_name is None:
                if is_list(t):
                    type_name = "list"
                elif is_dict(t):
                    type_name = "dict"
                elif is_set(t):
                    type_name = "set"
                elif is_tuple(t):
                    type_name = "tuple"
                elif t == "typeobj":
                    type_name = "type"
                else:
                    type_name = t
            return f"(({code}), {c_escape(type_name)})", "typeobj"
        if name == "id":
            code, t = self.gen_expr(node.args[0], scope)
            if t in ("int", "bool"):
                return f"((long long)({code}) * 2 + 1)", "int"
            if t == "float":
                tmp = self.temp("id")
                self.extra_decl(f"double {tmp};")
                return (f"({tmp} = {code}, "
                        f"*(long long *)&{tmp})"), "int"
            return f"((long long)(uintptr_t)({code}))", "int"
        if name == "hash":
            code, t = self.gen_expr(node.args[0], scope)
            if is_class(t) and c.find_method(
                    class_key(t), "__hash__")[1] is not None:
                return (self.method_call_code(code, t, "__hash__", None),
                        "int")
            if t in ("int", "bool"):
                return f"py_hash_int({code})", "int"
            if t == "float":
                return f"py_hash_float({code})", "int"
            if t == "str":
                return f"py_hash_str({code})", "int"
            if t == "bytes":
                return f"py_hash_bytes({code})", "int"
            if t == "none":
                return f"(({code}), py_hash_int(0))", "int"
            if is_tuple(t):
                tmp = self.temp("hash")
                parts = [f"long long {tmp} = 3430008LL"]
                for i, elem_t in enumerate(tuple_elem_types(t)):
                    elem = f"py_list_get_{list_suffix(elem_t)}({code}, {i})"
                    if list_suffix(elem_t) == "p":
                        elem = f"({c_type(elem_t)}){elem}"
                    sub, _ = self.gen_call_hash(elem, elem_t, node)
                    parts.append(f"{tmp} = ({tmp} ^ {sub}) * 1000003LL")
                parts.append(tmp)
                return "({ " + "; ".join(parts) + "; })", "int"
            # identity hash for class instances without __eq__
            return f"py_hash_ptr((void *)({code}))", "int"
        if name == "callable":
            arg = node.args[0]
            if isinstance(arg, ast.Name) and (
                    arg.id in module.functions
                    or c.resolve_class_name(module, arg.id)
                    or arg.id in BUILTINS):
                return "1", "bool"
            code, t = self.gen_expr(arg, scope)
            has_call = is_class(t) and c.find_method(
                class_key(t), "__call__")[1] is not None
            return f"((void)({code}), {1 if has_call else 0})", "bool"
        if name == "iter":
            code, t = self.gen_expr(node.args[0], scope)
            if t.startswith("iterator:"):
                return code, t
            if is_class(t):
                _d, iter_m = c.find_method(class_key(t), "__iter__")
                iter_code = self.method_call_code(code, t, "__iter__",
                                                  None)
                if is_list(iter_m.return_type):
                    return (f"py_iter_new({iter_code})",
                            "iterator:" + list_elem_type(iter_m.return_type))
                return iter_code, iter_m.return_type
            elem_t = c.iterable_target_types(node.args[0], scope, node)[0]
            list_code, _e = self.materialize_list(node.args[0], scope)
            return f"py_iter_new({list_code})", "iterator:" + elem_t
        if name == "next":
            code, t = self.gen_expr(node.args[0], scope)
            result_t = c.expr_type(node, scope)
            if t.startswith("iterator:"):
                elem_t = t[len("iterator:"):]
                suffix = list_suffix(elem_t)
                entry = f"py_iter_next_entry({code})"
                elem_code = f"{entry}->{suffix}"
                if suffix == "p":
                    elem_code = f"({c_type(elem_t)}){elem_code}"
            elif is_class(t):
                elem_code = self.method_call_code(code, t, "__next__",
                                                  None)
                elem_t = result_t
            else:
                raise CompileError("next() argument is not an iterator",
                                   node)
            if len(node.args) == 1:
                return self.cast(elem_code, elem_t, result_t), result_t
            default_code, default_t = self.gen_expr(node.args[1], scope)
            tmp, res = self.temp("next"), self.temp("res")
            default_cast = self.cast(default_code, default_t, result_t)
            elem_cast = self.cast(elem_code, elem_t, result_t)
            return (f"({{ jmp_buf _buf{tmp}; jmp_buf *_prev{tmp} = py_handler; "
                    f"{c_type(result_t)} {res}; py_handler = &_buf{tmp}; "
                    f"if (setjmp(_buf{tmp}) == 0) {{ {res} = {elem_cast}; "
                    f"py_handler = _prev{tmp}; }} else {{ "
                    f"py_handler = _prev{tmp}; "
                    f"if (py_exc_matches(\"StopIteration\")) "
                    f"{res} = {default_cast}; else py_die(py_exc_msg); }} "
                    f"{res}; }})"), result_t
        if name in ("getattr", "hasattr", "setattr"):
            obj_code, obj_t = self.gen_expr(node.args[0], scope)
            attr = node.args[1].value
            if name == "hasattr":
                exists = is_class(obj_t) and (
                    attr in c.all_fields(class_key(obj_t))
                    or c.find_method(class_key(obj_t), attr)[1] is not None
                    or c.find_class_var(class_key(obj_t), attr) is not None)
                return f"(({obj_code}), {1 if exists else 0})", "bool"
            if not is_class(obj_t):
                raise CompileError(
                    f"{name}() is only supported on class instances", node)
            fields = c.all_fields(class_key(obj_t))
            if name == "setattr":
                value_code, value_t = self.gen_expr(node.args[2], scope)
                if attr not in fields:
                    raise CompileError(
                        f"setattr() of unknown field {attr!r} (dynamic "
                        "attributes are not supported)", node)
                return (f"({self.field_ref(obj_code, attr, fields[attr])} = "
                        f"{self.cast(value_code, value_t, fields[attr])}, "
                        f"(void)0)"), "void"
            # getattr
            if attr in fields:
                return self.field_ref(obj_code, attr, fields[attr]), fields[attr]
            _, method = c.find_method(class_key(obj_t), attr)
            if method is not None and method.is_property:
                return (self.method_call_code(obj_code, obj_t, attr, None),
                        method.return_type)
            if len(node.args) == 3:
                default_code, default_t = self.gen_expr(node.args[2], scope)
                return f"(({obj_code}), {default_code})", default_t
            raise CompileError(f"class has no attribute {attr!r}", node)
        var_t = c.lookup_type(scope, name)
        if is_class(var_t) and c.find_method(
                class_key(var_t), "__call__")[1] is not None:
            _d, method = c.find_method(class_key(var_t), "__call__")
            obj_code = self.gen_expr(func, scope)[0]
            return (self.closure_call_code(obj_code, var_t, method,
                                           node, scope),
                    method.return_type)
        if name in module.functions and not (
                scope.function is not None and (
                    name in scope.function.all_params
                    or name in scope.function.locals)):
            fn = module.functions[name]
            call_args = self.build_call_codes(fn, node, scope)
            check = self.defined_check(
                module, name, f"NameError: name {name!r} is not defined")
            return (f"({check}, {fn.c_name}({', '.join(call_args)}))",
                    fn.return_type)
        cls_key = c.cls_owner_key(scope, name)
        if cls_key:
            code, t = self.constructor_call(cls_key, node, scope)
            for info in c.classes.values():
                if info.key != cls_key and \
                        c.is_subclass(info.key, cls_key):
                    sub_code, _st = self.constructor_call(
                        info.key, node, scope)
                    owner = c.classes[cls_key]
                    code = (f"(strcmp(v_{name}, {c_escape(info.name)}) "
                            f"== 0 ? (struct {owner.struct_name} *)"
                            f"({sub_code}) : {code})")
            return code, t
        key = c.resolve_class_name(module, name)
        if key:
            return self.constructor_call(key, node, scope)
        if name in module.from_imports:
            target, orig = module.from_imports[name]
            if target in SHIM_MODULES and target not in ("math", "asyncio"):
                return self.shim_call(target, orig, node, scope)
            if target != "math" and target != "asyncio":
                dep = c.modules[target]
                if orig in dep.functions:
                    fn = dep.functions[orig]
                    call_args = self.build_call_codes(fn, node, scope)
                    check = self.defined_check(
                        dep, orig,
                        f"NameError: name {name!r} is not defined")
                    return (f"({check}, {fn.c_name}"
                            f"({', '.join(call_args)}))", fn.return_type)
                raise CompileError(f"imported {name!r} is not callable here", node)
        if name in ("sum", "any", "all", "sorted", "reversed", "map", "filter") \
                or (name in ("min", "max") and len(node.args) == 1):
            return self.gen_aggregate(name, node, scope)
        if name == "list" and node.args and isinstance(node.args[0], ast.GeneratorExp):
            code, elem_t = self.materialize_list(node.args[0], scope)
            return code, make_list(elem_t)
        args = [self.gen_expr(a, scope) for a in node.args]
        codes = [a[0] for a in args]
        types = [a[1] for a in args]
        if name in module.from_imports:
            target, orig = module.from_imports[name]
            if target == "math":
                return self.math_call(orig, codes, node)
            if target == "asyncio":
                if orig == "run":
                    return self.gen_expr(node.args[0], scope)
                return "((void)0)", "void"
        if name == "print":
            raise CompileError("print() can only be used as a statement", node)
        if name in ("bytes", "bytearray"):
            mutable = 1 if name == "bytearray" else 0
            if not codes:
                return f"py_bytes_alloc(0, {mutable})", name
            if len(codes) == 2:
                enc = node.args[1].value.lower().replace("_", "-") \
                    if isinstance(node.args[1], ast.Constant) else "utf-8"
                if enc in ("ascii", "us-ascii"):
                    code = (f"py_bytes_copy(py_str_encode_ascii("
                            f"{codes[0]}, \"strict\"), {mutable})")
                else:
                    code = (f"py_bytes_copy(py_str_encode_utf8("
                            f"{codes[0]}), {mutable})")
                return code, name
            t = types[0]
            if t in ("int", "bool"):
                return f"py_bytes_zeros({codes[0]}, {mutable})", name
            if is_bytes_like(t):
                return f"py_bytes_copy({codes[0]}, {mutable})", name
            if is_list(t) or is_tuple(t):
                return f"py_bytes_from_list({codes[0]}, {mutable})", name
            if is_class(t) or t.startswith("iterator:"):
                list_code, _e = self.materialize_list(node.args[0], scope)
                return f"py_bytes_from_list({list_code}, {mutable})", name
            return f"py_bytes_copy({codes[0]}, {mutable})", name
        if name == "list":
            if not codes:
                return "py_list_new()", make_list("unknown")
            if types[0] == "str":
                tmp, idx = self.temp("list"), self.temp("i")
                self.extra_decl(f"List *{tmp};")
                self.extra_decl(f"long long {idx};")
                code = (f"({tmp} = py_list_new(), "
                        f"for ({idx} = 0; {codes[0]}[{idx}] != '\\0'; {idx}++) "
                        f"py_list_append_s({tmp}, py_str_index({codes[0]}, {idx})), "
                        f"{tmp})")
                # for-loop is not an expression; use statement expression
                code = ("({ " + f"List *{tmp} = py_list_new(); "
                        f"for (long long {idx} = 0; {codes[0]}[{idx}] != '\\0'; {idx}++) "
                        f"py_list_append_s({tmp}, py_str_index({codes[0]}, {idx})); "
                        f"{tmp}; }})")
                return code, make_list("str")
            if is_dict(types[0]):
                key_t = dict_key_type(types[0])
                field = dict_key_field(key_t)
                tmp, idx = self.temp("list"), self.temp("i")
                code = ("({ " + f"Dict *_d{tmp} = {codes[0]}; "
                        f"List *{tmp} = py_list_new(); "
                        f"for (long long {idx} = 0; {idx} < _d{tmp}->len; {idx}++) "
                        f"py_list_append_{list_suffix(key_t)}"
                        f"({tmp}, _d{tmp}->data[{idx}].{field}); "
                        f"{tmp}; }})")
                return code, make_list(key_t)
            result_t = c.builtin_type(name, node, scope)
            if is_bytes_like(types[0]):
                list_code, _e = self.materialize_list(node.args[0], scope)
                return list_code, result_t
            if is_class(types[0]) or types[0].startswith("iterator:"):
                list_code, _e = self.materialize_list(node.args[0], scope)
                return list_code, result_t
            return f"py_list_copy({codes[0]})", result_t
        if name in ("set", "frozenset"):
            if not codes:
                return "py_list_new()", make_set("unknown")
            result_t = c.builtin_type(name, node, scope)
            elem_t = set_elem_type(result_t)
            kind = dict_kind(elem_t)
            tmp, idx = self.temp("set"), self.temp("i")
            if types[0] == "str":
                code = ("({ " + f"char *_s{tmp} = {codes[0]}; "
                        f"List *{tmp} = py_list_new(); "
                        f"for (long long {idx} = 0; _s{tmp}[{idx}] != '\\0'; {idx}++) "
                        f"py_list_add_unique({tmp}, 2, 0, 0.0, "
                        f"py_str_index(_s{tmp}, {idx}), NULL); {tmp}; }})")
                return code, result_t
            if is_dict(types[0]):
                code = ("({ " + f"Dict *_d{tmp} = {codes[0]}; "
                        f"List *{tmp} = py_list_new(); "
                        f"for (long long {idx} = 0; {idx} < _d{tmp}->len; {idx}++) "
                        f"py_list_add_unique({tmp}, {kind}, "
                        f"_d{tmp}->data[{idx}].ki, _d{tmp}->data[{idx}].kf, "
                        f"_d{tmp}->data[{idx}].key, NULL); {tmp}; }})")
                return code, result_t
            if is_class(types[0]) or types[0].startswith("iterator:") \
                    or is_bytes_like(types[0]):
                list_code, _e = self.materialize_list(node.args[0], scope)
                code = ("({ " + f"List *_l{tmp} = {list_code}; "
                        f"List *{tmp} = py_list_new(); "
                        f"for (long long {idx} = 0; {idx} < _l{tmp}->len; {idx}++) "
                        f"py_list_add_unique({tmp}, {kind}, _l{tmp}->data[{idx}].i, "
                        f"_l{tmp}->data[{idx}].f, _l{tmp}->data[{idx}].s, "
                        f"_l{tmp}->data[{idx}].p); {tmp}; }})")
                return code, result_t
            code = ("({ " + f"List *_l{tmp} = {codes[0]}; "
                    f"List *{tmp} = py_list_new(); "
                    f"for (long long {idx} = 0; {idx} < _l{tmp}->len; {idx}++) "
                    f"py_list_add_unique({tmp}, {kind}, _l{tmp}->data[{idx}].i, "
                    f"_l{tmp}->data[{idx}].f, _l{tmp}->data[{idx}].s, "
                    f"_l{tmp}->data[{idx}].p); {tmp}; }})")
            return code, result_t
        if name == "tuple":
            if not codes:
                return "py_list_new()", make_tuple([])
            return f"py_list_copy({codes[0]})", types[0]
        if name == "dict":
            if not codes:
                return "py_dict_new()", make_dict("unknown")
            return f"py_dict_copy({codes[0]})", types[0]
        if name == "len":
            if is_bytes_like(types[0]):
                return f"(({codes[0]})->len)", "int"
            if types[0] == "str":
                return f"py_str_len({codes[0]})", "int"
            if is_class(types[0]):
                return (self.method_call_code(codes[0], types[0],
                                              "__len__", None), "int")
            return f"(({codes[0]})->len)", "int"
        if name == "int":
            if is_class(types[0]):
                for d in ("__int__", "__index__", "__trunc__"):
                    if c.find_method(class_key(types[0]), d)[1] is not None:
                        return (f"((long long)({self.method_call_code(codes[0], types[0], d, None)}))",
                                "int")
            if types[0] == "str":
                base = codes[1] if len(codes) > 1 else "10"
                return f"py_str_to_int({codes[0]}, {base})", "int"
            if is_bytes_like(types[0]):
                base = codes[1] if len(codes) > 1 else "10"
                return (f"py_str_to_int(py_bytes_decode_utf8({codes[0]}, "
                        f"\"strict\"), {base})"), "int"
            return f"((long long)({codes[0]}))", "int"
        if name == "float":
            if is_class(types[0]):
                for d in ("__float__", "__int__", "__index__"):
                    if c.find_method(class_key(types[0]), d)[1] is not None:
                        return (f"((double)({self.method_call_code(codes[0], types[0], d, None)}))",
                                "float")
            if types[0] == "str":
                return f"strtod({codes[0]}, NULL)", "float"
            return f"((double)({codes[0]}))", "float"
        if name == "str":
            return self.to_str(codes[0], types[0], node), "str"
        if name == "bool":
            return self.truthy(codes[0], types[0]), "bool"
        if name == "repr":
            return self.to_repr(codes[0], types[0], node), "str"
        if name == "open":
            mode = codes[1] if len(codes) == 2 else c_escape("r")
            binary = len(node.args) > 1 and isinstance(
                node.args[1], ast.Constant) and isinstance(
                node.args[1].value, str) and "b" in node.args[1].value
            for kw in node.keywords:
                if kw.arg == "mode":
                    mode = self.gen_expr(kw.value, scope)[0]
                    binary = isinstance(kw.value, ast.Constant) and \
                        isinstance(kw.value.value, str) and \
                        "b" in kw.value.value
            return (f"py_open_file({codes[0]}, {mode})",
                    "file_bytes" if binary else "file")
        if name == "input":
            prompt = codes[0] if codes else c_escape("")
            tmp = self.temp("line")
            code = ("({ " + f'printf("%s", {prompt}); fflush(stdout); '
                    f"char *{tmp} = py_file_readline(stdin); "
                    f"size_t _n{tmp} = strlen({tmp}); "
                    f"if (_n{tmp} && {tmp}[_n{tmp} - 1] == '\\n') {tmp}[_n{tmp} - 1] = '\\0'; "
                    f"{tmp}; }})")
            return code, "str"
        if name == "chr":
            return f"py_chr({codes[0]})", "str"
        if name == "ord":
            return f"py_ord({codes[0]})", "int"
        if name in ("hex", "oct", "bin"):
            base, prefix = {"hex": (16, "0x"), "oct": (8, "0o"),
                            "bin": (2, "0b")}[name]
            return f'py_int_base({codes[0]}, {base}, "{prefix}")', "str"
        if name == "abs":
            if is_class(types[0]):
                _d, m = c.find_method(class_key(types[0]), "__abs__")
                return (self.method_call_code(codes[0], types[0],
                                              "__abs__", None),
                        m.return_type)
            if types[0] == "float":
                return f"fabs({codes[0]})", "float"
            return f"llabs({codes[0]})", "int"
        if name in ("min", "max"):
            op = "<" if name == "min" else ">"
            if types[0] == "str":
                cmp_code = f"(strcmp({codes[0]}, {codes[1]}) {op} 0)"
            else:
                cmp_code = f"({codes[0]} {op} {codes[1]})"
            result_t = promote(types[0], types[1])
            return (f"({cmp_code} ? {self.cast(codes[0], types[0], result_t)} "
                    f": {self.cast(codes[1], types[1], result_t)})"), result_t
        if name == "round":
            if len(codes) == 1:
                return f"((long long)rint({codes[0]}))", "int"
            return (f"(rint(({codes[0]}) * pow(10.0, {codes[1]})) "
                    f"/ pow(10.0, {codes[1]}))"), "float"
        if name == "range":
            raise CompileError("range() is only supported as a for-loop iterable", node)
        raise CompileError(f"call to undefined function {name!r}", node)

    def gen_aggregate(self, name, node, scope):
        c = self.c
        if name == "sorted":
            list_code, elem_t = self.materialize_list(node.args[0], scope)
            reverse_code = "0"
            key_node = None
            for kw in node.keywords:
                if kw.arg == "reverse":
                    code, t = self.gen_expr(kw.value, scope)
                    reverse_code = self.truthy(code, t)
                elif kw.arg == "key":
                    key_node = kw.value
            tmp = self.temp("sorted")
            if key_node is None:
                if is_class(elem_t) and c.find_method(
                        class_key(elem_t), "__lt__")[1] is not None:
                    i, j = self.temp("i"), self.temp("j")
                    left = self._elem_code(tmp, j, elem_t)
                    right = self._elem_code(tmp, f"({j} + 1)", elem_t)
                    gt = self.compare_code(left, elem_t, ast.Gt(),
                                           right, elem_t, node)
                    lt_code = self.compare_code(left, elem_t, ast.Lt(),
                                                right, elem_t, node)
                    code = (f"({{ List *{tmp} = {list_code}; "
                            f"for (long long {i} = 0; {i} < {tmp}->len; {i}++) "
                            f"for (long long {j} = 0; {j} + 1 < {tmp}->len - {i}; {j}++) "
                            f"if (({reverse_code}) ? ({lt_code}) : ({gt})) "
                            f"{{ ListEntry _swap{tmp} = {tmp}->data[{j}]; "
                            f"{tmp}->data[{j}] = {tmp}->data[{j} + 1]; "
                            f"{tmp}->data[{j} + 1] = _swap{tmp}; }} "
                            f"{tmp}; }})")
                    return code, make_list(elem_t)
                if elem_t not in ("int", "float", "bool", "str"):
                    raise CompileError(
                        f"sorted() of {elem_t} needs a key function "
                        "(or __lt__ on the element class)", node)
                kind = dict_kind(elem_t)
                return (f"({{ List *{tmp} = {list_code}; "
                        f"py_list_sort_kind({tmp}, {kind}, {reverse_code}); {tmp}; }})",
                        make_list(elem_t))
            i, j = self.temp("i"), self.temp("j")
            left = self._elem_code(tmp, j, elem_t)
            right = self._elem_code(tmp, f"({j} + 1)", elem_t)
            lk, lkt = self.key_code(key_node, left, elem_t, scope, node)
            rk, rkt = self.key_code(key_node, right, elem_t, scope, node)
            cmp_code = self.compare_code(lk, lkt, ast.Gt(), rk, rkt, node)
            code = (f"({{ List *{tmp} = {list_code}; "
                    f"for (long long {i} = 0; {i} < {tmp}->len; {i}++) "
                    f"for (long long {j} = 0; {j} + 1 < {tmp}->len - {i}; {j}++) "
                    f"if (({reverse_code}) ? !({cmp_code}) && "
                    f"!{self.compare_code(lk, lkt, ast.Eq(), rk, rkt, node)} : ({cmp_code})) "
                    f"{{ ListEntry _swap{tmp} = {tmp}->data[{j}]; "
                    f"{tmp}->data[{j}] = {tmp}->data[{j} + 1]; "
                    f"{tmp}->data[{j} + 1] = _swap{tmp}; }} "
                    f"{tmp}; }})")
            return code, make_list(elem_t)
        if name == "reversed":
            arg = node.args[0]
            code, t = self.gen_expr(arg, scope)
            if t == "str":
                return f"py_str_slice({code}, 0, 0, -1, 0, 0)", "str"
            list_code, elem_t = self.materialize_list(arg, scope)
            tmp = self.temp("rev")
            return (f"({{ List *{tmp} = {list_code}; py_list_reverse({tmp}); {tmp}; }})",
                    make_list(elem_t))
        if name in ("map", "filter"):
            func_node, iter_node = node.args
            elem_t = c.iterable_target_types(iter_node, scope, node)[0]
            result_t = c.key_function_type(func_node, elem_t, scope, node)
            out_t = elem_t if name == "filter" else result_t
            tmp = self.temp("comp")
            var_name = f"_elem{tmp}"
            inner_scope = Scope(scope.module, scope.function,
                                renames={**scope.renames, var_name: (var_name, elem_t)})
            target = ast.Name(id=var_name, ctx=ast.Store())
            if name == "map":
                value_code, vt = self.key_code(func_node, var_name, elem_t, scope, node)
                suffix = list_suffix(out_t)
                value = self.cast(value_code, vt, out_t)
                if suffix == "p":
                    value = f"(void *)({value})"
                inner = f"py_list_append_{suffix}({tmp}, {value});"
            else:
                cond_code, ct = self.key_code(func_node, var_name, elem_t, scope, node)
                suffix = list_suffix(out_t)
                value = var_name
                if suffix == "p":
                    value = f"(void *)({value})"
                inner = (f"if ({self.truthy(cond_code, ct)}) "
                         f"py_list_append_{suffix}({tmp}, {value});")
            if isinstance(iter_node, ast.GeneratorExp):
                raise CompileError(f"{name}() over a generator expression is not supported",
                                   node)
            loop = self.loop_str(iter_node, target, [elem_t], inner_scope, inner, node)
            return (f"({{ List *{tmp} = py_list_new(); "
                    f"{c_type(elem_t)} {var_name} = {c_zero(elem_t) if elem_t != 'str' else chr(34)+chr(34)}; "
                    f"(void){var_name}; {loop} {tmp}; }})"), make_list(out_t)
        # sum / any / all / min / max over iterable or generator expression
        arg = node.args[0]
        result_t = c.builtin_type(name, node, scope)
        acc = self.temp("acc")
        if name == "sum":
            start_code = "0"
            if len(node.args) == 2:
                start_code = self.gen_expr(node.args[1], scope)[0]
            init = f"{c_type(result_t)} {acc} = {start_code};"
            update = lambda code, t: f"{acc} += {self.cast(code, t, result_t)};"
        elif name == "any":
            init = f"int {acc} = 0;"
            update = lambda code, t: f"if ({self.truthy(code, t)}) {acc} = 1;"
        elif name == "all":
            init = f"int {acc} = 1;"
            update = lambda code, t: f"if (!{self.truthy(code, t)}) {acc} = 0;"
        else:  # min / max
            flag = self.temp("seen")
            init = (f"{c_type(result_t)} {acc} = "
                    f"{c_zero(result_t) if result_t != 'str' else chr(34)+chr(34)}; "
                    f"int {flag} = 0;")
            op = ast.Lt() if name == "min" else ast.Gt()
            def update(code, t, acc=acc, flag=flag, op=op):
                cmp_code = self.compare_code(code, t, op, acc, result_t, node)
                return (f"if (!{flag} || {cmp_code}) "
                        f"{{ {acc} = {self.cast(code, t, result_t)}; {flag} = 1; }}")
        if isinstance(arg, ast.GeneratorExp):
            code, t = self.gen_expr(arg.elt, scope)
            loop = self.gen_generators_str(arg.generators, scope, update(code, t), node)
            elem_t = t
        else:
            elem_t = c.iterable_target_types(arg, scope, node)[0]
            var_name = f"_elem{acc}"
            inner_scope = Scope(scope.module, scope.function,
                                renames={**scope.renames, var_name: (var_name, elem_t)})
            target = ast.Name(id=var_name, ctx=ast.Store())
            loop = self.loop_str(arg, target, [elem_t], inner_scope,
                                 update(var_name, elem_t), node)
            loop = (f"{c_type(elem_t)} {var_name} = "
                    f"{c_zero(elem_t) if elem_t != 'str' else chr(34)+chr(34)}; "
                    f"(void){var_name}; " + loop)
        return f"({{ {init} {loop} {acc}; }})", result_t

    def constructor_call(self, key, node, scope):
        info = self.c.classes[key]
        _, init = self.c.find_method(key, "__init__")
        if init is None:
            call_args = []
        else:
            call_args = self.build_call_codes(init, node, scope, skip_self=True)
        check = self.defined_check(
            info.module, info.name,
            f"NameError: name {info.name!r} is not defined")
        return (f"({check}, new_{info.module.prefix}_{info.name}"
                f"({', '.join(call_args)}))", "class:" + key)

    def math_call(self, name, codes, node):
        return_t, c_fn = MATH_FUNCS[name]
        if name in ("floor", "ceil", "trunc"):
            return f"((long long){name}({codes[0]}))", "int"
        if name in ("isinf", "isnan"):
            return f"({name}({codes[0]}) != 0)", "bool"
        return f"{c_fn}({', '.join(codes)})", return_t

    def _re_pattern_code(self, pat_node, flags_node, scope, node):
        code, t = self.gen_expr(pat_node, scope)
        if t == "re_pattern":
            if flags_node is not None and not (
                    isinstance(flags_node, ast.Constant)
                    and flags_node.value == 0):
                raise CompileError(
                    "cannot process flags argument with a compiled "
                    "pattern", node)
            return code
        flags_code = "0"
        if flags_node is not None:
            flags_code, _ = self.gen_expr(flags_node, scope)
        return f"py_re_compile({code}, {flags_code})"

    def _re_repl_fn(self, repl_node, scope):
        """Function object if repl is a named function/lambda, else None."""
        if isinstance(repl_node, ast.Name):
            if scope.function is not None:
                fn = scope.function.lambdas.get(repl_node.id)
                if fn is not None:
                    return fn
            return scope.module.functions.get(repl_node.id)
        return None

    def _re_sub_callable_code(self, pat_code, fn, string_code, count_code,
                              node):
        pat, string, matches = self.temp("pat"), self.temp("str"), \
            self.temp("matches")
        out, last, done, idx, match = (self.temp("out"), self.temp("last"),
                                       self.temp("done"), self.temp("i"),
                                       self.temp("match"))
        code = (
            "({ "
            f"PyRePattern *{pat} = {pat_code}; "
            f"char *{string} = {string_code}; "
            f"long long _count{done} = {count_code}; "
            f"List *{matches} = py_re_finditer({pat}, {string}, 0, -1); "
            f"char *{out} = py_strdup(\"\"); "
            f"long long {last} = 0; long long {done} = 0; "
            f"for (long long {idx} = 0; {idx} < {matches}->len && "
            f"(_count{done} <= 0 || {done} < _count{done}); {idx}++) {{ "
            f"PyReMatch *{match} = (PyReMatch *){matches}->data[{idx}].p; "
            f"{out} = py_str_concat({out}, py_str_substring({string}, "
            f"{last}, {match}->caps[0])); "
            f"{out} = py_str_concat({out}, {fn.c_name}({match})); "
            f"{last} = {match}->caps[1]; {done}++; "
            "} "
            f"{out} = py_str_concat({out}, {string} + {last}); ")
        return code, out, done

    def _re_call_code(self, name, args, scope, node, pat_code=None):
        """Codegen for re module functions (pat_code None) and pattern
        methods (pat_code given)."""
        c = self.c
        if pat_code is None:
            if name == "escape":
                code, _ = self.gen_expr(args["pattern"], scope)
                return f"py_re_escape({code})", "str"
            pat_code = self._re_pattern_code(
                args["pattern"], args.get("flags"), scope, node)
            if name == "compile":
                return pat_code, "re_pattern"
        string_code, _ = self.gen_expr(args["string"], scope)
        pos_code = self.gen_expr(args["pos"], scope)[0] \
            if "pos" in args else "0"
        endpos_code = self.gen_expr(args["endpos"], scope)[0] \
            if "endpos" in args else "-1"
        if name in ("search", "match", "fullmatch"):
            fn = {"search": "py_re_search", "match": "py_re_match",
                  "fullmatch": "py_re_fullmatch"}[name]
            return (f"{fn}({pat_code}, {string_code}, {pos_code}, "
                    f"{endpos_code})"), "re_match"
        if name == "finditer":
            return (f"py_re_finditer({pat_code}, {string_code}, "
                    f"{pos_code}, {endpos_code})"), make_list("re_match")
        if name == "findall":
            pat_node = args.get("pattern")
            ngroups = None
            if pat_node is not None:
                ngroups = c._re_info_of_pattern_node(pat_node,
                                                     scope.module)
            else:
                ngroups = c._re_info_of_pattern_node(node.func.value,
                                                     scope.module)
            if ngroups is None:
                raise CompileError(
                    "re.findall() needs a statically known group count",
                    node)
            mode = 0 if ngroups == 0 else 1 if ngroups == 1 else 2
            result_t = make_list("str") if ngroups <= 1 else \
                make_list(make_tuple(["str"] * ngroups))
            return (f"py_re_findall({pat_code}, {string_code}, "
                    f"{pos_code}, {endpos_code}, {mode})"), result_t
        if name in ("sub", "subn"):
            count_code = self.gen_expr(args["count"], scope)[0] \
                if "count" in args else "0"
            fn = self._re_repl_fn(args["repl"], scope)
            if fn is not None:
                code, out, done = self._re_sub_callable_code(
                    pat_code, fn, string_code, count_code, node)
                if name == "sub":
                    return code + f"{out}; }})", "str"
                tmp = self.temp("subn")
                return (code + f"List *{tmp} = py_list_new(); "
                        f"py_list_append_s({tmp}, {out}); "
                        f"py_list_append_i({tmp}, {done}); "
                        f"{tmp}; }})"), make_tuple(["str", "int"])
            repl_code, _ = self.gen_expr(args["repl"], scope)
            if name == "sub":
                return (f"py_re_sub({pat_code}, {repl_code}, "
                        f"{string_code}, {count_code}, NULL)"), "str"
            return (f"py_re_subn({pat_code}, {repl_code}, {string_code}, "
                    f"{count_code})"), make_tuple(["str", "int"])
        if name == "split":
            maxsplit_code = self.gen_expr(args["maxsplit"], scope)[0] \
                if "maxsplit" in args else "0"
            return (f"py_re_split({pat_code}, {string_code}, "
                    f"{maxsplit_code})"), make_list("str")
        raise CompileError(f"re.{name}() is not supported", node)

    def shim_call(self, mod, name, node, scope):
        """Lower a stdlib-shim call (json/os/time/random/uuid/sys/base64,
        os.path, os.environ.get) to C. Types were checked in inference;
        re-checking here keeps codegen sound on its own."""
        if mod == "re":
            args = self.c._re_call_args(name, node, is_method=False)
            return self._re_call_code(name, args, scope, node)
        if mod == "hashlib":
            if name == "new":
                name_code, _ = self.gen_expr(node.args[0], scope)
                data_code = self.gen_expr(node.args[1], scope)[0] \
                    if len(node.args) > 1 else "NULL"
                return f"py_hash_named({name_code}, {data_code})", "hash"
            data_code = self.gen_expr(node.args[0], scope)[0] \
                if node.args else "NULL"
            return (f"py_hash_new({HASH_ALGOS[name]}, {data_code})",
                    "hash")
        if mod == "warnings":
            if name == "warn":
                msg_code, _ = self.gen_expr(node.args[0], scope)
                category = '"UserWarning"'
                cat_node = node.args[1] if len(node.args) > 1 else None
                for kw in node.keywords:
                    if kw.arg == "category":
                        cat_node = kw.value
                if isinstance(cat_node, ast.Name):
                    category = c_escape(cat_node.id)
                elif isinstance(cat_node, ast.Attribute):
                    category = c_escape(cat_node.attr)
                elif cat_node is not None:
                    category, _ = self.gen_expr(cat_node, scope)
                return f"py_warn({msg_code}, {category})", "void"
            if name == "catch_warnings":
                return "NULL", "warnings_ctx"
            return "((void)0)", "void"
        if mod == "json":
            if name == "dumps":
                return self._json_dumps_code(node, scope), "str"
            return self._json_loads_code(node, scope)
        args = [self.gen_expr(a, scope) for a in node.args]
        codes = [a[0] for a in args]
        types = [a[1] for a in args]
        if mod == "os.environ":  # .get(name[, default])
            default = codes[1] if len(codes) == 2 and types[1] == "str" \
                else c_escape("")
            return f"py_getenv_or({codes[0]}, {default})", "str"
        if mod == "os":
            if name == "getenv":
                default = codes[1] if len(codes) == 2 and types[1] == "str" \
                    else c_escape("")
                return f"py_getenv_or({codes[0]}, {default})", "str"
            if name == "getcwd":
                return "py_getcwd_str()", "str"
            if name == "listdir":
                path = codes[0] if codes else c_escape(".")
                return f"py_listdir({path})", make_list("str")
            if name == "cpu_count":
                return "py_cpu_count()", "int"
            if name == "getpid":
                return "((long long)getpid())", "int"
            if name == "readlink":
                return f"py_readlink_str({codes[0]})", "str"
            if name == "symlink":
                return f"py_symlink_path({codes[0]}, {codes[1]})", "void"
            if name == "access":
                return f"py_access_path({codes[0]}, {codes[1]})", "bool"
            if name == "chmod":
                return f"py_chmod_path({codes[0]}, {codes[1]})", "void"
            if name == "utime":
                times_node = node.args[1] if len(node.args) > 1 else None
                for kw in node.keywords:
                    if kw.arg == "times":
                        times_node = kw.value
                if times_node is None or (isinstance(times_node,
                                          ast.Constant)
                                          and times_node.value is None):
                    return (f"py_utime_path({codes[0]}, 0, 0, 0)",
                            "void")
                if isinstance(times_node, (ast.Tuple, ast.List)) and \
                        len(times_node.elts) == 2:
                    a_code, _ = self.gen_expr(times_node.elts[0], scope)
                    m_code, _ = self.gen_expr(times_node.elts[1], scope)
                    return (f"py_utime_path({codes[0]}, (double)({a_code}), "
                            f"(double)({m_code}), 1)"), "void"
                raise CompileError(
                    "os.utime() times must be a literal (atime, mtime) "
                    "tuple or None in pyaot", node)
            if name == "makedirs":
                exist_ok = "0"
                for kw in node.keywords:
                    if kw.arg == "exist_ok":
                        code, t = self.gen_expr(kw.value, scope)
                        exist_ok = self.truthy(code, t)
                return f"py_makedirs({codes[0]}, {exist_ok})", "void"
            if name == "mkdir":
                return f"py_mkdir_one({codes[0]})", "void"
            if name in ("remove", "unlink"):
                return f"py_remove_file({codes[0]})", "void"
            if name == "rmdir":
                return f"py_rmdir_one({codes[0]})", "void"
            if name in ("rename", "replace"):
                return f"py_rename_path({codes[0]}, {codes[1]})", "void"
            if name == "chdir":
                return f"py_chdir_path({codes[0]})", "void"
            if name in ("stat", "lstat"):
                follow = "1" if name == "stat" else "0"
                return (f"py_os_stat({codes[0]}, {follow})",
                        make_tuple(["int"] * 10))
        if mod == "os.path":
            if name == "join":
                code = codes[0]
                for extra in codes[1:]:
                    code = f"py_path_join2({code}, {extra})"
                return code, "str"
            if name in ("splitext", "split"):
                tmp, root, ext = self.temp("path"), self.temp("root"), \
                    self.temp("ext")
                fn = "py_path_splitext" if name == "splitext" \
                    else "py_path_split"
                code = (f"({{ char *{root}; char *{ext}; "
                        f"{fn}({codes[0]}, &{root}, &{ext}); "
                        f"List *{tmp} = py_list_new(); "
                        f"py_list_append_s({tmp}, {root}); "
                        f"py_list_append_s({tmp}, {ext}); {tmp}; }})")
                return code, make_tuple(["str", "str"])
            if name == "splitdrive":
                tmp = self.temp("path")
                code = (f"({{ List *{tmp} = py_list_new(); "
                        f"py_list_append_s({tmp}, \"\"); "
                        f"py_list_append_s({tmp}, {codes[0]}); {tmp}; }})")
                return code, make_tuple(["str", "str"])
            if name == "isabs":
                return f"(({codes[0]})[0] == '/')", "bool"
            if name in ("getmtime", "getatime", "getctime"):
                which = {"getmtime": 0, "getatime": 1,
                         "getctime": 2}[name]
                return f"py_path_time({codes[0]}, {which})", "float"
            if name == "relpath":
                start = codes[1] if len(codes) > 1 else c_escape(".")
                return f"py_path_relpath({codes[0]}, {start})", "str"
            if name == "commonpath":
                return f"py_path_commonpath({codes[0]})", "str"
            fn = {"basename": "py_path_basename",
                  "dirname": "py_path_dirname",
                  "abspath": "py_path_abspath",
                  "expanduser": "py_path_expanduser",
                  "expandvars": "py_path_expandvars",
                  "normpath": "py_path_normpath",
                  "realpath": "py_path_realpath",
                  "exists": "py_path_exists",
                  "isfile": "py_path_isfile",
                  "isdir": "py_path_isdir",
                  "islink": "py_path_islink",
                  "getsize": "py_path_getsize"}[name]
            result_t = "bool" if name in ("exists", "isfile", "isdir",
                                           "islink") \
                else "int" if name == "getsize" else "str"
            return f"{fn}({codes[0]})", result_t
        if mod == "time":
            if name == "sleep":
                return f"py_sleep_seconds((double)({codes[0]}))", "void"
            if name in ("localtime", "gmtime"):
                utc = "1" if name == "gmtime" else "0"
                if codes and types[0] != "none":
                    return (f"py_time_tuple((double)({codes[0]}), {utc}, 1)",
                            make_tuple(["int"] * 9))
                return (f"py_time_tuple(0, {utc}, 0)",
                        make_tuple(["int"] * 9))
            if name == "strftime":
                if len(codes) > 1:
                    return (f"py_time_strftime({codes[0]}, {codes[1]})",
                            "str")
                tmp = self.temp("tm")
                return (f"({{ List *{tmp} = py_time_tuple(0, 0, 0); "
                        f"py_time_strftime({codes[0]}, {tmp}); }})"), "str"
            if name == "strptime":
                fmt = codes[1] if len(codes) > 1 else \
                    c_escape("%a %b %d %H:%M:%S %Y")
                return (f"py_time_strptime({codes[0]}, {fmt})",
                        make_tuple(["int"] * 9))
            if name == "mktime":
                return f"py_time_mktime({codes[0]})", "float"
            if name == "ctime":
                if codes and types[0] != "none":
                    tmp = self.temp("tm")
                    return (f"({{ List *{tmp} = py_time_tuple("
                            f"(double)({codes[0]}), 0, 1); "
                            f"py_time_asctime({tmp}, 1); }})"), "str"
                return "py_time_asctime(NULL, 0)", "str"
            if name == "asctime":
                if codes:
                    return f"py_time_asctime({codes[0]}, 1)", "str"
                return "py_time_asctime(NULL, 0)", "str"
            which = "0" if name == "time" or name == "time_ns" else "1"
            if name.endswith("_ns"):
                return f"py_clock_ns({which})", "int"
            return f"py_clock_seconds({which})", "float"
        if mod == "random":
            if name == "seed":
                if not codes or types[0] == "none":
                    if codes:
                        return (f"({{ (void)({codes[0]}); "
                                "py_random_seed_entropy(); })"), "void"
                    return "py_random_seed_entropy()", "void"
                return f"py_random_seed_ll({codes[0]})", "void"
            if name == "random":
                return "py_random_random()", "float"
            if name == "randint":
                return f"py_random_randint({codes[0]}, {codes[1]})", "int"
            if name == "uniform":
                lo, hi = self.temp("lo"), self.temp("hi")
                return (f"({{ double {lo} = (double)({codes[0]}); "
                        f"double {hi} = (double)({codes[1]}); "
                        f"{lo} + ({hi} - {lo}) * py_random_random(); }})"), \
                    "float"
            if name == "randrange":
                if len(codes) == 1:
                    return (f"py_random_randrange({codes[0]}, 0, 1, 0)",
                            "int")
                step = codes[2] if len(codes) == 3 else "1"
                return (f"py_random_randrange({codes[0]}, {codes[1]}, "
                        f"{step}, 1)"), "int"
            if name == "getrandbits":
                return f"py_random_getrandbits_ll({codes[0]})", "int"
            if name == "shuffle":
                return f"py_random_shuffle({codes[0]})", "void"
            if name == "choice":
                return self._random_choice_code(codes[0], types[0], node)
        if mod == "uuid":
            return "py_uuid4_str()", "str"
        if mod == "sys":
            if name == "exc_info":
                return "py_exc_info()", make_tuple(["str", "str", "str"])
            if not codes:
                return "exit(0)", "void"
            if types[0] == "str":
                tmp = self.temp("msg")
                return (f"({{ char *{tmp} = {codes[0]}; "
                        f'fprintf(stderr, "%s\\n", {tmp}); exit(1); }})'), \
                    "void"
            if types[0] == "none":
                return f"({{ (void)({codes[0]}); exit(0); }})", "void"
            return f"exit((int)({codes[0]}))", "void"
        if mod == "base64":
            urlsafe = "1" if name.startswith("urlsafe") else "0"
            arg = codes[0]
            if types[0] == "str":
                arg = f"py_str_encode_utf8({arg})"
            if name.endswith("b64encode"):
                return f"py_b64encode_bytes({arg}, {urlsafe})", "bytes"
            validate = "0"
            for kw in node.keywords:
                if kw.arg == "validate":
                    validate = "1" if kw.value.value else "0"
            return (f"py_b64decode_bytes({arg}, {urlsafe}, {validate})",
                    "bytes")
        raise CompileError(f"{mod}.{name}() is not supported", node)

    def _random_choice_code(self, code, t, node):
        tmp, idx = self.temp("seq"), self.temp("idx")
        if t == "str":
            return (f"({{ char *{tmp} = {code}; "
                    f"py_str_index({tmp}, "
                    f"py_random_choice_index((long long)strlen({tmp}))); }})"), \
                "str"
        if is_list(t):
            elem_t = list_elem_type(t)
            if elem_t == "unknown":
                raise CompileError(
                    "cannot infer the element type for random.choice()",
                    node)
            suffix = list_suffix(elem_t)
            elem = f"py_list_get_{suffix}({tmp}, {idx})"
            if suffix == "p":
                elem = f"({c_type(elem_t)}){elem}"
            return (f"({{ List *{tmp} = {code}; "
                    f"long long {idx} = py_random_choice_index({tmp}->len); "
                    f"{elem}; }})"), elem_t
        if is_tuple(t):
            elems = tuple_elem_types(t)
            if not elems:
                raise CompileError(
                    "random.choice() of an empty tuple", node)
            merged = "unknown"
            for e in elems:
                merged = self.c.promote_type(merged, e)
            expr = None
            for i in reversed(range(len(elems))):
                suffix = list_suffix(elems[i])
                elem = f"py_list_get_{suffix}({tmp}, {i})"
                if suffix == "p":
                    elem = f"({c_type(elems[i])}){elem}"
                elem = self.cast(elem, elems[i], merged)
                expr = elem if expr is None else \
                    f"({idx} == {i} ? {elem} : {expr})"
            return (f"({{ List *{tmp} = {code}; "
                    f"long long {idx} = py_random_choice_index({tmp}->len); "
                    f"{expr}; }})"), merged
        raise CompileError(
            f"random.choice() needs a list, tuple, or str, not {t}", node)

    # ---------- json ----------
    def _json_dumps_code(self, node, scope):
        opts = json_dumps_options(node)
        indent = opts["indent"]
        indent_str = None if indent is None else \
            " " * indent if isinstance(indent, int) else indent
        if opts["separators"] is not None:
            item_sep, key_sep = opts["separators"]
        elif indent_str is not None:
            item_sep, key_sep = ",", ": "
        else:
            item_sep, key_sep = ", ", ": "
        ctx = (indent_str, item_sep, key_sep,
               opts["ensure_ascii"], opts["sort_keys"])
        return self._json_encode_node(node.args[0], scope, 0, ctx)

    def _json_prefixes(self, level, ctx):
        """(first-item prefix, later-item separator, closing prefix)."""
        indent_str, item_sep = ctx[0], ctx[1]
        if indent_str is None:
            return "", item_sep, ""
        return ("\n" + indent_str * (level + 1),
                item_sep + "\n" + indent_str * (level + 1),
                "\n" + indent_str * level)

    @staticmethod
    def _json_concat(pieces):
        code = pieces[0]
        for piece in pieces[1:]:
            code = f"py_str_concat({code}, {piece})"
        return code

    def _json_key_code(self, key_node, scope, ctx):
        if isinstance(key_node, ast.Constant):
            v = key_node.value
            if isinstance(v, str):
                return f"py_json_escape({c_escape(v)}, " \
                       f"{1 if ctx[3] else 0})"
            if isinstance(v, bool):
                text = "true" if v else "false"
            elif v is None:
                text = "null"
            elif isinstance(v, float):
                text = repr(v)
            else:
                text = str(v)
            return c_escape(f'"{text}"')
        code, _t = self.gen_expr(key_node, scope)
        return f"py_json_escape({code}, {1 if ctx[3] else 0})"

    def _json_encode_node(self, node, scope, level, ctx):
        first, sep, close = self._json_prefixes(level, ctx)
        if isinstance(node, ast.Dict):
            entries = []  # (key node, value node), CPython dedup rules
            seen = {}
            for k_node, v_node in zip(node.keys, node.values):
                if k_node is None:
                    raise CompileError(
                        "json.dumps() of a {**d} literal is not supported",
                        node)
                if isinstance(k_node, ast.Constant):
                    ident = (k_node.value,)
                    if ident in seen:
                        entries[seen[ident]] = (entries[seen[ident]][0],
                                                v_node)
                        continue
                    seen[ident] = len(entries)
                entries.append((k_node, v_node))
            if ctx[4]:  # sort_keys
                if not all(isinstance(k, ast.Constant)
                           for k, _v in entries):
                    raise CompileError(
                        "json.dumps(sort_keys=True) of a dict literal "
                        "needs literal keys in pyaot", node)
                def sort_key(entry):
                    v = entry[0].value
                    if isinstance(v, str):
                        return v
                    if isinstance(v, bool):
                        return "true" if v else "false"
                    return "null" if v is None else str(v)
                entries.sort(key=sort_key)
            if not entries:
                return c_escape("{}")
            pieces = [c_escape("{")]
            for i, (k_node, v_node) in enumerate(entries):
                pieces.append(c_escape(first if i == 0 else sep))
                pieces.append(self._json_key_code(k_node, scope, ctx))
                pieces.append(c_escape(ctx[2]))
                pieces.append(self._json_encode_node(
                    v_node, scope, level + 1, ctx))
            pieces.append(c_escape(close + "}"))
            return self._json_concat(pieces)
        if isinstance(node, (ast.List, ast.Tuple)):
            if not node.elts:
                return c_escape("[]")
            pieces = [c_escape("[")]
            for i, elt in enumerate(node.elts):
                if isinstance(elt, ast.Starred):
                    raise CompileError(
                        "json.dumps() of a starred literal is not "
                        "supported", elt)
                pieces.append(c_escape(first if i == 0 else sep))
                pieces.append(self._json_encode_node(
                    elt, scope, level + 1, ctx))
            pieces.append(c_escape(close + "]"))
            return self._json_concat(pieces)
        code, t = self.gen_expr(node, scope)
        return self._json_encode_typed(code, t, level, ctx, node)

    def _json_encode_typed(self, code, t, level, ctx, node):
        ensure = 1 if ctx[3] else 0
        if t == "int":
            return f"py_int_to_str({code})"
        if t == "bool":
            return f'(({code}) ? "true" : "false")'
        if t == "float":
            return f"py_json_float({code})"
        if t == "str":
            return f"py_json_escape({code}, {ensure})"
        if t == "none":
            if code == "NULL":
                return '"null"'
            return f'({{ (void)({code}); "null"; }})'
        first, sep, close = self._json_prefixes(level, ctx)
        if is_list(t):
            elem_t = list_elem_type(t)
            tmp, buf, idx = self.temp("list"), self.temp("buf"), \
                self.temp("i")
            if elem_t == "unknown":
                return (f"({{ List *{tmp} = {code}; "
                        f"if ({tmp}->len) py_die(\"ValueError: json.dumps() "
                        "element type unknown in pyaot; annotate the list\"); "
                        f"{c_escape('[]')}; }})")
            suffix = list_suffix(elem_t)
            elem = f"py_list_get_{suffix}({tmp}, {idx})"
            if suffix == "p":
                elem = f"({c_type(elem_t)}){elem}"
            encoded = self._json_encode_typed(elem, elem_t, level + 1,
                                              ctx, node)
            return (f"({{ List *{tmp} = {code}; "
                    f"char *{buf} = py_strdup(\"[\"); "
                    f"for (long long {idx} = 0; {idx} < {tmp}->len; "
                    f"{idx}++) {{ "
                    f"{buf} = py_str_concat({buf}, "
                    f"{idx} ? {c_escape(sep)} : {c_escape(first)}); "
                    f"{buf} = py_str_concat({buf}, {encoded}); }} "
                    f"if ({tmp}->len) {buf} = py_str_concat({buf}, "
                    f"{c_escape(close)}); "
                    f"{buf} = py_str_concat({buf}, \"]\"); {buf}; }})")
        if is_dict(t):
            value_t = dict_value_type(t)
            tmp, buf, idx, jdx = self.temp("dict"), self.temp("buf"), \
                self.temp("i"), self.temp("j")
            if value_t == "unknown":
                return (f"({{ Dict *{tmp} = {code}; "
                        f"if ({tmp}->len) py_die(\"ValueError: json.dumps() "
                        "value type unknown in pyaot; annotate the dict\"); "
                        f"{c_escape('{}')}; }})")
            field = {"float": "f", "str": "s"}.get(value_t, "i")
            encoded = self._json_encode_typed(
                f"{tmp}->data[{jdx}].{field}", value_t, level + 1, ctx, node)
            order = ""
            index_expr = idx
            if ctx[4]:  # sort_keys: insertion-sort an index array by key
                order = (f"long long *{jdx}_ord = (long long *)malloc("
                         f"sizeof(long long) * (size_t)({tmp}->len ? "
                         f"{tmp}->len : 1)); "
                         f"for (long long {idx} = 0; {idx} < {tmp}->len; "
                         f"{idx}++) {jdx}_ord[{idx}] = {idx}; "
                         f"for (long long {idx} = 1; {idx} < {tmp}->len; "
                         f"{idx}++) {{ long long _v{idx} = {jdx}_ord[{idx}]; "
                         f"long long _k{idx} = {idx} - 1; "
                         f"while (_k{idx} >= 0 && strcmp("
                         f"{tmp}->data[{jdx}_ord[_k{idx}]].key, "
                         f"{tmp}->data[_v{idx}].key) > 0) {{ "
                         f"{jdx}_ord[_k{idx} + 1] = {jdx}_ord[_k{idx}]; "
                         f"_k{idx}--; }} "
                         f"{jdx}_ord[_k{idx} + 1] = _v{idx}; }} ")
                index_expr = f"{jdx}_ord[{idx}]"
            return (f"({{ Dict *{tmp} = {code}; {order}"
                    f"char *{buf} = py_strdup(\"{{\"); "
                    f"for (long long {idx} = 0; {idx} < {tmp}->len; "
                    f"{idx}++) {{ long long {jdx} = {index_expr}; "
                    f"{buf} = py_str_concat({buf}, "
                    f"{idx} ? {c_escape(sep)} : {c_escape(first)}); "
                    f"{buf} = py_str_concat({buf}, py_json_escape("
                    f"{tmp}->data[{jdx}].key, {ensure})); "
                    f"{buf} = py_str_concat({buf}, {c_escape(ctx[2])}); "
                    f"{buf} = py_str_concat({buf}, {encoded}); }} "
                    f"if ({tmp}->len) {buf} = py_str_concat({buf}, "
                    f"{c_escape(close)}); "
                    f"{buf} = py_str_concat({buf}, \"}}\"); {buf}; }})")
        if is_tuple(t):
            elems = tuple_elem_types(t)
            if not elems:
                return f"(({code}), {c_escape('[]')})"
            tmp = self.temp("tuple")
            pieces = [c_escape("[")]
            for i, elem_t in enumerate(elems):
                suffix = list_suffix(elem_t)
                elem = f"py_list_get_{suffix}({tmp}, {i})"
                if suffix == "p":
                    elem = f"({c_type(elem_t)}){elem}"
                pieces.append(c_escape(first if i == 0 else sep))
                pieces.append(self._json_encode_typed(
                    elem, elem_t, level + 1, ctx, node))
            pieces.append(c_escape(close + "]"))
            return (f"({{ List *{tmp} = {code}; "
                    f"{self._json_concat(pieces)}; }})")
        raise CompileError(
            f"json.dumps() of {t} is not supported (int/float/bool/str/"
            "None, list, tuple, dict[str, scalar], and nested literals)",
            node)

    def _json_decode_typed(self, t, ptr, node):
        """C expression parsing one JSON value of static type t from
        char* variable `ptr` (advanced past the value)."""
        if t == "int":
            return f"py_json_parse_int(&{ptr})"
        if t == "float":
            return f"py_json_parse_float(&{ptr})"
        if t == "bool":
            return f"py_json_parse_bool(&{ptr})"
        if t == "str":
            return f"py_json_parse_string(&{ptr})"
        if t == "none":
            return (f"({{ py_json_parse_literal(&{ptr}, \"null\"); "
                    "(void *)NULL; })")
        if is_list(t):
            elem_t = list_elem_type(t)
            if elem_t == "unknown":
                raise CompileError(
                    "json.loads() target list needs an element type, "
                    "e.g. list[int] / list[str] / list[dict[str, int]]",
                    node)
            tmp = self.temp("list")
            suffix = list_suffix(elem_t)
            value = self._json_decode_typed(elem_t, ptr, node)
            if suffix == "p":
                value = f"(void *)({value})"
            return (f"({{ List *{tmp} = py_list_new(); "
                    f"py_json_expect(&{ptr}, '['); "
                    f"if (!py_json_try_consume(&{ptr}, ']')) {{ "
                    f"for (;;) {{ "
                    f"py_list_append_{suffix}({tmp}, {value}); "
                    f"if (py_json_try_consume(&{ptr}, ',')) continue; "
                    f"py_json_expect(&{ptr}, ']'); break; }} }} "
                    f"{tmp}; }})")
        if is_dict(t):
            value_t = dict_value_type(t)
            if value_t not in ("int", "float", "bool", "str"):
                raise CompileError(
                    "json.loads() target dict needs a scalar value type, "
                    "e.g. dict[str, int] / dict[str, str]", node)
            tmp, key = self.temp("dict"), self.temp("key")
            suffix = {"float": "f", "str": "s"}.get(value_t, "i")
            value = self._json_decode_typed(value_t, ptr, node)
            return (f"({{ Dict *{tmp} = py_dict_new(); "
                    f"py_json_expect(&{ptr}, '{{'); "
                    f"if (!py_json_try_consume(&{ptr}, '}}')) {{ "
                    f"for (;;) {{ "
                    f"char *{key} = py_json_parse_string(&{ptr}); "
                    f"py_json_expect(&{ptr}, ':'); "
                    f"py_dict_set_s{suffix}({tmp}, {key}, {value}); "
                    f"if (py_json_try_consume(&{ptr}, ',')) continue; "
                    f"py_json_expect(&{ptr}, '}}'); break; }} }} "
                    f"{tmp}; }})")
        if is_tuple(t):
            elems = tuple_elem_types(t)
            tmp = self.temp("tuple")
            parts = [f"List *{tmp} = py_list_new(); ",
                     f"py_json_expect(&{ptr}, '['); "]
            for i, elem_t in enumerate(elems):
                if elem_t == "unknown":
                    raise CompileError(
                        "json.loads() target tuple needs element types, "
                        "e.g. tuple[int, str]", node)
                if i:
                    parts.append(f"py_json_expect(&{ptr}, ','); ")
                suffix = list_suffix(elem_t)
                value = self._json_decode_typed(elem_t, ptr, node)
                if suffix == "p":
                    value = f"(void *)({value})"
                parts.append(f"py_list_append_{suffix}({tmp}, {value}); ")
            parts.append(f"py_json_expect(&{ptr}, ']'); {tmp}; ")
            return "({ " + "".join(parts) + "})"
        raise CompileError(
            f"json.loads() target type {t} is not supported; annotate "
            "with int/float/bool/str, list[...], dict[str, scalar], or "
            "tuple[...]", node)

    def _json_loads_code(self, node, scope):
        target = self.c.json_loads_targets.get(id(node))
        if target is None:
            raise CompileError(
                "json.loads() needs a known target type in pyaot: "
                "annotate the variable, e.g. "
                "data: dict[str, int] = json.loads(s), assign to an "
                "already-typed variable, or return it from a function "
                "with a return annotation", node)
        code, _t = self.gen_expr(node.args[0], scope)
        ptr, result = self.temp("json"), self.temp("parsed")
        parsed = self._json_decode_typed(target, ptr, node)
        return (f"({{ char *{ptr} = {code}; "
                f"{c_type(target)} {result} = {parsed}; "
                f"py_json_finish(&{ptr}); {result}; }})"), target

    def gen_method_call(self, node, scope):
        c = self.c
        func = node.func
        attr = func.attr
        obj = func.value
        shim = resolve_shim_chain(func, scope.module)
        if shim is not None and shim[0] not in ("math", "asyncio"):
            return self.shim_call(shim[0], shim[1], node, scope)
        # super().method(...) / super(B, self).method(...): resolved
        # by the instance's actual MRO at runtime (cooperative MI).
        if isinstance(obj, ast.Call) and isinstance(obj.func, ast.Name) \
                and obj.func.id == "super":
            fn = scope.function
            after, start, self_node, class_arg, _d, method = \
                c.super_method(scope, obj, attr)
            if self_node is None:
                self_code = f"v_{fn.params[0]}"
                cls_code = c_escape(c.classes[fn.owner_class].name) \
                    if not fn.is_classmethod else f"v_{fn.params[0]}"
                if fn.is_classmethod:
                    self_code = "NULL"
            elif class_arg:
                # super(B, SomeClass) / super(B, cls)
                if isinstance(self_node, ast.Name) and \
                        c.cls_owner_key(scope, self_node.id):
                    cls_code = f"v_{self_node.id}"
                else:
                    cls_code = c_escape(c.classes[start].name)
                self_code = "NULL"
            else:
                self_code, _st = self.gen_expr(self_node, scope)
                cls_code = c_escape(c.classes[start].name)
            if method is None:
                if c.classes[after].is_exception and attr == "__init__":
                    # Builtin exception __init__: set args on self.
                    if self_code == "NULL":
                        raise CompileError(
                            "super().__init__() needs an instance", node)
                    if node.args:
                        code, t = self.gen_expr(node.args[0], scope)
                        msg = self.to_str(code, t, node.args[0])
                        tmp = self.temp("args")
                        self.extra_decl(f"List *{tmp};")
                        return (f"({{ {tmp} = py_list_new(); "
                                f"py_list_append_s({tmp}, {msg}); "
                                f"{self.field_ref(self_code, 'args', make_list('str'))} = {tmp}; "
                                f"((void)0); }})"), "void"
                    return (f"({self.field_ref(self_code, 'args', make_list('str'))} = py_list_new(), "
                            f"((void)0))"), "void"
                raise CompileError(
                    f"super() object has no method {attr!r} after "
                    f"{c.classes[after].name!r} in the MRO", node)
            if method.is_static and not class_arg and self_node is not None:
                pass  # self still evaluated for side effects below
            call_args = [f"(void *)({self_code})", cls_code] + \
                self.build_call_codes(method, node, scope, skip_self=True)
            # Register dispatch in case the pre-scan missed this call
            # (e.g. synthesized code); generate() already ran its scan
            # before functions, so only pre-scanned keys are emitted.
            name = self.super_dispatch_name(after, attr, method)
            return f"{name}({', '.join(call_args)})", method.return_type
        if isinstance(obj, ast.Name) and obj.id in ("bytes", "bytearray") \
                and attr == "fromhex":
            code, _t = self.gen_expr(node.args[0], scope)
            mutable = 1 if obj.id == "bytearray" else 0
            return f"py_bytes_fromhex({code}, {mutable})", obj.id
        if isinstance(obj, ast.Name) and obj.id == "int" \
                and attr == "from_bytes":
            code, _t = self.gen_expr(node.args[0], scope)
            big = "1"
            signed_code = "0"
            order_node = node.args[1] if len(node.args) > 1 else None
            signed_node = node.args[2] if len(node.args) > 2 else None
            for kw in node.keywords:
                if kw.arg == "byteorder":
                    order_node = kw.value
                elif kw.arg == "signed":
                    signed_node = kw.value
            if order_node is not None:
                if isinstance(order_node, ast.Constant):
                    big = "0" if order_node.value == "little" else "1"
                else:
                    oc, _ot = self.gen_expr(order_node, scope)
                    big = f"(strcmp({oc}, \"little\") != 0)"
            if signed_node is not None:
                sc, st = self.gen_expr(signed_node, scope)
                signed_code = self.truthy(sc, st)
            return (f"py_int_from_bytes({code}, {big}, {signed_code})"), \
                "int"
        # module.func(...) / module.Class(...) / math.func(...)
        chain = resolve_module_attr(node.func, scope.module, c.modules)
        if chain is not None or (isinstance(obj, ast.Name)
                                 and obj.id in scope.module.imports):
            if chain is not None:
                mod_name, attr = chain
            else:
                mod_name = scope.module.imports[obj.id]
            if mod_name == "math":
                codes = [self.gen_expr(a, scope)[0] for a in node.args]
                return self.math_call(attr, codes, node)
            if mod_name == "asyncio":
                if attr == "run":
                    return self.gen_expr(node.args[0], scope)
                if attr == "sleep":
                    return "((void)0)", "void"
                raise CompileError(f"asyncio.{attr} is not supported", node)
            if mod_name in ("typing", "__future__", "asyncio"):
                raise CompileError(f"{mod_name}.{attr}() is not supported", node)
            dep = c.modules[mod_name]
            if attr in dep.functions:
                fn = dep.functions[attr]
                call_args = self.build_call_codes(fn, node, scope)
                check = self.defined_check(
                    dep, attr,
                    f"AttributeError: partially initialized module "
                    f"{mod_name!r} has no attribute {attr!r} (most "
                    f"likely due to a circular import)")
                return (f"({check}, {fn.c_name}"
                        f"({', '.join(call_args)}))", fn.return_type)
            if attr in dep.classes:
                return self.constructor_call(f"{dep.prefix}.{attr}", node, scope)
            raise CompileError(f"module {mod_name!r} has no function/class {attr!r}", node)
        # Class.static(...) / Class.method(obj, ...)
        if isinstance(obj, ast.Name):
            key = c.resolve_class_name(scope.module, obj.id)
            if key:
                defining, method = c.find_method(key, attr)
                if method is None:
                    raise CompileError(
                        f"class {c.classes[key].name!r} has no method {attr!r}", node)
                if method.is_classmethod:
                    call_args = [c_escape(c.classes[key].name)] + \
                        self.build_call_codes(method, node, scope,
                                              skip_self=True)
                    return (f"{method.c_name}({', '.join(call_args)})",
                            method.return_type)
                if method.is_static:
                    call_args = self.build_call_codes(method, node, scope)
                    return f"{method.c_name}({', '.join(call_args)})", method.return_type
                # unbound: first argument is self
                call_args = self.build_call_codes(method, node, scope)
                return f"{method.c_name}({', '.join(call_args)})", method.return_type
            cls_key = c.cls_owner_key(scope, obj.id)
            if cls_key:
                defining, method = c.find_method(cls_key, attr)
                if method is None:
                    raise CompileError(
                        f"cls has no method {attr!r}", node)
                if method.is_classmethod:
                    call_args = [f"v_{obj.id}"] + self.build_call_codes(
                        method, node, scope, skip_self=True)
                else:
                    call_args = self.build_call_codes(
                        method, node, scope)
                code = f"{method.c_name}({', '.join(call_args)})"
                for info in c.classes.values():
                    if info.key != cls_key and \
                            c.is_subclass(info.key, cls_key) and \
                            attr in info.methods:
                        impl = info.methods[attr]
                        if impl.is_classmethod:
                            sub_args = [f"v_{obj.id}"] + \
                                self.build_call_codes(
                                    impl, node, scope, skip_self=True)
                        elif impl.is_static:
                            sub_args = self.build_call_codes(
                                impl, node, scope)
                        else:
                            continue
                        code = (f"(strcmp(v_{obj.id}, "
                                f"{c_escape(info.name)}) == 0 ? "
                                f"{impl.c_name}({', '.join(sub_args)}) "
                                f": {code})")
                return code, method.return_type
        if attr in ("format", "format_map") \
                and self.c.expr_type(obj, scope) == "str":
            return self.gen_str_format(obj, attr, node, scope)
        args = [self.gen_expr(a, scope) for a in node.args]
        codes = [a[0] for a in args]
        types = [a[1] for a in args]
        obj_code, obj_t = self.gen_expr(obj, scope)
        if obj_t == "environ":
            return self.shim_call("os.environ", attr, node, scope)
        if obj_t in ("int", "bool") and attr == "to_bytes":
            length = "1"
            big = "1"
            signed_code = "0"
            length_node = node.args[0] if node.args else None
            order_node = node.args[1] if len(node.args) > 1 else None
            signed_node = node.args[2] if len(node.args) > 2 else None
            for kw in node.keywords:
                if kw.arg == "length":
                    length_node = kw.value
                elif kw.arg == "byteorder":
                    order_node = kw.value
                elif kw.arg == "signed":
                    signed_node = kw.value
            if length_node is not None:
                length = self.gen_expr(length_node, scope)[0]
            if order_node is not None:
                if isinstance(order_node, ast.Constant):
                    big = "0" if order_node.value == "little" else "1"
                else:
                    oc, _ot = self.gen_expr(order_node, scope)
                    big = f"(strcmp({oc}, \"little\") != 0)"
            if signed_node is not None:
                sc, st = self.gen_expr(signed_node, scope)
                signed_code = self.truthy(sc, st)
            return (f"py_int_to_bytes({obj_code}, {length}, {big}, "
                    f"{signed_code})"), "bytes"
        if is_list(obj_t):
            return self.gen_list_method(obj_code, obj_t, attr, node, scope,
                                        codes, types)
        if obj_t == "str":
            return self.gen_str_method(obj_code, attr, node, scope, codes, types)
        if is_bytes_like(obj_t):
            return self.gen_bytes_method(obj_code, obj_t, attr, node,
                                         scope, codes, types)
        if is_set(obj_t):
            return self.gen_set_method(obj_code, obj_t, attr, node, scope,
                                       codes, types)
        if is_tuple(obj_t):
            elem_types = tuple_elem_types(obj_t)
            tmp = self.temp("tuple")
            self.extra_decl(f"List *{tmp};")
            checks = []
            for i, elem_t in enumerate(elem_types):
                if self.c.promote_type(types[0], elem_t) is None and types[0] != "unknown":
                    continue
                suffix = list_suffix(elem_t)
                elem_code = f"py_list_get_{suffix}({tmp}, {i})"
                if suffix == "p":
                    elem_code = f"({c_type(elem_t)}){elem_code}"
                checks.append((i, self.compare_code(
                    codes[0], types[0], ast.Eq(), elem_code, elem_t, node)))
            if attr == "count":
                total = " + ".join(f"({chk} ? 1LL : 0LL)" for _i, chk in checks) or "0LL"
                return f"({tmp} = {obj_code}, ({total}))", "int"
            # index: first match or ValueError
            expr = '(py_die("ValueError: tuple.index(x): x not in tuple"), -1LL)'
            for i, chk in reversed(checks):
                expr = f"({chk} ? {i}LL : ({expr}))"
            return f"({tmp} = {obj_code}, ({expr}))", "int"
        if obj_t in ("file", "file_bytes"):
            binary = obj_t == "file_bytes"
            if attr == "read":
                if binary:
                    size = codes[0] if codes else "-1"
                    return (f"py_file_read_bytes({obj_code}, {size})",
                            "bytes")
                return f"py_file_read_all({obj_code})", "str"
            if attr == "readline":
                if binary:
                    return f"py_file_readline_bytes({obj_code})", "bytes"
                return f"py_file_readline({obj_code})", "str"
            if attr == "readlines":
                tmp, line = self.temp("lines"), self.temp("line")
                if binary:
                    code = ("({ " + f"List *{tmp} = py_list_new(); "
                            f"PyBytes *{line}; "
                            f"while (({line} = py_file_readline_bytes"
                            f"({obj_code}))->len > 0) "
                            f"py_list_append_p({tmp}, {line}); {tmp}; }})")
                    return code, make_list("bytes")
                code = ("({ " + f"List *{tmp} = py_list_new(); char *{line}; "
                        f"while (({line} = py_file_readline({obj_code}))[0] != '\\0') "
                        f"py_list_append_s({tmp}, {line}); {tmp}; }})")
                return code, make_list("str")
            if attr == "write":
                if binary:
                    tmp = self.temp("bytes")
                    self.extra_decl(f"PyBytes *{tmp};")
                    return (f"({tmp} = {codes[0]}, (long long)fwrite"
                            f"({tmp}->data, 1, (size_t){tmp}->len, "
                            f"{obj_code}))"), "int"
                tmp = self.temp("str")
                self.extra_decl(f"char *{tmp};")
                return (f"({tmp} = {codes[0]}, "
                        f"(long long)fwrite({tmp}, 1, strlen({tmp}), {obj_code}))"), "int"
            if attr == "close":
                return (f"(({obj_code}) != stdout && ({obj_code}) != stderr"
                        f" && ({obj_code}) != stdin ? "
                        f"(void)fclose({obj_code}) : (void)fflush({obj_code}))"), "void"
            if attr == "flush":
                return f"((void)fflush({obj_code}))", "void"
            if attr == "writelines":
                tmp, idx = self.temp("lines"), self.temp("i")
                if binary:
                    code = ("({ " + f"List *{tmp} = {codes[0]}; "
                            f"for (long long {idx} = 0; {idx} < {tmp}->len; {idx}++) "
                            f"fwrite(((PyBytes *){tmp}->data[{idx}].p)->data, 1, "
                            f"(size_t)((PyBytes *){tmp}->data[{idx}].p)->len, "
                            f"{obj_code}); }})")
                else:
                    code = ("({ " + f"List *{tmp} = {codes[0]}; "
                            f"for (long long {idx} = 0; {idx} < {tmp}->len; {idx}++) "
                            f"fwrite({tmp}->data[{idx}].s, 1, "
                            f"strlen({tmp}->data[{idx}].s), {obj_code}); }})")
                return code, "void"
            if attr == "seek":
                whence = codes[1] if len(codes) > 1 else "0"
                return (f"((long long)fseek({obj_code}, (long)({codes[0]}), "
                        f"(int)({whence})), (long long)ftell({obj_code}))"), "int"
            if attr == "tell":
                return f"((long long)ftell({obj_code}))", "int"
            raise CompileError(f"unsupported file method .{attr}()", node)
        if obj_t == "re_pattern":
            args = c._re_call_args(attr, node, is_method=True)
            return self._re_call_code(attr, args, scope, node,
                                      pat_code=obj_code)
        if obj_t == "re_match":
            return self._re_match_method_code(obj_code, attr, node, scope)
        if obj_t == "hash":
            if attr == "update":
                return f"py_hash_update({obj_code}, {codes[0]})", "void"
            if attr == "hexdigest":
                return f"py_hash_hexdigest({obj_code})", "str"
            if attr == "digest":
                return f"py_hash_digest_bytes({obj_code})", "bytes"
            if attr == "copy":
                return f"py_hash_copy({obj_code})", "hash"
            raise CompileError(f"unsupported hash method .{attr}()", node)
        if obj_t == "warnings_ctx":
            return "((void)0)", "void"
        if is_dict(obj_t):
            return self.gen_dict_method(obj_code, obj_t, attr, codes, types, node)
        if is_class(obj_t):
            _, method = c.find_method(class_key(obj_t), attr)
            if method is None:
                field_t = c.all_fields(class_key(obj_t)).get(attr)
                if field_t is not None and is_class(field_t) and \
                        c.find_method(class_key(field_t), "__call__")[1] is not None:
                    _d, call_m = c.find_method(class_key(field_t),
                                               "__call__")
                    field_code = self.field_ref(obj_code, attr, field_t)
                    return (self.closure_call_code(
                        field_code, field_t, call_m, node, scope),
                        call_m.return_type)
                raise CompileError(
                    f"class {c.classes[class_key(obj_t)].name!r} has no method {attr!r}",
                    node)
            return (self.method_call_code(obj_code, obj_t, attr, node, scope),
                    method.return_type)
        raise CompileError(f"{obj_t} has no method .{attr}() in pyaot", node)

    def _kind_args(self, code, t, elem_t):
        value = self.cast(code, t, elem_t)
        if elem_t == "float":
            return f"0, {value}, \"\", NULL"
        if elem_t == "str":
            return f"0, 0.0, {value}, NULL"
        if elem_t in ("int", "bool", "unknown"):
            return f"{value}, 0.0, \"\", NULL"
        return f"0, 0.0, \"\", (void *)({value})"

    def _re_group_index_code(self, obj_code, arg_node, scope):
        code, t = self.gen_expr(arg_node, scope)
        if t == "str":
            return f"py_re_group_index({obj_code}, {code})"
        return code

    def _re_match_method_code(self, obj_code, attr, node, scope):
        c = self.c
        if attr == "group":
            if len(node.args) <= 1:
                idx = self._re_group_index_code(
                    obj_code, node.args[0], scope) if node.args else "0"
                return f"py_re_group_str({obj_code}, {idx})", "str"
            tmp = self.temp("groups")
            parts = [f"({tmp} = py_list_new())"]
            self.extra_decl(f"List *{tmp};")
            for a in node.args:
                idx = self._re_group_index_code(obj_code, a, scope)
                parts.append(
                    f"py_list_append_s({tmp}, "
                    f"py_re_group_str({obj_code}, {idx}))")
            parts.append(tmp)
            return ("(" + ", ".join(parts) + ")",
                    make_tuple(["str"] * len(node.args)))
        if attr == "groups":
            ngroups = c._re_info_of_match_node(node.func.value,
                                               scope.module)
            if ngroups is None:
                raise CompileError(
                    "match.groups() needs a statically known group count",
                    node)
            if node.args:
                def_code, def_t = self.gen_expr(node.args[0], scope)
                has_def = "1" if def_t == "str" else "0"
                if def_t != "str":
                    def_code = "NULL"
            else:
                def_code, has_def = "NULL", "0"
            return (f"py_re_groups_list({obj_code}, {def_code}, "
                    f"{has_def})"), make_tuple(["str"] * ngroups)
        if attr == "groupdict":
            if node.args:
                def_code, def_t = self.gen_expr(node.args[0], scope)
                has_def = "1" if def_t == "str" else "0"
                if def_t != "str":
                    def_code = "NULL"
            else:
                def_code, has_def = "NULL", "0"
            return (f"py_re_groupdict({obj_code}, {def_code}, "
                    f"{has_def})"), make_dict("str")
        if attr in ("start", "end"):
            idx = self._re_group_index_code(
                obj_code, node.args[0], scope) if node.args else "0"
            fn = "py_re_group_start" if attr == "start" \
                else "py_re_group_end"
            return f"{fn}({obj_code}, {idx})", "int"
        if attr == "span":
            idx = self._re_group_index_code(
                obj_code, node.args[0], scope) if node.args else "0"
            tmp = self.temp("span")
            code = (f"({{ List *{tmp} = py_list_new(); "
                    f"py_list_append_i({tmp}, "
                    f"py_re_group_start({obj_code}, {idx})); "
                    f"py_list_append_i({tmp}, "
                    f"py_re_group_end({obj_code}, {idx})); {tmp}; }})")
            return code, make_tuple(["int", "int"])
        if attr == "expand":
            templ_code, _ = self.gen_expr(node.args[0], scope)
            return f"py_re_expand({obj_code}, {templ_code})", "str"
        raise CompileError(f"unsupported match method .{attr}()", node)

    def gen_list_method(self, obj_code, obj_t, attr, node, scope, codes, types):
        elem_t = list_elem_type(obj_t)
        suffix = list_suffix(elem_t)
        kind = dict_kind(elem_t) if elem_t in ("int", "float", "str", "bool") else 3
        if attr == "append":
            value = self.cast(codes[0], types[0], elem_t)
            if suffix == "p":
                value = f"(void *)({value})"
            return f"py_list_append_{suffix}({obj_code}, {value})", "void"
        if attr == "extend":
            return f"py_list_extend({obj_code}, {codes[0]})", "void"
        if attr == "pop":
            idx = codes[0] if codes else "-1"
            tmp, tidx, res = self.temp("list"), self.temp("idx"), self.temp("res")
            self.extra_decl(f"List *{tmp};")
            self.extra_decl(f"long long {tidx};")
            self.extra_decl(f"{c_type(elem_t)} {res};")
            get = f"py_list_get_{suffix}({tmp}, {tidx})"
            if suffix == "p":
                get = f"({c_type(elem_t)}){get}"
            return (f"({tmp} = {obj_code}, {tidx} = {idx}, "
                    f"{res} = {get}, py_list_remove_at({tmp}, {tidx}), {res})"), elem_t
        if attr in ("remove", "index", "count"):
            if is_class(elem_t) and self.c.find_method(
                    class_key(elem_t), "__eq__")[1] is not None:
                return (self.list_search_code(obj_code, elem_t, codes[0],
                                              types[0], attr, node),
                        "void" if attr == "remove" else "int")
            args = self._kind_args(codes[0], types[0], elem_t)
            if attr == "count":
                return f"py_list_count_kind({obj_code}, {kind}, {args})", "int"
            if attr == "index":
                return f"py_list_index_kind({obj_code}, {kind}, {args})", "int"
            tmp = self.temp("list")
            self.extra_decl(f"List *{tmp};")
            return (f"({tmp} = {obj_code}, "
                    f"py_list_remove_at({tmp}, "
                    f"py_list_index_kind({tmp}, {kind}, {args})))"), "void"
        if attr == "insert":
            tmp = self.temp("list")
            self.extra_decl(f"List *{tmp};")
            value = self.cast(codes[1], types[1], elem_t)
            if suffix == "p":
                value = f"(void *)({value})"
            return (f"({tmp} = {obj_code}, "
                    f"py_list_insert_entry({tmp}, {codes[0]}), "
                    f"py_list_set_{suffix}({tmp}, {codes[0]} < 0 ? "
                    f"({codes[0]} + {tmp}->len - 1 < 0 ? 0 : {codes[0]} + {tmp}->len - 1) : "
                    f"({codes[0]} > {tmp}->len - 1 ? {tmp}->len - 1 : {codes[0]}), "
                    f"{value}))"), "void"
        if attr == "sort":
            reverse_code = "0"
            key_node = None
            for kw in node.keywords:
                if kw.arg == "reverse":
                    code, t = self.gen_expr(kw.value, scope)
                    reverse_code = self.truthy(code, t)
                elif kw.arg == "key":
                    key_node = kw.value
            tmp = self.temp("list")
            self.extra_decl(f"List *{tmp};")
            if key_node is None:
                if is_class(elem_t):
                    if self.c.find_method(class_key(elem_t),
                                          "__lt__")[1] is None:
                        raise CompileError(
                            f"list.sort() of {elem_t} needs __lt__ on "
                            "the element class or a key function", node)
                    i, j = self.temp("i"), self.temp("j")
                    self.extra_decl(f"long long {i};")
                    self.extra_decl(f"long long {j};")
                    left = self._elem_code(tmp, j, elem_t)
                    right = self._elem_code(tmp, f"({j} + 1)", elem_t)
                    gt = self.compare_code(left, elem_t, ast.Gt(),
                                           right, elem_t, node)
                    lt_code = self.compare_code(left, elem_t, ast.Lt(),
                                                right, elem_t, node)
                    code = (f"({tmp} = {obj_code}, "
                            f"({{ for ({i} = 0; {i} < {tmp}->len; {i}++) "
                            f"for ({j} = 0; {j} + 1 < {tmp}->len - {i}; {j}++) "
                            f"if (({reverse_code}) ? ({lt_code}) : ({gt})) "
                            f"{{ ListEntry _swap{tmp} = {tmp}->data[{j}]; "
                            f"{tmp}->data[{j}] = {tmp}->data[{j} + 1]; "
                            f"{tmp}->data[{j} + 1] = _swap{tmp}; }} }}))")
                    return code, "void"
                return (f"({tmp} = {obj_code}, "
                        f"py_list_sort_kind({tmp}, {kind}, {reverse_code}))"), "void"
            i, j = self.temp("i"), self.temp("j")
            self.extra_decl(f"long long {i};")
            self.extra_decl(f"long long {j};")
            left = self._elem_code(tmp, j, elem_t)
            right = self._elem_code(tmp, f"({j} + 1)", elem_t)
            lk, lkt = self.key_code(key_node, left, elem_t, scope, node)
            rk, rkt = self.key_code(key_node, right, elem_t, scope, node)
            cmp_code = self.compare_code(lk, lkt, ast.Gt(), rk, rkt, node)
            eq_code = self.compare_code(lk, lkt, ast.Eq(), rk, rkt, node)
            code = (f"({tmp} = {obj_code}, "
                    f"({{ for ({i} = 0; {i} < {tmp}->len; {i}++) "
                    f"for ({j} = 0; {j} + 1 < {tmp}->len - {i}; {j}++) "
                    f"if (({reverse_code}) ? !({cmp_code}) && !({eq_code}) : ({cmp_code})) "
                    f"{{ ListEntry _swap{tmp} = {tmp}->data[{j}]; "
                    f"{tmp}->data[{j}] = {tmp}->data[{j} + 1]; "
                    f"{tmp}->data[{j} + 1] = _swap{tmp}; }} }}))")
            return code, "void"
        if attr == "reverse":
            return f"py_list_reverse({obj_code})", "void"
        if attr == "clear":
            return f"(({obj_code})->len = 0)", "void"
        if attr == "copy":
            return f"py_list_copy({obj_code})", obj_t
        raise CompileError(f"unsupported list method .{attr}()", node)

    def _format_field_value(self, field, pos_args, kw_args, node):
        """Resolve a str.format field name to (code, type)."""
        import re as _re
        m = _re.match(r"^(\d+|[A-Za-z_]\w*)?", field)
        head = m.group(1)
        rest = field[m.end():]
        if head is None or head == "":
            raise CompileError("empty format field", node)
        if head.isdigit():
            idx = int(head)
            if idx >= len(pos_args):
                raise CompileError(
                    f"format index {idx} out of range", node)
            code, t = pos_args[idx]
        else:
            if head not in kw_args:
                raise CompileError(
                    f"format field {head!r} has no matching argument", node)
            code, t = kw_args[head]
        while rest:
            if rest.startswith("."):
                m2 = _re.match(r"^\.([A-Za-z_]\w*)", rest)
                if not m2:
                    raise CompileError(f"bad format field {field!r}", node)
                attr = m2.group(1)
                rest = rest[m2.end():]
                if not is_class(t):
                    raise CompileError(
                        f"format field attribute .{attr} on {t}", node)
                _, method = self.c.find_method(class_key(t), attr)
                if method is not None and method.is_property:
                    code = self.method_call_code(code, t, attr, None)
                    t = method.return_type
                else:
                    if attr not in self.c.all_fields(class_key(t)):
                        raise CompileError(
                            f"class has no field {attr!r}", node)
                    t = self.c.all_fields(class_key(t))[attr]
                    code = self.field_ref(code, attr, t)
            elif rest.startswith("["):
                close = rest.find("]")
                if close < 0:
                    raise CompileError(f"bad format field {field!r}", node)
                key = rest[1:close]
                rest = rest[close + 1:]
                if is_dict(t):
                    value_t = dict_value_type(t)
                    ks = dict_key_suffix(dict_key_type(t))
                    suffix = dict_suffix(value_t)
                    key_code = c_escape(key) if dict_key_type(t) == "str" \
                        else key
                    code = f"py_dict_get_{ks}{suffix}({code}, {key_code})"
                    if suffix == "p":
                        code = f"({c_type(value_t)}){code}"
                    t = value_t
                elif is_list(t) or is_tuple(t):
                    elem_t = list_elem_type(t) if is_list(t) else \
                        tuple_elem_types(t)[int(key)]
                    suffix = list_suffix(elem_t)
                    code = f"py_list_get_{suffix}({code}, {int(key)})"
                    if suffix == "p":
                        code = f"({c_type(elem_t)}){code}"
                    t = elem_t
                else:
                    raise CompileError(
                        f"format field index on {t}", node)
            else:
                raise CompileError(f"bad format field {field!r}", node)
        return code, t

    def gen_str_format(self, obj, attr, node, scope):
        if not (isinstance(obj, ast.Constant)
                and isinstance(obj.value, str)):
            raise CompileError(
                "str.format() needs a literal format string in pyaot",
                node)
        fmt = obj.value
        # evaluate arguments once into temps
        assigns = []
        pos_args = []
        for a in node.args:
            code, t = self.gen_expr(a, scope)
            tmp = self.temp("fmt")
            self.extra_decl(f"{c_type(t)} {tmp};")
            assigns.append(f"{tmp} = {code}")
            pos_args.append((tmp, t))
        kw_args = {}
        for kw in node.keywords:
            if kw.arg is None:
                raise CompileError(
                    "str.format(**dict) is not supported; use format_map",
                    node)
            code, t = self.gen_expr(kw.value, scope)
            tmp = self.temp("fmt")
            self.extra_decl(f"{c_type(t)} {tmp};")
            assigns.append(f"{tmp} = {code}")
            kw_args[kw.arg] = (tmp, t)
        if attr == "format_map":
            if len(pos_args) != 1 or kw_args:
                raise CompileError(
                    "format_map() takes one dict argument", node)
            dict_code, dict_t = pos_args[0]
            if not is_dict(dict_t):
                raise CompileError("format_map() argument must be a dict",
                                   node)
            value_t = dict_value_type(dict_t)
            ks = dict_key_suffix(dict_key_type(dict_t))
            suffix = dict_suffix(value_t)

            def lookup(name):
                code = (f"py_dict_get_{ks}{suffix}({dict_code}, "
                        f"{c_escape(name)})")
                if suffix == "p":
                    code = f"({c_type(value_t)}){code}"
                return code, value_t
            kw_args = _FormatMapArgs(lookup)
            pos_args = []
        # parse fields
        parts = []
        auto_index = 0
        saw_auto = saw_manual = False
        i = 0
        literal = ""
        while i < len(fmt):
            ch = fmt[i]
            if ch == "{":
                if fmt[i + 1:i + 2] == "{":
                    literal += "{"
                    i += 2
                    continue
                # find matching close, tracking nested spec fields
                depth = 1
                j = i + 1
                while j < len(fmt) and depth:
                    if fmt[j] == "{":
                        depth += 1
                    elif fmt[j] == "}":
                        depth -= 1
                    j += 1
                if depth:
                    raise CompileError(
                        "single '{' encountered in format string", node)
                field = fmt[i + 1:j - 1]
                i = j
                if literal:
                    parts.append(c_escape(literal))
                    literal = ""
                # split spec (first ':' at depth 0) and conversion
                spec = None
                depth = 0
                for k, cch in enumerate(field):
                    if cch == "{":
                        depth += 1
                    elif cch == "}":
                        depth -= 1
                    elif cch == ":" and depth == 0:
                        spec = field[k + 1:]
                        field = field[:k]
                        break
                conversion = None
                if "!" in field:
                    field, conversion = field.split("!", 1)
                    if conversion not in ("r", "s", "a"):
                        raise CompileError(
                            f"bad format conversion !{conversion}", node)
                if field == "" or field[0] in ".[":
                    saw_auto = True
                    field = str(auto_index) + field
                    auto_index += 1
                elif field[0].isdigit():
                    saw_manual = True
                if saw_auto and saw_manual:
                    raise CompileError(
                        "cannot switch from automatic to manual field "
                        "specification", node)
                code, t = self._format_field_value(field, pos_args,
                                                   kw_args, node)
                if conversion in ("r", "a"):
                    code, t = self.to_repr(code, t, node), "str"
                elif conversion == "s":
                    code, t = self.to_str(code, t, node), "str"
                if spec is None:
                    parts.append(self.to_str(code, t, node)
                                 if conversion is None else code)
                else:
                    # nested fields inside spec
                    spec_code = self._format_spec_code(
                        spec, pos_args, kw_args, node)
                    parts.append(self.format_value(code, t, spec_code,
                                                   node))
            elif ch == "}":
                if fmt[i + 1:i + 2] == "}":
                    literal += "}"
                    i += 2
                else:
                    raise CompileError(
                        "single '}' encountered in format string", node)
            else:
                literal += ch
                i += 1
        if literal:
            parts.append(c_escape(literal))
        result = 'py_strdup("")'
        for part in parts:
            result = f"py_str_concat({result}, {part})"
        if assigns:
            result = "(" + ", ".join(assigns + [result]) + ")"
        return result, "str"

    def _format_spec_code(self, spec, pos_args, kw_args, node):
        code = 'py_strdup("")'
        i = 0
        literal = ""
        while i < len(spec):
            if spec[i] == "{":
                close = spec.find("}", i)
                if close < 0:
                    raise CompileError("bad nested format spec", node)
                if literal:
                    code = f"py_str_concat({code}, {c_escape(literal)})"
                    literal = ""
                field = spec[i + 1:close]
                vc, vt = self._format_field_value(field, pos_args,
                                                  kw_args, node)
                code = (f"py_str_concat({code}, "
                        f"{self.to_str(vc, vt, node)})")
                i = close + 1
            else:
                literal += spec[i]
                i += 1
        if literal:
            code = f"py_str_concat({code}, {c_escape(literal)})"
        return code

    def percent_code(self, fmt_code, node, scope):
        right = node.right
        if isinstance(right, ast.Tuple):
            elts = right.elts
            values = [self.gen_expr(e, scope) for e in elts]
        elif isinstance(right, ast.Call) and isinstance(right.func, ast.Name) \
                and right.func.id == "tuple" and len(right.args) == 1:
            # msg % tuple(args): spread a homogeneous list (varargs)
            code, t = self.gen_expr(right.args[0], scope)
            if is_list(t):
                elem_t = list_elem_type(t)
                kind = {"int": "i", "bool": "i", "float": "f",
                        "str": "s", "unknown": "i"}.get(elem_t)
                if kind is None:
                    raise CompileError(
                        "% formatting with tuple(args) needs scalar "
                        "arguments", node)
                return (f"py_percent_format_list({fmt_code}, {code}, "
                        f"'{kind}')")
            values = [(code, t)]
        else:
            code, t = self.gen_expr(right, scope)
            if is_dict(t):
                value_t = dict_value_type(t)
                kind = {"int": "i", "bool": "i", "float": "f",
                        "str": "s"}.get(value_t)
                if kind is None:
                    raise CompileError(
                        "% formatting with a dict needs scalar values",
                        node)
                return (f"py_percent_dict({fmt_code}, {code}, "
                        f"'{kind}')")
            values = [(code, t)]
        # If the format string is a literal, find which arguments are
        # consumed by %r/%a so they can be rendered with repr.
        repr_args = set()
        if isinstance(node.left, ast.Constant) \
                and isinstance(node.left.value, str):
            fmt = node.left.value
            argi = 0
            i = 0
            while i < len(fmt):
                if fmt[i] != "%":
                    i += 1
                    continue
                i += 1
                if i < len(fmt) and fmt[i] == "%":
                    i += 1
                    continue
                if i < len(fmt) and fmt[i] == "(":
                    close = fmt.find(")", i)
                    i = close + 1 if close >= 0 else len(fmt)
                while i < len(fmt) and fmt[i] in "#0- +":
                    i += 1
                if i < len(fmt) and fmt[i] == "*":
                    argi += 1
                    i += 1
                while i < len(fmt) and fmt[i].isdigit():
                    i += 1
                if i < len(fmt) and fmt[i] == ".":
                    i += 1
                    if i < len(fmt) and fmt[i] == "*":
                        argi += 1
                        i += 1
                    while i < len(fmt) and fmt[i].isdigit():
                        i += 1
                while i < len(fmt) and fmt[i] in "hlL":
                    i += 1
                if i < len(fmt):
                    if fmt[i] in "ra":
                        repr_args.add(argi)
                    argi += 1
                    i += 1
        kinds = ""
        inits = []
        for vi, (code, t) in enumerate(values):
            if vi in repr_args and t not in ("int", "bool", "float"):
                kinds += "s"
                inits.append(f"{{.s = {self.to_repr(code, t, node)}}}")
                continue
            if t in ("int", "bool"):
                kinds += "i"
                inits.append(f"{{.i = (long long)({code})}}")
            elif t == "float":
                kinds += "f"
                inits.append(f"{{.f = (double)({code})}}")
            elif t == "str":
                kinds += "s"
                inits.append(f"{{.s = {code}}}")
            else:
                # %s/%r of other types: pass rendered string
                kinds += "s"
                inits.append(f"{{.s = {self.to_str(code, t, node)}}}")
        array = "(PyVal[]){" + ", ".join(inits) + "}" if inits else "NULL"
        return (f"py_percent_format({fmt_code}, {len(values)}, "
                f"{c_escape(kinds)}, {array})")

    def gen_str_method(self, obj_code, attr, node, scope, codes, types):
        if attr in ("upper", "lower", "title", "capitalize"):
            return f"py_str_{attr}({obj_code})", "str"
        if attr in ("strip", "lstrip", "rstrip"):
            chars = codes[0] if codes else "NULL"
            left = "1" if attr in ("strip", "lstrip") else "0"
            right = "1" if attr in ("strip", "rstrip") else "0"
            return f"py_str_strip({obj_code}, {chars}, {left}, {right})", "str"
        if attr in ("split", "rsplit"):
            sep_node = node.args[0] if node.args else None
            max_node = node.args[1] if len(node.args) > 1 else None
            for kw in node.keywords:
                if kw.arg == "sep":
                    sep_node = kw.value
                elif kw.arg == "maxsplit":
                    max_node = kw.value
            if sep_node is None or (isinstance(sep_node, ast.Constant)
                                    and sep_node.value is None):
                sep = "NULL"
            else:
                sep = self.gen_expr(sep_node, scope)[0]
            maxsplit = self.gen_expr(max_node, scope)[0] \
                if max_node is not None else "-1"
            reverse = "1" if attr == "rsplit" else "0"
            return (f"py_str_split_max({obj_code}, {sep}, {maxsplit}, "
                    f"{reverse})"), make_list("str")
        if attr in ("partition", "rpartition"):
            reverse = "1" if attr == "rpartition" else "0"
            return (f"py_str_partition({obj_code}, {codes[0]}, {reverse})",
                    make_tuple(["str", "str", "str"]))
        if attr == "splitlines":
            keep = "0"
            if codes:
                keep = self.truthy(codes[0], types[0])
            for kw in node.keywords:
                if kw.arg == "keepends":
                    kc, kt = self.gen_expr(kw.value, scope)
                    keep = self.truthy(kc, kt)
            return f"py_str_splitlines({obj_code}, {keep})", make_list("str")
        if attr in ("removeprefix", "removesuffix"):
            return f"py_str_{attr}({obj_code}, {codes[0]})", "str"
        if attr == "swapcase":
            return f"py_str_swapcase({obj_code})", "str"
        if attr == "casefold":
            return f"py_str_lower({obj_code})", "str"
        if attr == "join":
            return f"py_str_join({obj_code}, {codes[0]})", "str"
        if attr in ("startswith", "endswith"):
            if len(codes) == 1 and types[0] == "str":
                return f"py_str_{attr}({obj_code}, {codes[0]})", "bool"
            start = codes[1] if len(codes) > 1 else "0"
            end = codes[2] if len(codes) > 2 else "0"
            has_end = "1" if len(codes) > 2 else "0"
            is_prefix = "1" if attr == "startswith" else "0"
            if is_tuple(types[0]):
                tmp = self.temp("affix")
                self.extra_decl(f"List *{tmp};")
                checks = []
                for i in range(len(tuple_elem_types(types[0]))):
                    checks.append(
                        f"py_str_affix_range({obj_code}, "
                        f"py_list_get_s({tmp}, {i}), {start}, {end}, "
                        f"{has_end}, {is_prefix})")
                return (f"({tmp} = {codes[0]}, "
                        f"({' || '.join(checks) if checks else '0'}))"), "bool"
            return (f"py_str_affix_range({obj_code}, {codes[0]}, {start}, "
                    f"{end}, {has_end}, {is_prefix})"), "bool"
        if attr in ("isdigit", "isalpha", "isalnum", "isspace"):
            return f"py_str_{attr}({obj_code})", "bool"
        if attr == "islower":
            return (f"(strcmp({obj_code}, py_str_lower({obj_code})) == 0 && "
                    f"py_str_isalpha({obj_code}))"), "bool"
        if attr == "isupper":
            return (f"(strcmp({obj_code}, py_str_upper({obj_code})) == 0 && "
                    f"py_str_isalpha({obj_code}))"), "bool"
        if attr in ("find", "rfind", "index", "rindex"):
            start = codes[1] if len(codes) > 1 else "0"
            end = codes[2] if len(codes) > 2 else "0"
            has_end = "1" if len(codes) > 2 else "0"
            reverse = "1" if attr in ("rfind", "rindex") else "0"
            find_code = (f"py_str_find_range({obj_code}, {codes[0]}, "
                         f"{start}, {end}, {has_end}, {reverse})")
            if attr in ("index", "rindex"):
                tmp = self.temp("idx")
                self.extra_decl(f"long long {tmp};")
                return (f"({tmp} = {find_code}, "
                        f"{tmp} < 0 ? (py_die(\"ValueError: substring not found\"), -1) "
                        f": {tmp})"), "int"
            return find_code, "int"
        if attr == "count":
            start = codes[1] if len(codes) > 1 else "0"
            end = codes[2] if len(codes) > 2 else "0"
            has_end = "1" if len(codes) > 2 else "0"
            return (f"py_str_count_range({obj_code}, {codes[0]}, {start}, "
                    f"{end}, {has_end})"), "int"
        if attr == "replace":
            return f"py_str_replace({obj_code}, {codes[0]}, {codes[1]})", "str"
        if attr in ("ljust", "rjust", "center", "zfill"):
            mode = {"ljust": 0, "rjust": 1, "center": 2, "zfill": 1}[attr]
            fill = codes[1] if len(codes) == 2 else ('"0"' if attr == "zfill" else '" "')
            return f"py_str_pad({obj_code}, {codes[0]}, {fill}, {mode})", "str"
        if attr == "encode":
            enc = "utf-8"
            errors_code = '"strict"'
            enc_node = node.args[0] if node.args else None
            err_node = node.args[1] if len(node.args) > 1 else None
            for kw in node.keywords:
                if kw.arg == "encoding":
                    enc_node = kw.value
                elif kw.arg == "errors":
                    err_node = kw.value
            if enc_node is not None and isinstance(enc_node, ast.Constant):
                enc = enc_node.value.lower().replace("_", "-")
            if err_node is not None:
                errors_code = self.gen_expr(err_node, scope)[0]
            if enc in ("ascii", "us-ascii"):
                return (f"py_str_encode_ascii({obj_code}, "
                        f"{errors_code})"), "bytes"
            return f"py_str_encode_utf8({obj_code})", "bytes"
        raise CompileError(f"unsupported str method .{attr}()", node)

    def gen_bytes_method(self, obj_code, obj_t, attr, node, scope,
                         codes, types):
        mutable = 1 if obj_t == "bytearray" else 0

        def sub_code(i):
            # bytes-like or int argument -> PyBytes*
            if types[i] in ("int", "bool"):
                tmp = self.temp("byte")
                self.extra_decl(f"long long {tmp};")
                return (f"({{ {tmp} = {codes[i]}; "
                        f"if ({tmp} < 0 || {tmp} > 255) "
                        f"py_die(\"ValueError: byte must be in "
                        f"range(0, 256)\"); "
                        f"py_bytes_new((const unsigned char *)&{tmp}, "
                        f"1, 0); }})")
            return codes[i]

        def opt_int(i, default):
            return codes[i] if len(codes) > i else default

        if attr == "decode":
            enc = "utf-8"
            errors_code = '"strict"'
            enc_node = node.args[0] if node.args else None
            err_node = node.args[1] if len(node.args) > 1 else None
            for kw in node.keywords:
                if kw.arg == "encoding":
                    enc_node = kw.value
                elif kw.arg == "errors":
                    err_node = kw.value
            if enc_node is not None and isinstance(enc_node, ast.Constant):
                enc = enc_node.value.lower().replace("_", "-")
            if err_node is not None:
                errors_code = self.gen_expr(err_node, scope)[0]
            if enc in ("ascii", "us-ascii"):
                return (f"py_bytes_decode_ascii({obj_code}, "
                        f"{errors_code})"), "str"
            return (f"py_bytes_decode_utf8({obj_code}, {errors_code})"), \
                "str"
        if attr == "hex":
            if not codes:
                return f"py_bytes_hex({obj_code})", "str"
            sep_code = codes[0]
            if types[0] == "str":
                sep_code = f"py_bytes_from_cstr({codes[0]}, 0)"
            per = codes[1] if len(codes) > 1 else "1"
            return f"py_bytes_hex_sep({obj_code}, {sep_code}, {per})", \
                "str"
        if attr in ("upper", "lower", "swapcase", "capitalize", "title"):
            mode = {"upper": 0, "lower": 1, "swapcase": 2,
                    "capitalize": 3, "title": 4}[attr]
            return f"py_bytes_case({obj_code}, {mode}, {mutable})", obj_t
        if attr == "expandtabs":
            tabsize = codes[0] if codes else "8"
            return (f"py_bytes_expandtabs({obj_code}, {tabsize}, "
                    f"{mutable})"), obj_t
        if attr in ("isdigit", "isalpha", "isalnum", "isspace",
                    "islower", "isupper", "isascii", "istitle"):
            mode = {"isdigit": 0, "isalpha": 1, "isalnum": 2,
                    "isspace": 3, "islower": 4, "isupper": 5,
                    "isascii": 6, "istitle": 7}[attr]
            return f"py_bytes_is({obj_code}, {mode})", "bool"
        if attr in ("strip", "lstrip", "rstrip"):
            chars = codes[0] if codes and types[0] != "none" else "NULL"
            left = 0 if attr == "rstrip" else 1
            right = 0 if attr == "lstrip" else 1
            return (f"py_bytes_strip({obj_code}, {chars}, {left}, "
                    f"{right}, {mutable})"), obj_t
        if attr in ("split", "rsplit"):
            sep_code = "NULL"
            maxsplit = "-1"
            if codes:
                if types[0] != "none":
                    sep_code = codes[0]
                if len(codes) > 1:
                    maxsplit = codes[1]
            for kw in node.keywords:
                code, t = self.gen_expr(kw.value, scope)
                if kw.arg == "sep" and t != "none":
                    sep_code = code
                elif kw.arg == "maxsplit":
                    maxsplit = code
            fn = "py_bytes_split" if attr == "split" else "py_bytes_rsplit"
            return (f"{fn}({obj_code}, {sep_code}, {maxsplit}, "
                    f"{mutable})"), make_list(obj_t)
        if attr == "splitlines":
            keepends = "0"
            if codes:
                keepends = self.truthy(codes[0], types[0])
            for kw in node.keywords:
                if kw.arg == "keepends":
                    code, t = self.gen_expr(kw.value, scope)
                    keepends = self.truthy(code, t)
            return (f"py_bytes_splitlines({obj_code}, {keepends}, "
                    f"{mutable})"), make_list(obj_t)
        if attr == "join":
            if is_tuple(types[0]):
                # materialise tuple (already a List) directly
                return (f"py_bytes_join({obj_code}, {codes[0]}, "
                        f"{mutable})"), obj_t
            return (f"py_bytes_join({obj_code}, {codes[0]}, "
                    f"{mutable})"), obj_t
        if attr in ("find", "rfind", "index", "rindex", "count"):
            start = opt_int(1, "0")
            end = opt_int(2, f"({obj_code})->len")
            if attr == "count":
                return (f"py_bytes_count({obj_code}, {sub_code(0)}, "
                        f"{start}, {end})"), "int"
            fn = "py_bytes_find_from" if attr in ("find", "index") \
                else "py_bytes_rfind_from"
            code = f"{fn}({obj_code}, {sub_code(0)}, {start}, {end})"
            if attr in ("index", "rindex"):
                tmp = self.temp("idx")
                self.extra_decl(f"long long {tmp};")
                code = (f"({tmp} = {code}, {tmp} < 0 ? "
                        f"(py_die(\"ValueError: subsection not found\"), "
                        f"-1) : {tmp})")
            return code, "int"
        if attr in ("startswith", "endswith"):
            start = opt_int(1, "0")
            end = opt_int(2, f"({obj_code})->len")
            fn = "py_bytes_startswith" if attr == "startswith" \
                else "py_bytes_endswith"
            if is_tuple(types[0]):
                tmp = self.temp("tuple")
                self.extra_decl(f"List *{tmp};")
                checks = []
                for i, elem_t in enumerate(tuple_elem_types(types[0])):
                    elem = f"(PyBytes *)py_list_get_p({tmp}, {i})"
                    checks.append(f"{fn}({obj_code}, {elem}, "
                                  f"{start}, {end})")
                joined = " || ".join(checks) or "0"
                return f"({tmp} = {codes[0]}, ({joined}))", "bool"
            return f"{fn}({obj_code}, {codes[0]}, {start}, {end})", "bool"
        if attr == "replace":
            count = codes[2] if len(codes) > 2 else "-1"
            return (f"py_bytes_replace({obj_code}, {codes[0]}, "
                    f"{codes[1]}, {count}, {mutable})"), obj_t
        if attr in ("center", "ljust", "rjust", "zfill"):
            mode = {"ljust": 0, "rjust": 1, "center": 2, "zfill": 3}[attr]
            if attr == "zfill":
                fill = "'0'"
            elif len(codes) > 1:
                fill = f"({codes[1]})->data[0]"
            else:
                fill = "' '"
            return (f"py_bytes_pad({obj_code}, {codes[0]}, {fill}, "
                    f"{mode}, {mutable})"), obj_t
        if attr in ("removeprefix", "removesuffix"):
            fn = "py_bytes_removeprefix" if attr == "removeprefix" \
                else "py_bytes_removesuffix"
            return f"{fn}({obj_code}, {codes[0]}, {mutable})", obj_t
        if attr in ("partition", "rpartition"):
            from_right = 1 if attr == "rpartition" else 0
            return (f"py_bytes_partition({obj_code}, {codes[0]}, "
                    f"{from_right}, {mutable})"), \
                make_tuple([obj_t, obj_t, obj_t])
        if attr == "append":
            return f"py_bytes_append_byte({obj_code}, {codes[0]})", "void"
        if attr == "insert":
            return (f"py_bytes_insert({obj_code}, {codes[0]}, "
                    f"{codes[1]})"), "void"
        if attr == "extend":
            if is_list(types[0]):
                value = f"py_bytes_from_list({codes[0]}, 0)"
            else:
                value = codes[0]
            return f"py_bytes_extend_inplace({obj_code}, {value})", "void"
        if attr == "remove":
            tmp, idx = self.temp("ba"), self.temp("idx")
            self.extra_decl(f"PyBytes *{tmp};")
            self.extra_decl(f"long long {idx};")
            return (f"({tmp} = {obj_code}, "
                    f"{idx} = py_bytes_find_from({tmp}, "
                    f"py_bytes_new((const unsigned char *)&({codes[0]}), "
                    f"1, 0), 0, {tmp}->len), "
                    f"{idx} < 0 ? (py_die(\"ValueError: bytearray.remove"
                    f"(x): x not in bytearray\"), (void)0) : "
                    f"(void)py_bytes_pop({tmp}, {idx}))"), "void"
        if attr == "clear":
            return f"(({obj_code})->len = 0)", "void"
        if attr == "reverse":
            tmp, i, j = self.temp("ba"), self.temp("i"), self.temp("j")
            return (f"({{ PyBytes *{tmp} = {obj_code}; "
                    f"for (long long {i} = 0, {j} = {tmp}->len - 1; "
                    f"{i} < {j}; {i}++, {j}--) {{ "
                    f"unsigned char _swap{tmp} = {tmp}->data[{i}]; "
                    f"{tmp}->data[{i}] = {tmp}->data[{j}]; "
                    f"{tmp}->data[{j}] = _swap{tmp}; }} }})"), "void"
        if attr == "copy":
            return f"py_bytes_copy({obj_code}, 1)", "bytearray"
        if attr == "pop":
            idx = codes[0] if codes else "-1"
            return f"py_bytes_pop({obj_code}, {idx})", "int"
        raise CompileError(f"unsupported {obj_t} method .{attr}()", node)

    def gen_set_method(self, obj_code, obj_t, attr, node, scope, codes, types):
        elem_t = set_elem_type(obj_t)
        kind = dict_kind(elem_t)
        if attr in ("add", "remove", "discard"):
            args = self._kind_args(codes[0], types[0], elem_t)
            if attr == "add":
                return f"py_list_add_unique({obj_code}, {kind}, {args})", "void"
            tmp = self.temp("set")
            self.extra_decl(f"List *{tmp};")
            if attr == "discard":
                return (f"({tmp} = {obj_code}, "
                        f"py_list_contains_kind({tmp}, {kind}, {args}) ? "
                        f"py_list_remove_at({tmp}, "
                        f"py_list_index_kind({tmp}, {kind}, {args})) : (void)0)"), "void"
            return (f"({tmp} = {obj_code}, "
                    f"py_list_remove_at({tmp}, "
                    f"py_list_index_kind({tmp}, {kind}, {args})))"), "void"
        if attr in ("union", "intersection", "difference", "symmetric_difference"):
            if attr == "symmetric_difference":
                return (f"py_set_union(py_set_difference({obj_code}, {codes[0]}, {kind}), "
                        f"py_set_difference({codes[0]}, {obj_code}, {kind}), {kind})"), obj_t
            fn = {"union": "py_set_union", "intersection": "py_set_intersection",
                  "difference": "py_set_difference"}[attr]
            return f"{fn}({obj_code}, {codes[0]}, {kind})", obj_t
        if attr in ("issubset", "issuperset", "isdisjoint"):
            if attr == "issubset":
                return (f"(py_set_difference({obj_code}, {codes[0]}, {kind})->len == 0)"), "bool"
            if attr == "issuperset":
                return (f"(py_set_difference({codes[0]}, {obj_code}, {kind})->len == 0)"), "bool"
            return (f"(py_set_intersection({obj_code}, {codes[0]}, {kind})->len == 0)"), "bool"
        if attr == "update":
            tmp, idx = self.temp("set"), self.temp("i")
            code = ("({ " + f"List *{tmp} = {obj_code}; List *_o{tmp} = {codes[0]}; "
                    f"for (long long {idx} = 0; {idx} < _o{tmp}->len; {idx}++) "
                    f"py_list_add_unique({tmp}, {kind}, _o{tmp}->data[{idx}].i, "
                    f"_o{tmp}->data[{idx}].f, _o{tmp}->data[{idx}].s, "
                    f"_o{tmp}->data[{idx}].p); }})")
            return code, "void"
        if attr == "clear":
            return f"(({obj_code})->len = 0)", "void"
        if attr == "copy":
            return f"py_list_copy({obj_code})", obj_t
        raise CompileError(f"unsupported set method .{attr}()", node)

    def gen_dict_method(self, obj_code, obj_t, attr, codes, types, node):
        value_t = dict_value_type(obj_t)
        key_t = dict_key_type(obj_t)
        suffix = dict_suffix(value_t)
        ks = dict_key_suffix(key_t)

        def wrap(code):
            return f"({c_type(value_t)}){code}" if suffix == "p" else code

        def store(code, t):
            value = self.cast(code, t, value_t)
            return f"(void *)({value})" if suffix == "p" else value

        if attr == "get":
            if len(codes) == 1:
                default = "(void *)0" if suffix == "p" else c_zero(value_t)
            else:
                default = store(codes[1], types[1])
            return wrap(f"py_dict_getdef_{ks}{suffix}({obj_code}, "
                        f"{key_arg(codes[0], key_t)}, {default})"), value_t
        if attr == "copy":
            return f"py_dict_copy({obj_code})", obj_t
        if attr == "update":
            return f"py_dict_update({obj_code}, {codes[0]})", "void"
        if attr == "clear":
            return f"py_dict_clear({obj_code})", "void"
        if attr in ("keys", "values", "items"):
            tmp_d, tmp_l, idx = (self.temp("dict"), self.temp("list"),
                                 self.temp("i"))
            self.extra_decl(f"Dict *{tmp_d};")
            self.extra_decl(f"List *{tmp_l};")
            self.extra_decl(f"long long {idx};")
            key_field = dict_key_field(key_t)
            key_code = f"{tmp_d}->data[{idx}].{key_field}"
            if is_class(key_t):
                key_code = f"({c_type(key_t)}){key_code}"
            value_code = f"{tmp_d}->data[{idx}].{suffix}"
            if attr == "keys":
                body = (f"py_list_append_{list_suffix(key_t)}"
                        f"({tmp_l}, {key_code});")
                result_t = make_list(key_t)
            elif attr == "values":
                body = f"py_list_append_{suffix}({tmp_l}, {value_code});"
                result_t = make_list(value_t)
            else:
                tmp_t = self.temp("tuple")
                self.extra_decl(f"List *{tmp_t};")
                body = (f"{{ {tmp_t} = py_list_new(); "
                        f"py_list_append_{list_suffix(key_t)}"
                        f"({tmp_t}, {key_code}); "
                        f"py_list_append_{suffix}({tmp_t}, {value_code}); "
                        f"py_list_append_p({tmp_l}, (void *){tmp_t}); }}")
                result_t = make_list(make_tuple([key_t, value_t]))
            code = (f"({{ {tmp_d} = {obj_code}; {tmp_l} = py_list_new(); "
                    f"for ({idx} = 0; {idx} < {tmp_d}->len; {idx}++) "
                    f"{body} {tmp_l}; }})")
            return code, result_t
        if attr in ("pop", "setdefault"):
            tmp_d, tmp_k, tmp_r = (self.temp("dict"), self.temp("key"),
                                   self.temp("res"))
            self.extra_decl(f"Dict *{tmp_d};")
            self.extra_decl(f"{c_type(key_t)} {tmp_k};")
            if attr == "pop":
                self.extra_decl(f"{c_type(value_t)} {tmp_r};")
                if len(codes) == 1:
                    # No default: missing key raises KeyError via get.
                    code = (f"({tmp_d} = {obj_code}, {tmp_k} = {codes[0]}, "
                            f"{tmp_r} = {wrap(f'py_dict_get_{ks}{suffix}({tmp_d}, {key_arg(tmp_k, key_t)})')}, "
                            f"py_dict_del_{ks}({tmp_d}, {key_arg(tmp_k, key_t)}), {tmp_r})")
                    return code, value_t
            default = self.cast(codes[1], types[1], value_t)
            if attr == "pop":
                code = (f"({tmp_d} = {obj_code}, {tmp_k} = {codes[0]}, "
                        f"py_dict_contains_{ks}({tmp_d}, {key_arg(tmp_k, key_t)}) "
                        f"? ({tmp_r} = {wrap(f'py_dict_get_{ks}{suffix}({tmp_d}, {key_arg(tmp_k, key_t)})')}, "
                        f"py_dict_del_{ks}({tmp_d}, {key_arg(tmp_k, key_t)}), {tmp_r}) "
                        f": {default})")
            else:
                stored = f"(void *)({default})" if suffix == "p" else default
                code = (f"({tmp_d} = {obj_code}, {tmp_k} = {codes[0]}, "
                        f"py_dict_contains_{ks}({tmp_d}, {key_arg(tmp_k, key_t)}) "
                        f"? {wrap(f'py_dict_get_{ks}{suffix}({tmp_d}, {key_arg(tmp_k, key_t)})')} "
                        f": (py_dict_set_{ks}{suffix}({tmp_d}, {key_arg(tmp_k, key_t)}, "
                        f"{stored}), "
                        f"{wrap(f'py_dict_get_{ks}{suffix}({tmp_d}, {key_arg(tmp_k, key_t)})')}))")
            return code, value_t
        raise CompileError(f"unsupported dict method .{attr}()", node)


def compile_source(source: str, filename: str = "<input>") -> str:
    """Compile Python-subset source to C11 source code."""
    compiler = Compiler(source, filename)
    compiler.collect()
    compiler.infer()
    return CodeGenerator(compiler).generate()


def find_c_compiler(explicit=None):
    if explicit:
        if shutil.which(explicit) or os.path.isfile(explicit):
            return explicit
        raise CompileError(f"C compiler not found: {explicit}")
    for candidate in ("cc", "gcc", "clang"):
        path = shutil.which(candidate)
        if path:
            return path
    raise CompileError("no C compiler found (looked for cc, gcc, clang)")


def compile_file(input_path, output_path, emit_c=None, cc=None, opt="-O2"):
    """Compile a .py file to a native executable. Returns the C source path
    if emit_c was given, else None."""
    with open(input_path, "r", encoding="utf-8") as f:
        source = f.read()
    c_source = compile_source(source, filename=input_path)
    c_compiler = find_c_compiler(cc)
    if emit_c:
        c_path = emit_c
        with open(c_path, "w", encoding="utf-8") as f:
            f.write(c_source)
        cleanup = False
    else:
        fd, c_path = tempfile.mkstemp(suffix=".c", prefix="pyaot-")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(c_source)
        cleanup = True
    try:
        cmd = [c_compiler, "-std=c11", opt, "-Wall", "-Wextra",
               "-o", output_path, c_path, "-lm"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise CompileError(
                "C compiler failed:\n" + (result.stderr or result.stdout))
        if result.stderr.strip():
            # Warnings are shown but do not fail the build.
            print(result.stderr, end="")
    finally:
        if cleanup:
            os.unlink(c_path)
    return c_path if emit_c else None
