"""pyaot: a small ahead-of-time compiler for a subset of Python.

Pipeline: Python source -> ast.parse -> type inference -> C11 codegen -> cc.
No third-party dependencies.
"""
from __future__ import annotations

import ast
import math
import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field

# Types: 'int' (long long), 'float' (double), 'bool' (int 0/1),
# 'str' (char *), 'list' (IntList *, a heap list of long long),
# 'void', 'unknown' (not yet inferred).
NUMERIC = {"int", "float", "bool"}
C_TYPE = {
    "int": "long long",
    "float": "double",
    "bool": "int",
    "str": "char *",
    "list": "IntList *",
    "void": "void",
}
C_ZERO = {"int": "0", "float": "0.0", "bool": "0", "str": "NULL", "list": "NULL"}
ANNOTATIONS = {"int": "int", "float": "float", "bool": "bool", "str": "str",
               "list": "list"}
BUILTINS = {"print", "len", "int", "float", "str", "bool", "abs", "min",
            "max", "range", "round"}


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
    return None


@dataclass
class Function:
    name: str
    node: ast.FunctionDef
    params: list = field(default_factory=list)       # list[str]
    param_types: dict = field(default_factory=dict)  # name -> type
    return_type: str = "unknown"
    locals: dict = field(default_factory=dict)       # name -> type
    declared_globals: set = field(default_factory=set)


@dataclass
class Scope:
    """A function scope, or the module scope (function=None)."""
    function: Function | None
    vars: dict  # name -> type (module vars, or function locals+params)

    @property
    def name(self):
        return self.function.name if self.function else "<module>"


