# pyaot — a Python ahead-of-time compiler

`pyaot` compiles a subset of Python **ahead of time** to a native
executable: Python source → C11 → `cc`/`gcc`/`clang` → machine code.
The compiler itself is written in Python using only the standard library
(`ast`); there are no third-party dependencies. The compiled program does
not need a Python interpreter.

## Usage

```sh
cd ~/workspace/pyaot
python3 -m pyaot examples/fibonacci.py -o fibonacci
./fibonacci

python3 -m pyaot examples/primes.py -o primes --emit-c   # also writes primes.c
python3 -m pyaot examples/fizzbuzz.py --emit-c -          # print generated C, don't build
python3 -m pyaot --help
```

Options: `-o/--output` (default: input name without `.py`),
`--emit-c [PATH]` (keep the generated C; `-` prints it and skips the
build), `--cc` (choose the C compiler), `-O{0,1,2,3,s}` (default `-O2`).
The C is compiled with `-std=c11 -Wall -Wextra -lm`.

## How it works

1. **Parse** — `ast.parse` from the Python standard library.
2. **Type inference** — a fixpoint pass over every module, function,
   method, and class field. Variable types come from assignments,
   function/method parameter types from call sites, return types from
   `return` expressions, and instance-field types from `self.x = ...`
   assignments. `int`/`float` mixing promotes to `float`. Annotations
   (`x: int = 0`, `def f(n: int) -> int:`, `d: dict[str, int]`,
   `items: list[Item]`) are honoured and can resolve anything inference
   cannot. Each variable/field has exactly one static type; assigning an
   incompatible type later is a compile error.
3. **C code generation** — typed variables become C locals/globals
   (`long long`, `double`, `int` for bool, `char *`, `List *`, `Dict *`,
   pointers to generated class structs), user functions/methods become C
   functions (with prototypes, so recursion and mutual recursion work;
   overridden methods get a dispatch function keyed on a type id), all
   imported modules are compiled into the same C file with mangled
   names, and a small runtime prelude implements Python semantics that
   C lacks: floor division/modulo with Python sign rules,
   `ZeroDivisionError`/`IndexError`/`KeyError` messages,
   shortest-round-trip float formatting matching CPython `repr`, string
   concatenation/repetition, and growable lists/dicts.
4. **Native build** — the system C compiler produces the executable.

## Supported subset

- **Types:** `int` (64-bit), `float` (double), `bool`, `str`,
  `list[V]` (homogeneous; `V` can be a scalar, `str`, a class, a dict,
  or another list), `dict[str, V]` (`V` is `int`/`float`/`bool`/`str`),
  `set[V]` (`V` is `int`/`float`/`bool`/`str`), tuples (heterogeneous,
  fixed length, no nesting), user classes, `None` (mainly for
  class/dict/list fields and variables, with `is None` checks), and
  file handles from `open()`. Annotations are honoured, including
  `typing` forms (`Optional[X]`, `Union[...]`, `List[X]`, `Dict[K, V]`,
  `X | None`, `Any` = inferred) and `from __future__ import annotations`
  (a no-op).
- **Literals & variables:** int/float/bool/string literals, assignment,
  multiple assignment, tuple unpacking (`a, b = b, a`, also from a tuple
  value or list), augmented assignment (incl. bitwise), annotations.
- **Operators:** `+ - * / // % ** & | ^ << >>` (Python semantics),
  unary `- + ~ not`, comparisons incl. chains, `in`/`not in`
  (list/str/dict/set/tuple), `and`/`or` operand-value semantics,
  conditional expressions, slices on lists/strings/tuples
  (`xs[1:3]`, `s[::-1]`, `xs[::2]`).
- **Strings:** concatenation, repetition, indexing/slicing, `len`,
  comparisons, iteration, f-strings with simple format specs, and
  methods: `upper lower title capitalize strip lstrip rstrip split
  join startswith endswith find rfind index count replace isdigit
  isalpha isalnum isspace islower isupper ljust rjust center zfill`.
