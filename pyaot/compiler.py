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
C_ZERO = {"int": "0", "float": "0.0", "bool": "0", "str": '""'}
ANNOTATIONS = {"int": "int", "float": "float", "bool": "bool", "str": "str", "list": "list:unknown", "dict": "dict:str:unknown", "set": "set:unknown", "tuple": "tuple:", "None": "none"}
BUILTINS = {"print", "len", "int", "float", "str", "bool", "abs", "min",
            "max", "range", "round", "isinstance", "dict", "list", "repr",
            "set", "frozenset", "tuple", "sum", "any", "all", "sorted",
            "reversed", "enumerate", "zip", "map", "filter", "chr", "ord",
            "hex", "oct", "bin", "open", "input", "type"}
DICT_VALUES = {"int", "float", "bool", "str", "unknown"}
EXCEPTIONS = {"Exception", "BaseException", "ValueError", "TypeError",
              "KeyError", "IndexError", "ZeroDivisionError", "RuntimeError",
              "AssertionError", "AttributeError", "NameError", "ImportError",
              "ModuleNotFoundError", "FileNotFoundError", "OSError", "IOError",
              "ArithmeticError", "LookupError", "StopIteration",
              "NotImplementedError", "OverflowError", "PermissionError",
              "TimeoutError", "ConnectionError", "EOFError", "MemoryError",
              "RecursionError", "SyntaxError", "IndentationError"}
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


def is_dict(t):
    return isinstance(t, str) and t.startswith("dict:")


def dict_value_type(t):
    return t.split(":")[2] if is_dict(t) else "unknown"


def make_dict(value_type):
    return f"dict:str:{value_type}"


def is_set(t):
    return isinstance(t, str) and t.startswith("set:")


def make_set(elem_type):
    return f"set:{elem_type}"


def set_elem_type(t):
    return t[len("set:"):] if is_set(t) else "unknown"


def is_tuple(t):
    return isinstance(t, str) and t.startswith("tuple:")


def make_tuple(elem_types):
    return "tuple:" + ",".join(elem_types)


def tuple_elem_types(t):
    body = t[len("tuple:"):] if is_tuple(t) else ""
    return body.split(",") if body else []


def is_list(t):
    return isinstance(t, str) and t.startswith("list:")


def list_elem_type(t):
    return t[len("list:"):] if is_list(t) else "unknown"


def make_list(elem_type):
    return f"list:{elem_type}"


def is_class(t):
    return isinstance(t, str) and t.startswith("class:")


def class_key(t):
    return t[len("class:"):]


def c_type(t):
    if t == "file":
        return "FILE *"
    if t == "none":
        return "void *"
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
    if is_dict(t) or is_class(t) or is_list(t) or is_set(t) or is_tuple(t) or t == "file":
        return "NULL"
    return C_ZERO[t]


def dict_kind(value_type):
    return {"int": 0, "float": 1, "str": 2, "bool": 3}.get(value_type, 0)


def list_suffix(elem_type):
    return {"float": "f", "str": "s"}.get(elem_type, "i" if elem_type in ("int", "bool", "unknown") else "p")