C_RUNTIME = r"""
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

#if defined(__GNUC__) || defined(__clang__)
#define PYAOT_UNUSED __attribute__((unused))
#else
#define PYAOT_UNUSED
#endif

typedef struct {
    long long *data;
    long long len;
    long long cap;
} IntList;

static PYAOT_UNUSED void py_die(const char *msg) {
    fprintf(stderr, "%s\n", msg);
    exit(1);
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
static PYAOT_UNUSED IntList *py_list_new(void) {
    IntList *l = (IntList *)malloc(sizeof(IntList));
    if (!l) py_die("MemoryError");
    l->data = NULL; l->len = 0; l->cap = 0;
    return l;
}
static PYAOT_UNUSED void py_list_append(IntList *l, long long v) {
    if (l->len == l->cap) {
        l->cap = l->cap ? l->cap * 2 : 8;
        l->data = (long long *)realloc(l->data, sizeof(long long) * (size_t)l->cap);
        if (!l->data) py_die("MemoryError");
    }
    l->data[l->len++] = v;
}
static PYAOT_UNUSED long long py_list_get(IntList *l, long long i) {
    if (i < 0) i += l->len;
    if (i < 0 || i >= l->len) py_die("IndexError: list index out of range");
    return l->data[i];
}
static PYAOT_UNUSED void py_list_set(IntList *l, long long i, long long v) {
    if (i < 0) i += l->len;
    if (i < 0 || i >= l->len) py_die("IndexError: list assignment index out of range");
    l->data[i] = v;
}
static PYAOT_UNUSED int py_list_contains(IntList *l, long long v) {
    for (long long i = 0; i < l->len; i++) if (l->data[i] == v) return 1;
    return 0;
}
static PYAOT_UNUSED IntList *py_list_concat(IntList *a, IntList *b) {
    IntList *r = py_list_new();
    for (long long i = 0; i < a->len; i++) py_list_append(r, a->data[i]);
    for (long long i = 0; i < b->len; i++) py_list_append(r, b->data[i]);
    return r;
}
static PYAOT_UNUSED void py_print_list(IntList *l) {
    printf("[");
    for (long long i = 0; i < l->len; i++)
        printf(i ? ", %lld" : "%lld", l->data[i]);
    printf("]");
}
static PYAOT_UNUSED char *py_list_to_str(IntList *l) {
    size_t cap = 64, n = 0;
    char *buf = (char *)malloc(cap);
    if (!buf) py_die("MemoryError");
    buf[0] = '\0';
    for (long long i = -1; i < l->len; i++) {
        char piece[40];
        if (i < 0) snprintf(piece, sizeof piece, "[");
        else snprintf(piece, sizeof piece, i ? ", %lld" : "%lld", l->data[i]);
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


def annotation_type(node, owner):
    if node is None:
        return None
    if isinstance(node, ast.Name) and node.id in ANNOTATIONS:
        return ANNOTATIONS[node.id]
    if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name) \
            and node.value.id == "list":
        return "list"  # list[int]; element type checked elsewhere
    raise CompileError(
        f"unsupported type annotation for {owner}; use int, float, bool, str or list",
        node)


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
    def __init__(self, source, filename="<input>"):
        self.filename = filename
        try:
            self.tree = ast.parse(source, filename=filename)
        except SyntaxError as e:
            raise CompileError(f"syntax error: {e.msg} (line {e.lineno})") from e
        self.functions = {}      # name -> Function
        self.module_vars = {}    # name -> type
        self.globals = set()     # module vars stored as C globals
        self.changed = False
        self.temp_id = 0
        self.loop_stack = []     # else-flag C name or None, per loop

    # ---------- collection ----------
    def collect(self):
        for stmt in self.tree.body:
            if isinstance(stmt, ast.FunctionDef):
                self.collect_function(stmt)
        # Module-level assigned names.
        for stmt in self.tree.body:
            if not isinstance(stmt, ast.FunctionDef):
                for node in ast.walk(stmt):
                    if isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                        targets = node.targets if isinstance(node, ast.Assign) \
                            else [node.target]
                        for t in targets:
                            for name in target_names(t):
                                self.module_vars.setdefault(name, "unknown")
                    elif isinstance(node, ast.For):
                        for name in target_names(node.target):
                            self.module_vars.setdefault(name, "unknown")
        # A module var referenced (not shadowed) inside a function, or
        # declared `global` there, becomes a C global.
        for fn in self.functions.values():
            referenced = {n.id for n in ast.walk(fn.node)
                          if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
            for name in referenced:
                if name in self.module_vars and name not in fn.locals \
                        and name not in fn.params:
                    self.globals.add(name)
            self.globals |= (fn.declared_globals & set(self.module_vars))

    def collect_function(self, node):
        if node.name in BUILTINS:
            raise CompileError(f"redefining builtin {node.name!r} is not supported", node)
        if node.name in self.functions:
            raise CompileError(f"duplicate function definition {node.name!r}", node)
        if node.decorator_list:
            raise CompileError("decorators are not supported", node)
        args = node.args
        if args.vararg or args.kwarg or args.kwonlyargs or args.posonlyargs:
            raise CompileError(
                "*args/**kwargs/keyword-only parameters are not supported", node)
        if args.defaults:
            raise CompileError("default parameter values are not supported", node)
        fn = Function(name=node.name, node=node)
        fn.params = [a.arg for a in args.args]
        for a in args.args:
            fn.param_types[a.arg] = annotation_type(a.annotation, a.arg) or "unknown"
        fn.return_type = annotation_type(node.returns, "return value") or "unknown"
        for sub in ast.walk(node):
            if isinstance(sub, ast.Global):
                fn.declared_globals.update(sub.names)
        for sub in ast.walk(node):
            if isinstance(sub, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                targets = sub.targets if isinstance(sub, ast.Assign) else [sub.target]
                for t in targets:
                    for name in target_names(t):
                        if name not in fn.declared_globals and name not in fn.params:
                            fn.locals.setdefault(name, "unknown")
            elif isinstance(sub, ast.For):
                for name in target_names(sub.target):
                    if name not in fn.declared_globals and name not in fn.params:
                        fn.locals.setdefault(name, "unknown")
        self.functions[node.name] = fn

    # ---------- type inference ----------
    def set_type(self, table, name, new_type, node, what="variable"):
        if new_type in (None, "unknown"):
            return
        if new_type == "void":
            raise CompileError(f"cannot assign the result of a void call/None to {what} {name!r}", node)
        old = table.get(name, "unknown")
        merged = promote(old, new_type)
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
                return self.module_vars
            if name in scope.function.params:
                return scope.function.param_types
            return scope.function.locals
        return self.module_vars

    def lookup_type(self, scope, name):
        if scope.function is not None:
            fn = scope.function
            if name in fn.params:
                return fn.param_types[name]
            if name in fn.locals and name not in fn.declared_globals:
                return fn.locals[name]
        return self.module_vars.get(name, "unknown")

    def infer(self):
        module_scope = Scope(None, self.module_vars)
        for _ in range(40):
            self.changed = False
            self.infer_stmts(self.tree.body, module_scope)
            for fn in self.functions.values():
                self.infer_stmts(fn.node.body, Scope(fn, fn.locals))
            if not self.changed:
                break
        # Defaults for anything inference could not pin down.
        for fn in self.functions.values():
            for p in fn.params:
                if fn.param_types[p] == "unknown":
                    fn.param_types[p] = "int"
            if fn.return_type == "unknown":
                fn.return_type = "void"

    def infer_stmts(self, stmts, scope):
        for stmt in stmts:
            self.infer_stmt(stmt, scope)

    def infer_stmt(self, node, scope):
        if isinstance(node, ast.FunctionDef):
            if scope.function is not None:
                raise CompileError("nested function definitions are not supported", node)
            return  # body inferred in its own scope
        if isinstance(node, ast.Assign):
            self.infer_assign(node.targets, node.value, scope, node)
        elif isinstance(node, ast.AnnAssign):
            ann = annotation_type(node.annotation, "variable")
            if not isinstance(node.target, ast.Name):
                raise CompileError("annotated assignment target must be a name", node)
            self.set_type(self.var_table(scope, node.target.id),
                          node.target.id, ann, node)
            if node.value is not None:
                t = self.expr_type(node.value, scope)
                self.set_type(self.var_table(scope, node.target.id),
                              node.target.id, t, node)
        elif isinstance(node, ast.AugAssign):
            vt = self.expr_type(node.value, scope)
            if isinstance(node.target, ast.Name):
                cur = self.lookup_type(scope, node.target.id)
                result = self.binop_type(cur, node.op, vt, node)
                self.set_type(self.var_table(scope, node.target.id),
                              node.target.id, result, node)
            elif isinstance(node.target, ast.Subscript):
                self.check_subscript_target(node.target, scope)
                if vt not in ("int", "bool", "unknown"):
                    raise CompileError("list elements are int; augmented value must be int", node)
            else:
                raise CompileError("unsupported augmented assignment target", node)
        elif isinstance(node, (ast.If, ast.While)):
            self.expr_type(node.test, scope)
            self.infer_stmts(node.body, scope)
            self.infer_stmts(node.orelse, scope)
        elif isinstance(node, ast.For):
            elem = self.for_elem_type(node, scope)
            if not isinstance(node.target, ast.Name):
                raise CompileError("for-loop target must be a single name", node)
            self.set_type(self.var_table(scope, node.target.id),
                          node.target.id, elem, node)
            self.infer_stmts(node.body, scope)
            self.infer_stmts(node.orelse, scope)
        elif isinstance(node, ast.Return):
            if scope.function is None:
                raise CompileError("return outside a function", node)
            if node.value is not None:
                t = self.expr_type(node.value, scope)
                fn = scope.function
                merged = promote(fn.return_type, t)
                if merged is None:
                    raise CompileError(
                        f"conflicting return types in {fn.name!r}: "
                        f"{fn.return_type} vs {t}", node)
                if merged != fn.return_type:
                    fn.return_type = merged
                    self.changed = True
        elif isinstance(node, ast.Expr):
            self.expr_type(node.value, scope)
        elif isinstance(node, (ast.Break, ast.Continue, ast.Pass, ast.Global)):
            pass
        else:
            raise CompileError(
                f"unsupported construct: {type(node).__name__} statement", node)

    def infer_assign(self, targets, value, scope, node):
        if isinstance(value, ast.Tuple):
            if len(targets) != 1 or not isinstance(targets[0], (ast.Tuple, ast.List)):
                raise CompileError(
                    "tuple values are only supported for unpacking assignment", node)
            if len(targets[0].elts) != len(value.elts):
                raise CompileError("unpacking assignment length mismatch", node)
            for target, elt in zip(targets[0].elts, value.elts):
                self.infer_assign([target], elt, scope, node)
            return
        t = self.expr_type(value, scope)
        for target in targets:
            if isinstance(target, ast.Name):
                if target.id in BUILTINS or target.id in self.functions:
                    raise CompileError(f"assigning to {target.id!r} is not supported", node)
                self.set_type(self.var_table(scope, target.id), target.id, t, node)
            elif isinstance(target, ast.Subscript):
                self.check_subscript_target(target, scope)
                if t not in ("int", "bool", "unknown"):
                    raise CompileError("list elements are int; assigned value must be int", node)
            elif isinstance(target, (ast.Tuple, ast.List)):
                raise CompileError(
                    "unpacking requires a tuple literal on the right-hand side", node)
            else:
                raise CompileError(
                    f"unsupported assignment target: {type(target).__name__}", node)

    def check_subscript_target(self, node, scope):
        if isinstance(node.slice, ast.Slice):
            raise CompileError("slices are not supported", node)
        base = self.expr_type(node.value, scope)
        idx = self.expr_type(node.slice, scope)
        if base not in ("list", "unknown"):
            raise CompileError("only list[int] item assignment is supported", node)
        if idx not in ("int", "bool", "unknown"):
            raise CompileError("list index must be int", node)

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
        if t == "list":
            return "int"
        if t == "str":
            return "str"
        if t == "unknown":
            return "unknown"
        raise CompileError(f"cannot iterate over {t}; use range(), a list, or a string", node)

    def binop_type(self, lt, op, rt, node):
        if lt == "unknown" or rt == "unknown":
            # Still catch obviously-wrong combos once both are known later.
            return "unknown"
        if lt == "str" or rt == "str":
            if isinstance(op, ast.Add) and lt == rt == "str":
                return "str"
            if isinstance(op, ast.Mult) and {lt, rt} <= {"str", "int", "bool"}:
                return "str"
            raise CompileError(
                f"unsupported operation {type(op).__name__} on {lt} and {rt}", node)
        if lt == "list" or rt == "list":
            if isinstance(op, ast.Add) and lt == rt == "list":
                return "list"
            raise CompileError(
                f"unsupported operation {type(op).__name__} on {lt} and {rt} "
                "(only list + list)", node)
        if lt in NUMERIC and rt in NUMERIC:
            if isinstance(op, ast.Div):
                return "float"
            if isinstance(op, ast.Pow):
                return "int" if lt in ("int", "bool") and rt in ("int", "bool") else "float"
            if isinstance(op, (ast.Add, ast.Sub, ast.Mult, ast.FloorDiv, ast.Mod)):
                return promote(lt, rt)
            raise CompileError(
                f"unsupported operator {type(op).__name__} "
                "(supported: + - * / // % **)", node)
        raise CompileError(f"unsupported operands {lt} and {rt}", node)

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
                return "void"
            raise CompileError(f"unsupported literal: {type(v).__name__}", node)
        if isinstance(node, ast.Name):
            if node.id in self.functions:
                raise CompileError(
                    f"function {node.id!r} used as a value is not supported", node)
            if node.id in BUILTINS:
                raise CompileError(f"builtin {node.id!r} used as a value is not supported", node)
            return self.lookup_type(scope, node.id)
        if isinstance(node, ast.BinOp):
            lt = self.expr_type(node.left, scope)
            rt = self.expr_type(node.right, scope)
            return self.binop_type(lt, node.op, rt, node)
        if isinstance(node, ast.BoolOp):
            types = [self.expr_type(v, scope) for v in node.values]
            result = types[0]
            for t in types[1:]:
                merged = promote(result, t)
                if merged is None:
                    raise CompileError(
                        f"and/or operands have incompatible types {result} and {t}", node)
                result = merged
            return result
        if isinstance(node, ast.UnaryOp):
            t = self.expr_type(node.operand, scope)
            if isinstance(node.op, ast.Not):
                return "bool"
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
                    if rt not in ("list", "str", "unknown"):
                        raise CompileError("in operator needs a list or string on the right", node)
                elif isinstance(op, (ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE)):
                    if lt != "unknown" and rt != "unknown" and promote(lt, rt) is None:
                        raise CompileError(f"cannot compare {lt} with {rt}", node)
                else:
                    raise CompileError(
                        f"unsupported comparison {type(op).__name__} (is/is not not supported)", node)
            return "bool"
        if isinstance(node, ast.IfExp):
            self.expr_type(node.test, scope)
            bt = self.expr_type(node.body, scope)
            ot = self.expr_type(node.orelse, scope)
            merged = promote(bt, ot)
            if merged is None:
                raise CompileError(f"conditional expression branches: {bt} vs {ot}", node)
            return merged
        if isinstance(node, ast.Call):
            return self.call_type(node, scope)
        if isinstance(node, ast.List):
            for elt in node.elts:
                t = self.expr_type(elt, scope)
                if t not in ("int", "bool", "unknown"):
                    raise CompileError(
                        f"only list[int] is supported, found element of type {t}", elt)
            return "list"
        if isinstance(node, ast.Subscript):
            if isinstance(node.slice, ast.Slice):
                raise CompileError("slices are not supported", node)
            base = self.expr_type(node.value, scope)
            idx = self.expr_type(node.slice, scope)
            if idx not in ("int", "bool", "unknown"):
                raise CompileError("index must be int", node)
            if base == "list":
                return "int"
            if base == "str":
                return "str"
            if base == "unknown":
                return "unknown"
            raise CompileError(f"cannot index {base}", node)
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

    def call_type(self, node, scope):
        func = node.func
        # list.append(x)
        if isinstance(func, ast.Attribute):
            if func.attr != "append":
                raise CompileError(
                    f"unsupported method .{func.attr}() (only list.append is supported)", node)
            base = self.expr_type(func.value, scope)
            if base not in ("list", "unknown"):
                raise CompileError(".append() is only supported on list[int]", node)
            if len(node.args) != 1 or node.keywords:
                raise CompileError("list.append() takes exactly one argument", node)
            t = self.expr_type(node.args[0], scope)
            if t not in ("int", "bool", "unknown"):
                raise CompileError("list elements are int; append argument must be int", node)
            return "void"
        if not isinstance(func, ast.Name):
            raise CompileError("unsupported call target", node)
        name = func.id
        if name in self.functions:
            fn = self.functions[name]
            if node.keywords:
                raise CompileError(f"keyword arguments in call to {name!r} are not supported", node)
            if len(node.args) != len(fn.params):
                raise CompileError(
                    f"{name}() takes {len(fn.params)} argument(s), got {len(node.args)}", node)
            for param, arg in zip(fn.params, node.args):
                t = self.expr_type(arg, scope)
                self.set_type(fn.param_types, param, t, node, what="parameter")
            return fn.return_type
        if name not in BUILTINS:
            raise CompileError(f"call to undefined function {name!r}", node)
        return self.builtin_type(name, node, scope)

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
        if kwargs:
            raise CompileError(f"keyword arguments to {name}() are not supported", node)
        types = [self.expr_type(a, scope) for a in args]
        if name == "range":
            raise CompileError("range() is only supported as a for-loop iterable", node)
        if name == "len":
            if len(args) != 1 or types[0] not in ("str", "list", "unknown"):
                raise CompileError("len() takes one string or list argument", node)
            return "int"
        if name in ("int", "float", "str", "bool"):
            if len(args) != 1:
                raise CompileError(f"{name}() takes exactly one argument in pyaot", node)
            if types[0] == "void":
                raise CompileError(f"{name}() of a void call/None", node)
            return name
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

    def temp(self, prefix="t"):
        self.temp_id += 1
        return f"_{prefix}{self.temp_id}"

    def emit(self, indent, text=""):
        self.lines.append("    " * indent + text if text else "")

    # ---------- names ----------
    def c_name(self, scope, name, node):
        c = self.c
        if scope.function is not None:
            fn = scope.function
            if name in fn.params or (name in fn.locals
                                     and name not in fn.declared_globals):
                return f"v_{name}"
            if name in c.module_vars:
                return f"g_{name}"
        else:
            if name in c.globals:
                return f"g_{name}"
            if name in c.module_vars:
                return f"v_{name}"
        raise CompileError(f"undefined name {name!r}", node)

    def declared_type(self, scope, name, node):
        t = self.c.lookup_type(scope, name)
        if t == "unknown":
            raise CompileError(
                f"cannot infer the type of {name!r}; add an annotation "
                f"like `{name}: int = ...`", node)
        return t

    # ---------- program ----------
    def generate(self):
        c = self.c
        self.lines.append("/* Generated by pyaot from Python source. */")
        self.lines.append(C_RUNTIME)
        for name in sorted(c.globals):
            t = c.module_vars[name]
            if t == "unknown":
                raise CompileError(f"cannot infer the type of global {name!r}")
            init = '""' if t == "str" else C_ZERO[t]
            self.lines.append(f"static {C_TYPE[t]} g_{name} = {init};")
        if c.globals:
            self.lines.append("")
        for fn in c.functions.values():
            self.lines.append(self.signature(fn) + ";")
        if c.functions:
            self.lines.append("")
        for fn in c.functions.values():
            self.gen_function(fn)
            self.lines.append("")
        self.gen_main()
        return "\n".join(self.lines) + "\n"

    def signature(self, fn):
        params = ", ".join(
            f"{C_TYPE[fn.param_types[p]]} v_{p}" for p in fn.params) or "void"
        return f"static {C_TYPE[fn.return_type]} fn_{fn.name}({params})"

    def gen_function(self, fn):
        scope = Scope(fn, fn.locals)
        body_lines = self._capture_body(lambda: self.gen_stmts(fn.node.body, scope, 1))
        self.lines.append(self.signature(fn) + " {")
        for name, t in fn.locals.items():
            if t == "unknown":
                raise CompileError(
                    f"cannot infer the type of local {name!r} in {fn.name}(); "
                    "add an annotation", fn.node)
            init = "py_list_new()" if t == "list" else ('""' if t == "str" else C_ZERO[t])
            self.emit(1, f"{C_TYPE[t]} v_{name} = {init};")
        for decl in self._extra_decls:
            self.emit(1, decl)
        self.lines.extend(body_lines)
        if fn.return_type != "void":
            self.emit(1, f"return {C_ZERO[fn.return_type]};")
        self.lines.append("}")

    def _capture_body(self, gen):
        saved, self.lines = self.lines, []
        self._extra_decls = []
        try:
            gen()
            return self.lines
        finally:
            body, self.lines = self.lines, saved
            self._captured_body = body

    def gen_main(self):
        c = self.c
        scope = Scope(None, c.module_vars)
        body = [s for s in c.tree.body if not isinstance(s, ast.FunctionDef)]
        body_lines = self._capture_body(lambda: self.gen_stmts(body, scope, 1))
        self.lines.append("int main(void) {")
        for name, t in c.module_vars.items():
            if name in c.globals:
                if t == "list":
                    self.emit(1, f"if (!g_{name}) g_{name} = py_list_new();")
                continue
            if t == "unknown":
                raise CompileError(
                    f"cannot infer the type of variable {name!r}; add an annotation")
            init = "py_list_new()" if t == "list" else ('""' if t == "str" else C_ZERO[t])
            self.emit(1, f"{C_TYPE[t]} v_{name} = {init};")
        for decl in self._extra_decls:
            self.emit(1, decl)
        self.lines.extend(body_lines)
        self.emit(1, "return 0;")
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
        if isinstance(node, ast.Expr):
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
            if node.value is None:
                self.emit(indent, "return;")
            else:
                code, _ = self.gen_expr(node.value, scope)
                self.emit(indent, f"return {code};")
        elif isinstance(node, ast.Break):
            if not self.loop_stack:
                raise CompileError("break outside a loop", node)
            flag = self.loop_stack[-1]
            if flag:
                self.emit(indent, f"{flag} = 0;")
            self.emit(indent, "break;")
        elif isinstance(node, ast.Continue):
            if not self.loop_stack:
                raise CompileError("continue outside a loop", node)
            self.emit(indent, "continue;")
        elif isinstance(node, (ast.Pass, ast.Global)):
            self.emit(indent, ";")
        elif isinstance(node, ast.FunctionDef):
            raise CompileError("nested function definitions are not supported", node)
        else:
            raise CompileError(
                f"unsupported construct: {type(node).__name__} statement", node)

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
        var = node.target.id
        var_c = self.c_name(scope, var, node.target)
        it = node.iter
        if isinstance(it, ast.Call) and isinstance(it.func, ast.Name) \
                and it.func.id == "range":
            codes = [self.gen_expr(a, scope)[0] for a in it.args]
            start, end, step = (["0", codes[0], "1"] if len(codes) == 1 else
                                [codes[0], codes[1], "1"] if len(codes) == 2 else codes)
            t_end, t_step = self.temp("end"), self.temp("step")
            self.emit(indent, "{")
            self.emit(indent + 1, f"long long {t_end} = {end};")
            self.emit(indent + 1, f"long long {t_step} = {step};")
            self.emit(indent + 1,
                      f'if ({t_step} == 0) py_die("ValueError: range() arg 3 must not be zero");')
            self.emit(indent + 1,
                      f"for ({var_c} = {start}; "
                      f"{t_step} > 0 ? {var_c} < {t_end} : {var_c} > {t_end}; "
                      f"{var_c} += {t_step}) {{")
            self.loop_stack.append(flag)
            self.gen_block(node.body, scope, indent + 2)
            self.loop_stack.pop()
            self.emit(indent + 1, "}")
            self.emit(indent, "}")
            return
        code, t = self.gen_expr(it, scope)
        t_list, t_idx = self.temp("iter"), self.temp("i")
        self.emit(indent, "{")
        if t == "list":
            self.emit(indent + 1, f"IntList *{t_list} = {code};")
            self.emit(indent + 1,
                      f"for (long long {t_idx} = 0; {t_idx} < {t_list}->len; {t_idx}++) {{")
            self.emit(indent + 2, f"{var_c} = {t_list}->data[{t_idx}];")
        elif t == "str":
            self.emit(indent + 1, f"char *{t_list} = {code};")
            self.emit(indent + 1,
                      f"for (long long {t_idx} = 0; {t_list}[{t_idx}] != '\\0'; {t_idx}++) {{")
            self.emit(indent + 2, f"{var_c} = py_str_index({t_list}, {t_idx});")
        else:
            raise CompileError(f"cannot iterate over {t}", node)
        self.loop_stack.append(flag)
        self.gen_block(node.body, scope, indent + 2)
        self.loop_stack.pop()
        self.emit(indent + 1, "}")
        self.emit(indent, "}")

    def gen_assign(self, targets, value, scope, indent, node):
        if isinstance(value, ast.Tuple):
            # Unpacking: evaluate all RHS values into temps first (swap-safe).
            target_elts = targets[0].elts
            temps = []
            self.emit(indent, "{")
            for elt in value.elts:
                code, t = self.gen_expr(elt, scope)
                tmp = self.temp()
                self.emit(indent + 1, f"{C_TYPE[t]} {tmp} = {code};")
                temps.append((tmp, t))
            for target, (tmp, t) in zip(target_elts, temps):
                self.assign_to(target, tmp, t, scope, indent + 1, node)
            self.emit(indent, "}")
            return
        code, t = self.gen_expr(value, scope)
        if len(targets) > 1:
            tmp = self.temp()
            self.emit(indent, "{")
            self.emit(indent + 1, f"{C_TYPE[t]} {tmp} = {code};")
            for target in targets:
                self.assign_to(target, tmp, t, scope, indent + 1, node)
            self.emit(indent, "}")
        else:
            self.assign_to(targets[0], code, t, scope, indent, node)

    def assign_to(self, target, code, t, scope, indent, node):
        if isinstance(target, ast.Name):
            self.emit(indent, f"{self.c_name(scope, target.id, target)} = {code};")
        elif isinstance(target, ast.Subscript):
            base, _ = self.gen_expr(target.value, scope)
            idx, _ = self.gen_expr(target.slice, scope)
            self.emit(indent, f"py_list_set({base}, {idx}, {code});")
        else:
            raise CompileError(
                f"unsupported assignment target: {type(target).__name__}", node)

    def gen_aug_assign(self, node, scope, indent):
        rhs, rt = self.gen_expr(node.value, scope)
        if isinstance(node.target, ast.Name):
            name = node.target.id
            lt = self.declared_type(scope, name, node.target)
            lhs = self.c_name(scope, name, node.target)
            self.emit(indent, f"{lhs} = {self.binop_code(lhs, lt, node.op, rhs, rt, node)};")
        elif isinstance(node.target, ast.Subscript):
            base, _ = self.gen_expr(node.target.value, scope)
            idx, _ = self.gen_expr(node.target.slice, scope)
            t_list, t_idx = self.temp("list"), self.temp("idx")
            self.emit(indent, "{")
            self.emit(indent + 1, f"IntList *{t_list} = {base};")
            self.emit(indent + 1, f"long long {t_idx} = {idx};")
            cur = f"py_list_get({t_list}, {t_idx})"
            new = self.binop_code(cur, "int", node.op, rhs, rt, node)
            self.emit(indent + 1, f"py_list_set({t_list}, {t_idx}, {new});")
            self.emit(indent, "}")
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
        for i, arg in enumerate(node.args):
            if i:
                self.emit(indent, f'printf("%s", {sep_code});')
            code, t = self.gen_expr(arg, scope)
            if t == "int":
                self.emit(indent, f'printf("%lld", {code});')
            elif t == "float":
                self.emit(indent, f'printf("%s", py_float_to_str({code}));')
            elif t == "bool":
                self.emit(indent, f'printf("%s", ({code}) ? "True" : "False");')
            elif t == "str":
                self.emit(indent, f'printf("%s", {code});')
            elif t == "list":
                self.emit(indent, f"py_print_list({code});")
            else:
                raise CompileError(f"cannot print value of type {t}", arg)
        self.emit(indent, f'printf("%s", {end_code});')

    def truthy(self, code, t):
        if t in NUMERIC:
            return f"({code} != 0)"
        if t == "str":
            return f"({code}[0] != '\\0')"
        if t == "list":
            return f"({code}->len != 0)"
        raise CompileError(f"value of type {t} has no truth value in pyaot")

    def to_str(self, code, t):
        if t == "str":
            return code
        if t == "int":
            return f"py_int_to_str({code})"
        if t == "float":
            return f"py_float_to_str({code})"
        if t == "bool":
            return f'(({code}) ? "True" : "False")'
        if t == "list":
            return f"py_list_to_str({code})"
        raise CompileError(f"cannot convert {t} to str")

    def binop_code(self, lc, lt, op, rc, rt, node):
        result = self.c.binop_type(lt, op, rt, node)
        if lt == "str" and rt == "str" and isinstance(op, ast.Add):
            return f"py_str_concat({lc}, {rc})"
        if isinstance(op, ast.Mult) and "str" in (lt, rt):
            s, n = (lc, rc) if lt == "str" else (rc, lc)
            return f"py_str_repeat({s}, {n})"
        if lt == "list" and rt == "list":
            return f"py_list_concat({lc}, {rc})"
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
        symbol = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*"}[type(op)]
        return f"({lc} {symbol} {rc})"

    def compare_code(self, lc, lt, op, rc, rt, node):
        if isinstance(op, (ast.In, ast.NotIn)):
            if rt == "list":
                code = f"py_list_contains({rc}, {lc})"
            elif rt == "str":
                code = f"(strstr({rc}, {lc}) != NULL)"
            else:
                raise CompileError("in operator needs a list or string on the right", node)
            return f"(!{code})" if isinstance(op, ast.NotIn) else code
        symbol = {ast.Eq: "==", ast.NotEq: "!=", ast.Lt: "<",
                  ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">="}[type(op)]
        if lt == "str" and rt == "str":
            return f"(strcmp({lc}, {rc}) {symbol} 0)"
        return f"({lc} {symbol} {rc})"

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
                raise CompileError("None is not supported as a value", node)
            raise CompileError(f"unsupported literal: {type(v).__name__}", node)
        if isinstance(node, ast.Name):
            t = self.declared_type(scope, node.id, node)
            return self.c_name(scope, node.id, node), t
        if isinstance(node, ast.BinOp):
            lc, lt = self.gen_expr(node.left, scope)
            rc, rt = self.gen_expr(node.right, scope)
            return self.binop_code(lc, lt, node.op, rc, rt, node), \
                c.binop_type(lt, node.op, rt, node)
        if isinstance(node, ast.BoolOp):
            codes = [self.gen_expr(v, scope) for v in node.values]
            result_t = c.expr_type(node, scope)
            code, t = codes[0]
            for next_code, _ in codes[1:]:
                if isinstance(node.op, ast.And):
                    code = f"({self.truthy(code, t)} ? {next_code} : {code})"
                else:
                    code = f"({self.truthy(code, t)} ? {code} : {next_code})"
                t = result_t
            return code, result_t
        if isinstance(node, ast.UnaryOp):
            code, t = self.gen_expr(node.operand, scope)
            if isinstance(node.op, ast.Not):
                return f"(!{self.truthy(code, t)})", "bool"
            if isinstance(node.op, ast.USub):
                return f"(-{code})", ("int" if t == "bool" else t)
            if isinstance(node.op, ast.UAdd):
                return f"(+{code})", ("int" if t == "bool" else t)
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
            return f"({self.truthy(tc, tt)} ? {bc} : {oc})", promote(bt, ot)
        if isinstance(node, ast.List):
            # Build via a helper expression: create list, append each element.
            # C comma expressions keep this usable inside larger expressions.
            tmp = self.temp("list")
            parts = [f"({tmp} = py_list_new())"]
            # tmp must be declared; use a static thread-local pool trick:
            # instead declare temps at function top via self.extra_decls.
            self.extra_decl(f"IntList *{tmp};")
            for elt in node.elts:
                code, _ = self.gen_expr(elt, scope)
                parts.append(f"py_list_append({tmp}, {code})")
            parts.append(tmp)
            return "(" + ", ".join(parts) + ")", "list"
        if isinstance(node, ast.Subscript):
            base, bt = self.gen_expr(node.value, scope)
            idx, _ = self.gen_expr(node.slice, scope)
            if bt == "list":
                return f"py_list_get({base}, {idx})", "int"
            if bt == "str":
                return f"py_str_index({base}, {idx})", "str"
            raise CompileError(f"cannot index {bt}", node)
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
                        vc = self.to_str(vc, vt)
                    code = f"py_str_concat({code}, {vc})"
            return code, "str"
        if isinstance(node, ast.Call):
            return self.gen_call(node, scope)
        raise CompileError(f"unsupported construct: {type(node).__name__} expression", node)

    def format_value(self, code, t, spec, node):
        # spec like .2f, 10, 010, .3g, 5.1f, %
        import re
        m = re.fullmatch(r"(\d+)?(?:\.(\d+))?([feg%])?", spec)
        if not m:
            raise CompileError(f"unsupported f-string format spec {spec!r}", node)
        width, prec, kind = m.group(1) or "", m.group(2), m.group(3)
        buf = self.temp("buf")
        self.extra_decl(f"char {buf}[128];")
        if kind in ("f", "e", "g", "%") or (prec is not None and t == "float"):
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
            return self.to_str(code, t)
        if t == "str":
            return (f"(snprintf({buf}, sizeof {buf}, \"%{width}s\", {code}), "
                    f"py_strdup({buf}))")
        raise CompileError(f"cannot format {t} with spec {spec!r}", node)

    def extra_decl(self, decl):
        if not hasattr(self, "_extra_decls"):
            self._extra_decls = []
        self._extra_decls.append(decl)

    def gen_call(self, node, scope):
        c = self.c
        func = node.func
        if isinstance(func, ast.Attribute):  # list.append(x)
            base, _ = self.gen_expr(func.value, scope)
            arg, _ = self.gen_expr(node.args[0], scope)
            return f"py_list_append({base}, {arg})", "void"
        if not isinstance(func, ast.Name):
            raise CompileError("unsupported call target", node)
        name = func.id
        if name in c.functions:
            fn = c.functions[name]
            args = [self.gen_expr(a, scope)[0] for a in node.args]
            return f"fn_{name}({', '.join(args)})", fn.return_type
        if name == "print":
            raise CompileError("print() can only be used as a statement", node)
        args = [self.gen_expr(a, scope) for a in node.args]
        codes = [a[0] for a in args]
        types = [a[1] for a in args]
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
            return self.to_str(codes[0], types[0]), "str"
        if name == "bool":
            return self.truthy(codes[0], types[0]), "bool"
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
            return f"({cmp_code} ? {codes[0]} : {codes[1]})", result_t
        if name == "round":
            if len(codes) == 1:
                return f"((long long)rint({codes[0]}))", "int"
            # round(x, n): scale, rint (banker's rounding, like Python), unscale
            return (f"(rint(({codes[0]}) * pow(10.0, {codes[1]})) "
                    f"/ pow(10.0, {codes[1]}))"), "float"
        if name == "range":
            raise CompileError("range() is only supported as a for-loop iterable", node)
        raise CompileError(f"call to undefined function {name!r}", node)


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