- **Lists:** literals, `append extend insert pop remove index count
  sort` (incl. `reverse=`/`key=`), `reverse clear copy`, indexing/
  assignment, slicing, `len`, `in`, concatenation, repetition,
  iteration, printing, `list()`/`list(iterable)`.
- **Dicts (`dict[str, V]`):** literals, indexing (missing key raises
  `KeyError`), assignment/augmented assignment, `del`, `in`, `len`,
  `.get/.pop/.setdefault` (explicit default required), `.update`,
  `.clear`, `.copy`, `d1 | d2`, `d |= other`, `==`/`!=`, iteration over
  keys/`.keys()`/`.values()`/`.items()`, CPython-format printing.
- **Sets:** literals, `add remove discard update clear copy`,
  `union intersection difference symmetric_difference`,
  `issubset issuperset isdisjoint`, `| & - ^`, subset comparisons,
  `in`, `len`, iteration (insertion order), printing (`{1, 2}`,
  `set()` when empty), `set(iterable)`.
- **Tuples:** literals as values, constant indexing (any index for
  homogeneous tuples), unpacking, `len`, `in`, `count`, `index`,
  concatenation, iteration (homogeneous), `==`/`!=`, printing
  (`(1, 'a')`, `(5,)`), passing/returning.
- **Comprehensions:** list/dict/set comprehensions with multiple `for`
  clauses and `if` filters; generator expressions inside
  `sum/any/all/min/max/list(...)`.
- **Classes:** `__init__`, instance attributes, methods, passing/
  returning instances, class variables, single inheritance with
  override + dynamic dispatch, `super()`, `__str__`/`__repr__`,
  `__eq__` (used by `==`), `isinstance`, `@staticmethod`, `@property`
  (getter), `@dataclass` (generated `__init__`/`__repr__`/`__eq__`
  from annotated fields, with defaults), `@lru_cache`/`@cache`
  (accepted, no memoisation).
- **Functions:** positional/keyword arguments, default values
  (evaluated once at definition, mutable defaults shared like CPython),
  keyword-only parameters, `*args` (as `list[V]`), `**kwargs` (as
  `dict[str, V]`, homogeneous), `*list`/`**dict` call unpacking,
  recursion/mutual recursion, `global`, lambda assigned to a name
  (module or local, no captures) or passed to `sorted(key=...)` /
  `map` / `filter`.
- **Imports:** multi-file programs: sibling modules and local packages
  (`import helper`, `import pkg.mod as m`, `from pkg import name`,
  `from . import sub`, `from .mod import func`, `from ..mod import x`,
  re-exports through `__init__.py`). Modules compile into one C file
  with mangled names; module-level code runs once in dependency order.
  Circular imports are a compile error naming the cycle. Built-in
  shims: `math` (common functions/constants), `typing` and
  `__future__` (annotations, no-ops), `dataclasses` (`@dataclass`),
  `asyncio` (`run`/`sleep`, executed synchronously — see below).
- **Control flow:** `if`/`elif`/`else`, `while`, `for` over
  `range`/list/str/dict/set/tuple/`enumerate`/`zip`/dict views,
  `break`, `continue`, loop `else`, `pass`.
- **Exceptions:** `try`/`except` (builtin exception names, tuples,
  `as e` binds the message string), `else`, `finally`, `raise
  ValueError("msg")`, bare `raise` re-raise, `assert`. Runtime errors
  (`ZeroDivisionError`, `KeyError`, `IndexError`, …) are catchable.
- **`with` / files:** `open(path[, mode])`, `read`, `readline`,
  `readlines`, `write`, `close`; `with open(...) as f:` and
  `with obj as x:` for classes defining `__enter__`/`__exit__`.
  `input()` reads a line from stdin.
- **`async`/`yield` (synchronous subset):** `async def`/`await` execute
  sequentially in call order (`asyncio.run(coro)` runs it,
  `asyncio.sleep` is a no-op) — no concurrency. A function containing
  `yield`/`yield from` is evaluated eagerly and returns a `list` of the
  yielded values; iterating/`sum`/`list(...)` over it works.