def list_field(elem_type):
    return {"float": "f", "str": "s"}.get(elem_type, "i" if elem_type in ("int", "bool", "unknown") else "p")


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
        merged = promote(dict_value_type(a), dict_value_type(b))
        return make_dict(merged) if merged is not None else None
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
    is_async: bool = False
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
    base_key: str | None = None
    fields: dict = field(default_factory=dict)       # own instance fields
    class_vars: dict = field(default_factory=dict)   # name -> type
    methods: dict = field(default_factory=dict)      # name -> Function
    tid: int = 0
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
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <setjmp.h>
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
static const char *py_exc_msg = "";
static PYAOT_UNUSED void py_die(const char *msg) {
    py_exc_msg = msg;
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
        return py_exc_matches("FileNotFoundError") || py_exc_matches("OSError");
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
    while (b > 0) { if (b & 1) r *= a; a *= a; b >>= 1; }
    return r;
}
static PYAOT_UNUSED char *py_strdup(const char *s) {
    size_t n = strlen(s) + 1;
    char *p = (char *)malloc(n);
    if (!p) py_die("MemoryError");
    memcpy(p, s, n);
    return p;
}
static PYAOT_UNUSED char *py_str_concat(const char *a, const char *b) {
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
    for (long long i = 0; i < l->len; i++) if (strcmp(l->data[i].s, v) == 0) return 1;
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
static PYAOT_UNUSED int py_entry_eq_kind(ListEntry *a, int kind, long long i,
                                         double f, const char *s, void *p) {
    if (kind == 0) return a->i == i;
    if (kind == 1) return a->f == f;
    if (kind == 2) return strcmp(a->s, s) == 0;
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
/* ---- dict[str, V]: insertion-ordered, linear search ---- */
typedef struct {
    char *key;
    long long i;
    double f;
    char *s;
} DictEntry;
typedef struct {
    DictEntry *data;
    long long len;
    long long cap;
} Dict;
static PYAOT_UNUSED char *py_str_repr(const char *s) {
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
static PYAOT_UNUSED Dict *py_dict_new(void) {
    Dict *d = (Dict *)malloc(sizeof(Dict));
    if (!d) py_die("MemoryError");
    d->data = NULL; d->len = 0; d->cap = 0;
    return d;
}
static PYAOT_UNUSED long long py_dict_find(Dict *d, const char *key) {
    for (long long i = 0; i < d->len; i++)
        if (strcmp(d->data[i].key, key) == 0) return i;
    return -1;
}
static PYAOT_UNUSED int py_dict_contains(Dict *d, const char *key) {
    return py_dict_find(d, key) >= 0;
}
static PYAOT_UNUSED DictEntry *py_dict_slot(Dict *d, const char *key) {
    long long i = py_dict_find(d, key);
    if (i >= 0) return &d->data[i];
    if (d->len == d->cap) {
        d->cap = d->cap ? d->cap * 2 : 8;
        d->data = (DictEntry *)realloc(d->data, sizeof(DictEntry) * (size_t)d->cap);
        if (!d->data) py_die("MemoryError");
    }
    DictEntry *e = &d->data[d->len++];
    e->key = py_strdup(key); e->i = 0; e->f = 0.0; e->s = (char *)"";
    return e;
}
static PYAOT_UNUSED void py_dict_set_i(Dict *d, const char *k, long long v) { py_dict_slot(d, k)->i = v; }
static PYAOT_UNUSED void py_dict_set_f(Dict *d, const char *k, double v) { py_dict_slot(d, k)->f = v; }
static PYAOT_UNUSED void py_dict_set_s(Dict *d, const char *k, char *v) { py_dict_slot(d, k)->s = v; }
static PYAOT_UNUSED void py_dict_key_error(const char *key) {
    char *r = py_str_repr(key);
    size_t n = strlen(r) + 16;
    char *msg = (char *)malloc(n);
    if (!msg) py_die("MemoryError");
    snprintf(msg, n, "KeyError: %s", r);
    py_die(msg);
}
static PYAOT_UNUSED long long py_dict_get_i(Dict *d, const char *k) {
    long long i = py_dict_find(d, k);
    if (i < 0) py_dict_key_error(k);
    return d->data[i].i;
}
static PYAOT_UNUSED double py_dict_get_f(Dict *d, const char *k) {
    long long i = py_dict_find(d, k);
    if (i < 0) py_dict_key_error(k);
    return d->data[i].f;
}
static PYAOT_UNUSED char *py_dict_get_s(Dict *d, const char *k) {
    long long i = py_dict_find(d, k);
    if (i < 0) py_dict_key_error(k);
    return d->data[i].s;
}
static PYAOT_UNUSED long long py_dict_getdef_i(Dict *d, const char *k, long long def) {
    long long i = py_dict_find(d, k);
    return i < 0 ? def : d->data[i].i;
}
static PYAOT_UNUSED double py_dict_getdef_f(Dict *d, const char *k, double def) {
    long long i = py_dict_find(d, k);
    return i < 0 ? def : d->data[i].f;
}
static PYAOT_UNUSED char *py_dict_getdef_s(Dict *d, const char *k, char *def) {
    long long i = py_dict_find(d, k);
    return i < 0 ? def : d->data[i].s;
}
static PYAOT_UNUSED void py_dict_del(Dict *d, const char *k) {
    long long i = py_dict_find(d, k);
    if (i < 0) py_dict_key_error(k);
    for (long long j = i + 1; j < d->len; j++) d->data[j - 1] = d->data[j];
    d->len--;
}
static PYAOT_UNUSED void py_dict_clear(Dict *d) { d->len = 0; }
static PYAOT_UNUSED void py_dict_update(Dict *d, Dict *other) {
    for (long long i = 0; i < other->len; i++) {
        DictEntry *e = py_dict_slot(d, other->data[i].key);
        e->i = other->data[i].i; e->f = other->data[i].f; e->s = other->data[i].s;
    }
}
static PYAOT_UNUSED Dict *py_dict_copy(Dict *d) {
    Dict *r = py_dict_new();
    py_dict_update(r, d);
    return r;
}
static PYAOT_UNUSED int py_dict_eq(Dict *a, Dict *b, int kind) {
    if (a->len != b->len) return 0;
    for (long long i = 0; i < a->len; i++) {
        long long j = py_dict_find(b, a->data[i].key);
        if (j < 0) return 0;
        if (kind == 1) { if (a->data[i].f != b->data[j].f) return 0; }
        else if (kind == 2) { if (strcmp(a->data[i].s, b->data[j].s) != 0) return 0; }
        else if (a->data[i].i != b->data[j].i) return 0;
    }
    return 1;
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
            char *kr = py_str_repr(d->data[i].key);
            char *vr;
            if (kind == 1) vr = py_float_to_str(d->data[i].f);
            else if (kind == 2) vr = py_str_repr(d->data[i].s);
            else if (kind == 3) vr = py_strdup(d->data[i].i ? "True" : "False");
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
    if (n < 0 || n > 127) py_die("ValueError: chr() arg not in range(128) in pyaot");
    char *s = (char *)malloc(2);
    if (!s) py_die("MemoryError");
    s[0] = (char)n; s[1] = '\0';
    return s;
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


def annotation_type(node, owner, compiler=None, module=None):
    """Resolve a type annotation to a pyaot type, or None if absent."""
    if node is None:
        return None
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
                vt = annotation_type(node.slice.elts[1], owner, compiler, module)
                return make_dict(vt if vt in DICT_VALUES else "unknown")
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
            if kt != "str" or vt not in DICT_VALUES:
                raise CompileError(
                    "only dict[str, int|float|bool|str] is supported", node)
            return make_dict(vt)
    if isinstance(node, ast.Attribute) and compiler is not None and module is not None:
        # helper.ClassName annotation
        if isinstance(node.value, ast.Name) and node.value.id in module.imports:
            mod_name = module.imports[node.value.id]
            if mod_name != "math":
                key = f"{compiler.modules[mod_name].prefix}.{node.attr}"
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


class Compiler:
    """A whole program: the entry module plus imported local modules."""

    def __init__(self, source, filename="<input>"):
        self.filename = filename
        self.modules = {}        # module name -> Module ("__main__" = entry)
        self.module_order = []   # Module objects, dependencies first
        self.classes = {}        # class key -> ClassInfo
        self.changed = False
        self._loading = []       # module names on the import stack
        self._next_tid = 1
        entry_dir = os.path.dirname(os.path.abspath(filename)) \
            if filename != "<input>" else None
        self.entry_dir = entry_dir
        self.entry = self._load_module("__main__", source, filename)

    # ---------- module loading / imports ----------
    def _parse(self, source, filename):
        try:
            return ast.parse(source, filename=filename)
        except SyntaxError as e:
            raise CompileError(f"syntax error: {e.msg} (line {e.lineno})") from e

    def _load_module(self, name, source, path):
        if name in self._loading:
            cycle = " -> ".join(self._loading + [name])
            raise CompileError(f"circular import detected: {cycle}")
        if name in self.modules:
            return self.modules[name]
        module = Module(name=name, path=path, tree=self._parse(source, path or name))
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
            self._collect_imports(module)
            self._collect_classes(module)
            self._collect_functions(module)
            self._collect_module_vars(module)
        finally:
            self._loading.pop()
        self.module_order.append(module)
        return module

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
        """Load a local module (sibling or package) or a shim; return name."""
        if mod_name in ("math", "typing", "__future__", "asyncio", "dataclasses"):
            return mod_name
        if mod_name in self.modules:
            if mod_name in self._loading:
                cycle = " -> ".join(self._loading + [mod_name])
                raise CompileError(f"circular import detected: {cycle}", node)
            return mod_name
        candidate = self._find_module_file(mod_name, importer)
        if candidate and self.filename != "<input>" and \
                os.path.abspath(candidate) == os.path.abspath(self.filename):
            raise CompileError(
                f"circular import detected: {mod_name} is the entry module", node)
        if not candidate:
            raise CompileError(
                f"cannot import {mod_name!r}: no local module file found "
                "(only local modules/packages and the math/typing/asyncio/"
                "dataclasses shims are supported; external packages cannot "
                "be compiled by pyaot)", node)
        with open(candidate, "r", encoding="utf-8") as f:
            source = f.read()
        self._load_module(mod_name, source, candidate)
        return mod_name

    def _collect_imports(self, module):
        for stmt in module.tree.body:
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
                    if bind in module.imports or bind in module.from_imports:
                        if module.imports.get(bind) == target:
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
                for alias in stmt.names:
                    if alias.name == "*":
                        raise CompileError("star imports are not supported", stmt)
                    bind = alias.asname or alias.name
                    if bind in module.imports or bind in module.from_imports:
                        raise CompileError(f"duplicate import name {bind!r}", stmt)
                    if target in ("typing", "__future__", "asyncio", "dataclasses"):
                        pass  # shim: names are annotations/no-ops
                    elif target == "math":
                        if alias.name not in MATH_FUNCS and alias.name not in MATH_CONSTS:
                            raise CompileError(
                                f"math.{alias.name} is not in the pyaot math shim "
                                f"(supported: {', '.join(sorted(MATH_FUNCS))} and "
                                f"{', '.join(sorted(MATH_CONSTS))})", stmt)
                    elif alias.name in self.modules[target].from_imports:
                        # re-exported name: from pkg import name where
                        # pkg/__init__ did from .mod import name
                        module.from_imports[bind] = \
                            self.modules[target].from_imports[alias.name]
                        continue
                    elif alias.name in self.modules[target].imports:
                        module.imports[bind] = \
                            self.modules[target].imports[alias.name]
                        continue
                    else:
                        dep = self.modules[target]
                        if alias.name not in dep.functions \
                                and alias.name not in dep.classes \
                                and alias.name not in dep.module_vars:
                            # maybe a submodule: from pkg import sub
                            sub_name = f"{target}.{alias.name}"
                            if self._find_module_file(sub_name, module):
                                self._import_module(sub_name, stmt, module)
                                module.imports[bind] = sub_name
                                continue
                            raise CompileError(
                                f"cannot import {alias.name!r} from {target!r}: "
                                "no such function, class, or variable", stmt)
                    module.from_imports[bind] = (target, alias.name)
        # Imports nested in functions/classes are not supported.
        for stmt in module.tree.body:
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                for sub in ast.walk(stmt):
                    if isinstance(sub, (ast.Import, ast.ImportFrom)):
                        raise CompileError(
                            "imports are only supported at module top level", sub)

    # ---------- classes ----------
    def resolve_class_name(self, module, name):
        """Class key for a bare name in module, or None."""
        if name in module.classes:
            return f"{module.prefix}.{name}"
        if name in module.from_imports:
            target, orig = module.from_imports[name]
            if target in self.modules and orig in self.modules[target].classes:
                return f"{self.modules[target].prefix}.{orig}"
        return None

    def _collect_classes(self, module):
        # First pass: shells, so bases/annotations can reference any class.
        for stmt in module.tree.body:
            if not isinstance(stmt, ast.ClassDef):
                continue
            if stmt.name in BUILTINS:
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
            if len(stmt.bases) > 1:
                raise CompileError("multiple inheritance is not supported", stmt)
            key = f"{module.prefix}.{stmt.name}"
            info = ClassInfo(key=key, module=module, name=stmt.name, node=stmt)
            info.is_dataclass = is_dataclass
            info.tid = self._next_tid
            self._next_tid += 1
            module.classes[stmt.name] = info
            self.classes[key] = info
        # Second pass: bases, class variables, methods.
        for info in list(module.classes.values()):
            stmt = info.node
            if stmt.bases:
                base = stmt.bases[0]
                base_key = None
                if isinstance(base, ast.Name):
                    base_key = self.resolve_class_name(module, base.id)
                elif isinstance(base, ast.Attribute) and isinstance(base.value, ast.Name) \
                        and base.value.id in module.imports:
                    mod_name = module.imports[base.value.id]
                    if mod_name != "math" and base.attr in self.modules[mod_name].classes:
                        base_key = f"{self.modules[mod_name].prefix}.{base.attr}"
                if base_key is None:
                    raise CompileError(
                        "base class must be a class defined in this program "
                        "(single inheritance only)", base)
                info.base_key = base_key
            # Inheritance cycle check.
            seen, cur = set(), info
            while cur is not None:
                if cur.key in seen:
                    raise CompileError(f"inheritance cycle involving {info.name!r}", stmt)
                seen.add(cur.key)
                cur = self.classes.get(cur.base_key) if cur.base_key else None
            for item in stmt.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    if item.name in info.methods:
                        raise CompileError(
                            f"duplicate method {item.name!r} in class {info.name!r}", item)
                    info.methods[item.name] = self._make_function(
                        item, module, owner_class=info.key)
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
        """[class, base, grandbase, ...] ClassInfo list."""
        out, cur = [], self.classes.get(key)
        while cur is not None:
            out.append(cur)
            cur = self.classes.get(cur.base_key) if cur.base_key else None
        return out

    def is_subclass(self, sub_key, super_key):
        return any(info.key == super_key for info in self.class_hierarchy(sub_key))

    def find_method(self, key, name):
        """(defining ClassInfo, Function) or (None, None)."""
        for info in self.class_hierarchy(key):
            if name in info.methods:
                return info, info.methods[name]
        return None, None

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

    def find_class_var(self, key, name):
        for info in self.class_hierarchy(key):
            if name in info.class_vars:
                return info
        return None

    def promote_type(self, a, b):
        if is_list(a) and is_list(b):
            merged = self.promote_type(list_elem_type(a), list_elem_type(b))
            return make_list(merged) if merged is not None else None
        if is_dict(a) and is_dict(b):
            merged = self.promote_type(dict_value_type(a), dict_value_type(b))
            return make_dict(merged) if merged is not None else None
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
        if owner_class is None and node.name in BUILTINS:
            raise CompileError(f"redefining builtin {node.name!r} is not supported", node)
        is_static = is_property = False
        for dec in node.decorator_list:
            dec_name = dec.id if isinstance(dec, ast.Name) else \
                dec.attr if isinstance(dec, ast.Attribute) else None
            if dec_name == "staticmethod" and owner_class is not None:
                is_static = True
            elif dec_name == "property" and owner_class is not None:
                is_property = True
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
                    "@property, and @lru_cache/@cache (ignored)", dec)
        args = node.args
        fn = Function(name=node.name, node=node, module=module,
                      owner_class=owner_class)
        fn.is_static = is_static
        fn.is_property = is_property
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
            fn.param_types[fn.params[0]] = "class:" + owner_class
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
                    fn.param_types[a.arg] = ann if is_dict(ann) else make_dict("unknown")
                else:
                    fn.param_types[a.arg] = ann
            fn.param_types.setdefault(a.arg, "unknown")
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
                    fn.locals.setdefault(sub.name, "str")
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
                module.module_vars.setdefault(node.name, "str")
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
            if name in scope.function.params:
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
            dep = self.modules[target]
            if orig in dep.module_vars:
                return dep.module_vars[orig]
        return "unknown"

    def infer(self):
        for _ in range(60):
            self.changed = False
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
                        t = self.expr_type(value, scope)
                        targets = item.targets if isinstance(item, ast.Assign) else [item.target]
                        for target in targets:
                            self.set_type(info.class_vars, target.id, t, item,
                                          what="class variable")
            return
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            if scope.function is not None:
                raise CompileError("imports are only supported at module top level", node)
            return
        if isinstance(node, ast.Assign):
            self.infer_assign(node.targets, node.value, scope, node)
        elif isinstance(node, ast.AnnAssign):
            ann = annotation_type(node.annotation, "variable", self, scope.module)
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
                    result = self.binop_type(cur, node.op, vt, node)
                    self.set_type(self.var_table(scope, node.target.id),
                                  node.target.id, result, node)
            elif isinstance(node.target, ast.Subscript):
                elem = self.check_subscript_target(node.target, scope)
                result = self.binop_type(elem, node.op, vt, node)
                self.infer_subscript_assign(node.target, result, scope, node)
            elif isinstance(node.target, ast.Attribute):
                cur = self.expr_type(node.target, scope)
                result = self.binop_type(cur, node.op, vt, node)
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
                if not isinstance(target, ast.Subscript):
                    raise CompileError("only del dict[key] is supported", node)
                base = self.expr_type(target.value, scope)
                idx = self.expr_type(target.slice, scope)
                if not is_dict(base) and base != "unknown":
                    raise CompileError("only del dict[key] is supported", node)
                if idx not in ("str", "unknown"):
                    raise CompileError("dict key must be str", node)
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
                        if not isinstance(name_node, ast.Name) \
                                or name_node.id not in EXCEPTIONS:
                            raise CompileError(
                                "except clause must name a builtin exception "
                                f"({', '.join(sorted(EXCEPTIONS))})", handler)
                if handler.name:
                    self.set_type(self.var_table(scope, handler.name),
                                  handler.name, "str", handler)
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
                else:
                    raise CompileError(
                        "raise is only supported for builtin exceptions, "
                        "e.g. raise ValueError('msg')", node)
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
            if it.func.attr == "items":
                return ["str", value_t]
            return ["str" if it.func.attr == "keys" else value_t]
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
            raise CompileError("nested unpacking is not supported", node)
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
            if any(isinstance(e, ast.Starred) for e in targets[0].elts):
                raise CompileError("starred unpacking targets are not supported", node)
            t = self.expr_type(value, scope)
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
        if is_dict(base) or base == "unknown":
            if value_type != "unknown" and value_type not in DICT_VALUES:
                raise CompileError(
                    f"dict values must be int/float/bool/str, not {value_type}", node)
            if isinstance(base_node, ast.Name) and base in ("unknown",) or is_dict(base):
                if isinstance(base_node, ast.Name):
                    self.set_type(self.var_table(scope, base_node.id), base_node.id,
                                  make_dict(value_type), node)
                elif isinstance(base_node, ast.Attribute):
                    self.infer_attribute_assign(base_node, make_dict(value_type),
                                                scope, node)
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
                if mod_name == "math":
                    raise CompileError("cannot assign to math attributes", node)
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
        if is_class(obj_type):
            info = self.classes[class_key(obj_type)]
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
            raise CompileError("slices are not supported", node)
        base = self.expr_type(node.value, scope)
        idx = self.expr_type(node.slice, scope)
        if is_list(base):
            if idx not in ("int", "bool", "unknown"):
                raise CompileError("list index must be int", node)
            return list_elem_type(base)
        if is_dict(base):
            if idx not in ("str", "unknown"):
                raise CompileError("dict key must be str", node)
            return dict_value_type(base)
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
        if is_list(t):
            return list_elem_type(t)
        if t == "str":
            return "str"
        if is_dict(t):
            return "str"  # iterating a dict yields keys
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
            "a set, or a tuple", node)

    def binop_type(self, lt, op, rt, node):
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
        if lt == "str" or rt == "str":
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
        if is_class(obj_type):
            key = class_key(obj_type)
            _, method = self.find_method(key, attr)
            if method is not None and method.is_property:
                return method.return_type
            fields = self.all_fields(key)
            if attr in fields:
                return fields[attr]
            owner = self.find_class_var(key, attr)
            if owner is not None:
                return owner.class_vars[attr]
            _, method = self.find_method(key, attr)
            if method is not None:
                raise CompileError(
                    f"method {attr!r} used as a value is not supported", node)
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
            if v is None:
                return "none"
            raise CompileError(f"unsupported literal: {type(v).__name__}", node)
        if isinstance(node, ast.Name):
            module = scope.module
            if node.id in module.functions:
                raise CompileError(
                    f"function {node.id!r} used as a value is not supported", node)
            if node.id in module.classes or self.resolve_class_name(module, node.id):
                raise CompileError(
                    f"class {node.id!r} used as a value is not supported", node)
            if node.id in module.imports:
                raise CompileError(
                    f"module {node.id!r} used as a value is not supported", node)
            if node.id in module.from_imports:
                target, orig = module.from_imports[node.id]
                if target != "math" and orig not in self.modules[target].module_vars:
                    raise CompileError(
                        f"imported {node.id!r} used as a value is not supported", node)
            if node.id in BUILTINS:
                raise CompileError(f"builtin {node.id!r} used as a value is not supported", node)
            return self.lookup_type(scope, node.id)
        if isinstance(node, ast.Attribute):
            return self.attribute_type(node, scope)
        if isinstance(node, ast.BinOp):
            lt = self.expr_type(node.left, scope)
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
                    if rt not in ("str", "unknown") and not is_dict(rt) \
                            and not is_list(rt) and not is_set(rt) and not is_tuple(rt):
                        raise CompileError(
                            "in operator needs a list, string, dict, set, or tuple "
                            "on the right", node)
                    if is_dict(rt) and lt not in ("str", "unknown"):
                        raise CompileError("dict membership test needs a str key", node)
                elif isinstance(op, (ast.Eq, ast.NotEq, ast.Is, ast.IsNot)):
                    if isinstance(op, (ast.Is, ast.IsNot)) \
                            and "none" not in (lt, rt) and "unknown" not in (lt, rt):
                        raise CompileError(
                            "is/is not is only supported for None checks", node)
                    if lt != "unknown" and rt != "unknown" \
                            and self.promote_type(lt, rt) is None:
                        raise CompileError(f"cannot compare {lt} with {rt}", node)
                elif isinstance(op, (ast.Lt, ast.LtE, ast.Gt, ast.GtE)):
                    if is_set(lt) and is_set(rt):
                        continue  # subset/superset comparisons
                    if is_dict(lt) or is_dict(rt) or is_class(lt) or is_class(rt) \
                            or is_list(lt) or is_tuple(lt):
                        raise CompileError(
                            f"ordering comparison on {lt} and {rt} is not supported", node)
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
        if isinstance(node, ast.List):
            elem_type = "unknown"
            for elt in node.elts:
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
                    raise CompileError("set unpacking {*s} is not supported", elt)
                t = self.expr_type(elt, scope)
                merged = self.promote_type(elem_type, t)
                if merged is None:
                    raise CompileError(
                        f"set elements must have one type, found {elem_type} and {t}",
                        elt)
                elem_type = merged
            if is_class(elem_type) or is_list(elem_type) or is_dict(elem_type) \
                    or is_tuple(elem_type) or is_set(elem_type):
                raise CompileError(
                    f"set elements of type {elem_type} are not supported "
                    "(int/float/bool/str only)", node)
            return make_set(elem_type)
        if isinstance(node, ast.Tuple):
            elem_types = []
            for elt in node.elts:
                if isinstance(elt, ast.Starred):
                    raise CompileError("tuple unpacking (*t,) is not supported", elt)
                t = self.expr_type(elt, scope)
                if is_tuple(t):
                    raise CompileError("nested tuples are not supported", elt)
                if t == "void":
                    raise CompileError("tuple element cannot be a void call", elt)
                elem_types.append(t)
            return make_tuple(elem_types)
        if isinstance(node, ast.Dict):
            value_type = "unknown"
            for k_node, v_node in zip(node.keys, node.values):
                if k_node is None:
                    raise CompileError("dict unpacking {**d} is not supported", node)
                kt = self.expr_type(k_node, scope)
                if kt not in ("str", "unknown"):
                    raise CompileError(
                        f"only dict[str, V] is supported, found key of type {kt}", k_node)
                vt = self.expr_type(v_node, scope)
                if vt != "unknown" and vt not in DICT_VALUES:
                    raise CompileError(
                        f"dict values must be int/float/bool/str, not {vt}", v_node)
                merged = promote(value_type, vt)
                if merged is None:
                    raise CompileError(
                        f"dict values must have one type, found {value_type} and {vt}",
                        v_node)
                value_type = merged
            return make_dict(value_type)
        if isinstance(node, ast.Subscript):
            if isinstance(node.slice, ast.Slice):
                base = self.expr_type(node.value, scope)
                for part in (node.slice.lower, node.slice.upper, node.slice.step):
                    if part is not None:
                        pt = self.expr_type(part, scope)
                        if pt not in ("int", "bool", "unknown"):
                            raise CompileError("slice bounds must be int", part)
                if is_list(base) or base == "str":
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
            if is_list(base):
                if idx not in ("int", "bool", "unknown"):
                    raise CompileError("list index must be int", node)
                return list_elem_type(base)
            if base == "str":
                if idx not in ("int", "bool", "unknown"):
                    raise CompileError("string index must be int", node)
                return "str"
            if is_dict(base):
                if idx not in ("str", "unknown"):
                    raise CompileError("dict key must be str", node)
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
            if is_set(base):
                raise CompileError("sets are not subscriptable", node)
            if base == "unknown":
                return "unknown"
            raise CompileError(f"cannot index {base}", node)
        if isinstance(node, (ast.ListComp, ast.SetComp)):
            self.infer_generators(node.generators, scope, node)
            elem_t = self.expr_type(node.elt, scope)
            if isinstance(node, ast.SetComp):
                return make_set(elem_t)
            return make_list(elem_t)
        if isinstance(node, ast.DictComp):
            self.infer_generators(node.generators, scope, node)
            kt = self.expr_type(node.key, scope)
            if kt not in ("str", "unknown"):
                raise CompileError("only dict[str, V] comprehensions are supported",
                                   node.key)
            vt = self.expr_type(node.value, scope)
            if vt != "unknown" and vt not in DICT_VALUES:
                raise CompileError(
                    f"dict values must be int/float/bool/str, not {vt}", node.value)
            return make_dict(vt)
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
                    if part.conversion != -1:
                        raise CompileError("f-string conversions (!r/!s/!a) are not supported", part)
                    self.expr_type(part.value, scope)
                    if part.format_spec is not None:
                        spec = "".join(
                            p.value for p in part.format_spec.values
                            if isinstance(p, ast.Constant))
                        if len(part.format_spec.values) != 1 or \
                                not _valid_format_spec(spec):
                            raise CompileError(
                                f"unsupported f-string format spec {spec!r}; "
                                "supported: .Nf, .Ne, .Ng, width for int/str", part)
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
        for param, arg in assigned.items():
            t = self.expr_type(arg, scope)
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

    def call_type(self, node, scope):
        func = node.func
        if isinstance(func, ast.Attribute):
            return self.method_call_type(node, scope)
        if not isinstance(func, ast.Name):
            raise CompileError("unsupported call target", node)
        name = func.id
        module = scope.module
        if scope.function is not None and name in scope.function.lambdas:
            fn = scope.function.lambdas[name]
            self._check_call_args(fn, node, scope)
            return fn.return_type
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
            dep = self.modules[target]
            if orig in dep.functions:
                fn = dep.functions[orig]
                self._check_call_args(fn, node, scope)
                return fn.return_type
            raise CompileError(f"imported {name!r} is not callable here", node)
        if name not in BUILTINS:
            raise CompileError(f"call to undefined function {name!r}", node)
        return self.builtin_type(name, node, scope)

    def method_call_type(self, node, scope):
        func = node.func
        attr = func.attr
        obj = func.value
        # super().method(...)
        if isinstance(obj, ast.Call) and isinstance(obj.func, ast.Name) \
                and obj.func.id == "super":
            if obj.args or obj.keywords:
                raise CompileError("only zero-argument super() is supported", obj)
            fn = scope.function
            if fn is None or fn.owner_class is None:
                raise CompileError("super() is only supported inside a method", node)
            base_key = self.classes[fn.owner_class].base_key
            if base_key is None:
                raise CompileError(
                    f"class {self.classes[fn.owner_class].name!r} has no base class "
                    "for super()", node)
            _, method = self.find_method(base_key, attr)
            if method is None:
                raise CompileError(f"base class has no method {attr!r}", node)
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
                self._check_call_args(method, node, scope, skip_self=False)
                return method.return_type
        # module.func(...) / module.Class(...) / math.func(...)
        if isinstance(obj, ast.Name) and obj.id in scope.module.imports:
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
        if base == "str":
            return self.str_method_type(attr, node, scope)
        if is_set(base):
            elem_t = set_elem_type(base)
            if attr in ("add", "remove", "discard"):
                if len(node.args) != 1 or node.keywords:
                    raise CompileError(f"set.{attr}() takes one argument", node)
                t = self.expr_type(node.args[0], scope)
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
        if base == "file":
            if attr == "read":
                return "str"
            if attr == "readline":
                return "str"
            if attr == "readlines":
                return make_list("str")
            if attr == "write":
                if len(node.args) != 1:
                    raise CompileError("file.write() takes one string", node)
                self.expr_type(node.args[0], scope)
                return "int"
            if attr == "close":
                return "void"
            raise CompileError(f"unsupported file method .{attr}()", node)
        if is_dict(base):
            return self.dict_method_type(base, attr, node, scope)
        if is_class(base):
            _, method = self.find_method(class_key(base), attr)
            if method is None:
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
        if attr == "split":
            if len(args) > 1 or node.keywords:
                raise CompileError("str.split() takes at most one separator", node)
            arg_types()
            return make_list("str")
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
                if len(args) != 1 or node.keywords:
                    raise CompileError(f"str.{attr}() takes one argument", node)
                arg_types()
            return "bool"
        if attr in ("find", "rfind", "index", "count"):
            if len(args) != 1 or node.keywords:
                raise CompileError(f"str.{attr}() takes one argument", node)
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
        if attr == "format":
            raise CompileError(
                "str.format() is not supported; use an f-string", node)
        raise CompileError(f"unsupported str method .{attr}()", node)

    def dict_method_type(self, base, attr, node, scope):
        value_t = dict_value_type(base)
        if attr == "get":
            if len(node.args) != 2 or node.keywords:
                raise CompileError(
                    "dict.get() needs a key and a default in pyaot "
                    "(no None return)", node)
            kt = self.expr_type(node.args[0], scope)
            if kt not in ("str", "unknown"):
                raise CompileError("dict key must be str", node.args[0])
            dt = self.expr_type(node.args[1], scope)
            merged = promote(value_t, dt)
            if merged is None:
                raise CompileError(
                    f"dict.get() default type {dt} does not match value type {value_t}",
                    node)
            return merged
        if attr in ("keys", "values", "items"):
            raise CompileError(
                f"dict.{attr}() is only supported as a for-loop iterable", node)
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
            if len(node.args) != 2 or node.keywords:
                raise CompileError(
                    f"dict.{attr}() needs a key and a default in pyaot", node)
            kt = self.expr_type(node.args[0], scope)
            if kt not in ("str", "unknown"):
                raise CompileError("dict key must be str", node.args[0])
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
                if kw.arg not in ("sep", "end"):
                    raise CompileError(f"print() keyword {kw.arg!r} is not supported (sep/end only)", node)
                if self.expr_type(kw.value, scope) not in ("str", "unknown"):
                    raise CompileError(f"print() {kw.arg}= must be a string", kw.value)
            return "void"
        if kwargs and name != "sorted":
            raise CompileError(f"keyword arguments to {name}() are not supported", node)
        if name == "isinstance":
            if len(args) != 2:
                raise CompileError("isinstance() takes exactly two arguments", node)
            self.expr_type(args[0], scope)
            cls_node = args[1]
            key = None
            if isinstance(cls_node, ast.Name):
                key = self.resolve_class_name(scope.module, cls_node.id)
            elif isinstance(cls_node, ast.Attribute) \
                    and isinstance(cls_node.value, ast.Name) \
                    and cls_node.value.id in scope.module.imports:
                mod_name = scope.module.imports[cls_node.value.id]
                if mod_name != "math" and cls_node.attr in self.modules[mod_name].classes:
                    key = f"{self.modules[mod_name].prefix}.{cls_node.attr}"
            if key is None:
                raise CompileError(
                    "isinstance() second argument must be a class defined in "
                    "this program", node)
            return "bool"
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
                    return make_list("str")
            raise CompileError(
                "list() takes no arguments or one list/set/tuple/str/dict", node)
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
                    return make_set("str")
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
            if not (1 <= len(args) <= 2) or kwargs:
                raise CompileError("open() takes a path and optional mode", node)
            for a in args:
                t = self.expr_type(a, scope)
                if t not in ("str", "unknown"):
                    raise CompileError("open() arguments must be strings", node)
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
                                  and not is_dict(types[0]) and not is_list(types[0])
                                  and not is_set(types[0]) and not is_tuple(types[0])):
                raise CompileError(
                    "len() takes one string, list, dict, set, or tuple argument", node)
            return "int"
        if name in ("int", "float", "str", "bool"):
            if len(args) != 1:
                raise CompileError(f"{name}() takes exactly one argument in pyaot", node)
            if types[0] == "void":
                raise CompileError(f"{name}() of a void call", node)
            if name in ("int", "float") and (is_dict(types[0]) or is_class(types[0])
                                             or types[0] == "none"
                                             or is_list(types[0])):
                raise CompileError(f"{name}() of {types[0]} is not supported", node)
            return name
        if name == "repr":
            if len(args) != 1 or types[0] == "void":
                raise CompileError("repr() takes exactly one argument", node)
            return "str"
        if name == "abs":
            if len(args) != 1 or types[0] not in NUMERIC | {"unknown"}:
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
                for sub in compiler.classes.values():
                    if sub.key != info.key \
                            and compiler.is_subclass(sub.key, info.key) \
                            and name in sub.methods:
                        self.dispatches.add((info.key, name))
                        break

    def temp(self, prefix="t"):
        self.temp_id += 1
        return f"_{prefix}{self.temp_id}"

    def emit(self, indent, text=""):
        self.lines.append("    " * indent + text if text else "")

    def extra_decl(self, decl):
        self._extra_decls.append(decl)

    def cast(self, code, from_t, to_t):
        if from_t == "none" and to_t not in (None, "unknown", "none"):
            if is_class(to_t) or is_dict(to_t) or is_list(to_t) \
                    or is_set(to_t) or is_tuple(to_t):
                return f"({c_type(to_t)})NULL"
            if to_t == "str":
                return '""'
            return "0"
        if from_t == to_t or to_t in (None, "unknown") or from_t == "unknown":
            return code
        if is_class(to_t) and (is_class(from_t) or from_t == "void *"):
            return f"({c_type(to_t)})({code})"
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
            if target != "math" and orig in c.modules[target].module_vars:
                return f"g_{c.modules[target].prefix}_{orig}"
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
                if ftype == "unknown":
                    ftype = "int"
                self.lines.append(f"    {c_type(ftype)} f_{fname};")
            self.lines.append("};")
        if infos:
            self.lines.append("")
        # Globals: module variables and class variables.
        for module in c.module_order:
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
        for fn in c.all_functions():
            self.gen_function(fn)
            self.lines.append("")
        for module in c.module_order:
            self.gen_module_init(module)
            self.lines.append("")
        self.lines.append("int main(void) {")
        for module in c.module_order:
            self.emit(1, f"init_{module.prefix}();")
        self.emit(1, "return 0;")
        self.lines.append("}")
        return "\n".join(self.lines) + "\n"

    def signature(self, fn):
        params = ", ".join(
            f"{c_type(fn.param_types[p])} v_{p}" for p in fn.all_params) or "void"
        return f"static {c_type(fn.return_type)} {fn.c_name}({params})"

    def constructor_signature(self, info):
        _, init = self.c.find_method(info.key, "__init__")
        if init is None:
            params = "void"
        else:
            params = ", ".join(
                f"{c_type(init.param_types[p])} v_{p}"
                for p in init.all_params[1:]) or "void"
        return (f"static struct {info.struct_name} *"
                f"new_{info.module.prefix}_{info.name}({params})")

    def gen_constructor(self, info):
        c = self.c
        defining, init = c.find_method(info.key, "__init__")
        self.lines.append(self.constructor_signature(info) + " {")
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
                self.emit(1, f"self->f_{fname} = py_dict_new();")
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
        params = [f"struct {info.struct_name} *v_self"] + [
            f"{c_type(method.param_types[p])} v_{p}" for p in method.all_params[1:]]
        return (f"static {c_type(method.return_type)} "
                f"dispatch_{info.module.prefix}_{info.name}_{name}"
                f"({', '.join(params)})")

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
            if defining is None or defining.key == key:
                continue
            # Only emit a case for the class that defines the override;
            # subclasses inheriting it share the defining class's tid
            # check via their own case below.
            self_arg = [] if impl.is_static else \
                [f"(struct {defining.struct_name} *)v_self"]
            rest = impl.all_params if impl.is_static else impl.all_params[1:]
            args = ", ".join(
                self_arg +
                [self.cast(f"v_{p}", method.param_types[p],
                           impl.param_types[q])
                 for p, q in zip(method.all_params[1:], rest)])
            call = f"{impl.c_name}({args})"
            if method.return_type != "void":
                call = "return " + self.cast(call, impl.return_type,
                                              method.return_type)
            self.emit(1, f"case {sub.tid}: {call};"
                         + ("" if method.return_type != "void" else " return;"))
        self.emit(1, "default: break;")
        self.emit(1, "}")
        defining, impl = c.find_method(key, name)
        self_arg = [] if impl.is_static else \
            [f"(struct {defining.struct_name} *)v_self"]
        rest = impl.all_params if impl.is_static else impl.all_params[1:]
        args = ", ".join(
            self_arg +
            [self.cast(f"v_{p}", method.param_types[p], impl.param_types[q])
             for p, q in zip(method.all_params[1:], rest)])
        call = f"{impl.c_name}({args})"
        if method.return_type != "void":
            self.emit(1, f"return {self.cast(call, impl.return_type, method.return_type)};")
        else:
            self.emit(1, f"{call};")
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
                init = "py_dict_new()"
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
        for name, t in module.module_vars.items():
            if is_list(t):
                self.emit(1, f"if (!g_{module.prefix}_{name}) "
                             f"g_{module.prefix}_{name} = py_list_new();")
            elif is_dict(t):
                self.emit(1, f"if (!g_{module.prefix}_{name}) "
                             f"g_{module.prefix}_{name} = py_dict_new();")
        for decl in self._extra_decls:
            self.emit(1, decl)
            m = re.search(r"\*?(\w+);$", decl)
            if m:
                self.emit(1, f"(void){m.group(1)};")
        self._extra_decls = []
        self.lines.extend(body_lines)
        self.lines.append("}")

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
                base, _ = self.gen_expr(target.value, scope)
                idx, _ = self.gen_expr(target.slice, scope)
                self.emit(indent, f"py_dict_del({base}, {idx});")
        elif isinstance(node, ast.With):
            self.gen_with(node, scope, indent)
        elif isinstance(node, ast.Try):
            self.gen_try(node, scope, indent)
        elif isinstance(node, ast.Raise):
            if node.exc is None:
                self.emit(indent, "py_die(py_exc_msg);")
            else:
                exc = node.exc
                if isinstance(exc, ast.Call):
                    name = exc.func.id
                    if exc.args:
                        code, t = self.gen_expr(exc.args[0], scope)
                        msg = self.to_str(code, t, exc.args[0])
                        self.emit(indent,
                                  f'py_die(py_str_concat("{name}: ", {msg}));')
                    else:
                        self.emit(indent, f'py_die("{name}");')
                else:
                    self.emit(indent, f'py_die("{exc.id}");')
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
        elif isinstance(node, (ast.Pass, ast.Global, ast.Import, ast.ImportFrom)):
            self.emit(indent, ";")
        elif isinstance(node, ast.ClassDef):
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
            self.emit(indent, ";")
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if scope.function is not None:
                raise CompileError("nested function definitions are not supported", node)
            fn = scope.module.functions.get(node.name)
            if fn is not None:
                self.gen_defaults(fn, scope, indent)
            self.emit(indent, ";")
        else:
            raise CompileError(
                f"unsupported construct: {type(node).__name__} statement", node)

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
            elif t == "file":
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
                cond = " || ".join(
                    f'py_exc_matches("{n.id}")' for n in names)
            keyword = "if" if i == 0 else "else if"
            self.emit(indent + 2, f"{keyword} ({cond}) {{")
            if handler.name:
                var_c = self.c_name(scope, handler.name, handler)
                self.emit(indent + 3, f"{var_c} = py_strdup(py_exc_str());")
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

    def build_call_codes(self, fn, node, scope, skip_self=False):
        """C argument codes for a call to fn, in signature order."""
        assigned, vararg_nodes, vararg_starred, kwarg_entries, kwarg_starred = \
            self.c.map_call_args(fn, node, skip_self)
        codes = {}
        for param, arg in assigned.items():
            code, t = self.gen_expr(arg, scope)
            codes[param] = self.cast(code, t, fn.param_types[param])
        for param in fn.params[1:] if skip_self else fn.params:
            if param not in codes:
                codes[param] = f"g_default_{fn.c_name}_{param}"
        for param in fn.kwonly:
            if param not in codes:
                codes[param] = f"g_default_{fn.c_name}_{param}"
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
                parts.append(f"py_dict_set_{suffix}({tmp}, {c_escape(key)}, "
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
            return f"{var_c} = {value_codes[0]};"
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
            inner2 = f"{first_c} = {counter}++; " + inner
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
        if t == "str":
            bind = self._bind_target_str(
                target, types, [f"py_str_index({tmp}, {idx})"], scope, node)
            return (f"{{ char *{tmp} = {code}; "
                    f"for (long long {idx} = 0; {tmp}[{idx}] != '\\0'; {idx}++) "
                    f"{{ {bind} {inner} }} }}")
        if is_dict(t):
            value_t = dict_value_type(t)
            field = {"float": "f", "str": "s"}.get(value_t, "i")
            if view == "items":
                values = [f"{tmp}->data[{idx}].key", f"{tmp}->data[{idx}].{field}"]
            elif view == "values":
                values = [f"{tmp}->data[{idx}].{field}"]
            else:
                values = [f"{tmp}->data[{idx}].key"]
            bind = self._bind_target_str(target, types, values, scope, node)
            return (f"{{ Dict *{tmp} = {code}; "
                    f"for (long long {idx} = 0; {idx} < {tmp}->len; {idx}++) "
                    f"{{ {bind} {inner} }} }}")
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
        if t == "str":
            tmp, idx = self.temp("list"), self.temp("i")
            code2 = ("({ " + f"char *_s{tmp} = {code}; List *{tmp} = py_list_new(); "
                     f"for (long long {idx} = 0; _s{tmp}[{idx}] != '\\0'; {idx}++) "
                     f"py_list_append_s({tmp}, py_str_index(_s{tmp}, {idx})); {tmp}; }})")
            return code2, "str"
        if is_dict(t):
            tmp, idx = self.temp("list"), self.temp("i")
            code2 = ("({ " + f"Dict *_d{tmp} = {code}; List *{tmp} = py_list_new(); "
                     f"for (long long {idx} = 0; {idx} < _d{tmp}->len; {idx}++) "
                     f"py_list_append_s({tmp}, _d{tmp}->data[{idx}].key); {tmp}; }})")
            return code2, "str"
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
            self.emit(indent, ";")
            return
        if len(targets) == 1 and isinstance(targets[0], (ast.Tuple, ast.List)) \
                and not isinstance(value, ast.Tuple):
            code, t = self.gen_expr(value, scope)
            if not (is_tuple(t) or is_list(t)):
                raise CompileError(f"cannot unpack {t}", node)
            tmp = self.temp("unpack")
            self.emit(indent, "{")
            self.emit(indent + 1, f"List *{tmp} = {code};")
            self.emit(indent + 1,
                      f'if ({tmp}->len != {len(targets[0].elts)}) '
                      'py_die("ValueError: unpacking length mismatch");')
            elems = tuple_elem_types(t) if is_tuple(t) else \
                [list_elem_type(t)] * len(targets[0].elts)
            for i, (target, elem_t) in enumerate(zip(targets[0].elts, elems)):
                suffix = list_suffix(elem_t)
                elem_code = f"py_list_get_{suffix}({tmp}, {i})"
                if suffix == "p":
                    elem_code = f"({c_type(elem_t)}){elem_code}"
                self.assign_to(target, elem_code, elem_t, scope, indent + 1, node)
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
        if isinstance(obj, ast.Name):
            module = scope.module
            if obj.id in module.imports:
                mod_name = module.imports[obj.id]
                if mod_name == "math":
                    raise CompileError("cannot assign to math attributes", target)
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
                return f"({code})->f_{attr}", fields[attr]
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
        if isinstance(target, ast.Name):
            target_t = self.declared_type(scope, target.id, target)
            self.emit(indent, f"{self.c_name(scope, target.id, target)} "
                              f"= {self.cast(code, t, target_t)};")
        elif isinstance(target, ast.Attribute):
            lvalue, target_t = self.attribute_lvalue(target, scope)
            self.emit(indent, f"{lvalue} = {self.cast(code, t, target_t)};")
        elif isinstance(target, ast.Subscript):
            base, bt = self.gen_expr(target.value, scope)
            idx, _ = self.gen_expr(target.slice, scope)
            if is_list(bt):
                elem_t = list_elem_type(bt)
                suffix = list_suffix(elem_t)
                value = self.cast(code, t, elem_t)
                if suffix == "p":
                    value = f"(void *)({value})"
                self.emit(indent, f"py_list_set_{suffix}({base}, {idx}, {value});")
            elif is_dict(bt):
                value_t = dict_value_type(bt)
                suffix = {"float": "f", "str": "s"}.get(value_t, "i")
                self.emit(indent, f"py_dict_set_{suffix}({base}, {idx}, "
                                  f"{self.cast(code, t, value_t)});")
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
            if is_dict(lt) and isinstance(node.op, ast.BitOr):
                self.emit(indent, f"py_dict_update({lhs}, {rhs});")
                return
            new = self.binop_code(lhs, lt, node.op, rhs, rt, node)
            self.emit(indent, f"{lhs} = {self.cast(new, self.c.binop_type(lt, node.op, rt, node), lt)};")
        elif isinstance(node.target, ast.Attribute):
            lvalue, lt = self.attribute_lvalue(node.target, scope)
            # Attribute lvalue may contain a call; evaluate object once.
            if "(" in lvalue.split("->")[0]:
                obj_code, obj_t = self.gen_expr(node.target.value, scope)
                tmp = self.temp("obj")
                self.extra_decl(f"{c_type(obj_t)} {tmp};")
                self.emit(indent, "{")
                self.emit(indent + 1, f"{tmp} = {obj_code};")
                lvalue2 = f"{tmp}->f_{node.target.attr}"
                new = self.binop_code(lvalue2, lt, node.op, rhs, rt, node)
                self.emit(indent + 1, f"{lvalue2} = {self.cast(new, self.c.binop_type(lt, node.op, rt, node), lt)};")
                self.emit(indent, "}")
            else:
                new = self.binop_code(lvalue, lt, node.op, rhs, rt, node)
                self.emit(indent, f"{lvalue} = {self.cast(new, self.c.binop_type(lt, node.op, rt, node), lt)};")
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
                new = self.binop_code(cur, elem_t, node.op, rhs, rt, node)
                new_t = self.c.binop_type(elem_t, node.op, rt, node)
                value = self.cast(new, new_t, elem_t)
                if suffix == "p":
                    value = f"(void *)({value})"
                self.emit(indent + 1, f"py_list_set_{suffix}({t_list}, {t_idx}, {value});")
                self.emit(indent, "}")
            elif is_dict(bt):
                value_t = dict_value_type(bt)
                suffix = {"float": "f", "str": "s"}.get(value_t, "i")
                t_dict, t_key = self.temp("dict"), self.temp("key")
                self.emit(indent, "{")
                self.emit(indent + 1, f"Dict *{t_dict} = {base};")
                self.emit(indent + 1, f"char *{t_key} = {idx};")
                cur = f"py_dict_get_{suffix}({t_dict}, {t_key})"
                new = self.binop_code(cur, value_t, node.op, rhs, rt, node)
                self.emit(indent + 1,
                          f"py_dict_set_{suffix}({t_dict}, {t_key}, "
                          f"{self.cast(new, self.c.binop_type(value_t, node.op, rt, node), value_t)});")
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
        for kw in node.keywords:
            code, _ = self.gen_expr(kw.value, scope)
            if kw.arg == "sep":
                sep_code = code
            elif kw.arg == "end":
                end_code = code
        # Evaluate all arguments first (CPython order), then print.
        evaluated = []
        for arg in node.args:
            code, t = self.gen_expr(arg, scope)
            tmp = self.temp("print")
            self.emit(indent, "{")
            self.emit(indent + 1, f"{c_type(t)} {tmp} = {code};")
            evaluated.append((tmp, t, arg))
        for i, (code, t, arg) in enumerate(evaluated):
            if i:
                self.emit(indent + 1, f'printf("%s", {sep_code});')
            if t == "int":
                self.emit(indent + 1, f'printf("%lld", {code});')
            elif t == "float":
                self.emit(indent + 1, f'printf("%s", py_float_to_str({code}));')
            elif t == "bool":
                self.emit(indent + 1, f'printf("%s", ({code}) ? "True" : "False");')
            elif t == "str":
                self.emit(indent + 1, f'printf("%s", {code});')
            elif is_list(t):
                elem_t = list_elem_type(t)
                if elem_t in ("int", "float", "bool", "str", "unknown"):
                    self.emit(indent + 1, f"py_print_list({code}, {dict_kind(elem_t)});")
                else:
                    tmp, idx = self.temp("list"), self.temp("i")
                    self.emit(indent + 1, "{")
                    self.emit(indent + 1, f"List *{tmp} = {code};")
                    self.emit(indent + 1, 'printf("[");')
                    self.emit(indent + 1,
                              f"for (long long {idx} = 0; {idx} < {tmp}->len; {idx}++) {{")
                    self.emit(indent + 2, f'if ({idx}) printf(", ");')
                    elem_code = f"({c_type(elem_t)}){tmp}->data[{idx}].p"
                    self.emit(indent + 2,
                              f'printf("%s", {self.to_repr(elem_code, elem_t, arg)});')
                    self.emit(indent + 1, "}")
                    self.emit(indent + 1, 'printf("]");')
                    self.emit(indent + 1, "}")
            elif is_dict(t) or is_class(t) or t == "none" or is_set(t) or is_tuple(t):
                self.emit(indent + 1, f'printf("%s", {self.to_str(code, t, arg)});')
            else:
                raise CompileError(f"cannot print value of type {t}", arg)
        self.emit(indent + 1, f'printf("%s", {end_code});')
        for _ in evaluated:
            self.emit(indent, "}")

    def truthy(self, code, t):
        if t in NUMERIC:
            return f"({code} != 0)"
        if t == "str":
            return f"({code}[0] != '\\0')"
        if is_list(t) or is_dict(t) or is_set(t) or is_tuple(t):
            return f"({code}->len != 0)"
        if is_class(t) or t == "file":
            return f"(({code}), 1)"
        if t == "none":
            return f"(({code}), 0)"
        raise CompileError(f"value of type {t} has no truth value in pyaot")

    def to_str(self, code, t, node=None):
        if t == "none":
            return f'(({code}), "None")'
        if t == "str":
            return code
        if t == "int":
            return f"py_int_to_str({code})"
        if t == "float":
            return f"py_float_to_str({code})"
        if t == "bool":
            return f'(({code}) ? "True" : "False")'
        if is_list(t):
            elem_t = list_elem_type(t)
            if elem_t in ("int", "float", "bool", "str", "unknown"):
                return f"py_list_to_str({code}, {dict_kind(elem_t)})"
            raise CompileError(
                f"str() of list[{elem_t}] is not supported (print() works)", node)
        if is_set(t):
            return f"py_set_to_str({code}, {dict_kind(set_elem_type(t))})"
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
            return f"py_dict_to_str({code}, {dict_kind(dict_value_type(t))})"
        if is_class(t):
            key = class_key(t)
            defining, method = self.c.find_method(key, "__str__")
            if method is None:
                raise CompileError(
                    f"cannot print/str() a {self.c.classes[key].name!r} instance: "
                    "define __str__ in the class", node)
            return self.method_call_code(code, t, "__str__", None)
        raise CompileError(f"cannot convert {t} to str", node)

    def to_repr(self, code, t, node=None):
        if t == "str":
            return f"py_str_repr({code})"
        if is_class(t):
            key = class_key(t)
            _, method = self.c.find_method(key, "__repr__")
            if method is not None:
                return self.method_call_code(code, t, "__repr__", None)
            # Fall back to __str__ (CPython would use a default object repr
            # with an address; documented difference).
            return self.to_str(code, t, node)
        return self.to_str(code, t, node)

    def binop_code(self, lc, lt, op, rc, rt, node):
        result = self.c.binop_type(lt, op, rt, node)
        if isinstance(op, ast.BitOr) and is_dict(result):
            tmp = self.temp("dict")
            self.extra_decl(f"Dict *{tmp};")
            return (f"({tmp} = py_dict_copy({lc}), "
                    f"py_dict_update({tmp}, {rc}), {tmp})")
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
        symbol = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*",
                  ast.BitAnd: "&", ast.BitOr: "|", ast.BitXor: "^",
                  ast.LShift: "<<", ast.RShift: ">>"}[type(op)]
        return f"({lc} {symbol} {rc})"

    def compare_code(self, lc, lt, op, rc, rt, node):
        if isinstance(op, (ast.In, ast.NotIn)):
            if is_list(rt):
                suffix = list_suffix(list_elem_type(rt))
                value = f"(void *)({lc})" if suffix == "p" else lc
                code = f"py_list_contains_{suffix}({rc}, {value})"
            elif rt == "str":
                code = f"(strstr({rc}, {lc}) != NULL)"
            elif is_dict(rt):
                code = f"py_dict_contains({rc}, {lc})"
            elif is_set(rt):
                suffix = list_suffix(set_elem_type(rt))
                code = f"py_list_contains_{suffix}({rc}, {lc})"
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
        if lt == "none" or rt == "none":
            other_code, other_t = (rc, rt) if lt == "none" else (lc, lt)
            if is_class(other_t) or is_dict(other_t) or is_list(other_t) \
                    or is_set(other_t) or is_tuple(other_t):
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
                    code = f"({code} && {lc}->len < {rc}->len)"
                return code
            code = f"(py_set_difference({rc}, {lc}, {kind})->len == 0)"
            if isinstance(op, ast.Gt):
                code = f"({code} && {lc}->len > {rc}->len)"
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
            kind = dict_kind(elem_t) if elem_t in ("int", "float", "str", "bool") else 3
            code = f"py_list_eq_kind({lc}, {rc}, {kind})"
            return f"(!{code})" if isinstance(op, ast.NotEq) else code
        if is_dict(lt) and is_dict(rt):
            kind = dict_kind(dict_value_type(self.c.promote_type(lt, rt)))
            code = f"py_dict_eq({lc}, {rc}, {kind})"
            return f"(!{code})" if isinstance(op, ast.NotEq) else code
        symbol = {ast.Eq: "==", ast.NotEq: "!=", ast.Is: "==",
                  ast.IsNot: "!=", ast.Lt: "<",
                  ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">="}[type(op)]
        if lt == "str" and rt == "str":
            return f"(strcmp({lc}, {rc}) {symbol} 0)"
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
            codes = self.build_call_codes(
                method, node, scope, skip_self=not method.is_static)
        else:
            codes = [f"g_default_{method.c_name}_{p}"
                     if p in method.defaults else c_zero(method.param_types[p])
                     for p in method.all_params[1:]]
        if (key, attr) in self.dispatches:
            info = self.c.classes[key]
            return (f"dispatch_{info.module.prefix}_{info.name}_{attr}"
                    f"({', '.join([obj_code] + codes)})")
        if method.is_static:
            return f"{method.c_name}({', '.join(codes)})"
        args = [f"(struct {defining.struct_name} *)({obj_code})"] + codes
        return f"{method.c_name}({', '.join(args)})"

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
            if v is None:
                return "NULL", "none"
            raise CompileError(f"unsupported literal: {type(v).__name__}", node)
        if isinstance(node, ast.Name):
            module = scope.module
            if node.id in module.from_imports:
                target, orig = module.from_imports[node.id]
                if target == "math" and orig in MATH_CONSTS:
                    return MATH_CONSTS[orig], "float"
            t = self.declared_type(scope, node.id, node)
            return self.c_name(scope, node.id, node), t
        if isinstance(node, ast.Attribute):
            # math.pi etc. are reads, not lvalues
            if isinstance(node.value, ast.Name) \
                    and scope.module.imports.get(node.value.id) == "math":
                if node.attr in MATH_CONSTS:
                    return MATH_CONSTS[node.attr], "float"
                raise CompileError(f"math.{node.attr} is not a supported constant", node)
            # @property read: obj.attr calls the getter
            if not (isinstance(node.value, ast.Name)
                    and (node.value.id in scope.module.imports
                         or c.resolve_class_name(scope.module, node.value.id))):
                obj_code, obj_t = self.gen_expr(node.value, scope)
                if is_class(obj_t):
                    _, method = c.find_method(class_key(obj_t), node.attr)
                    if method is not None and method.is_property:
                        return (self.method_call_code(obj_code, obj_t, node.attr, None),
                                method.return_type)
            lvalue, t = self.attribute_lvalue(node, scope)
            if t == "unknown":
                raise CompileError(
                    f"cannot infer the type of attribute {node.attr!r}", node)
            return lvalue, t
        if isinstance(node, ast.BinOp):
            lc, lt = self.gen_expr(node.left, scope)
            rc, rt = self.gen_expr(node.right, scope)
            return self.binop_code(lc, lt, node.op, rc, rt, node), \
                c.binop_type(lt, node.op, rt, node)
        if isinstance(node, ast.BoolOp):
            codes = [self.gen_expr(v, scope) for v in node.values]
            result_t = c.expr_type(node, scope)
            code, t = codes[0]
            code = self.cast(code, t, result_t)
            for next_code, next_t in codes[1:]:
                next_code = self.cast(next_code, next_t, result_t)
                if isinstance(node.op, ast.And):
                    code = f"({self.truthy(code, result_t)} ? {next_code} : {code})"
                else:
                    code = f"({self.truthy(code, result_t)} ? {code} : {next_code})"
            return code, result_t
        if isinstance(node, ast.UnaryOp):
            code, t = self.gen_expr(node.operand, scope)
            if isinstance(node.op, ast.Not):
                return f"(!{self.truthy(code, t)})", "bool"
            if isinstance(node.op, ast.USub):
                return f"(-{code})", ("int" if t == "bool" else t)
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
                code, t = self.gen_expr(elt, scope)
                value = self.cast(code, t, elem_t)
                args = {"int": f"{value}, 0.0, \"\", NULL",
                        "bool": f"{value}, 0.0, \"\", NULL",
                        "float": f"0, {value}, \"\", NULL",
                        "str": f"0, 0.0, {value}, NULL"}.get(
                            elem_t, f"{value}, 0.0, \"\", NULL")
                parts.append(f"py_list_add_unique({tmp}, {kind}, {args})")
            parts.append(tmp)
            return "(" + ", ".join(parts) + ")", result_t
        if isinstance(node, ast.Tuple):
            result_t = c.expr_type(node, scope)
            tmp = self.temp("tuple")
            self.extra_decl(f"List *{tmp};")
            parts = [f"({tmp} = py_list_new())"]
            for elt, elem_t in zip(node.elts, tuple_elem_types(result_t)):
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
            suffix = {"float": "f", "str": "s"}.get(value_t, "i")
            tmp = self.temp("dict")
            self.extra_decl(f"Dict *{tmp};")
            parts = [f"({tmp} = py_dict_new())"]
            for k_node, v_node in zip(node.keys, node.values):
                kc, _ = self.gen_expr(k_node, scope)
                vc, vt = self.gen_expr(v_node, scope)
                parts.append(f"py_dict_set_{suffix}({tmp}, {kc}, "
                             f"{self.cast(vc, vt, value_t)})")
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
                result_t = c.expr_type(node, scope)
                return (f"py_list_slice({base}, {start}, {stop}, {step}, "
                        f"{has_start}, {has_stop})"), result_t
            idx, _ = self.gen_expr(node.slice, scope)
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
            if is_dict(bt):
                value_t = dict_value_type(bt)
                suffix = {"float": "f", "str": "s"}.get(value_t, "i")
                return f"py_dict_get_{suffix}({base}, {idx})", value_t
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
                        "str": f"0, 0.0, {value}, NULL"}.get(
                            elem_t, f"{value}, 0.0, \"\", NULL")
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
            suffix = {"float": "f", "str": "s"}.get(value_t, "i")
            tmp = self.temp("comp")
            kc, _kt = self.gen_expr(node.key, scope)
            vc, vt = self.gen_expr(node.value, scope)
            inner = (f"py_dict_set_{suffix}({tmp}, {kc}, "
                     f"{self.cast(vc, vt, value_t)});")
            loop = self.gen_generators_str(node.generators, scope, inner, node)
            return f"({{ Dict *{tmp} = py_dict_new(); {loop} {tmp}; }})", result_t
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
                    if part.format_spec is not None:
                        spec = part.format_spec.values[0].value
                        vc = self.format_value(vc, vt, spec, part)
                    else:
                        vc = self.to_str(vc, vt, part)
                    code = f"py_str_concat({code}, {vc})"
            return code, "str"
        if isinstance(node, ast.Call):
            return self.gen_call(node, scope)
        raise CompileError(f"unsupported construct: {type(node).__name__} expression", node)

    def format_value(self, code, t, spec, node):
        import re
        m = re.fullmatch(r"(\d+)?(?:\.(\d+))?([feg%])?", spec)
        if not m:
            raise CompileError(f"unsupported f-string format spec {spec!r}", node)
        width, prec, kind = m.group(1) or "", m.group(2), m.group(3)
        buf = self.temp("buf")
        self.extra_decl(f"char {buf}[128];")
        if kind in ("f", "e", "g", "%") or (prec is not None and t == "float"):
            if t not in NUMERIC:
                raise CompileError(f"cannot format {t} with spec {spec!r}", node)
            c_spec = f"%{width}.{prec if prec is not None else '6'}{kind if kind in ('f','e','g') else 'f'}"
            if kind == "%":
                return (f"(snprintf({buf}, sizeof {buf}, \"{c_spec}%%\", "
                        f"({code}) * 100.0), py_strdup({buf}))")
            return (f"(snprintf({buf}, sizeof {buf}, \"{c_spec}\", "
                    f"(double)({code})), py_strdup({buf}))")
        if t in ("int", "bool"):
            return (f"(snprintf({buf}, sizeof {buf}, \"%{width}lld\", "
                    f"(long long)({code})), py_strdup({buf}))")
        if t == "float":
            return self.to_str(code, t, node)
        # str / list / dict / class: format the string form with width
        return (f"(snprintf({buf}, sizeof {buf}, \"%{width}s\", "
                f"{self.to_str(code, t, node)}), py_strdup({buf}))")

    def gen_call(self, node, scope):
        c = self.c
        func = node.func
        if isinstance(func, ast.Attribute):
            return self.gen_method_call(node, scope)
        if not isinstance(func, ast.Name):
            raise CompileError("unsupported call target", node)
        name = func.id
        module = scope.module
        if scope.function is not None and name in scope.function.lambdas:
            fn = scope.function.lambdas[name]
            call_args = self.build_call_codes(fn, node, scope)
            return f"{fn.c_name}({', '.join(call_args)})", fn.return_type
        if name == "isinstance":
            obj_code, obj_t = self.gen_expr(node.args[0], scope)
            cls_node = node.args[1]
            if isinstance(cls_node, ast.Name):
                key = c.resolve_class_name(module, cls_node.id)
            else:
                mod_name = module.imports[cls_node.value.id]
                key = f"{self.modules[mod_name].prefix}.{cls_node.attr}"
            if not is_class(obj_t):
                return f"(({obj_code}), 0)", "bool"
            tmp = self.temp("obj")
            self.extra_decl(f"{c_type(obj_t)} {tmp};")
            tids = [str(info.tid) for info in c.classes.values()
                    if c.is_subclass(info.key, key)]
            checks = " || ".join(f"{tmp}->_tid == {tid}" for tid in tids) or "0"
            return f"({tmp} = {obj_code}, ({checks}))", "bool"
        if name in module.functions:
            fn = module.functions[name]
            call_args = self.build_call_codes(fn, node, scope)
            return f"{fn.c_name}({', '.join(call_args)})", fn.return_type
        key = c.resolve_class_name(module, name)
        if key:
            return self.constructor_call(key, node, scope)
        if name in module.from_imports:
            target, orig = module.from_imports[name]
            if target != "math":
                dep = c.modules[target]
                if orig in dep.functions:
                    fn = dep.functions[orig]
                    call_args = self.build_call_codes(fn, node, scope)
                    return f"{fn.c_name}({', '.join(call_args)})", fn.return_type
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
                tmp, idx = self.temp("list"), self.temp("i")
                code = ("({ " + f"Dict *_d{tmp} = {codes[0]}; "
                        f"List *{tmp} = py_list_new(); "
                        f"for (long long {idx} = 0; {idx} < _d{tmp}->len; {idx}++) "
                        f"py_list_append_s({tmp}, _d{tmp}->data[{idx}].key); "
                        f"{tmp}; }})")
                return code, make_list("str")
            result_t = c.builtin_type(name, node, scope)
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
                        f"py_list_add_unique({tmp}, 2, 0, 0.0, "
                        f"_d{tmp}->data[{idx}].key, NULL); {tmp}; }})")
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
            if types[0] == "str":
                return f"((long long)strlen({codes[0]}))", "int"
            return f"({codes[0]}->len)", "int"
        if name == "int":
            if types[0] == "str":
                return f"strtoll({codes[0]}, NULL, 10)", "int"
            return f"((long long)({codes[0]}))", "int"
        if name == "float":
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
            return f"py_open_file({codes[0]}, {mode})", "file"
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
            return f"((long long)(unsigned char)({codes[0]})[0])", "int"
        if name in ("hex", "oct", "bin"):
            base, prefix = {"hex": (16, "0x"), "oct": (8, "0o"),
                            "bin": (2, "0b")}[name]
            return f'py_int_base({codes[0]}, {base}, "{prefix}")', "str"
        if name == "abs":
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
                if elem_t not in ("int", "float", "bool", "str"):
                    raise CompileError(
                        f"sorted() of {elem_t} needs a key function", node)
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
        return (f"new_{info.module.prefix}_{info.name}({', '.join(call_args)})",
                "class:" + key)

    def math_call(self, name, codes, node):
        return_t, c_fn = MATH_FUNCS[name]
        if name in ("floor", "ceil", "trunc"):
            return f"((long long){name}({codes[0]}))", "int"
        if name in ("isinf", "isnan"):
            return f"({name}({codes[0]}) != 0)", "bool"
        return f"{c_fn}({', '.join(codes)})", return_t

    def gen_method_call(self, node, scope):
        c = self.c
        func = node.func
        attr = func.attr
        obj = func.value
        # super().method(...)
        if isinstance(obj, ast.Call) and isinstance(obj.func, ast.Name) \
                and obj.func.id == "super":
            fn = scope.function
            base_key = c.classes[fn.owner_class].base_key
            defining, method = c.find_method(base_key, attr)
            if method is None:
                raise CompileError(f"base class has no method {attr!r}", node)
            self_code = f"v_{fn.params[0]}"
            if method.is_static:
                call_args = self.build_call_codes(method, node, scope)
                return f"{method.c_name}({', '.join(call_args)})", method.return_type
            call_args = [f"(struct {defining.struct_name} *)({self_code})"] + \
                self.build_call_codes(method, node, scope, skip_self=True)
            return f"{method.c_name}({', '.join(call_args)})", method.return_type
        # module.func(...) / module.Class(...) / math.func(...)
        if isinstance(obj, ast.Name) and obj.id in scope.module.imports:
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
                return f"{fn.c_name}({', '.join(call_args)})", fn.return_type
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
                if method.is_static:
                    call_args = self.build_call_codes(method, node, scope)
                    return f"{method.c_name}({', '.join(call_args)})", method.return_type
                # unbound: first argument is self
                call_args = self.build_call_codes(method, node, scope)
                return f"{method.c_name}({', '.join(call_args)})", method.return_type
        args = [self.gen_expr(a, scope) for a in node.args]
        codes = [a[0] for a in args]
        types = [a[1] for a in args]
        obj_code, obj_t = self.gen_expr(obj, scope)
        if is_list(obj_t):
            return self.gen_list_method(obj_code, obj_t, attr, node, scope,
                                        codes, types)
        if obj_t == "str":
            return self.gen_str_method(obj_code, attr, node, scope, codes, types)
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
        if obj_t == "file":
            if attr == "read":
                return f"py_file_read_all({obj_code})", "str"
            if attr == "readline":
                return f"py_file_readline({obj_code})", "str"
            if attr == "readlines":
                tmp, line = self.temp("lines"), self.temp("line")
                code = ("({ " + f"List *{tmp} = py_list_new(); char *{line}; "
                        f"while (({line} = py_file_readline({obj_code}))[0] != '\\0') "
                        f"py_list_append_s({tmp}, {line}); {tmp}; }})")
                return code, make_list("str")
            if attr == "write":
                tmp = self.temp("str")
                self.extra_decl(f"char *{tmp};")
                return (f"({tmp} = {codes[0]}, "
                        f"(long long)fwrite({tmp}, 1, strlen({tmp}), {obj_code}))"), "int"
            if attr == "close":
                return f"((void)fclose({obj_code}))", "void"
            raise CompileError(f"unsupported file method .{attr}()", node)
        if is_dict(obj_t):
            return self.gen_dict_method(obj_code, obj_t, attr, codes, types, node)
        if is_class(obj_t):
            _, method = c.find_method(class_key(obj_t), attr)
            if method is None:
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

    def gen_str_method(self, obj_code, attr, node, scope, codes, types):
        if attr in ("upper", "lower", "title", "capitalize"):
            return f"py_str_{attr}({obj_code})", "str"
        if attr in ("strip", "lstrip", "rstrip"):
            chars = codes[0] if codes else "NULL"
            left = "1" if attr in ("strip", "lstrip") else "0"
            right = "1" if attr in ("strip", "rstrip") else "0"
            return f"py_str_strip({obj_code}, {chars}, {left}, {right})", "str"
        if attr == "split":
            sep = codes[0] if codes else "NULL"
            return f"py_str_split({obj_code}, {sep})", make_list("str")
        if attr == "join":
            return f"py_str_join({obj_code}, {codes[0]})", "str"
        if attr in ("startswith", "endswith"):
            return f"py_str_{attr}({obj_code}, {codes[0]})", "bool"
        if attr in ("isdigit", "isalpha", "isalnum", "isspace"):
            return f"py_str_{attr}({obj_code})", "bool"
        if attr == "islower":
            return (f"(strcmp({obj_code}, py_str_lower({obj_code})) == 0 && "
                    f"py_str_isalpha({obj_code}))"), "bool"
        if attr == "isupper":
            return (f"(strcmp({obj_code}, py_str_upper({obj_code})) == 0 && "
                    f"py_str_isalpha({obj_code}))"), "bool"
        if attr == "find":
            return f"py_str_find({obj_code}, {codes[0]})", "int"
        if attr == "rfind":
            tmp, idx, found = self.temp("str"), self.temp("i"), self.temp("found")
            code = ("({ " + f"char *{tmp} = {obj_code}; long long {found} = -1; "
                    f"for (long long {idx} = 0; {tmp}[{idx}]; {idx}++) "
                    f"if (strncmp({tmp} + {idx}, {codes[0]}, strlen({codes[0]})) == 0) "
                    f"{found} = {idx}; {found}; }})")
            return code, "int"
        if attr == "index":
            tmp = self.temp("idx")
            self.extra_decl(f"long long {tmp};")
            return (f"({tmp} = py_str_find({obj_code}, {codes[0]}), "
                    f"{tmp} < 0 ? (py_die(\"ValueError: substring not found\"), -1) "
                    f": {tmp})"), "int"
        if attr == "count":
            return f"py_str_count({obj_code}, {codes[0]})", "int"
        if attr == "replace":
            return f"py_str_replace({obj_code}, {codes[0]}, {codes[1]})", "str"
        if attr in ("ljust", "rjust", "center", "zfill"):
            mode = {"ljust": 0, "rjust": 1, "center": 2, "zfill": 1}[attr]
            fill = codes[1] if len(codes) == 2 else ('"0"' if attr == "zfill" else '" "')
            return f"py_str_pad({obj_code}, {codes[0]}, {fill}, {mode})", "str"
        raise CompileError(f"unsupported str method .{attr}()", node)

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
        suffix = {"float": "f", "str": "s"}.get(value_t, "i")
        if attr == "get":
            return (f"py_dict_getdef_{suffix}({obj_code}, {codes[0]}, "
                    f"{self.cast(codes[1], types[1], value_t)})"), value_t
        if attr == "copy":
            return f"py_dict_copy({obj_code})", obj_t
        if attr == "update":
            return f"py_dict_update({obj_code}, {codes[0]})", "void"
        if attr == "clear":
            return f"py_dict_clear({obj_code})", "void"
        if attr in ("pop", "setdefault"):
            tmp_d, tmp_k, tmp_r = self.temp("dict"), self.temp("key"), self.temp("res")
            self.extra_decl(f"Dict *{tmp_d};")
            self.extra_decl(f"char *{tmp_k};")
            if attr == "pop":
                self.extra_decl(f"{c_type(value_t)} {tmp_r};")
            default = self.cast(codes[1], types[1], value_t)
            if attr == "pop":
                code = (f"({tmp_d} = {obj_code}, {tmp_k} = {codes[0]}, "
                        f"py_dict_contains({tmp_d}, {tmp_k}) "
                        f"? ({tmp_r} = py_dict_get_{suffix}({tmp_d}, {tmp_k}), "
                        f"py_dict_del({tmp_d}, {tmp_k}), {tmp_r}) : {default})")
            else:
                code = (f"({tmp_d} = {obj_code}, {tmp_k} = {codes[0]}, "
                        f"py_dict_contains({tmp_d}, {tmp_k}) "
                        f"? py_dict_get_{suffix}({tmp_d}, {tmp_k}) "
                        f": (py_dict_set_{suffix}({tmp_d}, {tmp_k}, {default}), "
                        f"py_dict_get_{suffix}({tmp_d}, {tmp_k})))")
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