- **Builtins:** `print` (`sep=`/`end=`), `len int float str bool repr
  abs min max round range isinstance list dict set frozenset tuple
  sum any all sorted reversed enumerate zip map filter chr ord hex
  oct bin open input`.

## Not supported (clear compile error with line number)

Nested functions/classes, closures (lambda captures), decorators other
than `@staticmethod`/`@property`/`@dataclass`/`@lru_cache`,
`@classmethod`, metaclasses, multiple inheritance, nested tuples,
tuple repetition, slice assignment, starred unpacking targets,
`str.format`, dicts with non-`str` keys or mixed value types, sets of
non-scalar elements, star imports, imports inside functions, and —
importantly — **external packages** (`aiohttp`, `requests`, `os`, …):
pyaot compiles only the program's own local modules plus the small
shims above. Compiling a program that depends on third-party/native
libraries would additionally need a Python runtime/FFI layer, which
pyaot does not have. Unsupported constructs are rejected during
compilation — never silently miscompiled. Example:

```text
$ python3 -m pyaot tests/errors/import_unknown.py -o x
pyaot: error: tests/errors/import_unknown.py:line 1: cannot import 'os': no local module file found ...
```

## Known semantic differences from CPython

- Integers are 64-bit; overflow wraps instead of growing to bigint.
- `int ** int` with a negative exponent is a runtime error.
- Mixed `int`/`float` in containers, `min`/`max`, `and`/`or` promotes
  to `float` (`[1.5, 2]` prints `[1.5, 2.0]`).
- Annotations act as compiler directives and convert; CPython ignores
  them. Variables/fields are default-initialised instead of raising
  `NameError`/`AttributeError` when read before assignment.
- `dict.get`/`pop`/`setdefault` require an explicit default.
- Instance fields are static (assigned somewhere in the program text);
  no dynamic attribute addition. Printing an instance requires
  `__str__`; a list of instances prints via `__repr__` or `__str__`.
- `reversed()` returns a list (or string), not an iterator;
  `enumerate`/`zip`/`map`/`filter` results are materialised lists.
  Set iteration order is insertion order, not hash order.
- Generators are eager lists: infinite generators never terminate,
  `next()` is not supported, and side effects happen at call time.
  `async` code runs sequentially; there is no event loop, task
  concurrency, or cancellation.
- `with` exit/`close` runs after the body on the normal path only; if
  the body raises, it is skipped. `return`/`break`/`continue` inside
  `try`/`finally` is rejected. `except ... as e` binds a string (the
  message), not an exception object.
- `@lru_cache` is ignored (no memoisation). `@property` has no setter.
- Memory is not freed; uncaught runtime errors print a Python-style
  message to stderr and exit 1 (no traceback).

## Examples & tests

`examples/` contains `fibonacci.py` (recursion), `fizzbuzz.py`,
`primes.py` (sieve), `floats_strings.py`, `wordcount.py` (dicts),
`classes.py` (inheritance, `super()`, `__str__`, dispatch), and
`multifile/` (a two-module program: `main.py` + `helper.py`).
`tests/cases/` additionally covers kwargs/defaults/`*args`/`**kwargs`,
tuples/sets/slices, comprehensions, exceptions, str/list/set methods,
dataclasses/`with`/files, generators/async, and a local package with
relative imports.

```sh
python3 tests/run_tests.py        # add -v to see program output
```

The test runner compiles every example and every program in
`tests/cases/` (a subdirectory with a `main.py` is a multi-file
program), runs the native binary, and diffs its output against
CPython; programs in `tests/errors/` must be rejected with a line
number in the error message.

## Layout

```text
pyaot/
  pyaot/__main__.py    CLI (python3 -m pyaot ...)
  pyaot/compiler.py    parser front-end, type inference, C codegen, cc driver
  examples/            sample programs
  tests/run_tests.py   test runner (native vs CPython diff)
  tests/cases/         programs that must compile and match CPython
  tests/errors/        programs that must be rejected
```
