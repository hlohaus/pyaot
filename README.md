# pyaot — a Python ahead-of-time compiler

`pyaot` compiles a subset of Python **ahead of time** to a native
executable: Python source → C11 → `cc`/`gcc`/`clang` → machine code.
The compiler itself is written in Python using only the standard library
(`ast`); there are no third-party dependencies. The compiled program does
not need a Python interpreter.

## Why pyaot

Ship a Python project as **one native executable** — no interpreter, no
virtualenv, no `pip install` on the target machine. pyaot infers types,
generates C11, and lets your system C compiler do the optimizing. The
result starts like a native program because it is one.

Proven on a real, large project — [gpt4free](https://github.com/xtekky/gpt4free)
(g4f), an LLM provider aggregator with an OpenAI-compatible API and a web
GUI:

| | CPython + g4f[slim] | pyaot native |
|---|---|---|
| Runtime needed | Python interpreter + venv + packages | libc/libm only |
| g4f source compiling standalone | — | **264/264 files, 0 fail** |
| g4f[slim] dependency files compiling | — | **647/843** (fastapi 54/54, aiohttp 53/54, curl_cffi 28/28) |
| API binary | — | 37.4 MB ELF PIE, no libpython |
| Startup to first `GET /v1/models` | interpreter + import stack | **1.07 s**, 194 models, HTTP 200 |
| RSS after serving | — | ~115 MB |
| Chat completions + streaming SSE | 200 | 200, same content/usage/`[DONE]` |
| Architectures | wherever Python runs | amd64 + arm64 CLI+GUI builds (arm64 qemu-verified) |
| Test suite | — | 329 tests, CPython-diffed |

Large programs stay buildable: at ≥8 MB of generated C, pyaot splits the
output into translation units and compiles them in parallel (the full g4f
API graph — 89 MB of C — builds in 14 TUs at ~2.9 GB peak RSS where
single-TU gcc OOMs in a 6 GB cell).

### Quickstart

```sh
git clone https://github.com/hlohaus/pyaot
cd pyaot
python3 -m pyaot examples/fibonacci.py -o fibonacci
./fibonacci            # native executable, no Python needed to run it

# your project:
python3 -m pyaot path/to/main.py -o myapp
./myapp --help
```

### Honest limits

pyaot compiles a large subset of Python, not all of it. Code outside the
subset gets a clear, line-numbered compile error instead of a silent
miscompile. Native-extension packages are covered by shims for the APIs
real projects use (documented per shim below); where a shim cannot be
sound, it raises `NotImplementedError` rather than faking behavior.
Compiling is not the same as every optional code path working — the
recounts and validation results below state exactly what was measured.

## Requirements

- **Compiler:** Python >= 3.10 (uses `ast.Match*` node types;
  tested on Python 3.12.3), standard library only — zero pip
  dependencies (`requirements.txt` documents this). Check:
  `python3 --version`.
- **C compiler:** a C11 compiler (`cc`/`gcc`/`clang`); generated C
  is built with `-std=c11 -Wall -Wextra -lm` (tested: cc 13.3.0).
  Check: `cc --version`.
- **Platform:** Linux x86-64 tested (aarch64 under qemu and on
  hardware). The runtime also builds for macOS (arm64/x86-64;
  `_DARWIN_C_SOURCE`, `-dead_strip`) and Windows x86-64 (mingw/zig
  `x86_64-windows-gnu`: generators on Win32 fibers, a small POSIX
  compatibility layer for `setenv`/`mkdir`/`realpath`/`utimensat`/
  `strptime`, symlinks unsupported); those two are compile-checked
  with `zig cc` here and exercised by the g4f native CI build, not
  by this test suite. Without `python3-config` (Windows), `--ffi`
  takes the embed flags from `sysconfig` (`<prefix>/include`,
  `<prefix>/libs/pythonXY.lib`). `PYAOT_EXTRA_LDFLAGS` appends
  linker flags (e.g. `-Wl,-rpath,@executable_path/../lib` for a
  binary shipped inside a Python runtime tree).
- **`--ffi` mode additionally:** Python dev headers + libpython
  matching the target interpreter (`python3-config --embed` must
  report `-lpython`; override with `PYAOT_PYTHON_CONFIG`), plus
  whatever foreign packages the compiled program imports, installed
  for that interpreter at runtime. Check:
  `python3-config --embed --ldflags`.
- **Produced binaries:** standalone binaries need only libc/libm
  (no Python interpreter); `--ffi` binaries need libpython and the
  foreign packages above at runtime; `--bundle` binaries carry
  the foreign packages inside the executable and need only a
  matching libpython + standard library, libc, and a writable
  bundle cache directory (see "Bundling foreign packages" below).
- **g4f minimum requirements:** `requirements-g4f-min.txt` lists
  g4f 9.2.2's minimum (`min` extra = base) dependencies —
  `requests`, `aiohttp`, `brotli>=1.2.1`, `pycryptodome`,
  `nest-asyncio2` — the foreign packages needed to run g4f with
  only its minimum requirements present (no `[all]` extras).
  `tests/ffi/ffi_g4f_min.py` smoke-tests each offline, and
  `tests/bundle/` verifies they bundle into an executable that
  runs isolated. `requirements-g4f-slim.txt` lists the `slim`
  extra exactly (base + API/GUI/search stack; not a subset of
  `min`).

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
build), `--cc` (choose the C compiler), `-O{0,1,2,3,s}` (default `-O2`),
and `--ffi` (foreign imports via embedded CPython, see below; off by
default), `--ffi-only` (compile nothing natively; run the entry
in the embedded CPython), `--bundle` (embed the foreign packages into the
executable; implies `--ffi`), and `--bundle-requirements FILE`
(bundle the distributions named in a requirements file;
`!name` lines and `--bundle-exclude NAME` drop a distribution
even if an extra pulls it in), `--exclude-module NAME` (pretend
a foreign module is not installed, so optional-dependency
fallbacks run), `--target TRIPLE --sysroot PATH
--target-python-config PATH` (cross-compile: standalone needs a
cross cc + target libc sysroot; `--ffi`/`--bundle` additionally
needs target libpython + target-arch wheels, clear error
without), and `--no-strip` (keep symbols; executables are
stripped by default). The C is
compiled with `-std=c11 -Wall -Wextra -lm`
(plus `python3-config --embed` flags with `--ffi`).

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

- **Types:** `int` (arbitrary precision; values that fit use a
  64-bit fast path, overflow promotes to bigint instead of
  raising), `float` (double),
  `bool`, `str`, `bytes`, `bytearray`, `complex`, `list[V]` (homogeneous; `V`
  can be any pyaot type, including nested containers and classes),
  `dict[K, V]` (`K` is `int`/`float`/`bool`/`str`/`bytes`, or a
  class without `__eq__` keyed by identity; `V` is any pyaot type,
  so `dict[str, list[int]]` and dicts of dicts/classes work),
  `set[V]` (`V` is `int`/`float`/`bool`/`str`/`bytes`, or an
  identity-keyed class), tuples (heterogeneous,
  fixed length, nesting supported), user classes, `None`/`Optional[T]`
  (prints as `None`, `is None` checks), regex pattern/match objects,
  hash objects, type objects from `type()`, and file handles from
  `open()`. Annotations are honoured, including
  `typing` forms (`Optional[X]`, `Union[...]`, `List[X]`, `Dict[K, V]`,
  `X | None`; `Any` and `type[T]` = tagged dynamic value standalone,
  foreign under `--ffi`) and `from __future__ import annotations`
  (a no-op).
- **Literals & variables:** int/float/bool/string literals, assignment,
  chained assignment (`a = b = 5`), multiple assignment, tuple/list
  unpacking incl. nested targets and one starred target
  (`a, *rest = xs`), starred literals (`[*xs, 6]`, `{*s, 1}`,
  `{**d, "b": 2}`, `(*t, 9)` from a tuple), augmented assignment
  (incl. bitwise), annotations, the walrus operator
  (`if (n := len(xs)) > 3:`), and `del` for variables, attributes,
  dict keys, list indexes, and list slices.
- **Operators:** `+ - * / // % ** & | ^ << >>` (Python semantics),
  unary `- + ~ not`, comparisons incl. chains, `in`/`not in`
  (list/str/dict/set/tuple), `and`/`or` operand-value semantics,
  conditional expressions, slices on lists/strings/tuples
  (`xs[1:3]`, `s[::-1]`, `xs[::2]`) including slice assignment and
  `del xs[a:b]`.
- **Strings:** concatenation, repetition, indexing/slicing, `len`,
  comparisons, iteration, f-strings with the full format-spec
  mini-language (`[[fill]align][sign][#][0][width][grouping]
  [.precision][type]`, types `s d b o x X e E f F g G % c n`),
  conversions (`!r`/`!s`/`!a`) and nested spec expressions
  (`f"{x:.{n}f}"`), `str.format`/`format_map` with a literal format
  string (positional/keyword fields, `{0.attr}`, `{0[key]}`,
  conversions, nested specs), and `%`-formatting (tuple, single value,
  or `%(name)s` with a homogeneous scalar dict), and methods: `upper lower title capitalize strip lstrip rstrip split
  join startswith endswith find rfind index count replace isdigit
  isalpha isalnum isspace islower isupper ljust rjust center zfill
  encode` (utf-8/ascii, returns `bytes`; `decode` on `str` is an
  error, as in CPython).
- **Bytes/bytearray:** literals (incl. `\x00` escapes), indexing
  (returns `int`), slicing, concatenation, repetition, comparisons,
  `in` (int or subsequence), `len`, iteration over ints,
  CPython-format repr/printing (`b'...'`, `bytearray(b'...')`),
  constructors (`bytes()`, `bytes(n)`, `bytes(list[int])`,
  `bytes(str, encoding)`, `bytes.fromhex`, `int.to_bytes`/
  `int.from_bytes`), methods (`decode` utf-8/ascii with
  strict/ignore/replace, `hex`, `upper`/`lower`/`title`/
  `capitalize`/`swapcase`, `strip`/`split`/`rsplit`/`splitlines`,
  `join`, `find`/`rfind`/`index`/`count`, `startswith`/`endswith`
  incl. tuple prefixes, `replace`, `center`/`ljust`/`rjust`/`zfill`,
  `removeprefix`/`removesuffix`, `partition`/`rpartition`,
  `expandtabs`, `isdigit`/`isalpha`/...), and bytearray mutation
  (`append`/`insert`/`extend`/`remove`/`pop`/`clear`/`reverse`,
  item/slice assignment, `del`, in-place `+=` visible through
  aliases). `bytes` is hashable and works as a dict key/set element
  by content; `bytearray` is unhashable. Limits: `bytes %`
  formatting and extended-slice bytearray assignment are compile
  errors; decode `replace` emits one U+FFFD per invalid byte
  (CPython groups some sequences); only utf-8/ascii codecs.
  `re` accepts bytes patterns/subjects (see the `re` shim below).
- **Lists:** literals, `append extend insert pop remove index count
  sort` (incl. `reverse=`/`key=`), `reverse clear copy`, indexing/
  assignment, slicing, `len`, `in`, concatenation, repetition,
  iteration, printing, `list()`/`list(iterable)`.
- **Dicts (`dict[K, V]`):** literals (incl. `{**d}` unpacking),
  indexing (missing key raises `KeyError`), assignment/augmented
  assignment, `del`, `in`, `len`, `.get(key[, default])`,
  `.pop(key[, default])`, `.setdefault(key, default)`, `.update`,
  `.clear`, `.copy`, `d1 | d2`, `d |= other`, `==`/`!=` (pointer
  values compare by identity), iteration over keys and
  `.keys()`/`.values()`/`.items()` (also as lists), `list(d)`/
  `set(d)`/`sorted(d)` over keys, CPython-format printing including
  nested container/class values.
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
  clauses and `if` filters; generator expressions are lazy
  generators (outermost iterable evaluated immediately, captured
  variables — including comprehension variables — bind late, as in
  CPython; also inside `sum/any/all/min/max/list(...)`). Async
  comprehensions (`[x async for x in agen()]`) work inside
  `async def`.
- **Complex:** literals, `+ - * / **`, unary `-`/`+`, `==`/`!=`,
  `abs`, `.real`/`.imag`, `.conjugate()`, `complex(...)` from
  numbers/strings/bytes, CPython-format printing, list/dict/set
  elements and dict keys, f-string format subset
  (`[[sign][z][#][0][width][grouping][.prec][eEfFgG]]`), and a
  `cmath` shim subset (`sqrt exp log log10 sin cos tan asin acos
  atan sinh cosh tanh asinh acosh atanh phase polar rect isinf
  isnan isfinite`, constants). Ordering comparisons and `%`
  formatting are errors, as in CPython.
- **Classes:** `__init__`, instance attributes, methods, passing/
  returning instances, class variables, single and multiple
  inheritance (C3 MRO, diamond inheritance, cooperative `super()`
  in zero-arg and two-arg form following the instance's actual MRO,
  `super().attr` for properties/class variables/fields, fields and
  class variables from all bases, `issubclass`, exceptions with
  multiple bases; an inconsistent MRO is a compile error naming the
  bases, as CPython raises `TypeError`. Limits: bases must be
  classes defined in the program or builtin exceptions; no
  `__mro__`/`__bases__` are not provided; descriptors/metaclasses/`__slots__` see below),
  override + dynamic dispatch, `super()`, `__str__`/`__repr__`
  (`str()` falls back to `__repr__`), `isinstance` (user classes,
  builtin types incl. `bytes`/`bytearray`, and tuples of them),
  `@staticmethod`, `@classmethod` (`cls` is the receiver class:
  `cls.__name__`, `cls.class_var`, `cls.static/class_method()`, and
  `cls(...)` construction dispatch to the receiver subclass),
  `@property` with `.setter`/`.deleter` (incl. augmented assignment
  through the property; assigning to a setter-less property is a
  compile error), `@dataclass` (generated `__init__`/`__repr__`/
  `__eq__` from annotated fields, with defaults), `@lru_cache`/
  `@cache` (accepted, no memoisation), and operator/protocol
  dunders: arithmetic incl. reflected and in-place forms
  (`__add__`/`__radd__`/`__iadd__`/…/`__matmul__`) with
  `NotImplemented` fallback to the reflected operation (and
  reflected-first for subclasses overriding it), comparisons
  (`__eq__`/`__ne__`/`__lt__`/`__le__`/`__gt__`/`__ge__`, also used
  by `sorted`/`list.sort` via `__lt__` and by list
  `in`/`index`/`count`/`remove` via `__eq__`), `__neg__`/`__pos__`/
  `__invert__`/`__abs__`, `__bool__`/`__len__`, `__getitem__`/
  `__setitem__`/`__delitem__`/`__contains__`, `__iter__`/`__next__`
  (returning a list, a generator, an `iter(...)` iterator, or an
  iterator object; `__aiter__`/`__anext__` and
  `__aenter__`/`__aexit__` for async iteration/context managers;
  integer-`__getitem__` sequence-protocol iteration until
  `IndexError`), `__call__` (callable instances, incl. as
  `map`/`filter`/`sorted` key), `__hash__`/`hash()`, and
  `__int__`/`__float__`/`__index__`/`__trunc__` for `int()`/
  `float()`. Limits: a dunder whose parameter has a known
  incompatible type is treated as not applicable (the usual
  isinstance-guard outcome); `NotImplemented` is only supported as
  a dunder return value, not stored/compared as a value; dict/set
  keys for instances are by identity, so a class defining both
  `__eq__` and `__hash__` cannot be a dict/set key (compile error),
  and `__eq__` without `__hash__` is unhashable; slice subscripts
  on instances are a compile error (no slice type to pass).
- **Functions:** positional/keyword arguments, default values
  (evaluated once at definition, mutable defaults shared like CPython),
  keyword-only parameters, `*args` (as `list[V]`), `**kwargs` (as
  `dict[str, V]`, homogeneous), `*list`/`**dict` call unpacking,
  recursion/mutual recursion, `global`/`nonlocal`, nested functions
  and closures (captured variables are shared cells, so `nonlocal`
  mutation and late binding match CPython; closures can be returned,
  stored, and passed as arguments where the type is inferable;
  defaults reading enclosing locals are evaluated at definition
  time), and lambda with captures (assigned, returned, stored, or
  passed to `sorted(key=...)` / `map` / `filter`). Limits: one
  closure type per variable/parameter/container (passing two
  different closures to the same parameter is a type conflict);
  walrus/`del` on captured
  variables, and lambda capturing a comprehension variable are
  compile errors (use a default argument: `lambda x=x: ...`).
- **`match`:** literal/value patterns (incl. dotted values),
  singleton `None`/`True`/`False` (identity-checked, so `1` does not
  match `case True`), capture, wildcard, `pattern as name`,
  top-level and nested or-patterns, sequence patterns over
  list/tuple with one star capture, mapping patterns with `**rest`,
  class patterns (keyword form; positional form for same-module
  classes with a literal `__match_args__` or `@dataclass` field
  order, and for builtin `int`/`float`/`bool`/`str`/`list`/`dict`/
  `set`/`tuple`/`bytes`/`bytearray` with at most one positional
  subpattern), and guards. The subject is evaluated once; bindings
  only take effect after the whole pattern matches, and a failed
  guard moves to the next case. Limits: capture names need one
  compatible static type across cases and other uses; sequence/
  mapping/class patterns need a statically compatible subject type
  (otherwise a compile error rather than a runtime non-match); a
  star capture from a tuple is a `list`; nested or-pattern
  alternatives must bind the same names from the same subject path
  (otherwise use a top-level or-pattern); positional class patterns
  for imported classes need keyword form.
- **Imports:** multi-file programs: sibling modules and local packages
  (`import helper`, `import pkg.mod as m`, `from pkg import name`,
  `from . import sub`, `from .mod import func`, `from ..mod import x`,
  re-exports through `__init__.py`). Modules compile into one C file
  with mangled names; module-level code runs once, in import order.
  Circular imports follow CPython partial-initialization semantics:
  a module imported while it is still initializing is visible with
  the names defined so far, deferred use inside functions works,
  class bases and default values evaluated at definition time see
  the partial state, `from a import name` of a not-yet-defined name
  raises `ImportError` ("cannot import name ... from partially
  initialized module ..."), and reading a not-yet-defined module
  attribute raises `AttributeError` with the same wording.
  `from a import value` binds a snapshot, as in CPython. Importing
  the entry file under its module name loads a second copy, like
  `__main__` vs the named module. Function-level imports
  (`import x` / `from x import name` inside a top-level function)
  initialize the module at call time; limits: the imported name
  must not be used outside the importing function(s) or shadow a
  module-level name; imports inside methods and nested functions
  also work (binding module-wide), imports directly in a class
  body are compile errors for local modules. Star imports from local modules work (`__all__` literal honoured,
  else public declared/re-exported names); star imports from
  foreign/shim modules are compile errors.
  Built-in
  shims: `math` (common functions/constants), `typing` and
  `__future__` (annotations, no-ops), `dataclasses` (`@dataclass`),
  `asyncio` (`run`/`sleep`, executed synchronously — see below),
  `cmath` (subset above), and
  the standard-library shims below. Both `import json` /
  `json.dumps(...)` and `from json import dumps` forms work for every
  shim, including `import os.path`, `from os import path`, and
  `from os.path import join`.
- **Standard-library shims:**
  - `json`: `dumps(value, indent=, separators=, ensure_ascii=,
    sort_keys=)` with CPython-compatible output (escaping, float
    formatting, `Infinity`/`NaN`) for scalars, `list`/`tuple`/
    `dict[str, scalar]`, and nested literals — a literal may mix value
    types (`json.dumps({"a": 1, "b": [True, None]})`), but only inline
    in the `dumps` call, since a pyaot dict variable has one value
    type. `indent`/`separators`/`ensure_ascii`/`sort_keys` must be
    literals. `loads(s)` needs a known static target type, from an
    annotation (`data: dict[str, int] = json.loads(s)`,
    `list[dict[str, str]]`, `tuple[int, str]`, scalars), assignment to
    an already-typed variable, a return annotation, or a parameter
    type; without one it is a compile error. The JSON value must match
    the target type (an `int` target rejects `1.5` with `ValueError`;
    a `float` target accepts integers). Invalid JSON raises
    `ValueError`.
  - `os` / `os.path`: `getenv(name[, default])`, `environ.get(...)`,
    `environ[name]` (missing key raises `KeyError`),
    `name in environ`, `getcwd`, `listdir([path])`, `makedirs(path,
    exist_ok=)`, `mkdir`, `remove`/`unlink`, `rmdir`, `rename`,
    `cpu_count`, `getpid`, `readlink`, `symlink`, `access`, `chmod`,
    `utime` (literal `(atime, mtime)` tuple or `None`), `replace`,
    `chdir`, `stat`/`lstat` (10-tuple of ints, not a `stat_result`
    object), `F_OK`/`R_OK`/`W_OK`/`X_OK`,
    `sep`/`name`/`linesep`/`pathsep`/`curdir`/`pardir`;
    `path.join/basename/dirname/splitext/split/exists/isfile/isdir/
    islink/isabs/abspath/realpath/relpath/commonpath/splitdrive/
    expanduser/expandvars/normpath/getsize/getmtime/getatime/
    getctime` with POSIX `posixpath` semantics. Filesystem errors
    raise `OSError`.
  - `time`: `time`, `monotonic`, `perf_counter`, `time_ns`,
    `monotonic_ns`, `perf_counter_ns`, `sleep(seconds)`,
    `localtime`/`gmtime` (9-tuple of ints, not `struct_time`),
    `strftime`, `strptime`, `mktime`, `ctime`, `asctime`.
  - `random`: `seed([int])`, `random`, `randint`, `uniform`,
    `choice(list/tuple/str)`, `randrange`, `shuffle(list)`,
    `getrandbits(k)` for `k <= 63`. This is MT19937 with
    CPython-compatible seeding, so seeded sequences match CPython
    exactly. `seed()`/`seed(None)` seeds from OS entropy.
  - `uuid`: `uuid4()` returns a `str` in canonical version-4 format
    (not a `UUID` object; no `.hex` etc.).
  - `sys`: `platform`, `argv` (`list[str]`), `maxsize`, `byteorder`,
    `stdout`/`stderr`/`stdin` (real files; `print(file=..., flush=)`
    works), `exit([code-or-message])`, `exc_info()` returning a
    `(type_name, message, "")` tuple of strings (CPython returns
    type/value/traceback objects).
  - `base64`: `b64encode`/`b64decode` and the `urlsafe_` variants,
    `bytes` in and `bytes` out as in CPython (`b64decode` also
    accepts `str`), `b64decode(..., validate=True)` supported as a
    literal.
  - `re`: `search`, `match`, `fullmatch`, `findall`, `finditer`
    (materialised list of match objects), `sub`, `subn`, `split`,
    `compile`, `escape`, for both `str` and `bytes` patterns and
    subjects (bytes groups/replacements, `bytearray` subjects, NUL
    and high bytes in pattern and subject; mixing a `str` pattern
    with a `bytes` subject or vice versa raises the CPython
    `TypeError` at runtime); pattern objects with the same methods plus
    `.pattern`/`.flags`/`.groups`/`.groupindex`; match objects with
    `.group(n|name|...)`, `.groups()`, `.groupdict()`,
    `.start/.end/.span`, `.expand`, `m[n]`, `.re`/`.string`/`.pos`/
    `.endpos`/`.lastindex`/`.lastgroup`. Flags `IGNORECASE`,
    `LOCALE` (bytes patterns only), `MULTILINE`, `DOTALL`,
    `VERBOSE`, `ASCII`, `UNICODE` (and `I/L/M/S/X/A/U`), also via
    `from re import ...`. `UNICODE` with a bytes pattern and
    `LOCALE` with a `str` pattern raise `ValueError`, as in
    CPython; `\u`/`\U`/`\N` escapes are errors in bytes patterns. The engine is a
    backtracking matcher in the C prelude supporting literals, `.`,
    character classes (ranges, negation, `\d\D\w\W\s\S` in/out),
    anchors `^ $ \A \Z \z \b \B`, alternation, capturing /
    non-capturing / named groups, backreferences (`\1`-`\9`,
    `\g<name>`, `(?P=name)`), greedy/lazy/possessive quantifiers
    incl. `{m,n}`, atomic groups, lookahead, fixed-width lookbehind,
    conditionals, scoped/global inline flags, verbose mode, and
    comment groups. Replacement templates and callable replacements
    (a named function or local lambda taking the match) work.
    Literal patterns are validated at compile time with CPython's own
    `re` plus pyaot restrictions, so invalid/unsupported literal
    patterns are compile errors with line numbers; dynamic patterns
    are validated by the C parser at runtime (`re.error`, catchable
    via `except re.error` / `except Exception`). Limits: the engine
    is byte-oriented — `\w`/`\d`/`\s`, word boundaries, and
    `IGNORECASE` are ASCII-only, `.` matches one byte, and
    positions/spans are byte offsets (consistent with pyaot's
    byte-based `len`/slicing, different from CPython codepoint
    indices on non-ASCII text); non-ASCII characters inside a
    character class and `\N{...}` are errors; backreferences are
    single-digit (use `\g<12>` for group 12); `findall` and
    `match.groups()` need a statically known group count (literal
    pattern or a variable assigned `re.compile(literal)`);
    `match.lastindex` is `-1` instead of `None` when no group
    matched. Catastrophic backtracking aborts with `RuntimeError`
    after a step limit instead of hanging forever.
  - `hashlib`: `md5`, `sha1`, `sha224`, `sha256`, `sha384`, `sha512`,
    and `new(name[, data])`, implemented in the C prelude. Input is
    `bytes`/`bytearray` (so `hashlib.sha256(s.encode()).hexdigest()`
    works and matches CPython, incl. embedded NUL bytes). Hash
    objects support `.update(bytes)`, `.hexdigest()` (str),
    `.digest()` (raw digest as `bytes`), `.copy()`, `.name`,
    `.digest_size`, `.block_size`. `usedforsecurity=` is accepted
    and ignored.
  - `warnings`: `warn(message[, category])` prints
    `Category: message` to stderr; `filterwarnings`/`simplefilter`
    are accepted no-ops (no filter state is kept, `warn` always
    prints); `catch_warnings()` works as a context manager but does
    not record warnings.
  - The following shims are embedded Python sources
    (`pyaot/shim_sources.py`) compiled into the program like local
    modules, so subclassing, `isinstance`, and annotations work:
  - `html`: `escape`/`unescape` with the full HTML5 entity table
    (`html.entities.html5`/`name2codepoint`/`codepoint2name`);
    `html.parser.HTMLParser` subset (`feed`/`close`, `handle_*`
    callbacks, `convert_charrefs`, script/style raw text,
    `getpos`/`get_starttag_text`). Limits: incomplete tags split
    across `feed()` chunks and malformed-HTML recovery approximate
    CPython; `getpos` columns are byte offsets.
  - `logging`: `getLogger` hierarchy/propagation, `Logger`
    `debug`/`info`/`warning`/`error`/`critical`/`exception`/`log`
    with `%-args` and `exc_info`, `basicConfig`, levels,
    `Formatter` (`%`-style and basic `{`-style), `Handler`/
    `StreamHandler`/`FileHandler`/`NullHandler`, `Filter`,
    `LoggerAdapter`, `disable`, `getLevelName`/`addLevelName`.
    Log messages may be non-string objects and are stringified when enabled.
    Limits: `%-args` to one `Logger` method must have one consistent
    static type across calls; `StreamHandler` stream must be a real
    file (`sys.stdout`/`sys.stderr`/`open(...)`, not `io.StringIO`);
    `LogRecord` pathname/filename/lineno/funcName are `""`/`0` (no
    caller introspection); exception formatting is
    `TypeName: message` with no traceback; `record.args` is empty
    (the message is pre-formatted); no `dictConfig`/`fileConfig`.
  - `urllib.parse`: `quote`/`quote_plus`/`unquote`/`unquote_plus`/
    `quote_from_bytes`/`unquote_to_bytes`, `urlencode`
    (`dict[str, str]` only; list-of-pairs, `doseq` list values, and
    `quote_via` callables are compile errors), `parse_qs`/
    `parse_qsl`, `urlparse`/`urlsplit`/`urlunparse`/`urlunsplit`/
    `urljoin`, `ParseResult`/`SplitResult` (fields, indexing,
    iteration, `geturl`, `_replace`, `hostname`/`username`/
    `password`; `.port` returns `-1` when absent instead of `None`).
    Str inputs only; only UTF-8 encoding. `urllib.error`:
    `URLError`/`HTTPError`/`ContentTooShortError`.
    `urllib.request`: `Request` objects and
    `pathname2url`/`url2pathname` are real; `urlopen`/`urlretrieve`/
    `build_opener`/`install_opener` raise `URLError` — compiled
    programs have no network stack and never return fake data.
  - `pathlib`: `Path`/`PosixPath`/`PurePath`/`PurePosixPath` with
    construction, `/` operator, `name`/`stem`/`suffix`/`suffixes`/
    `parent`/`parents`/`parts`, `with_name`/`with_stem`/
    `with_suffix`, `relative_to`/`is_relative_to`, `match`,
    `exists`/`is_file`/`is_dir`/`is_symlink`, `stat`/`lstat`
    (`StatResult` fields), `read_text`/`write_text`/`read_bytes`/
    `write_bytes`, `open` (text mode only), `mkdir`/`touch`/
    `unlink`/`rmdir`/`rename`/`replace`/`symlink_to`/`readlink`,
    `glob`/`rglob`/`iterdir`, `resolve`/`absolute`/`expanduser`,
    `cwd`/`home`, `__str__`/`__repr__`/eq/hash/order. Limits:
    constructor/`joinpath`/`relative_to` arguments must be `str`
    (use `str(path)`); `.parts`/`.parents` return lists;
    `iterdir`/`glob`/`rglob` return sorted lists, not generators;
    `open()` supports path-like objects whose `__fspath__` returns
    `str`; `WindowsPath` raises `NotImplementedError`.
    `Path.info` and `pathlib.types.PathInfo` (3.14 API) are
    included: lazy cached stat/lstat snapshot with
    `exists`/`is_dir`/`is_file`/`is_symlink`
    (`follow_symlinks` keyword).
  - `datetime`: `timedelta`, `date`, `time`, `datetime`, `tzinfo`,
    fixed-offset `timezone` (incl. `timezone.utc`), arithmetic
    (incl. date/datetime subtraction), comparisons, `isoformat`/
    `fromisoformat`, `strftime`, `strptime` (via the `time` shim),
    `timestamp`/`fromtimestamp`, `now`/`today`/`utcnow`,
    `astimezone` for fixed offsets and rule-based tzinfo
    (zoneinfo), `isocalendar`. Limits:
    `replace(tzinfo=None)` keeps the existing tzinfo instead of
    clearing it; `fold` does not affect wall-time arithmetic.
  - `io`: `StringIO`/`BytesIO` (`read`/`write`/`readline`/
    `readlines`/`seek`/`tell`/`getvalue`/`truncate`/iteration),
    `SEEK_SET`/`SEEK_CUR`/`SEEK_END`, `UnsupportedOperation`.
    No newline translation; no `TextIOWrapper` etc.
  - `string`: constants (`ascii_letters`, `digits`, `punctuation`,
    …), `capwords`, `Template` (`substitute`/`safe_substitute`
    with `dict[str, str]`). No `Formatter`.
  - `abc`: `ABC`, `@abstractmethod` (recognised by the compiler;
    instantiating a class with unimplemented abstract methods
    raises `TypeError` as in CPython). `ABCMeta.register` raises
    `TypeError` (no virtual subclassing).
  - `argparse`: `ArgumentParser`, `add_argument` (`store`,
    `store_true`/`store_false`/`store_const`,
    `BooleanOptionalAction` (`--flag`/`--no-flag`, default `None`),
    `append`, `count` (default `None`),
    `default`, `type=int`/`float`/`str` or any callable such as
    `type=Path` (called, real object stored; string defaults are
    converted too), `choices` (checked after type conversion, so
    typed choices work), `required`, `help`, `dest`, `nargs`
    (multi-value/append results are lists of converted values),
    `const`, `metavar`),
    positionals, `add_subparsers`/`add_parser`,
    `parse_args`/`parse_known_args`, `format_help` (approximate
    layout). Namespace values are typed as in CPython (`int`,
    `float`, `bool`, …). Limits: help layout is approximate;
    `parse_known_args` returns unrecognized options and extra positionals.
  - `inspect`: `isclass` for builtin type values and the
    `Parameter`/`Signature` containers only; `signature`,
    `getfullargspec`, `getsource`, `currentframe`, `stack`,
    `getmembers` raise clear errors (no runtime function/frame
    objects exist in compiled programs). Under `--ffi`, imports use
    CPython's `inspect` instead; support for native callable
    introspection remains limited.
  - `threading` + `_thread`: real OS threads (pthread)
    serialised by a GIL, like CPython — threads interleave
    when one blocks in `time.sleep()`, a lock acquire, `join`,
    or `poll`; CPU-bound code does not preempt (no switch
    interval) and blocking socket recv/accept holds the GIL.
    `Thread`/`Timer`/`Lock`/`RLock`/`Event`/`Semaphore`/
    `BoundedSemaphore`/`Condition`/`Barrier`/`local`,
    `current_thread`/`main_thread`/`active_count`/
    `enumerate`/`get_ident`/`get_native_id`/`stack_size`;
    `_thread.start_new_thread`/`allocate_lock`/`exit`/
    `interrupt_main`/`_count`. Non-daemon threads are joined
    at program exit; an unhandled exception in a thread is
    printed to stderr and the process continues, as in
    CPython. `Condition`/`Event`/`Semaphore`/`Barrier` poll
    with short sleeps. Limits: thread idents are synthetic
    (main is 1), `threading.excepthook` raises
    `NotImplementedError`.
  - `shutil`: `which` (returns `""` instead of `None` when not
    found), `copyfile`, `copymode`, `copystat`, `copy`, `copy2`,
    `copytree(dirs_exist_ok=)`, `rmtree(ignore_errors=)`, `move`,
    `Error`/`SameFileError`. Limits: `str` paths only; `copy2`
    preserves mode and times, not xattrs/ACLs; no
    `ignore`/`onerror` callbacks, `get_terminal_size`,
    `disk_usage`, or `copyfileobj`.
  - `functools`: `partial`/`partialmethod`, `wraps`/
    `update_wrapper`, real `lru_cache`/`cache` (bare and factory
    forms, `maxsize`/`typed`, `cache_info`/`cache_clear`/
    `cache_parameters`, method binding), `reduce`, `cmp_to_key`,
    `total_ordering` (compiler class-decorator transform),
    `cached_property`, `singledispatch`/`singledispatchmethod`
    (explicit-class `register` only). Limits: `partial` repr omits
    the address; `lru_cache` keys compare by equality, so `1` and
    `1.0` share an entry unless `typed=True`; singledispatch
    resolution is exact type, else the last registered matching
    class (no MRO linearization); calling `total_ordering` as a
    plain function raises `TypeError`.
  - `contextlib`: `contextmanager`/`asynccontextmanager`
    (generator throw/close semantics, `RuntimeError` on missing or
    extra yield), `suppress`, `closing`, `nullcontext`, `chdir`,
    `ExitStack`/`AsyncExitStack` (`enter_context`, `push`,
    `callback`, `pop_all`, LIFO unwind with suppression),
    `ContextDecorator`/`AsyncContextDecorator`,
    `AbstractContextManager`/`AbstractAsyncContextManager`.
    `redirect_stdout`/`redirect_stderr` raise
    `NotImplementedError` on entry (native `print` cannot be
    redirected soundly); `__exit__` traceback argument is `None`.
  - `platform`: `uname`, `system`, `node`, `release`, `version`,
    `machine`, `processor`, `platform`, `architecture`,
    `python_version`/`python_version_tuple`, `libc_ver`,
    `freedesktop_os_release`, and the `win32_ver`/`mac_ver`/
    `java_ver` stubs. Values come from `os.uname()` of the machine
    running the compiled program (a cross-compiled binary reports
    its target); `python_implementation()` returns `"pyaot"` and
    the Python version is the compiler host's `sys.version_info`.
  - `binascii`: `hexlify`/`unhexlify` (`b2a_hex`/`a2b_hex`, `sep`/
    `bytes_per_sep`), `b2a_base64`/`a2b_base64` (incl.
    `strict_mode`), `crc32`, `a2b_qp`/`b2a_qp`, `Error`. No uu
    functions.
  - `secrets`: `token_bytes`/`token_hex`/`token_urlsafe`,
    `randbits`, `randbelow` (rejection sampling), `choice`,
    `compare_digest`, `SystemRandom` subset — all backed by real
    `os.urandom` entropy, never a PRNG.
  - `copy`: `copy`/`deepcopy` for atomic values, list/dict/set/
    frozenset/tuple/bytearray, and user objects via
    `__copy__`/`__deepcopy__` or `__dict__` state; deepcopy memo
    preserves shared references and cycles. Limits:
    `__reduce_ex__`/`__getstate__`/`__setstate__` are not honored;
    shallow copy of a user instance may not share typed container
    fields with the original.
  - `types`: `SimpleNamespace`, `ModuleType` (subclassable),
    `MappingProxyType`, `DynamicClassAttribute`, real
    `NoneType`/`EllipsisType`/`NotImplementedType`. Function/code/
    frame type objects are placeholders that raise `TypeError` on
    instantiation, so `isinstance(fn, types.FunctionType)` is
    `False` standalone; `new_class`/`prepare_class` raise
    `TypeError` standalone. Under `--ffi` the real stdlib is used.
  - `mimetypes`: `guess_type`, `guess_extension`,
    `guess_all_extensions`, `add_type`, `init`, `MimeTypes`, with
    a curated 211-extension table plus `encodings_map`/
    `suffix_map`. Limits: `init()` does not read system
    `mime.types` files; the table is a subset of CPython's full
    map. Under `--ffi` the real stdlib is used (likewise for
    `functools`, `contextlib`, `platform`, `binascii`, `secrets`,
    `copy`, and `types`).
  - `subprocess`: real POSIX processes (fork + execve, exec-error
    pipe so a missing program raises `FileNotFoundError` in the
    parent): `Popen`/`run`/`call`/`check_call`/`check_output`/
    `getoutput`/`getstatusoutput`, `PIPE`/`DEVNULL`/`STDOUT`,
    `communicate()` multiplexed with `poll(2)`, timeouts (with
    kill in `run`), text mode, `env`/`cwd`/`shell=True`,
    `start_new_session`, `preexec_fn`, `pass_fds`, `close_fds`,
    `CompletedProcess`/`CalledProcessError`/`TimeoutExpired`.
    Limits: POSIX only; `bufsize` accepted and ignored; encoding
    defaults to utf-8.
  - `socket`: real POSIX sockets (TCP/UDP over IPv4/IPv6,
    `AF_UNIX`, DNS via `getaddrinfo` in connect/bind, timeouts,
    non-blocking mode, `makefile`, `create_connection`,
    `socketpair` as a loopback pair). Limits: no TLS, no
    ancillary data (`sendmsg`/`recvmsg`), `getsockopt` only for
    int options set in-process, `getaddrinfo` returns one
    resolved address, unconnected datagram `sendto` to varying
    peers is not supported.
  - `http.cookies`/`http.cookiejar`: `SimpleCookie`/`Morsel`
    parsing and output, `Cookie`/`CookieJar` with domain/path/
    secure/expiry matching. Limits: no Netscape/Mozilla file
    formats (`save`/`load` raise `NotImplementedError`).
  - `http.client`: real HTTP/1.1 client (Content-Length and
    chunked bodies, headers, keep-alive basics).
    `HTTPSConnection` raises `NotImplementedError` (no TLS in
    the standalone runtime; use `--ffi` for real `ssl`).
  - `http.server`: `HTTPServer` (`serve_forever`/
    `handle_request`/`shutdown`), `BaseHTTPRequestHandler`
    subclassing (`do_GET`/`do_POST`/…, `send_response`/
    `send_header`/`end_headers`/`send_error`, `rfile`/`wfile`),
    `SimpleHTTPRequestHandler` file serving.
    `ThreadingHTTPServer` is sequential (single-threaded
    runtime; correct but not concurrent). Under `--ffi` the
    real stdlib is used for `subprocess`/`socket`/`http.*`.
  - `operator`: the full function set (arithmetic, comparison,
    bitwise, in-place, `concat`/`contains`/`countOf`/`indexOf`,
    `getitem`/`setitem`/`delitem`, `truth`/`is_`/`is_not`/`call`,
    `index`, `length_hint`) plus `itemgetter`/`attrgetter`/
    `methodcaller` and the dunder aliases.
  - `ipaddress`: `IPv4Address`/`IPv6Address`, networks and
    interfaces, strict parsing (leading zeros, scope ids,
    embedded IPv4 tails), containment, `hosts()`, subnets/
    supernet, `overlaps`/`subnet_of`/`supernet_of`,
    `address_exclude`, `collapse_addresses`,
    `summarize_address_range`, packed/exploded/compressed/
    reverse-pointer forms, `ipv4_mapped`/`sixtofour`/`teredo`,
    and the IANA `is_private`/`is_global` registries.
  - `atexit`: `register`/`unregister` (including decorator form),
    callbacks run LIFO at exit on normal return, `sys.exit`,
    `SystemExit`, and unhandled-exception paths (`os._exit`
    skips them, like CPython); a failing callback is reported on
    stderr and does not stop the remaining callbacks or change
    the exit code. Under `--ffi` the real stdlib registry is run
    before the embedded interpreter shuts down.
  - `importlib`: `import_module`/`reload`/`invalidate_caches`
    over a compiler-generated registry of the modules compiled
    into the program (local modules/packages, embedded shims,
    native shim namespaces); literal
    `import_module("shim")` calls pull that shim into the
    compiled graph. Module objects are `types.ModuleType`
    instances whose attributes are a snapshot of the module
    namespace at import time (refreshed on each import/reload;
    writing to the module object does not write back into
    compiled globals). `importlib.util`: `find_spec`,
    `resolve_name`, `spec_from_file_location`, `module_from_spec`
    (the loader's `exec_module` raises `NotImplementedError`:
    dynamic loading of arbitrary `.py` files needs `--ffi`).
    `importlib.metadata`: `version`/`distribution`/`metadata`/
    `files`/`requires`/`distributions`/`entry_points` over an
    honestly empty registry standalone (no installed
    distributions; `PackageNotFoundError`), with `Distribution`/
    `EntryPoint`/`EntryPoints` value classes. `importlib.
    resources`: filesystem-backed `files()`/`as_file` and the
    legacy `read_text`/`read_binary`/`is_resource`/`contents`
    when the anchor package has a real `__path__`/`__file__` on
    disk. `importlib.abc`: minimal finder/loader base classes.
    Modules not compiled into the program raise
    `ModuleNotFoundError` / `find_spec` returns `None`. Under
    `--ffi` the real stdlib is used for `operator`, `ipaddress`,
    `atexit`, and `importlib.*`.
  - `weakref`: `ref`, `WeakKeyDictionary`, `WeakValueDictionary`,
    `WeakSet`, `finalize`, `proxy`, `getweakrefcount`/
    `getweakrefs`. Honest GC limit: the native runtime is
    leak-mostly (objects are never freed), so `ref()` always
    returns the referent, death callbacks never fire, and weak
    containers never auto-remove entries; `finalize` callbacks
    run at exit via the `atexit` shim. Correct for long-lived
    caches (g4f's per-loop connector cache); code relying on
    prompt collection behaves differently standalone. `--ffi`
    uses real `weakref`.
  - `webbrowser`: `open`/`open_new`/`open_new_tab`, `get`,
    `register`, `Error`; `$BROWSER` (colon-separated, `%s`
    placeholder) or `xdg-open`/`sensible-browser`/`www-browser`/
    `open` found via `shutil.which`, launched in the background
    through the `subprocess` shim.
  - `xml.etree.ElementTree`: a real parser (elements, attributes,
    text/tail, namespaces as `{uri}local`, CDATA, predefined and
    numeric entities, comments/PIs skipped unless
    `TreeBuilder(insert_comments/insert_pis)`), `Element`
    append/extend/insert/remove/clear/get/set/keys/items,
    `find`/`findall`/`findtext`/`iterfind` paths (`tag`, `./tag`,
    `.//tag`, `a//b`, `*`, `{uri}tag`, `prefix:tag` with a
    namespaces dict or `register_namespace`, `tag[@attr]`,
    `tag[@attr='v']`, `tag[n]`, `tag[last()]`, `tag[.='text']`;
    absolute/parent axes raise `SyntaxError`), `iter`/`itertext`,
    `tostring`/`tostringlist` (xml/html/text methods, `ns0:`
    prefixes unless registered, `default_namespace`,
    `xml_declaration`), `indent`, `ElementTree` parse/write,
    `SubElement`, `Comment`/`ProcessingInstruction`, `QName`,
    `ParseError` (a `SyntaxError` with CPython-style
    `line, column` messages), `XMLParser` feed/close,
    `fromstring`/`fromstringlist`/`XML`/`parse`/`iterparse`
    (whole input), `dump`. DOCTYPE internal entities are not
    expanded (undefined entity is a `ParseError`);
    `XMLPullParser` and `canonicalize` raise
    `NotImplementedError`. `xml`/`xml.etree` package stubs.
  - `collections`: `OrderedDict` (insertion-ordered,
    `move_to_end`, `popitem(last)`), `defaultdict`, `Counter`
    (`most_common`/`elements`/`total`, arithmetic), `deque`
    (`maxlen`, `rotate`), `ChainMap`, `UserDict`/`UserList`/
    `UserString`, and `namedtuple` (`_fields`/`_field_defaults`/
    `_asdict`/`_replace`/`_make`, defaults, `rename`; not a
    `tuple` subclass standalone, so `isinstance(point, tuple)` is
    `False`). `collections.abc`: the ABC hierarchy with mixins.
  - `tempfile`: `gettempdir`/`gettempprefix`, `mkstemp` (O_EXCL,
    mode 0o600), `mkdtemp`, `mktemp`, `NamedTemporaryFile`/
    `TemporaryFile`/`SpooledTemporaryFile` (delete on close;
    `TemporaryFile` is not unlinked immediately, `Spooled` always
    uses a real file), `TemporaryDirectory`.
  - `email.utils`: `formatdate`/`format_datetime`/`localtime`,
    `parsedate`/`parsedate_tz`/`parsedate_to_datetime`/
    `mktime_tz` (RFC 2822, optional weekday, 2/4-digit years,
    named/numeric zones, comments stripped),
    `parseaddr`/`formataddr`/`getaddresses`, `make_msgid`,
    `quote`. `email.policy`/`parser`/`message`/`feedparser`/
    `generator`/`header`/`headerregistry`/`charset`/`encoders`/
    `contentmanager`/`iterators`/`base64mime`/`quoprimime` and
    `email.mime.*`: `Policy`/`EmailPolicy`/`Compat32` (instances
    `default`/`SMTP`/`SMTPUTF8`/`HTTP`/`compat32`/`strict`,
    `clone`, header store/fetch/source parsing, folding),
    `Message`/`EmailMessage`/`MIMEPart` (header mapping,
    `get_content`/`set_content`, `add_alternative`/
    `add_related`/`add_attachment`, `get_body`, `iter_parts`/
    `iter_attachments`, multipart `walk`, `as_string`/
    `as_bytes`), `Parser`/`BytesParser`/`HeaderParser`/
    `FeedParser` (folded headers, unixfrom, nested multipart,
    preamble/epilogue, `message/rfc822`, defects),
    `Address`/`Group` and typed headers (`.addresses`/`.groups`,
    `.datetime`, `.params`, `.content_type`, RFC 2047 decoding),
    `Header`/`decode_header`/`make_header`, and
    `MIMEText`/`MIMEMultipart`/`MIMEApplication`/`MIMEImage`/
    `MIMEAudio`/`MIMEMessage`. Limits: header values delegate
    `str` behaviour but are not `str` subclasses standalone;
    address parsing covers common mailbox/group forms (route
    addresses simplified); folding approximates CPython's
    common output.
  - `select`: real `poll(2)`/`epoll(7)` (native primitives):
    `select.select` over poll (int fds and `fileno()` objects,
    original objects returned, `FD_SETSIZE` range check kept),
    `select.poll` and `select.epoll` (register/modify/
    unregister, edge-triggered, `ipoll`, context manager),
    `POLL*`/`EPOLL*` constants, `error = OSError`. Limits: no
    kqueue/devpoll; epoll raises `OSError(ENOSYS)` off Linux;
    timeouts rounded to whole milliseconds.
  - `concurrent.futures`: `Future` (real state machine,
    callbacks, cancel-while-pending) and a **sequential**
    `ThreadPoolExecutor` (work runs immediately in the submitting
    thread; `as_completed` yields in submission order — no
    parallelism is faked), `wait`/`as_completed`;
    `ProcessPoolExecutor` raises `NotImplementedError`.
  - `hmac`: RFC 2104 over the `hashlib` shim (`new`/`HMAC`/
    `digest`, constant-time `compare_digest` for equal lengths).
    `shlex`: `split`/`quote`/`join` and the `shlex` class
    (punctuation chars, comments). `traceback`: no frame stack
    exists in compiled programs, so `format_exc`/`print_exc`
    render the `TypeName: message` line and
    `extract_tb`/`format_stack` are empty (honest degradation).
    `fnmatch`: `fnmatch`/`fnmatchcase`/`filter`/`translate`.
    `posixpath`: POSIX path string operations.
    Under `--ffi` the real stdlib is used for all of these.
  - `zlib`: real DEFLATE (RFC 1951) implemented in the C
    prelude — own inflate (stored/fixed/dynamic Huffman,
    preset dictionaries, zlib/raw/gzip/auto `wbits`) and deflate
    (LZ77 hash chains with lazy matching, length-limited
    Huffman, stored/fixed/dynamic block choice, levels 0-9,
    strategies incl. `Z_FILTERED` approximated) — no libz
    dependency, standalone binaries still need only libc/libm.
    `compress`/`decompress`, `compressobj`/`decompressobj`
    (copy, flush modes, `zdict`, `eof`/`unused_data`/
    `unconsumed_tail` drain loop), `crc32`/`adler32`, CPython
    error messages. Limits: `compressobj` buffers input and
    emits on `flush()` (`compress()` returns `b""`);
    `Z_PARTIAL_FLUSH`/`Z_BLOCK`/`Z_TREES` are approximated by
    `Z_SYNC_FLUSH`; `decompressobj` re-inflates its buffered
    input on each call (chunked feeding of very large streams
    is quadratic) and `unconsumed_tail` is an identity marker
    for the standard drain loop, not the exact remaining
    bytes; `memoryview` input is not accepted (bytes/bytearray
    only); compressed bytes are valid DEFLATE with comparable
    ratio but not byte-identical to zlib's;
    `ZLIB_VERSION` is `"1.0-pyaot"`.
  - `gzip`: `compress`/`decompress` (multi-member,
    `BadGzipFile`/`EOFError` with CPython messages), `GzipFile`
    (rb/wb/ab/xb, FEXTRA/FNAME/FCOMMENT/FHCRC headers,
    CRC/ISIZE verification, seek/tell), `open` binary and text.
    Limits: reading decompresses the whole stream into memory
    on first read (seek/tell are then exact); writing buffers
    until flush/close or 64 KiB.
  - `zipfile`: `ZipFile` read/write/append/exclusive,
    `ZipInfo`, `ZIP_STORED`/`ZIP_DEFLATED`, `writestr`/`write`/
    `open` (read and write), `read`/`namelist`/`infolist`/
    `getinfo`/`testzip`/`printdir`, `extract`/`extractall`
    with CPython path sanitisation, archive/member comments,
    ZIP64 read/write, data-descriptor entries, cp437/UTF-8
    filenames, CRC/size verification, `is_zipfile`. Limits:
    the archive is buffered in memory and written on `close()`
    (a file object is rewritten from offset 0);
    `ZIP_BZIP2`/`ZIP_LZMA` read/write via the bz2/lzma
    shims (ZIP LZMA header + raw LZMA1 stream, like
    CPython); encrypted entries raise `RuntimeError`;
    multi-disk
    archives raise `BadZipFile`. Under `--ffi` the real
    stdlib is used for `zlib`, `gzip`, and `zipfile`.
  - `difflib`: `SequenceMatcher` (Ratcliff-Obershelp with
    autojunk popular-element handling), `Differ`, `ndiff`,
    `unified_diff`, `context_diff`, `get_close_matches`,
    `restore`, `Match`, `IS_LINE_JUNK`/`IS_CHARACTER_JUNK`.
    Limits: `HtmlDiff` raises `NotImplementedError`;
    diff/grouped-opcode results are lists, not generators;
    sequences are materialised to lists. Under `--ffi` the
    real stdlib module is used.
  - `keyword` (`kwlist`/`softkwlist`/`iskeyword`/
    `issoftkeyword`), `itertools` (`count`/`cycle`/`repeat`/
    `chain`+`from_iterable`/`compress`/`dropwhile`/`takewhile`/
    `filterfalse`/`islice`/`starmap`/`zip_longest`/`accumulate`/
    `product`/`permutations`/`combinations`/
    `combinations_with_replacement`/`groupby`/`tee` (shared
    materialised cache)/`pairwise`/`batched`), `textwrap`
    (`dedent`/`indent`/`TextWrapper`/`wrap`/`fill`/`shorten`;
    no hyphen breaking), `struct` (`pack`/`unpack`/
    `unpack_from`/`pack_into`/`calcsize`/`Struct`, format chars
    `x c b B h H i I l L q Q n N e f d s p P`, byte orders
    `< > = ! @` with x86_64 alignment for `@`, IEEE-754
    half/single/double by hand), `locale` (C/POSIX only;
    `setlocale`/`getlocale`/`localeconv`/`strxfrm`/`strcoll`/
    `format_string`, other locales raise `locale.Error`),
    `decimal` (exact coefficient/exponent `Decimal` arithmetic,
    `quantize` rounding modes, `Context`/`getcontext`/
    `setcontext`/`localcontext`, `as_tuple`; `from_float` uses
    the shortest repr, not the exact binary expansion, and
    transcendental methods are float fallbacks), `array`
    (`array` typecodes `bBuhHiIlLqQfd`, `tobytes`/`frombytes`/
    `tolist`/`byteswap`), `codecs` (`encode`/`decode`/`lookup`/
    incremental UTF-8 codec/BOM constants; `getreader`/
    `getwriter` raise `NotImplementedError`), `pprint`
    (`pformat`/`pprint`/`PrettyPrinter`/`saferepr`), `reprlib`
    (`Repr`/`aRepr`/`repr`), and `yarl` (`URL` parsing and
    `with_*`/`joinpath`/`update_query` subset; no IDNA/
    punycode or strict validation). Under `--ffi` the real
    stdlib/`yarl` modules are used.
  - `aiohttp` client subset + `requests` subset (foreign
    packages, shimmed standalone over the `socket`/`http`
    shims): `ClientSession` get/post/put/delete/head/patch/
    options/request (async context manager and awaitable),
    `ClientResponse` status/reason/headers/url/cookies/
    history/content (`StreamReader` read/readline/iter_any/
    async-for lines)/ok/content_type, async `read`/`text`/
    `json`, `raise_for_status`, `ClientTimeout`,
    `TCPConnector`/`UnixConnector`/`BaseConnector` semantics,
    `CookieJar`, `FormData` (urlencoded + multipart),
    `WSMsgType`, and the `ClientError` hierarchy;
    `requests` get/post/…/`Session`, `Response`
    status_code/text/content/json/headers/cookies/history/
    ok, `raise_for_status`, `iter_content`/`iter_lines`
    (lists, not generators), `codes`, and the
    `requests.exceptions` hierarchy. Shared core: real
    HTTP/1.1, redirects with history, gzip decompression,
    cookies, query params, Basic auth, `http://` proxy.
    Limits: bodies are fully buffered (streaming APIs
    iterate the buffer), requests run synchronously inside
    the coroutine (no concurrent I/O), no connection
    pooling, no WebSocket client (`ws_connect` raises
    `ClientError`), and `aiohttp.web` is a stub raising
    `NotImplementedError` on use. Under `--ffi` the real
    installed `aiohttp`/`requests` are used.
  - `ssl` + HTTPS: real TLS over OpenSSL, loaded at runtime
    via `dlopen` (`libssl.so.3`/`.so`/`.so.1.1`, macOS
    `.dylib`) — no link-time dependency, so standalone
    binaries stay libc/libm-only until TLS is used; if
    OpenSSL is absent, a clear `SSLError` is raised (never
    faked). `SSLContext` client+server, `wrap_socket`,
    SNI, hostname + system-CA verification, ALPN,
    `load_cert_chain` (incl. password), `load_verify_locations`
    (cafile/capath/cadata), `create_default_context`,
    `getpeercert` subject/issuer, `cipher()`/`version()`.
    HTTPS works in `http.client.HTTPSConnection`, the
    `aiohttp` shim (`TCPConnector(ssl=…)`, per-request
    `ssl=`) and the `requests` shim (`verify=`/`cert=`), and
    `uvicorn` `ssl_keyfile`/`ssl_certfile`. Limits: no
    MemoryBIO/`wrap_bio`, no SNI callback, no session
    resumption, `SSLSocket` wraps rather than subclasses
    `socket`, HTTPS proxies (CONNECT) unsupported. Under
    `--ffi` the real stdlib `ssl` is used.
  - Web framework subsets (foreign packages, shimmed
    standalone over the `socket` shim; real packages under
    `--ffi`): `starlette` (applications/routing/requests/
    responses/websockets/datastructures/middleware incl.
    CORS/staticfiles/background/exceptions/status/types),
    `fastapi` (`FastAPI`/`APIRouter`, method + websocket
    decorators, path/query/header/cookie/form/file/body
    injection, `Depends` incl. `Annotated[…, Depends(…)]`
    and security dependencies `HTTPBearer`/`HTTPBasic`/
    API-key/OAuth2-password-bearer, 422 validation errors,
    exception handlers, middleware, mount, streaming
    responses, basic `openapi()` + `/openapi.json`/`/docs`/
    `/redoc`), `flask` (`Flask`/`Blueprint`, route
    converters, `request`/`g`/`session`, `jsonify`/
    `redirect`/`abort`/`send_file`/`send_from_directory`,
    `render_template(_string)` subset, `url_for`,
    `test_client`, WSGI app, concurrent `run()`), `uvicorn`
    (`run`/`Config`/`Server`, `"module:attr"` + factory,
    lifespan, TLS via `ssl_keyfile`/`ssl_certfile`),
    `pydantic` (`BaseModel` defaults/`Field`/validators/
    serializers/`model_dump`/`model_validate`, `RootModel`,
    `TypeAdapter`), `a2wsgi` (`WSGIMiddleware`/
    `ASGIMiddleware`), and a `markitdown` stub (registry +
    converter dispatch; built-in conversion raises
    `NotImplementedError`, never faked). Real HTTP serving
    (chunked request/response, WebSocket frames in the
    Starlette/FastAPI path). Connections are served
    concurrently, one asyncio-shim task each: a socket read or
    write that would block suspends only that connection
    (fd readiness), so slow clients, streaming responses and
    WebSockets do not hold up others; the same goes for the
    WSGI server and Flask `run()`. Limits: `Connection: close`
    (no keep-alive); TLS connections are handled blocking once
    their first bytes arrive; no
    pydantic annotation-driven validation (coercion only
    from a default value's type; model-annotated FastAPI
    parameters receive the parsed dict standalone);
    `response_model` recorded, not enforced; basic OpenAPI;
    Flask template subset with autoescape **off** and an
    unsigned session cookie; `uvicorn` `reload=True` raises
    and `workers>1` is ignored with a note; no TLS in Flask
    `run()`.
  - `bs4` (BeautifulSoup subset, standalone; real package under
    `--ffi`): `BeautifulSoup(markup, "html.parser"/"xml")`,
    `Tag`/`NavigableString`/`Comment`/`Doctype`/`ResultSet`,
    `find`/`find_all` (name/list/callable/regex, attrs dict,
    `class_`/kwargs, `string=`, limit, recursive), `select`/
    `select_one` (selector lists, descendant/`>`/`+`/`~`,
    `#id`/`.class`, attribute operators, `:not`/`:has`/
    `:contains`/`:root`/`:empty`/nth-child family), `attrs`/
    `get`/`has_attr`/item access, multi-valued `class`/`rel`
    lists, `get_text`/`text`/`string`/`strings`, `title`-style
    dynamic tag access, `soup(["meta"])`, `extract`/`decompose`/
    `unwrap`/`replace_with`/`append`/`insert`, `new_tag`/
    `new_string`, serialization with alphabetically sorted
    attributes, `decode_contents`/`prettify`. Limits: only the
    `html.parser` and `xml` tree builders (others raise
    `FeatureNotFound`; `xml` is the same tokenizer without void
    elements, no namespace processing), no implied end tags
    (`<p>one<p>two` nests, unlike html.parser), `SoupStrainer`/
    `builder=`/`parse_only` raise `NotImplementedError`,
    `NavigableString` is not a `str` subclass standalone
    (`isinstance(x, str)` is `False`; it compares equal to
    `str` and delegates `str` methods), unknown entities keep
    their trailing semicolon.
  - `cryptography` + `Crypto` (pycryptodome) subsets
    (standalone; real packages under `--ffi`): real crypto via
    OpenSSL EVP dlopen()ed at runtime (libcrypto, no link-time
    dependency; clear error if absent, never faked). RSA key
    generation, PEM/DER serialization (PKCS8/Traditional/SPKI/
    PKCS1, password-encrypted PEM), PKCS1v15/OAEP
    encrypt+decrypt, PKCS1v15/PSS sign+verify, public/private
    numbers and reconstruction; hashes, HMAC, AES
    ECB/CBC/CTR/CFB/OFB/GCM, ChaCha20-Poly1305, TripleDES-CBC,
    PKCS7/ANSIX923 padding, PBKDF2/HKDF/Scrypt, Fernet/
    MultiFernet; `Crypto.Cipher` AES/DES3/ChaCha20_Poly1305/
    PKCS1_OAEP/PKCS1_v1_5, `Crypto.PublicKey.RSA`,
    `Crypto.Signature` pkcs1_15/pss, `Crypto.Hash`,
    `Crypto.Util.Padding`, `Crypto.Random`. Limits: RSA only
    (EC/Ed25519/x509 raise `UnsupportedAlgorithm`), cipher
    contexts buffer until `finalize()` (concatenated output
    identical), encrypted DER private keys unsupported (use
    PEM), OpenSSH key format unsupported, AES-CCM/SIV/OCB and
    ChaCha20-non-AEAD raise, GCM `decrypt()` without
    `decrypt_and_verify()` raises in the `Crypto` shim.
  - `enum` (standalone; real module under `--ffi`):
    `Enum`/`IntEnum`/`StrEnum`/`Flag`/`IntFlag`, `auto()`,
    aliases (identity, excluded from iteration, in
    `__members__`), value/name lookup, `_missing_`,
    `_generate_next_value_`, custom `__init__`/`__new__`
    (tuple member values unpacked), mixed-in bases
    (`class C(str, Enum)`, `(int, Enum)`, `(tuple, Enum)`),
    named Flag composites and pseudo-members, boundaries
    (`STRICT`/`KEEP`/`CONFORM`/`EJECT`), `@unique`,
    `@verify(UNIQUE/CONTINUOUS)`, `@global_enum`,
    `member()`/`nonmember()`/`_ignore_`, and the functional
    API (`Enum('E', 'A B')`, pairs, `start=`/`type=`).
    Members are native class instances registered in a C
    registry, so methods/properties/classmethods (including
    iterating `cls`), `isinstance` against the mixin type,
    and identity all behave as in CPython. Limits: members
    cannot be added after class creation, extending an enum
    with members raises `TypeError` as in CPython,
    `type(EnumClass)` prints `<class 'type'>` (not
    `<class 'enum.EnumType'>`), and pickle support is
    `__reduce_ex__` returning `(EnumClass, (value,))`.
  - `ast` + `token`/`tokenize` (standalone; real modules
    under `--ffi`): `tokenize` is a hand-written lexer
    producing CPython-shaped `TokenInfo` tuples (NAME/NUMBER/
    STRING/OP/COMMENT/NEWLINE/NL/INDENT/DEDENT/ENDMARKER and
    FSTRING_START/MIDDLE/END, `generate_tokens`, bytes
    `tokenize` with ENCODING, `detect_encoding`, `untokenize`);
    `ast.parse` is a recursive-descent parser over those
    tokens producing node objects for the full CPython 3.12
    node set (`Module`/`FunctionDef`/`Call`/`Name`/`Constant`/
    `Match`/type parameters/… with `lineno`/`col_offset`/
    `end_lineno`/`end_col_offset` as UTF-8 byte offsets),
    plus `walk` (BFS), `iter_fields`/`iter_child_nodes`,
    `NodeVisitor`/`NodeTransformer`, `literal_eval`, `dump`
    (including `include_attributes`/`indent`), `unparse`,
    `get_docstring`, `get_source_segment`,
    `copy_location`/`fix_missing_locations`/
    `increment_lineno`. Verified against CPython: `dump`
    identical on 129/130 real files sampled from the stdlib
    and site-packages (1 skipped, CPython `SyntaxError`), and
    token streams identical on the test corpus. Limits: the
    parser is lenient (some invalid programs CPython rejects
    are accepted), type comments are not attached
    (`type_ignores` is empty), `\N{...}` string escapes raise
    `SyntaxError`, syntax-error messages/positions are
    approximate, and `compile()` of a node tree is not
    available standalone. `tokenize` limits: type comments
    are plain COMMENT tokens, soft keywords are NAME.
  - `optparse`, `fractions`, `numbers`, `calendar`,
    `linecache`, `contextvars`, `bisect` (standalone; real
    modules under `--ffi`): `optparse` `OptionParser`/
    `OptionGroup`/`Values` with store/store_const/store_true/
    store_false/append/count/callback/help/version actions,
    int/float/complex/choice types, abbreviated long options,
    CPython-shaped usage/help/error output (help wrapping is
    a simple approximation; `Values.read_module`/`read_file`
    raise `NotImplementedError`); `fractions.Fraction` exact
    rational arithmetic (construction from int/float/str/
    `as_integer_ratio`, `limit_denominator`, CPython numeric
    hash so equal numbers hash equal); `numbers` ABC hierarchy
    (`Number`>`Complex`>`Real`>`Rational`>`Integral`;
    builtin int/float/complex are not virtual subclasses, so
    `isinstance(1, numbers.Integral)` is `False` standalone);
    `calendar` with `Day`/`Month` IntEnums, `Calendar`/
    `TextCalendar`/`HTMLCalendar` (English names only;
    `itermonthdates` yields `(year, month, day)` tuples, not
    `datetime.date`); `linecache` getline/getlines/cache;
    `contextvars` `ContextVar`/`Context`/`Token`/
    `copy_context` over a single global current context (no
    per-thread/asyncio-task isolation); `bisect` with `key=`.
  - `pickle` + `copyreg` (standalone; real modules under
    `--ffi`): real pickle format, protocols 0-5
    (`dump`/`dumps`/`load`/`loads`, `Pickler`/`Unpickler`,
    `persistent_id`/`persistent_load`); dumps are
    byte-identical to CPython for the tested corpus (scalars,
    containers, `collections`/`datetime`/`Decimal`/`Fraction`/
    `pathlib` values, user classes via global name,
    `__reduce_ex__`/`__getstate__`). Limits: globals resolve
    only in `__main__`/compiled modules and the shimmed
    stdlib subset (local/nested classes raise
    `PicklingError`), `dispatch_table` is recorded but not
    consulted, recursive-container identity is not preserved
    standalone (structure is), and `loads` of untrusted data
    is unsafe exactly as in CPython. `copyreg` dispatch
    registration is recorded; registered reducers for foreign
    types are not invoked standalone.
  - `ctypes` + `ctypes.util` (standalone via dlopen/libffi;
    real module under `--ffi`): `CDLL`/`PyDLL`, scalar types,
    `POINTER`, `Array` subclasses, `create_string_buffer`/
    `create_unicode_buffer`, `Structure`/`Union` with natural
    alignment/`_pack_`/bitfields/nested fields, `byref`,
    `cast`, `sizeof`/`alignment`/`addressof`, `string_at`,
    `memmove`/`memset`, errno, foreign calls with
    `argtypes`/`restype`/`errcheck` including variadic
    functions, and `CFUNCTYPE` callbacks through libffi
    closures (libffi is dlopened at runtime; without it a
    generated trampoline covers int/pointer/double calls with
    at most 6 arguments). Limits: struct-by-value arguments/
    returns and `c_longdouble` raise `NotImplementedError`,
    `c_int * 3` array-type creation is not dispatched (use an
    `Array` subclass or `create_string_buffer`), callbacks
    need libffi and an exception in a callback propagates
    through the C caller without cleanup, buffers leak (no
    `__del__`), `WinDLL`/`OleDLL` raise `OSError`, attribute
    names colliding with builtins (e.g. `libc.abs`) need
    `libc["abs"]`, and `use_errno` is best-effort.
  - `annotationlib` (standalone; real module under `--ffi`
    on Python 3.14+): `Format`, `ForwardRef`,
    `get_annotations`, `type_repr`, `annotations_to_string`,
    `call_annotate_function`,
    `get_annotate_from_class_namespace`. Limits: annotations
    are the compiled `__annotations__` dicts (string
    annotations stay strings for `VALUE`); `eval_str` and
    `ForwardRef.evaluate()` raise `NotImplementedError`.
    `trio` (+ `trio.abc`/`lowlevel`/`from_thread`/
    `to_thread`/`socket`/`testing`): stub — imports and
    subclassing `trio.abc` bases work so optional-trio code
    compiles, calling/constructing anything raises
    `NotImplementedError`; exception types are real. Real
    trio is used under `--ffi`. `importlib.machinery` /
    `readers` / `simple` / `_bootstrap` /
    `_bootstrap_external` / `_abc`: suffix constants,
    finder/loader classes, `PathFinder.find_spec` over
    compiled modules; dynamic loading of `.py`/`.so` files
    standalone raises `NotImplementedError`.
  - `heapq`: heappush/pop/replace/pushpop/heapify,
    nlargest/nsmallest (with `key=`), lazy `merge`
    (reverse merge of non-numeric keys is materialised).
    `concurrent.interpreters`: stub — main interpreter
    introspection works, `create()`/`exec()` raise
    `NotImplementedError`. `brotli` (+ `_brotli`): real
    compression via system libbrotli dlopen through the
    ctypes shim (no link dependency; `brotli.error` if the
    library is absent); `Compressor`/`Decompressor` buffer
    and run the one-shot C API, decompressed output is
    capped at 64 MiB (shim used in both modes, since it
    already calls the real library). `heapq` /
    `concurrent.interpreters` use the real modules under
    `--ffi`.
  - `lxml.etree` / `lxml.html` (standalone; real lxml under
    `--ffi`): real XML parsing over the ElementTree shim and
    HTML parsing over the html.parser shim, `_Element` /
    `ElementBase` (subclassable, incl.
    `ElementNamespaceClassLookup` custom element classes),
    `getparent`/`getroottree`, `nsmap`/`prefix`,
    `addprevious`/`addnext`/`replace`/`drop_tree`/`drop_tag`,
    find/findall, an XPath subset (`/`, `//`, `./`, `.//`,
    `*`, `prefix:tag` with `namespaces=`, `[@attr]`,
    `[@attr='v']`, `[n]`, `[last()]`, `contains()`,
    `text()=`, child/parent/ancestor/descendant/sibling
    axes, union, trailing `/text()` and `/@attr`,
    `count()`/`string()`/`boolean()`), a cssselect subset,
    `tostring` (pretty_print/xml_declaration/encoding/method),
    `ElementTree` parse/write, `iterparse`, `XMLParser` /
    `HTMLParser` (`remove_blank_text`; `recover` does a
    simple close-open-tags repair), `Comment` /
    `ProcessingInstruction` / `CDATA` / `QName` / `xmlfile`,
    and `lxml.html` `HtmlElement` (`text_content`, `classes`,
    `find_class`, `get_element_by_id`, `iterlinks`,
    `fragment_fromstring`). Limits: no XSLT/XMLSchema/RelaxNG/
    DTD validation/XInclude (raise `NotImplementedError`),
    namespace declarations are collected document-wide onto
    the root `nsmap`, `sourceline` is 0, XPath/cssselect are
    the subsets above. `cffi` (+ `_cffi_backend`): stub —
    imports and `FFI()` construction work so optional-cffi
    code compiles, `cdef`/`dlopen`/`set_source`/`verify` and
    backend construction raise `NotImplementedError`; use
    the `ctypes` shim standalone or real cffi under `--ffi`.
  - `multiprocessing` (standalone; real module under
    `--ffi`): real fork-based `Process` (target/args inherited
    through fork, so closures work; subclass `run()` too),
    `Queue`/`SimpleQueue`/`JoinableQueue` and `Pipe`/
    `Connection` passing pickle-framed objects over pipes,
    `Pool` (`map`/`imap`/`imap_unordered`/`starmap`/`apply`/
    `apply_async`/`map_async`; workers are forked per call,
    initializer runs in each worker, results/exceptions come
    back pickled), `Lock`/`RLock`/`Semaphore`/
    `BoundedSemaphore`/`Event`/`Condition`/`Barrier` and
    `Value`/`Array` backed by an unlinked temporary file
    shared across fork (`flock` via the ctypes shim), and a
    `Manager` serving `dict`/`list` proxies from a forked
    process. Limits: fork start method only (`spawn` raises
    `ValueError`), Pool worker state does not persist between
    calls, `Queue.qsize()` is approximate, other Manager
    proxy types and `shared_memory` are not provided.
    `h2` (+ `connection`/`config`/`events`/`exceptions`/
    `settings`/`stream`): stub — imports, event/exception
    types and setting codes work so optional HTTP/2 code
    compiles, constructing `H2Connection`/`H2Configuration`
    raises `NotImplementedError`; real h2 under `--ffi`.
    `xml.sax` (+ `handler`/`saxutils`/`xmlreader`),
    `xml.dom`/`xml.dom.minidom`, `xml.parsers.expat` and
    `xml.etree.cElementTree`: real SAX event dispatch, DOM
    tree (`Document`/`Element`/`Text`, `getElementsByTagName`,
    `toxml`/`toprettyxml`) and expat-style handlers over the
    ElementTree shim parser; namespace prefixes are not
    preserved (local names reported), no DTD/external
    entities, expat input is buffered until the final
    `Parse` call.
  - `et_xmlfile` (standalone; real package under `--ffi`):
    incremental XML writer with the `lxml.etree.xmlfile`
    shape openpyxl uses — `xmlfile(out)` context manager,
    `.element(tag, attrib, nsmap)` context manager,
    `.write(str | Element)`, namespace declarations emitted
    where a prefix first appears in scope. Limits: no
    buffered-mode distinction, no HTML mode.
    `pip` (+ `pip._internal`): stub — imports work so code
    probing for pip compiles, `main()` raises
    `NotImplementedError`; real pip under `--ffi`.
  - `numpy` (+ `numpy.random`, `numpy.linalg`; standalone,
    real numpy under `--ffi`): sound pure-Python subset —
    `ndarray` over a flat list (contiguous, copy semantics,
    no views/strides aliasing), `array`/`asarray`/`zeros`/
    `ones`/`full`/`empty`/`arange`/`linspace`/`eye`/`diag`,
    elementwise arithmetic with basic broadcasting,
    `matmul`/`dot` (1-D/2-D), indexing/slicing/bool-mask,
    `reshape`/`transpose`/`flatten`, `sum`/`mean`/`min`/
    `max`/`std`/`var`/`prod`/`cumsum` with `axis`,
    `argmin`/`argmax`/`argsort`/`sort`/`unique`/`where`/
    `concatenate`/`stack`/`clip`, `sqrt`/`exp`/`log`/
    `sin`/`cos` ufuncs, `tolist`/`astype`/`copy`, common
    numeric `dtype`s, `numpy.random` legacy + `default_rng`
    (sequences differ from real numpy), `numpy.linalg`
    `norm`/`det`/`inv`/`solve` for small dense matrices.
    Limits: no BLAS/SIMD, structured/record dtypes,
    `datetime64`, FFT, or `eig`/`svd`/`qr` (raise
    `NotImplementedError`); comparison operators are
    coerced to bool by the compiler, so `a > 2` raises via
    `__bool__` — use `np.greater`/`less`/`equal`/
    `not_equal`/`greater_equal`/`less_equal`; float
    formatting in `repr`/`str` is Python's; performance is
    interpreted-loop speed.
  - `pandas` (+ `pandas.core`/`core.frame`/`core.series`/
    `core.indexes.base`/`errors`, `pandas._libs.*` stubs;
    standalone, real pandas under `--ffi`): sound
    pure-Python subset — `Index`/`Series`/`DataFrame` over
    column lists, construction from dicts / list-of-dicts /
    list-of-lists, column + mask + `loc`/`iloc` selection,
    `head`/`tail`, `describe`, `sum`/`mean`/`min`/`max`/
    `std`/`var`/`median`/`count`/`nunique`/`value_counts`,
    `sort_values`/`sort_index`, `groupby` aggregations,
    `dropna`/`fillna`, `drop`/`rename`/`assign`/
    `reset_index`/`set_index`/`drop_duplicates`,
    `concat`/`merge` (inner/left/right/outer),
    `read_csv`/`read_table` over the `csv` shim with
    int/float/str inference, `to_csv`/`to_dict`/`to_json`.
    `numpy._core.*`/`numpy.core.*` aliases re-export the
    numpy shim surface. Limits: no
    datetime64/timedelta/categorical/sparse dtypes (raise
    `NotImplementedError`), no MultiIndex, pivot/resample/
    rolling, or Excel/parquet/SQL IO; `pandas._libs.*`
    native kernels are stubs that raise on use; repr is a
    plain aligned table, not pandas' exact formatting;
    comparison operators are coerced to bool by the
    compiler, so `df[df["a"] > 1]` raises via `__bool__` —
    use `df[df["a"].gt(1)]`; performance is list-loop speed.
  - `zoneinfo` (standalone, real module under `--ffi`):
    `ZoneInfo` with real TZif parsing (v1-v4, 64-bit
    transitions) of the system tzdata under `TZPATH`,
    PEP 495 fold/gap handling, POSIX TZ footer rules after
    the last recorded transition, `from_file`,
    `available_timezones`, `reset_tzpath`, `clear_cache`,
    `ZoneInfoNotFoundError`; validated against CPython over
    all 498 zones (offsets/names/dst/fold, historical and
    footer years). Limits: system tzdata only (no `tzdata`
    package fallback); `ZoneInfo(key)` is not
    identity-cached standalone, so equality/hash are by key
    and `is` between two constructions is `False`.
  - `pydoc` (standalone, real module under `--ffi`):
    `render_doc`/`help`/`doc` with CPython's `TextDoc`
    format (backspace-bolded headings; `plaintext` renderer
    without), `getdoc`/`splitdoc`/`describe`/`isdata`/
    `synopsis`, for function values (signatures from the
    compiler's parameter metadata), class objects (methods/
    class vars from `__dict__`, MRO groups) and module
    objects. Limits: string module names cannot be located
    standalone (`render_doc("os")` raises `ImportError`;
    pass the object), `locate`/`writedoc`/`HTMLDoc` raise
    `NotImplementedError`, `apropos` returns `[]`, no pager
    or interactive help; a method whose first parameter is
    not named `self` is shown under "Static methods".
  - `pyarrow` (+ `compute`/`parquet`/`ipc`/`fs`/`dataset`/
    `types`/`lib`/`csv`/`json`/`feather`/`flight`/`memory`/
    `error`; stub standalone, real package under `--ffi`):
    imports, subclassable stub classes and the real
    exception hierarchy (`ArrowInvalid(ValueError)`, …);
    constructing or calling anything raises
    `NotImplementedError` — no Arrow behaviour is faked.
  - `tarfile` (standalone, real module under `--ffi`):
    real ustar/GNU/PAX reading and writing (buffered in
    memory like `zipfile`), plain/gzip/bzip2/xz archives
    (`r:*` autodetects all four; `compresslevel`/`preset`
    honoured),
    `TarInfo`/`add`/`addfile`/`gettarinfo`,
    `extract`/`extractall`/`extractfile`, GNU
    longname/longlink and PAX extended headers, base-256
    numeric fields on read, `data`/`tar`/`fully_trusted`
    extraction filters. Limits: sparse files,
    multi-volume archives and device/fifo extraction
    raise; stream modes are accepted but buffered;
    extraction strips absolute/parent components unless
    `fully_trusted` is given. `dis` (standalone, real
    module under `--ffi`): the CPython 3.12 opcode tables
    (`opname`/`opmap`/`has*`/`cmp_op`, named opcode
    constants, `Instruction`/`Positions`) are real data;
    disassembly entry points raise `NotImplementedError`
    — a native binary has no CPython bytecode, and none
    is faked. `gc` (standalone, real module under
    `--ffi`): the control surface is real
    (enable/disable, thresholds, debug flags, callbacks,
    `collect()` reporting 0 — there is no cyclic collector
    or tracked-object graph standalone);
    `get_objects`/`get_referrers`/`get_referents`/
    `is_tracked` raise `NotImplementedError`.
    `simplejson` (+ `decoder`/`encoder`/`scanner`;
    standalone, real package under `--ffi`): real
    encoder/decoder with the simplejson options
    (`ignore_nan` — NaN/Infinity encode as `null` by
    default, `use_decimal`, `namedtuple_as_object`,
    `tuple_as_array`, `int_as_string_bitcount`,
    `item_sort_key`, `for_json`, `parse_float`/`parse_int`/
    `parse_constant`, `object_hook`/`object_pairs_hook`).
    Limits: circular references are caught by a recursion
    depth cap; `__version__` is `"0+pyaot"`.
  - `bz2` (+ `_bz2`) / `lzma` (+ `_lzma`) (standalone,
    real modules under `--ffi`): real compression via the
    system libbz2/liblzma dlopen through the ctypes shim
    (streaming `BZ2_bzCompress`/`lzma_code` over manually
    laid-out 64-bit stream structs, no link dependency;
    clear `OSError`/`LZMAError` if the library is absent).
    `compress`/`decompress` (multi-stream, trailing junk
    ignored like CPython), `BZ2Compressor`/
    `BZ2Decompressor` and `LZMACompressor`/
    `LZMADecompressor` (`eof`/`unused_data`/`needs_input`/
    `max_length`), `BZ2File`/`LZMAFile` and `open` binary
    and text; lzma `FORMAT_XZ`/`FORMAT_ALONE`/
    `FORMAT_RAW`/`FORMAT_AUTO`, integrity checks, presets
    (incl. `PRESET_EXTREME`) and filter chains
    (LZMA1/LZMA2/delta/BCJ), `is_check_supported`.
    Byte-identical output to CPython (same libraries),
    cross-validated both directions. Limits: 64-bit only;
    file reading decompresses the whole stream into memory
    (like the gzip shim); `tarfile` bzip2/xz and `zipfile`
    `ZIP_BZIP2`/`ZIP_LZMA` are wired through these shims.
  - `scipy` (+ `optimize`/`stats`/`sparse`/`sparse.linalg`/
    `sparse.csgraph`/`linalg`/`signal`/`special`/
    `integrate`/`interpolate`/`ndimage`/`io`/`fft`/
    `spatial`/`spatial.transform`/`spatial.distance`/
    `cluster`/`cluster.vq`/`cluster.hierarchy`/
    `constants`/`misc`/`_lib`), `numexpr`, and
    `onnxruntime` (+ `capi`/`backend`/`quantization`/
    `transformers`/`tools`/`datasets`; stubs standalone,
    real packages under `--ffi`): imports, subclassable
    stub classes (the union of the submodules' common
    names, same source reused) and real exception types
    (`scipy.linalg.LinAlgError`, `numexpr.NumExprError`,
    `onnxruntime.RuntimeException`, …); constructing or
    calling anything raises `NotImplementedError` — no
    numerical/ML behaviour is faked. `__version__` is
    `"0+pyaot"`.
  - `multidict` (+ `multidict._multidict`; standalone,
    real package under `--ffi`): `MultiDict`/`CIMultiDict`
    over an ordered pair list (`add`/`extend`/`update`/
    `merge`, `getall`/`getone`/`popall`/`popone`,
    `setdefault`, `to_dict`, case-insensitive keys for
    `CIMultiDict`), `MultiDictProxy`/`CIMultiDictProxy`,
    `istr`, `MultiMapping`/`MutableMultiMapping`.
    Limits: `keys()`/`values()`/`items()` return lists,
    not live views; `__version__` is `"0+pyaot"`.
    `numpy.linalg._umath_linalg` aliases the
    `numpy.linalg` shim (`det`/`inv`/`solve`; LAPACK
    kernels `eig`/`svd`/`qr`/`cholesky`/`lstsq`/`slogdet`
    raise `NotImplementedError`). The `pandas._libs.*`
    stub now covers every submodule (`tslibs.fields`/
    `tslibs.base`/`byteswap`/`sas`/`tslib`/`_cyutility`
    included) with the union of names from pandas'
    `.pyi` stubs.
  - `numba` (+ `core.*`/`typed`/`types`/`cuda`/`extending`
    submodules; standalone, real package under `--ffi`):
    passthrough — `jit`/`njit`/`cfunc`/`vectorize`/
    `guvectorize`/`stencil`/`generated_jit` return the plain
    function unchanged (pyaot already compiles it natively;
    signatures/options accepted and ignored), `prange` is
    serial `range`, `objmode` is a no-op context manager,
    `cuda.is_available()` is `False`. Limits:
    `vectorize`/`guvectorize` return the scalar function,
    not a ufunc; `typed.Dict`/`typed.List` raise
    `NotImplementedError`. `torch` (+ `nn`/`nn.functional`/
    `optim`/`utils.data`/`cuda`/`jit`/`autograd`/
    `distributed`/`amp`/`onnx`; stub standalone, real
    package under `--ffi`): imports/subclassing work,
    `dtype`/`device` value objects, `cuda.is_available()`
    is `False`, `no_grad`/`inference_mode` no-op context
    managers/decorators; constructing tensors/modules or
    calling compute functions raises `NotImplementedError`.
    `typing_extensions` expanded to the full construct
    surface (`Annotated`/`Literal`/`Final`/`Self`/
    `NotRequired`/`Required`/`ReadOnly`/`TypeGuard`/
    `TypeIs`/…, `TypeVar`/`ParamSpec`/`NewType`/
    `TypeAliasType`, `final`/`override`/`overload`/
    `deprecated`/`runtime_checkable` passthrough
    decorators, `cast`/`assert_type`/`reveal_type`
    identity, `sentinel`, `Doc`, `Format`). Limits:
    `get_origin`/`get_args` return `None`/`()`,
    `evaluate_forward_ref` raises.
  - `rich` (+ `console`/`text`/`table`/`panel`/`rule`/
    `tree`/`progress`/`syntax`/`markdown`/`json`/
    `columns`/`align`/`padding`/`style`/`theme`/`color`/
    `segment`/`box`/`emoji`/`traceback`/`logging`/
    `pretty`/`live`/`status`/`layout`/`prompt`/… and
    `pip._vendor.rich.*`; standalone, real package under
    `--ffi`): real rendering — `Console` markup to ANSI
    on terminals (stripped otherwise), `Text`, `Table`,
    `Panel`, `Rule`, `Tree`, `Progress`, `Syntax` (plain,
    no pygments highlighting), `Markdown`, `JSON`,
    `Columns`, `Align`, `Padding`, box constants,
    `traceback.install` no-op, `RichHandler`. Rendering
    verified byte-identical against pip's vendored rich
    for the common surface. Limits: no Live/layout/
    screen/pager interactivity (Live renders once on
    exit, Status is a no-op context), small emoji table,
    cell width counts code points (no East-Asian wide
    handling), highlighters do not colour numbers/URLs.
    `IPython` (+ `display`/`core.*`/`terminal.*`; stub
    standalone, real package under `--ffi`):
    `get_ipython()` returns `None` (no shell standalone),
    `display()` prints, display objects carry their data,
    magic registration decorators pass through; starting
    a shell/`embed()` raises `NotImplementedError`.
    `winreg`/`_winreg` (stub standalone, real module
    under `--ffi` on Windows): constants carry their real
    Windows values; every registry operation raises
    `NotImplementedError`.
  - `traitlets` (+ `config`/`utils.bunch`/
    `utils.importstring`/`log`; standalone, real package
    under `--ffi`): real trait descriptors with validation
    (`Int`/`Float`/`Bool`/`Unicode`/`Enum`/`List`/`Dict`/
    `Instance`/`Type`/`Union`/…), `@default`/`@validate`/
    `@observe`, change notification with
    `hold_trait_notifications`, `link`/`directional_link`,
    `Bunch`, `Config`/`Configurable`/
    `SingletonConfigurable`/`Application` (CLI
    `--Class.trait=value` and aliases). Limits: config
    file loaders raise `NotImplementedError`, `add_traits`
    is instance-level only, help text is abbreviated.
    `mmap` (standalone, real module under `--ffi`): real
    POSIX memory mapping via libc `mmap`/`munmap`/`msync`/
    `madvise` (dlopen through the ctypes shim, no link
    dependency) — file-backed and anonymous mappings,
    read/write/seek/find, slicing, `flush`/`move`/
    `resize`, read-only mappings raise `TypeError` on
    write like CPython. Limits: no Windows tagname, no
    buffer-protocol export (`memoryview(m)` unsupported).
    `openpyxl`/`openpyxl.tests` (stub standalone, real
    package under `--ffi`): imports and exception types
    work; constructing a `Workbook` or calling
    `load_workbook` raises `NotImplementedError`.
    `getpass` (standalone, real module under `--ffi`):
    real unix `getpass()` — `/dev/tty`, prompt, echo
    disabled via libc `tcgetattr`/`tcsetattr` through the
    ctypes shim, terminal restored, newline written;
    CPython's fallback (prompt + `GetPassWarning`, stdin
    line, `EOFError`) without a controlling terminal;
    `getuser()` env precedence then `/etc/passwd` by uid.
    Limits: POSIX/glibc only, no `echo_char`.
    `python_calamine` and `onnx` (+ `helper`/
    `numpy_helper`/`mapping`/`checker`/`shape_inference`/
    …; stubs standalone, real packages under `--ffi`):
    imports, exception types and `SheetTypeEnum` work;
    constructing a workbook/`ModelProto` or calling
    `load_workbook`/`onnx.load`/`helper.make_*` raises
    `NotImplementedError`.
    `odf` (+ `opendocument`/`element`/`namespaces`/`text`/
    `table`/`style`/`office`/`config`/`dc`/`meta`/`draw`/
    `presentation`/`number`/`manifest` re-exports from one
    core shim; standalone, real odfpy under `--ffi`): a
    real subset — `Element` tree (`qname` tuples,
    `attributes` keyed by `(namespace, local)`, `childNodes`
    with `Text` nodes, `addElement`/`addText`,
    `getAttribute`/`setAttribute`, `getElementsByType`,
    `str()` = text content) for the common text/table/
    style/office/config element classes, odfpy attribute
    kwargs (`valuetype`, `booleanvalue`, `stylename`,
    `fontweight`, ...) mapped to namespaced XML names, and
    `OpenDocumentText`/`Spreadsheet`/`Presentation`/
    `Drawing`/`Image`/`Chart` with `save()`/`load()` over a
    real ODF zip (mimetype stored first, `content.xml`/
    `styles.xml`/`meta.xml`/`settings.xml`/manifest), so
    pandas' ODS reader/writer shapes work and documents
    roundtrip. Limits: no schema validation, embedded
    objects/pictures are kept as elements only, `styles.xml`
    is regenerated minimal (automatic styles live in
    `content.xml`), flat XML loads but `save()` writes the
    zip form, less-common element classes are absent, and
    `odf.office.Text` is the text-node class (name
    collision in the union core).
    `yaml` (standalone, the real package under `--ffi`):
    reads configuration files — `safe_load`/`load`/`full_load`
    with block and flow collections, all scalar styles, anchors,
    aliases and `<<`. Tags, directives, `? ` keys, several
    documents and dates raise `YAMLError`; there is no dumping.
    `tomllib`/`tomli` (standalone, real modules under
    `--ffi`): a real TOML 1.0 parser — `load`/`loads`,
    `TOMLDecodeError`, tables, array-of-tables, dotted and
    quoted keys, basic/literal single- and multiline
    strings, dec/hex/oct/bin ints, floats with inf/nan,
    arrays, inline tables, offset/local datetimes, local
    dates/times. Limits: duplicate/redefinition checks are
    best-effort and error messages/positions approximate
    CPython's. `tomli_w` (standalone, real package under
    `--ffi`): real writer — `dump`/`dumps`, nested tables,
    arrays of tables, datetime/date/time; the
    `multiline_strings` option is ignored (always basic
    strings). `cStringIO` (both modes; the py2 name):
    `StringIO` subclass of the `io` shim's.
    `js` (stub standalone; the real module exists only
    under Pyodide): Pyodide's JavaScript-global bridge —
    importing works and common globals (`Object`, `Promise`,
    `fetch`, `console`, `Atomics`, `TextDecoder`, `Blob`,
    `URL`, `XMLHttpRequest`, typed arrays, ...) are present
    as proxies, but calling them or `.new()` raises
    `NotImplementedError`; browser-only globals (`window`,
    `self`, `document`, `location`, `process`,
    `crossOriginIsolated`) are absent, so `hasattr` feature
    checks answer `False` off-browser.
    `pyxlsb` (+ `workbook`/`worksheet`/`xlsbpackage`/
    `record`/`records`; stub standalone, real package under
    `--ffi`) and `pyodide` (+ `ffi`/`code`/`http`/
    `webloop`/`console`; stub standalone, real package
    under Pyodide): imports and subclassing work, `Cell`
    is a real `(r, c, v)` container and `JsException` a
    real exception type, `can_run_sync()` honestly returns
    `False` off-browser; constructing a
    `Workbook`/`Worksheet`/`JsProxy` or calling
    `open_workbook()`/`to_js()`/`run_sync()`/`run_js()`/
    `pyfetch()` raises `NotImplementedError` (no .xlsb
    reader and no JavaScript engine standalone).
    `pydantic_core` (+ `_pydantic_core`/`core_schema`;
    standalone, real package under `--ffi`): the
    `core_schema` `*_schema()` builders are real dict
    constructors (as in pydantic-core itself),
    `to_json`/`from_json`/`to_jsonable_python` run over
    the `json` shim, sentinels/`Some`/`ArgsKwargs`/error
    types are real; constructing `SchemaValidator`/
    `SchemaSerializer`/`Url`/`MultiHostUrl`/`TzInfo`
    (the Rust engine) raises `NotImplementedError`.
  - `defusedxml` (+ `common`/`ElementTree`/
    `cElementTree`/`minidom`/`sax`/`lxml`; standalone,
    real package under `--ffi`): `parse`/`fromstring`/
    `iterparse`/`parseString` over the ElementTree/
    minidom/sax/lxml shims with defusedxml's
    `forbid_dtd`/`forbid_entities`/`forbid_external`
    checks (DOCTYPE prolog scan; the xml shims never
    expand entities or fetch external references, and an
    external DTD identifier alone is allowed like real
    defusedxml). `defuse_stdlib()` raises
    `NotSupportedError` (compiled imports cannot be
    monkey-patched). `six` (+ `six.moves`; standalone,
    real package under `--ffi`): Python-3 side —
    type aliases, `ensure_binary`/`ensure_str`/
    `ensure_text`, `iterkeys`/`itervalues`/`iteritems`,
    `next`/`advance_iterator`, `reraise`/`raise_from`,
    `wraps`, `print_`, and `six.moves` aliases onto the
    stdlib shims (`tkinter`/`xmlrpc`/`socketserver`/
    `urllib.robotparser` are `None`, no shim yet).
    `add_metaclass`/`with_metaclass` raise
    `NotImplementedError` (dynamic metaclass class
    rebuilding is outside the static class model; class
    decorators other than `@dataclass` are compile
    errors anyway).
  - `urllib3` (+ `exceptions`/`util`/`util.retry`/
    `util.url`/`util.timeout`/`fields`/`filepost`/
    `response`/`poolmanager`/`connectionpool`;
    standalone, real package under `--ffi`): real
    HTTP/HTTPS over the `http.client` shim —
    `PoolManager`/`ProxyManager`/`HTTPConnectionPool`/
    `HTTPSConnectionPool`, `urllib3.request` (incl.
    `json=`), redirects, `Retry` (status forcelist +
    connect-error retries with backoff), `Timeout`,
    `parse_url`/`Url`, multipart `fields=`/
    `encode_multipart_formdata`, `HTTPResponse`
    (`data`/`json()`/`stream()`/`headers`).
    Limits: no connection pooling/reuse (each request
    opens a new connection), no HTTP/2, no proxy
    CONNECT tunnelling (`ProxyManager` https raises
    `ProxyError`; http proxying sends absolute URI).
  - `anyio` (+ `abc`/`to_thread`/`from_thread`/
    `lowlevel`; standalone, real package under
    `--ffi`): over the asyncio shim loop — `run`,
    `sleep`, `create_task_group`/`TaskGroup`
    (`start_soon`/`start`), `CancelScope`,
    `move_on_after`/`fail_after` (+`_at` forms),
    `Event`/`Lock`/`Semaphore`/`CapacityLimiter`,
    memory object streams (`send`/`receive`,
    `WouldBlock`/`EndOfStream`), `to_thread.run_sync`,
    `get_cancelled_exc_class`. Limits: asyncio backend
    only (no trio), `to_thread` runs inline in the loop
    thread, `from_thread` raises `NotImplementedError`,
    TaskGroup raises the first child exception instead
    of an `ExceptionGroup`.
  - `csv` (standalone; real module under `--ffi`):
    `reader`/`writer`/`DictReader`/`DictWriter`, dialects
    (`excel`/`excel-tab`/`unix`, register/get/list/
    unregister), `Sniffer` (`sniff`/`has_header`), quoting
    modes incl. `QUOTE_NONNUMERIC`, `escapechar`/
    `doublequote`/`skipinitialspace`/`strict`,
    `field_size_limit`. Limits: the reader materialises
    its input iterable at construction (no incremental
    streaming; quoted embedded newlines work), `Sniffer`
    is a delimiter/header heuristic subset.
    `unittest` (+ `mock`/`case`/`result`/`suite`/`loader`/
    `runner`/`main`/`signals`/`util`/`async_case`;
    standalone, real package under `--ffi`): `TestCase`
    assert* family, `setUp`/`tearDown`/`addCleanup`,
    `subTest`, skip/expectedFailure decorators,
    `TestSuite`, `TestLoader` discovery over class
    `__dict__`/`__mro__` (the compiler now records own
    methods in class `__dict__`), `TextTestRunner`,
    `FunctionTestCase`, `IsolatedAsyncioTestCase`, and
    `unittest.mock` (`Mock`/`MagicMock` child mocks, call
    recording, `side_effect`, `call`/`ANY`,
    `patch`/`patch.object`/`patch.dict`, `mock_open`).
    Limits: `unittest.main()` needs explicit `module=`
    standalone (no `__main__` discovery), failure output
    has no traceback, `assertLogs`/`assertWarns` and
    `create_autospec` raise `NotImplementedError`,
    `spec=` is not enforced, and monkeypatching a
    compiled function/method does not affect static
    dispatch (patch data attributes, or use `--ffi`).
    `encodings` (+ `aliases` and common codec submodules;
    standalone, real package under `--ffi`): full alias
    table, `normalize_encoding`, `search_function`, and
    real encode/decode (via `codecs.encode`/`decode` too)
    for utf-8/16/32, ascii, latin-1, single-byte charmap
    encodings (cp1252, iso8859-*, koi8-*, mac_*, ...),
    `unicode_escape`, `punycode`, `idna`. Limits:
    multibyte CJK encodings raise `LookupError`
    standalone; `str.encode()`/`bytes.decode()` in
    compiled code do not route through the shim.
  - `errno`: Linux errno constants + `errorcode` dict.
    `glob`: `glob`/`iglob`/`escape` with recursive `**`,
    `root_dir`, `include_hidden` (results unsorted, as in
    CPython); `dir_fd` raises `NotImplementedError`, bytes
    pathnames are decoded as UTF-8. `azure` (+ `azure.core`,
    `azure.identity`, `azure.ai.documentintelligence`,
    `azure.ai.contentunderstanding`): stub — imports work so
    optional-dependency code compiles, constructing or
    calling anything raises `NotImplementedError`; the real
    packages are used under `--ffi`.
  - `unicodedata` (standalone; real module under `--ffi`):
    `lookup`/`name`/`category`/`bidirectional`/`combining`/
    `east_asian_width`/`mirrored`/`decomposition`/`digit`/
    `decimal`/`numeric`/`normalize` (NFC/NFD/NFKC/NFKD)/
    `is_normalized`/`unidata_version` with real Unicode 15.0.0
    data for every codepoint (property runs, decomposition +
    composition exclusions, front-coded explicit names;
    CJK/Khitan/Nushu and Hangul names algorithmic; `lookup`
    also accepts formal name aliases and named sequences),
    packed as varints + DEFLATE + base85 (~184 KB blob,
    decoded lazily section by section). Limits: `ucd_3_2_0`
    and the `UCD` type are not provided; data is fixed at
    Unicode 15.0.0; character arguments are decoded from the
    byte-oriented UTF-8 `str` model, so U+0000 cannot be
    represented (`lookup("NULL")` returns `""`). `pty` (standalone; real module under
    `--ffi`): real POSIX `openpty`/`fork`/`spawn` (plus
    deprecated `master_open`/`slave_open`, `CHILD`,
    `STDIN_FILENO`/`STDOUT_FILENO`/`STDERR_FILENO`) over libc
    `openpty`/`login_tty` via the `ctypes` shim (the `os` shim
    has no `openpty`/`login_tty`/`execlp`; `spawn` does its
    own PATH search + `execve` and raw-mode stdin via libc
    termios). Limits: POSIX/glibc only (`libc.so.6`, then
    `libutil.so.1`); no `tty`/`termios` re-exports
    (`setraw`/`tcgetattr`/`tcsetattr`).
  - `stat`: Linux mode constants, `S_IS*`/`S_IFMT`/`S_IMODE`,
    `filemode`. `queue`: thread-safe `Queue`/`LifoQueue`/
    `PriorityQueue`/`SimpleQueue` with blocking `get`/`put`
    (polling under a lock, like the threading shim),
    `task_done`/`join`, `Empty`/`Full`. `configparser`:
    `ConfigParser`/`RawConfigParser` with defaults,
    basic `%(name)s` and extended `${name}` interpolation,
    `SectionProxy`, typed getters, `read`/`read_string`/
    `read_dict`/`write`; converters are stored but
    `get<name>` accessors are not synthesised.
    `asyncio.events`: re-exports the asyncio shim's
    event-loop API (`AbstractEventLoop`, `Handle`,
    `TimerHandle`, `get_event_loop`/`get_running_loop`/
    policy functions). Real modules under `--ffi`.
  - `colorsys`, `exceptiongroup`, `email.errors`,
    `sysconfig` (standalone; real modules under `--ffi`):
    `colorsys` full rgb<->yiq/hls/hsv API with CPython
    formulas; `exceptiongroup` `ExceptionGroup`/
    `BaseExceptionGroup` with `split`/`subgroup`/`derive`
    (limits: `except*` is a compiler feature not provided,
    `BaseExceptionGroup(...)` keeps the base type standalone,
    `format_exception` is plain rendering); `email.errors`
    full defect/error hierarchy; `sysconfig` paths/config
    vars describing the pyaot runtime (no CPython install
    layout; `SOABI`/`EXT_SUFFIX` carry a `pyaot` tag because
    CPython extension modules cannot load standalone).
  - `pytest` (standalone stub; real package under `--ffi`
    when installed): **not a test runner** — `main()` raises
    `NotImplementedError` clearly. Implemented for code that
    uses pytest outside a runner: `raises` (context manager
    and callable form, `match=`), `approx`, `param`, `mark`
    decorators (recorded, function unchanged), `fixture`
    (recorded, function unchanged), `skip`/`xfail`/`fail`/
    `exit`, `importorskip`, and `MonkeyPatch`
    setattr/delattr/setenv/delenv/undo. `warns`,
    `deprecated_call`, and `raises_group` raise
    `NotImplementedError`.
  - `builtins` (standalone; real module under `--ffi`):
    constructor/function delegates (`print`, `len`, `int`,
    `sorted`, `isinstance`, `getattr`, …), the exception
    hierarchy by name (so `raise builtins.ValueError` is caught
    by `except ValueError`), and `__import__` resolving only
    modules compiled into the program. Limits: type objects
    are constructor functions, not the builtin types
    (`isinstance(x, builtins.int)` is `False` standalone).
  - `signal` (standalone; real module under `--ffi`): Linux/
    Darwin signal constants, `signal`/`getsignal` with real
    POSIX handler registration, `SIG_IGN`/`SIG_DFL`,
    `raise_signal`, `strsignal`, `valid_signals`. Limits: the
    handler runs directly from signal context with
    `(signum, None)` (no frame; CPython defers to the main
    thread between bytecodes, pyaot has no checkpoint, so
    handlers should be small), and `getsignal` for a never-set
    signal returns `SIG_DFL` (not `default_int_handler`).
  - `asyncio` (standalone; real module under `--ffi` apart
    from compiler-lowered `run`/`sleep` there): a real
    single-threaded event loop. Tasks are native coroutines
    stepped by the scheduler and suspend at `sleep` timers,
    unfinished `Future`/`Task` awaits, lock/event/condition/
    semaphore/queue waits, and socket fd readiness, so
    concurrent tasks interleave at awaits exactly like
    CPython. `run`, `create_task`/`ensure_future`/`Task`/
    `Future`, `gather`, `wait`, `wait_for` (real timeout:
    cancels the inner task and raises `TimeoutError` after
    its cleanup), `shield`, `timeout`/`timeout_at`,
    `TaskGroup`, cancellation delivered as `CancelledError`
    at the current suspension point (before the first step
    the body never runs; cancelling the running task
    delivers at its next suspension point),
    `get_running_loop` (raises outside a loop)/
    `get_event_loop`/`new_event_loop`/`set_event_loop`,
    `call_soon`/`call_later`/`call_at`, `add_reader`/
    `add_writer`, `run_until_complete`/`run_forever`/`stop`,
    `current_task`/`all_tasks`, `Lock`/`Event`/`Condition`/
    `Semaphore`/`BoundedSemaphore`/`Queue`/`PriorityQueue`/
    `LifoQueue` with waiter wakeup, and nonblocking TCP
    `open_connection`/`start_server` (concurrent connection
    handlers) over the `socket` shim. Limits:
    `run_in_executor`/`to_thread` run the callable
    immediately in this thread (a blocking callable blocks
    the loop), `open_connection(ssl=...)` and the protocol
    API (`loop.create_server`) raise `NotImplementedError`,
    `TaskGroup` raises the first child exception instead of
    an `ExceptionGroup`, and `run_until_complete` on a
    future that can never complete raises `RuntimeError`
    instead of blocking forever.
  - `os` process/fd primitives: `pipe`, `fork`, `execv`/`execve`,
    `_exit`, `waitpid`, `kill`, `dup`/`dup2`, `close`, `read`,
    `write`, `open`, `setsid`, `getppid`, `isatty`,
    `set_blocking`/`get_blocking`,
    `set_inheritable`/`get_inheritable`, `umask`, `strerror`,
    `O_*`/`SEEK_*`/`WNOHANG` constants; `sys.executable` is the
    compiled program itself.
- **Control flow:** `if`/`elif`/`else`, `while`, `for` over
  `range`/list/str/dict/set/tuple/`enumerate`/`zip`/dict views,
  `break`, `continue`, loop `else`, `pass`.
- **Exceptions:** `try`/`except` (builtin and user-defined
  exception names, tuples), `else`, `finally`, `raise
  ValueError("msg")`, bare `raise` re-raise, `assert`. Runtime errors
  (`ZeroDivisionError`, `KeyError`, `IndexError`, …) are catchable.
  User exception classes (`class MyError(Exception): ...`, also
  subclassing builtin exceptions like `ValueError` or other user
  exceptions) can be raised as `raise MyError("msg")`, `raise
  MyError`, or `raise instance`, caught by their own name, a user
  base class, the builtin base, or `Exception`; `except MyError as
  e` binds the instance (custom `__init__` fields, `super().__init__
  (msg)`, `e.args`, `str(e)`/`repr(e)` work). Limits: `except
  BuiltinError as e` binds the message string, not an object;
  `e.args` is a `list[str]`, not a tuple; exception chaining
  (`raise ... from e`) does not store the cause; no traceback.
- **`with` / files:** `open(path[, mode])` (text and binary modes;
  `"rb"`/`"wb"` give `bytes` read/write), `read`, `readline`,
  `readlines`, `write`, `close`; `with open(...) as f:` and
  `with obj as x:` for classes defining `__enter__`/`__exit__`.
  `input()` reads a line from stdin.
- **Descriptors / metaclasses / `__slots__` (subset):** a class
  variable holding a descriptor instance with statically known type
  honours `__get__`/`__set__`/`__delete__` (data descriptors win over
  fields) and `__set_name__` (owner passed as a type object whose
  `__name__` works). `metaclass=Meta` (Meta may subclass `type`)
  calls `__new__`, then bases' `__init_subclass__(cls, **class
  keywords)`, then `__init__`, with `(name: str, bases: list[str],
  namespace: dict[str, str])` — pyaot classes are not runtime
  values, so hooks cannot modify the class and returns are ignored;
  `__prepare__` and metaclass-conflict modelling are unsupported.
  `__slots__` (string or tuple/list of string literals) is enforced
  at compile time when every class in the hierarchy declares it.
- **Generators (truly lazy):** a function containing `yield` /
  `yield from` returns a generator object; the body runs only when
  resumed (`next()`/`send()`/iteration), so side effects happen on
  consumption, not at call time, and infinite generators work with
  bounded consumption. `send(v)` delivers `v` as the `yield`
  expression's value (sending non-None to a just-started generator
  raises `TypeError`), `throw(...)` raises at the yield point
  (catchable inside, `finally`/`with` exits run), `close()` raises
  `GeneratorExit` there (a no-op on unstarted/finished generators;
  yielding again raises `RuntimeError`), and `return v` is available
  as `StopIteration.value` via `except StopIteration as e`.
  `yield from` delegates `send`/`throw`/`close` and yields the
  subgenerator's return value; delegating to a plain iterator,
  `range`/`enumerate`/`zip`, a user-class iterator (its
  `send`/`throw`/`close` methods when defined), or — under `--ffi`
  — a foreign generator/iterator also works. Generator methods,
  nested generator closures, and `__iter__` as a generator method
  work; iteration in `for`/comprehensions/`sum`/`list(...)` etc.
  consumes lazily. Implementation: each generator/coroutine body
  runs on its own heap stack via POSIX `ucontext` (`swapcontext` at
  each `yield`), which is why `yield` works inside
  `try`/`finally`/`with`/loops/expressions without a state-machine
  transform. This uses `ucontext` on POSIX (glibc, musl, macOS,
  BSDs) and Win32 fibers on Windows, with 512 KiB of stack
  per live generator, so very deep recursion inside a generator
  overflows sooner than on the main stack, and each `yield from`
  level adds a stack. There is no GC finalisation: an abandoned
  suspended generator's `finally` blocks do not run (call
  `close()`). Yield/send/return types are static: the send type is
  inferred from `Generator[Y, S, R]` annotations, typed assignments
  (`x: int = yield ...`), and `send(...)` call sites; widening a
  generator to `Iterator[Y]` loses `send`/`throw`. `next()` /
  `send(None)` into a typed send reads the zero/`NULL` sentinel for
  that type (so a second `next()` after exhaustion reports
  `StopIteration.value` as `0`/`NULL`, not `None`, when the return
  type is `int`/a pointer type). Walrus inside a generator
  expression and genexps in default-argument/decorator/key-lambda
  positions are compile errors. `repr(gen)` is `<generator>`
  (CPython includes a name and address).
- **`async`:** `async def` without `yield`
  returns a lazy coroutine object (body runs on `await` /
  `asyncio.run(...)`; re-awaiting raises `RuntimeError`);
  `async def` with `yield` is an async generator with
  `__anext__`/`asend`/`athrow`/`aclose`. `async for` works over
  async generators, user classes with `__aiter__`/`__anext__`, and
  — under `--ffi` — foreign async iterables; `async with` works via
  native and foreign `__aenter__`/`__aexit__` (exception type/value
  passed, suppression honoured; `__exit__`/`__aexit__` receive the
  exception type name and message as strings, `None` when no
  exception, and no traceback object). Standalone,
  `asyncio.run(coro)` runs the shim event loop (see above):
  tasks interleave at suspension points (`asyncio.sleep`
  timers, future/lock/queue waits, fd readiness), with real
  cancellation and `wait_for` timeouts; awaiting a plain
  coroutine drives it in the current task, as in CPython.
  Foreign coroutines under `--ffi` run on the embedded
  CPython loop as before (compiler-lowered `sleep` there is
  still a no-op awaitable).
- **Dynamic class creation:** `type(name, (Base,), attrs)` —
  the g4f provider pattern
  (`CustomProvider = type(name, (OpenaiTemplate,), class_attrs)`)
  — creates a runtime subclass of a native class in both
  standalone and `--ffi` modes (under `--ffi`, a foreign base
  instead makes a real CPython class). Namespace attributes and
  methods override the base for instance/class access through
  `Any`, for base methods reading `self.url`-style class
  variables, and for `self.method()` dispatch from base code;
  instantiation runs the namespace `__init__` if present, else
  the base `__init__` (kwargs included); `isinstance`/
  `issubclass` against both the dynamic class and its bases,
  classmethod `cls.__name__`, `__name__`/`__qualname__`/
  `__module__`/`__bases__`/`__mro__`/`__dict__`, class-attribute
  mutation, subclassing a dynamic class, and `__set_name__`
  hooks work. Passing a dynamic class/instance to foreign code
  under `--ffi` materializes a real subclass of the base
  wrappers carrying the namespace. Limits: instances share the
  base struct layout (no new typed fields; namespace data lives
  in the class namespace), a lambda used as a namespace method
  does not bind `self` (use a named function), and statically
  typed access that the compiler resolves without the dynamic
  check (e.g. `cls.attr` inside a classmethod) can still see
  the base value.
- **Builtins:** `print` (`sep=`/`end=`/`file=`/`flush=`), `len int float str bool repr
  abs min max round range isinstance list dict set frozenset tuple
  bytes bytearray sum any all sorted reversed enumerate zip map
  filter chr ord hex oct bin open input type id hash iter next
  format (`map`/`zip` take multiple iterables, shortest wins)
  callable`, plus `getattr`/`hasattr`/`setattr`/`delattr`/`vars`
  with literal or computed attribute names (class instances, `Any`
  values, and foreign objects under `--ffi`; `getattr` default
  supported). `type(x)` returns
  a type object that prints as `<class 'int'>`, has `.__name__`, and
  compares equal to another `type(...)` of the same type; `id(x)` is
  the object address for heap values (identity comparisons work).

## Foreign imports / FFI (`--ffi`, opt-in)

Without `--ffi`, behaviour is exactly as described above: binaries
are standalone, link no libpython, and imports that are neither
local modules nor stdlib shims are compile errors.

With `--ffi`, such imports become **foreign imports** backed by an
embedded CPython interpreter (`Py_Initialize`, `PyImport_ImportModule`).
The binary links libpython via flags discovered at compile time from
`python3-config --embed --cflags --ldflags` (override the config
script with `PYAOT_PYTHON_CONFIG`); if none is found or it does not
report `-lpython`, compilation fails with a clear error. The
compile-time interpreter's `sys.path` is embedded in the binary, so
packages installed for that interpreter (e.g. a venv's `aiohttp` /
`requests` when pyaot itself runs under that venv) are importable at
runtime. Tradeoff: the binary now depends on that Python installation
and libpython, and startup includes interpreter initialisation;
standalone mode remains the default for dependency-free binaries.
`--emit-c - --ffi` prints the FFI C source; link it manually with
`cc -std=c11 out.c -lm $(python3-config --embed --cflags --ldflags)`.

Foreign values are a distinct static type (`foreign`, a `PyObject*`
handle). Supported operations: attribute access/assignment/deletion
(incl. foreign modules, `import a.b.c`, `import a.b as x`,
`from a import b`), calls with positional/keyword/`*args`/`**kwargs`
arguments, subscript get/set/delete incl. slices, iteration
(`for`, comprehensions, unpacking incl. starred), truthiness, `len`,
`str`/`repr`/printing and f-string format specs (via `__format__`),
arithmetic/bitwise/matmul and in-place operators, comparisons
(incl. `in`, `is`/`is not`), unary `- + ~ not`, `with` on foreign
context managers (`__exit__` runs on both paths, with exception
type/value and suppression), `isinstance` against foreign classes
(and builtin types for foreign objects), `type()`/`id()`/`hash()`/
`callable()`/`iter()`/`next()`/`getattr`/`hasattr`/`setattr` with
dynamic names, and aggregates (`sum`/`any`/`all`/`min`/`max`/
`sorted`/`reversed`/`map`/`filter`, incl. foreign key functions).
Foreign imports may also appear inside top-level functions, nested
functions, and class bodies (they bind module-wide, not as class
attributes). `Any` annotations and mixed-type list/dict/set literals
become foreign values under `--ffi` (heterogeneous containers of
CPython objects; operations dispatch in CPython), and bytes regex
works via foreign `re`. `eval`/`exec`/`compile` run in the embedded
CPython with real semantics (optional globals/locals dicts; a native
`dict[str, V]` globals/locals argument is written back after the
call, except `__builtins__`). Standalone, `eval`/`exec`/`compile`
are clear compile errors (no Python runtime in the binary).
`type(name, bases, dict)` works in both modes (see dynamic class
creation below).

**Subclassing foreign classes (`--ffi`).** `class Foo(ForeignBase)`
creates a real CPython subclass: the metaclass is resolved like
CPython (most-derived metaclass of the bases, `__mro_entries__`
expansion for `typing.TypedDict`/`NamedTuple`/`Generic`/`Protocol`,
explicit `metaclass=` checked for conflicts), `metaclass.__prepare__`
supplies the namespace (so `enum.Enum` works), class-body statements
execute in order into that namespace (methods as real Python
functions wrapping pyaot callbacks, with `__name__`/`__qualname__`/
`__doc__`/`__annotations__`/`__signature__`, class attributes,
properties/staticmethods/classmethods in decorator order, nested
foreign classes, name mangling), and `metaclass(name, bases, ns,
**keywords)` finishes the class (so `__init_subclass__`,
`__set_name__`, dataclass/TypedDict processing all run for real).
`super().__init__(...)` and two-arg `super(Foo, self)` reach the
foreign base; overridden methods are dispatched from foreign code
back into pyaot (e.g. `requests` calling an `AuthBase.__call__`
override, `unittest` running `TestCase` methods); instances are
typed `foreign` in pyaot and `isinstance(x, ForeignBase)` is true
on both sides. Native class wrappers retain their native base
hierarchy for foreign `isinstance` and `issubclass` checks.
Builtin bases (`object`, `type`, builtin exceptions,
`dict`/`list`/`str`/...), `abc.ABCMeta`, and typing special bases
also become real foreign subclasses under `--ffi` (`abc.ABC` alone
stays native); an optional-dependency fallback class colliding with
a foreign import (`try: from pkg import Thing / except ImportError:
class Thing: ...`) becomes a foreign class bound to the same name.
Mixing a native pyaot base with a foreign base, or a native
metaclass, is a clear compile error (pyaot classes are not CPython
types). Standalone, subclassing a foreign class is a clear
line-numbered error. Limits: instances have no distinct static
subclass type (they are `foreign`); a native descriptor instance in
a foreign class body is a compile error (make the descriptor class
foreign, e.g. `class Desc(object)`); method `__annotations__` /
`__signature__` annotation values are strings, while class-level
`__annotations__` are evaluated where possible.

**Foreign decorators (`--ffi`).** `@foreign_decorator` and
`@foreign_factory(args)` on top-level functions, foreign-class
methods, and foreign classes are applied by the embedded CPython to
a real Python function wrapping the pyaot callable, in source
order, stacked with `@property`/`@staticmethod`/`@classmethod`/
`@cached_property`/`@abstractmethod`/`@dataclass` in position
(so `@functools.lru_cache` over `@staticmethod` exposes
`cache_info()` like CPython). The decorated name binds as a foreign
value; recursion through it goes through the decorator.
`functools.wraps` preserves name/doc for direct foreign decoration;
for a user decorator wrapping a nested closure, attribute writes on
the wrapper (e.g. `__doc__` via `wraps`) may not persist, because
each conversion creates a fresh callback wrapper. On native
classes: instance methods and property getters get the decorator
applied to the bound method on first use, cached per instance
(foreign code never sees the native instance); static methods are
decorated once at definition; native class decorators (other than
`@dataclass`), classmethods, and property setters/deleters with
foreign decorators are clear compile errors. Nested-function
decorators (standalone too) are applied as callables to the closure
in the enclosing scope, except bare `@lru_cache`/`@cache`, which
remain native-ignore (no memoisation) unless imported from
`functools`. Passing a pyaot class itself to foreign code passes a
placeholder class object (name/`__name__` only; it is not a real
CPython type and cannot be instantiated/subclassed foreignly).

Conversions both ways for `int`/`float`/`bool`/`str`/`bytes`/
`bytearray`/`None` and `list`/`dict`/`tuple`/`set` of convertible
elements (nested). Native values passed to foreign code are
converted; foreign results assigned to an annotated variable
(`x: int = foreign_call()`) or passed to a native-typed parameter
are converted with a runtime type check (`int`/`float` accept
numbers like CPython's `int()`/`float()`, `str`/`bytes` are strict,
containers convert element-wise; `None` becomes the native
null/empty sentinel and vice versa). A variable that ever holds a
foreign value stays foreign; annotate to convert.

Callbacks: pyaot functions, lambdas (inline or assigned), closures,
bound methods, and callable instances passed to foreign code (also
nested in list/tuple/set/dict literals, or assigned to foreign
attributes/items) become real CPython callables via a C trampoline
(`METH_VARARGS|METH_KEYWORDS`). Positional/keyword arguments,
defaults, `*args`, and `**kwargs` are converted per the callback's
inferred/annotated types (unannotated callback parameters and
return become foreign); wrong arity/keywords raise `TypeError` in
the foreign caller, and pyaot exceptions raised inside a callback
are re-raised as the CPython builtin exception of the same name
when one exists, else `RuntimeError` preserving `TypeName: message`.

Foreign exceptions propagate into pyaot `try`/`except`: matching by
foreign exception class (`except SomeForeignError`, incl. attribute
form and tuples) uses `PyObject_IsInstance`, builtin names match by
type name, and `as e` binds the foreign exception object (in
`--ffi` mode also for builtin exception handlers). Type name and
message are preserved; tracebacks and `__cause__`/`__context__`
chaining are not. `raise foreign_exc` / `raise ForeignClass` works.

Async: foreign coroutine objects are real CPython coroutines.
`asyncio.run(foreign_coro)` runs them on the embedded interpreter's
event loop (real concurrency inside CPython, incl. `asyncio.sleep`
and foreign `async` libraries), and `await foreign_coro` inside
sequential pyaot async drives the coroutine to completion via that
loop (blocking; coroutines needing a loop shared with other pyaot
code are not supported). `async for` over foreign async iterables,
`async with` via foreign `__aenter__`/`__aexit__`, and
`yield from` a foreign generator/iterator (forwarding
`send`/`throw`/`close`, returning its `StopIteration.value`) also
work. Native pyaot `async` remains sequential. Native
generator/coroutine/async-generator objects passed to foreign code
are wrapped (`pyaot_generator`/`pyaot_async_generator` C types with
`send`/`throw`/`close`/`__anext__`/`asend`/`athrow`/`aclose`, and a
real coroutine object for native coroutines); awaiting a native
coroutine drives it synchronously, so it cannot run inside an
already-running foreign event loop if it itself awaits foreign
coroutines. Foreign values cannot convert back to native
generator/coroutine types (keep them foreign).

Limits: the GIL is held for the whole run (callbacks re-acquire it
via `PyGILState`); reference counting is leak-mostly (references
obtained from CPython are never `DECREF`ed by generated code, so
long-running foreign-heavy programs grow memory, but do not crash
from refcount errors); foreign values in native containers are
identity-keyed in dicts/sets; `isinstance(native_instance,
ForeignClass)` is `False` (pyaot instances are not CPython objects
unless passed as callbacks). Compiling a program with `--ffi` does
not by itself make a foreign library's *behaviour* available
offline: network/file side effects are whatever the foreign code
does at runtime.

### Bundling foreign packages into the executable (`--bundle`)

`--bundle` (implies `--ffi`) embeds the foreign packages into the
binary so it runs where they are **not installed**:

```sh
# bundle whatever the program's foreign imports need (+ transitive deps)
venv/bin/python -m pyaot --bundle prog.py -o prog
# or name the set explicitly, e.g. g4f's minimum requirements
venv/bin/python -m pyaot --bundle \
    --bundle-requirements requirements-g4f-min.txt prog.py -o prog
```

How it works: the distributions are resolved from the **build
interpreter's** site-packages — transitive dependencies discovered
from package metadata (PEP 508 markers honoured), installed
versions must satisfy the specifiers, nothing is downloaded — and
their files (as recorded in each distribution's `RECORD`, incl.
`.dist-info` and native extension `.so` files; `__pycache__`/
`.pyc` skipped) are zipped and appended to the executable with a
footer (magic + archive length + SHA-256). At startup the archive
is integrity-checked and extracted **once** to a hash-keyed cache
directory (`$PYAOT_BUNDLE_CACHE`, else
`$XDG_CACHE_HOME/pyaot/bundles/<sha256>`, else
`~/.cache/pyaot/bundles/<sha256>`, else a per-user temp dir;
extraction is atomic via temp dir + rename, a complete cache entry
is reused), and that directory is prepended to the embedded
interpreter's `sys.path`. Extraction to real files is what makes
native extensions (brotli, `Crypto`, aiohttp's accelerators) load
soundly. A bundled binary does **not** embed the build machine's
`sys.path`: only the standard-library paths of the matching
CPython are baked in, and the embedded interpreter runs isolated
(`PYTHONPATH`, user site, and `site` are ignored), so installed
packages cannot leak in — the bundle is the only source of foreign
packages. Console scripts and files recorded outside
site-packages are skipped (reported at build time; e.g.
charset-normalizer's and idna's `bin/` entry points); package data
files inside site-packages are included. Entry points declared in
`.dist-info` are present for `importlib.metadata`, but no console
`--bundle-sourceless` (or `PYAOT_BUNDLE_SOURCELESS=1`) ships
bytecode only: each bundled `.py` becomes a sourceless
`<module>.pyc` in its place, instead of the `.py` plus its
`__pycache__` copy (the g4f bundle shrinks by about 8.5 MB
compressed). Tracebacks then show no source lines and
`inspect.getsource()` fails; the bytecode is the build
interpreter's, so the runtime Python must be the same X.Y.
scripts are created. `--bundle` cannot be combined with
`--emit-c -` (the archive belongs to the built executable).

Verified with g4f's minimum requirements
(`requirements-g4f-min.txt`: requests, aiohttp, brotli>=1.2.1,
pycryptodome, nest-asyncio2 — 17 distributions with transitive
deps: urllib3, certifi, charset-normalizer, idna,
aiohappyeyeballs, aiosignal, attrs, frozenlist, multidict,
propcache, typing_extensions, yarl): a program using all five
(brotli and AES roundtrips, requests preparation, aiohttp
`ClientTimeout`/`FormData`, `nest_asyncio2.apply`) bundled and run
isolated (fresh `HOME`, no `PYTHONPATH`, cwd elsewhere) produces
output identical to CPython, while the same program built `--ffi`
without bundling fails there with `ModuleNotFoundError`
(`tests/bundle/bundle_g4f_min.py` checks both). Auto-bundling a
program that imports `g4f.errors` likewise carries g4f 9.2.2
itself plus its minimum-requirements deps and runs isolated
(`tests/bundle/bundle_g4f_errors.py`). Per-package status for the
minimum set: **all five bundle and run isolated**, including the
native extensions in brotli, pycryptodome (54 `.so` files), and
aiohttp/multidict/frozenlist/yarl/propcache/charset-normalizer.

`requirements-g4f-slim.txt` records g4f 9.2.2's `slim` extra
exactly as in its metadata. Note `slim` is **not** a subset of
`min`: it is the base set plus the API/GUI/search stack (fastapi,
flask, werkzeug, pillow, curl_cffi, cryptography, …; 22
distributions before transitive deps), omitting only the heaviest
`all` extras. The requests+pycryptodome subset of slim is
bundle-tested isolated (`tests/bundle/bundle_slim_subset.py`,
auto-bundled). Optional foreign imports that are not installed
(`try: import PyPDF2 ... except ImportError`, including fallback
imports in the `except` branch) are skipped with a warning
instead of failing auto-bundling, mirroring the program's own
fallback (`tests/bundle/bundle_optional_import.py`); a required
import with no providing distribution is still a clear error.
Parenthesised requirement specifiers (`defusedxml (>=0.7.1,<0.8.0)`)
and compatible-release specifiers (`~=1.2.3`) are parsed.

Measured size/startup (this machine, median of 15 runs; the
min/slim programs are the offline smoke programs above, so
startup is dominated by importing aiohttp/requests/Crypto, not by
bundling; first bundled run includes one-time extraction):

| mode | program | binary size | startup (median) | runtime remainder |
|---|---|---|---|---|
| standalone | hello-world | 16,440 B | ~1 ms | libc/libm only |
| `--ffi` unbundled | g4f-min smoke | 652,784 B | ~378 ms | matching libpython + stdlib + the foreign packages installed for that interpreter |
| `--ffi --bundle` (requests+pycryptodome subset of slim) | slim-subset smoke | 4,836,515 B | ~194 ms warm cache | matching libpython + stdlib + writable bundle cache dir |
| `--ffi --bundle` g4f-min (17 dists, 8.8 MB archive) | g4f-min smoke | 9,460,213 B | ~363 ms warm cache, ~1,060 ms first run (extraction) | matching libpython + stdlib + writable bundle cache dir |

Runtime remainder for bundled binaries: a **matching libpython**
(same CPython minor version/architecture as the build interpreter
— the bundled `.so` files and the linked libpython both require
it) with its standard library, libc, and a writable cache
directory (or `PYAOT_BUNDLE_CACHE` pointing at one; if the cache
cannot be written, startup fails with a traceback rather than
silently using installed packages). The bundle is not a static
binary and does not embed CPython itself.

#### Self-contained binaries (`--static-python`)

`--static-python` (implies `--bundle`) removes that remainder:
libpython is linked **statically** (`libpythonX.Y-pic.a` preferred,
`--export-dynamic` so bundled extension modules resolve Python
symbols from the executable) and the bundle archive additionally
carries the **standard library** (under `__pyaot_stdlib__/`,
including target-arch `lib-dynload` extension modules; test
suites, IDLE/tkinter, `pydoc_data`, `lib2to3`, `ensurepip` and
other triplets' `_sysconfigdata` skipped). Because there is no interpreter yet at startup,
the runtime extracts the archive in C (statically linked zlib,
footer SHA-256 verified) to the same hash-keyed cache before
`Py_Initialize`, then derives `sys.path`/`sys.prefix` from the
extracted directory. The resulting binary needs only libc/libm
(plus whatever shared libraries bundled extension modules
themselves link, e.g. libssl for a distro `_ssl`). It requires
the static `libpythonX.Y.a` and `libz.a` for the target at build
time (clear error otherwise); Debian's static libpython omits
`Hacl_Hash_SHA2.o`, which the runtime then provides from its own
SHA-2 code (detected via `nm`). For cross builds where the
target stdlib differs from the build interpreter's, point
`PYAOT_STDLIB_DIR`/`PYAOT_DYNLOAD_DIR` at the target stdlib tree
(e.g. a python-build-standalone arm64 Python 3.15 while building
with a host 3.15). Verified: g4f API entry cross-built for
aarch64 (Python 3.12 and 3.15) runs under `qemu-aarch64` with a
minimal sysroot containing no libpython at all, output identical
to CPython (`FastAPI`, 96 routes), and the gcc+sysroot build
(below) runs on real Debian 12 aarch64 hardware.

**python-build-standalone static libpython.** When the static
archive sits in a python-build-standalone *full* distribution
(`PYTHON.json` + `build/lib` above it), pyaot links the static
dependency archives it ships (OpenSSL, zlib, expat, libffi,
sqlite, ...; Tk/X11 skipped) in a link group plus the system
libraries `PYTHON.json` lists, and uses `-export_dynamic` on
macOS. Caveat: current PBS `pgo+lto` archives contain LLVM
bitcode (clang 23 for the 20261211 release), which GNU ld cannot
read and an older clang/lld (e.g. zig 0.17's LLVM 22) rejects
(`Invalid record`); link them with a matching clang/lld, or use
a gcc-built distro static libpython (Debian/Ubuntu
`libpythonX.Y-dev`), which is what the g4f Linux release build
does.

**Cross aarch64 recipe (learned the hard way).** Link with the
target's gcc against a target sysroot, e.g.
`--cc aarch64-linux-gnu-gcc --target aarch64-linux-gnu
--sysroot <debian-bookworm-arm64-sysroot>
--target-python-config <target python3.X-config>
--static-python`, with target-arch wheels on `PYTHONPATH` and
`PYAOT_STDLIB_DIR` pointing at the target stdlib. Do **not** use
`zig cc -target aarch64-linux-gnu.<glibc>` for this: its default
non-PIE `ET_EXEC` layout puts the TLS segment outside its LOAD
range (and requests a 16 MB stack), which segfaults on real
aarch64 hardware after `Py_Initialize`, during imports — while
passing under qemu, for both Python 3.12 and 3.15. gcc with the
bookworm sysroot (glibc 2.36; resulting max symbol version
`GLIBC_2.35`) produces a normal PIE with TLS inside its LOAD and
runs on the hardware. pyaot now passes `-fPIE -pie` explicitly
for Linux cross targets so the layout does not depend on the
linker's default, but the sysroot gcc remains the verified
recipe. Note the bundle archive is appended after stripping
(pyaot strips before appending): never strip the finished
bundled binary, that truncates the archive. The embedded runtime defaults
`PYTHON_JIT=0` (unless already set) as a precaution for CPython
3.15 static/cross binaries. `PYAOT_DEBUG=1` prints startup
progress markers to stderr for field diagnosis. First-run bundle
extraction inflates with a small worker pool (default up to 4,
`PYAOT_EXTRACT_JOBS=1` for serial); warm runs only check the
cache marker.

#### Startup prewarm (`--prewarm-code` / `--prewarm-file`)

`--prewarm-code CODE` (or `--prewarm-file FILE`; `--ffi` and
above) runs a Python snippet in a background thread of the
embedded CPython, started as soon as the interpreter and bundle
paths are ready, so GIL-releasing startup work overlaps native
module init and foreign imports on the main thread. The snippet
gets globals `{prewarm, result}`; `prewarm` is also
`sys.modules["_pyaot_prewarm"]` with `.done` (a
`threading.Event` set when the snippet finishes), `.result`
(the dict the snippet fills) and `.error` (`None`, or
`"TypeName: message"` — prewarm failure never kills the program;
main code decides whether to fall back). Main code waits with
`prewarm.done.wait()` before using results; `PYAOT_NO_PREWARM=1`
disables it at runtime. Caveats: pure-Python CPU work in the
snippet only progresses while the main thread executes Python
bytecode or releases the GIL, and concurrent imports of the same
package from both threads can hit circular-import partial-init
errors in some packages (observed with flask/werkzeug), so
prewarm imports should be leaf/native packages. The g4f entries
use this to generate the 4096-bit RSA session key
`create_app()` otherwise generates synchronously on every
startup (`examples/g4f_e2e/prewarm_rsa.py`); the entry registers
an install callback and never waits for the thread (waiting
exposed the keygen tail and measured slower on a core-quota
machine), so if `create_app()` reaches the key first it
generates inline as before and the late install is a no-op.
`--version`/`--help` and non-serving modes skip it.

#### FFI-only mode (`--ffi-only`)

`--ffi-only` (implies `--ffi`) compiles nothing natively: the
binary is a tiny stub that initializes the embedded CPython
(bundle extraction, `--exclude-module` blocker and
`--prewarm-code` included, exactly as in compiled mode) and then
executes the entry source as `__main__` in the embedded
interpreter. Every import resolves through CPython's import
system at runtime (bundled packages with `--bundle`/
`--static-python`, otherwise installed packages), `sys.argv` is
the process argv, unhandled exceptions print a traceback and
exit 1, and `SystemExit` codes propagate (None → 0, int → that
code, anything else printed to stderr → 1). The entry must only
import modules available at runtime: sibling local modules are
not compiled or bundled unless a bundle requirements file
includes them, and without `--bundle-requirements` auto-bundling
sees only the entry's own imports, so dynamically loaded
submodules need the explicit file, as in compiled mode.
`--exclude-module` also blocks imports that happen inside
foreign Python code (a `sys.meta_path` finder raising
`ImportError`), in both modes.

Measured on the g4f CLI entry (`examples/g4f_e2e/main_cli.py`,
`--static-python -O3 -flto`, prewarm, same 53-distribution
53.8 MB bundle, markitdown/pandas/pystray/python-xlib excluded;
x86_64, interleaved 15 rounds, ready = start → `GET /v1` 200,
workers=1):

| variant | size | ready median | RSS | `--version` | build |
|---|---|---|---|---|---|
| full-compiled | 75.5 MB | 2.49 s | 111 MB | 0.55 s | 348 s |
| `--ffi-only` | 63.3 MB | 2.28 s | 97 MB | 0.53 s | 31 s |

First run (fresh bundle cache): `--version` ~1.8 s both
(extraction-bound), ready ~3.2–3.7 s both. So for a
network-bound program whose hot code is already foreign
(fastapi/aiohttp/providers), ffi-only is smaller (−12 MB),
leaner (−14 MB RSS, no native module placeholders/duplicated
module state), at least as fast to start, and ~11× faster to
build. The tradeoff is real: no native-code speedup for
CPU-bound Python in the compiled graph (the sieve/fib class of
workloads), and the entry source ships in the binary. Prefer
full compilation when the program's own Python is the hot path;
prefer `--ffi-only` when it mostly orchestrates foreign
packages. Note the aarch64 CLI build above was already
effectively ffi-only except for the entry (built from
`examples/g4f_e2e/`, where `g4f` is not a local module, so it
stayed foreign): the `--ffi-only` aarch64 Python 3.15 binary is
the same size (92.2 MB, same 56-distribution bundle) and serves
200 under qemu with the same timings.

### Conditional definitions, optional dependencies, dynamic names

Module-level `if`/`try`/`except`/`for`/`while`/`with` blocks may
define classes, functions, and variables, including fallback
branches defining the same name twice: a single definition is
registered statically with a runtime defined-ness flag (reading it
before its branch runs raises `NameError`/`ImportError` like
CPython, incl. circular/partial initialization); duplicate
definitions are renamed per branch and the public name becomes an
`Any` alias selected by whichever branch executed (subclassing the
alias, `isinstance(x, Alias)`, and annotations naming it are
limited). Optional imports work standalone: an unavailable import
inside `try/except ImportError` raises `ImportError` at runtime so
the fallback branch runs; assigning to an imported name (the
`except ImportError: name = None` pattern) rebinds it. `if
TYPE_CHECKING:` blocks are stripped (the `else` branch is kept; a
user variable literally named `TYPE_CHECKING` is treated as the
typing constant). A `from pkg import name` where `pkg` defines only
a module-level `__getattr__` (PEP 562 lazy loading) binds a dynamic
`Any` obtained by calling that `__getattr__` at import time.
Attribute access `pkg.name` also calls it for names not statically
declared in the module; statically declared but not yet initialized
names do not fall back to it. An `AttributeError` from a
`from`-import's `__getattr__` propagates instead of becoming
`ImportError`. Unresolved annotations degrade
to inferred/`Any` types (lowercase `any` is `Any`); typing/shim
names used as values are real objects under `--ffi` and `Any`
placeholders standalone. Shim calls with foreign/`Any` arguments
delegate to the real stdlib under `--ffi` (e.g. `re.sub` on a
foreign subject, non-ASCII regex patterns); standalone shim subsets
are unchanged. `str.join` materialises any iterable via `list(...)`
with a checked element conversion. `json.dumps` encodes
`Any`/foreign values (nested foreign values are formatted from
indent level 0); `json.loads` without an annotated target returns
`Any`; `json.dump`/`json.load` work on native/foreign files.
`return super().__init__(...)` in `__init__` is allowed with a
runtime `None` check. `fn(*args)`, `fn(**kwargs)`, and combined
forwarding to fixed-parameter functions work when the source is a
variable, with runtime arity/key/duplicate checks (messages
approximate CPython's). A splatted parameter is bound as `Any`
and converted (checked) to the parameter type at the call, so
splatting a typed dict (e.g. `dict[str, int]`) into a signature
with `Any = None` parameters binds `None` for absent keys, not
the mapping value type's zero; absent keys read the precomputed
default object (evaluated in the defining module), not a
re-evaluation of the default expression in the caller. Unknown container elements are stored as
`Any`. Only the standard streams cross the FFI as native files;
other files must stay foreign. Dynamic/undefined module names
become `Any` module variables with defined-ness flags, so reads
raise `NameError` at runtime; several statically-unresolvable
operations (dynamic `raise`, `sorted` of `Any`, dict `update(**kw)`,
augmented item assignment on `Any`, dynamic format strings) dispatch
dynamically and raise at runtime like CPython where the value does
not support them. Approximations to be aware of: missing call
arguments may be filled with `None` and extra/unexpected arguments
ignored when static signature resolution is dynamic; some
`open()`/encode/decode/shim keyword arguments are accepted but not
fully honoured; `os.stat` `*_ns` attributes return seconds, not
nanoseconds; async-generator `.close()` is accepted (lowered to
generator close) although CPython async generators only have
`aclose()`; standalone `await` of an `Any` does not drive a
coroutine. These keep large dynamic codebases compiling; they are
documented here rather than claimed as exact semantics.

### Compiling g4f and its dependencies

Pure-Python files are the compilation target. C-extension modules
(157 `.so` files in the g4f[slim] venv) have no `.py` source to
compile; under `--ffi`/`--bundle` they run via the embedded
CPython/bundled packages instead — that is the boundary.
Recount (method: `tools/recount.py --stub` compiles
`import pkg.mod` from an entry outside the package, how package
modules really load, with `--emit-c -`, i.e. front-end + C codegen
without `cc`, per-file timeout; results cached by file+compiler
hash, and modules covered by another module's successful compile
count as compiling). Latest, 2026-12-14 against g4f upstream
`1063c71` (264 files): standalone **264/264 compile, 0 fail**
(wall 1500.9 s at jobs=2 under a 1.5-core quota, 90 compiles for
264 uncached files; was 50/264 on 2026-12-13, 0/264 before the
first eight shims). Slim/min deps recount, 2026-12-16, direct
`slim` packages only (Crypto, PIL, cryptography, aiohttp, fastapi,
websockets, werkzeug, uvicorn, ddgs, curl_cffi, flask, requests,
bs4, pystray, dotenv, aiohttp_socks, a2wsgi, certifi, multipart,
python_multipart, brotli, nest_asyncio2; 843 files in the
g4f[slim] venv): standalone **647/843 compile, 196 fail** (wall
1632.3 s at jobs=2, 429 compiles; local-package precedence means a
package's own files compile against the real siblings, not the
shim). Per package: fastapi 54/54, curl_cffi 28/28, pystray
13/13, cryptography 75/78, aiohttp 53/54, werkzeug 47/52, PIL
79/97, Crypto 145/248, websockets 33/52, uvicorn 26/46, bs4
5/15. Top blockers then: `bytearray(str)` without encoding (44),
unsupported decorators (26), `bytes(range)` (19), `sum()` over
non-numeric elements (17), missing optional imports (44 files,
html5lib/watchfiles/socket/...). Those paths are fixed where g4f
(slim/min) actually uses them (2026-12-16, scope narrowed to
g4f-used APIs; full recount not rerun): `bytes`/`bytearray` with
encoding/errors (positional, keyword, non-literal; a str-typed
non-literal argument is copied as bytes, since inference widens
bytes parameters to str — a literal str still errors),
`bytes(range(...))`, `sum()` over lists/tuples with a matching
start, decorators on classes nested in functions (incl.
`@pytest.mark.parametrize`), `html5lib`/`watchfiles` stub shims
(namespaces/`Change` real, parsing/watching raise
`NotImplementedError`), and the missing `socket` constants plus
`socket.create_server`. Verified by rebuilding the standalone
native g4f API (no ffi/bundle/libpython, libc/libm only):
`/v1/models` 200 with 194 models, chat completions and streaming
SSE 200 against a local mock upstream with real usage, unknown
provider 404. Note the single-TU C output for the full API graph
is ~92 MB and `cc` (gcc) OOMs on it in a 6 GB cell; clang `-O0`
links it (52 MB unstripped, startup 1.79 s to first models
response, RSS ~77 MB). An entry importing all 264 g4f modules in one
graph also generates C standalone, as do `g4f.Provider`,
`g4f.api`, `g4f.gui`, `g4f.client`, and the integration/locals/mcp
entries individually. The last walls were: conditional duplicate
classes with an unknown/foreign base (the `class
FormData(CurlMime)` fallback in `g4f/requests/curl_cffi.py`
compiles as a shell and raises `NameError` if that branch ever
executes standalone, exactly where CPython would), self-shadowing
bases (`class BaseModel(BaseModel)` in `g4f/client/stubs.py`
resolves to the imported base), `__getattribute__` dispatch,
typing `Dict`/`List`/`Set` bases, `NewType`/`TypeVar`/`cast` and
`get_origin`/`get_args`/`get_type_hints` (returning
`None`/`()`/`{}`; annotations are erased), non-ASCII regex
character classes (UTF-8 codepoint ranges), guarded `isinstance`
against a conditional-import class, conflicting return/parameter/
local types widening to `Any`, `dataclasses.field(...)`,
`json.dump(s)(..., default=...)`, `json.JSONDecoder`/
`JSONEncoder` (incl. `raw_decode`), `hashlib.sha3_*` (own Keccak
in the C prelude), `os.walk` (materialised; mutating `dirnames`
to prune does not work), `random.choices`/`sample` (unweighted;
weights ignored, seeded sequence differs from CPython),
`**expr` forwarded to fixed parameters (the expression is
re-evaluated per parameter; a missing required key raises
`KeyError`), `asyncio` subprocess `Process`/
`create_subprocess_exec`/`create_subprocess_shell`,
`wrap_future`/`run_coroutine_threadsafe`, and the `werkzeug`
shim. `headroom`, `gpt4all`, `langchain_community`, and
`pydantic_ai` have no shim: standalone, importing them raises
`ModuleNotFoundError`, so a program's `except ImportError`
fallback runs (under `--ffi` the real packages are used). Stubs
raising at runtime, and the documented dynamic
approximations above, are the boundary: compiling is not the
same as every provider working standalone (network, browser
automation, and optional native dependencies still need their
real packages, via `--ffi`/`--bundle`). `--ffi` sampled every
6th file **44/44** compile (2026-12-12; a full `--ffi` recount
is impractical because each entry point re-infers its whole
dependency graph). Dependency `.py` files: sampled every 50th file in the venv
site-packages (102 files, excluding g4f) with
`tools/recount.py --stub` standalone:
**24/102 compile** (jobs=2, 2026-12-16 after the
`tomllib`/`tomli`/`tomli_w`/`cStringIO` shims; was
25/102 after the `pyxlsb`/`pyodide` stubs — sample
alignment shifts as venv contents and the root list
change, so headlines are not directly comparable).
`cStringIO` (17 before) and `tomllib` (4 before) no
longer block anything in the sample; the files they
unblocked hit the next wall. Top remaining blocker:
`tables` 22, then `numpy` 3 and pairs (`anyio`,
`urllib`, `cryptography`, `win32pdh`, `site`). Most of
the rest are native-extension walls (`torch`,
`onnxruntime`, ...).
Compiling *all* g4f + deps files is not reached; the remaining
walls are compile time per entry point and the dynamic
approximations documented above. No g4f speedup is claimed:
g4f's real cost is network-bound provider calls.

#### End-to-end g4f entries (compiled and run, offline)

`examples/g4f_e2e/` contains entry programs that compile the
installed g4f 9.2.2 package itself (package source next to the
entry, `--ffi` for third-party deps) and run offline, output
diffed exactly against CPython in the g4f[slim] venv
(2026-12-12, `-O0`, `--no-cache` compile; run times median of 3;
peak RSS single run):

| stage | output (identical to CPython) | compile | binary | native run | CPython run | peak RSS native / CPython |
|---|---|---|---|---|---|---|
| providers/models | `version 9.2.2`, `providers 67`, first five provider names, default/`gpt-4o` model names | 42.0 s | 8.2 MB | 1.39 s | 2.10 s | 88 MB / 164 MB |
| API app construction | `FastAPI`, `routes 96`, first route paths | 53.4 s | 10.5 MB | 3.73 s | 3.29 s | 203 MB / 183 MB |
| GUI app construction | `Flask`, `rules 62`, first URL rules | 44.6 s | 9.0 MB | 3.63 s | 2.89 s | 188 MB / 169 MB |
| bundled providers entry | same as stage 1, run isolated (fresh `HOME`) | 49.0 s | 42.6 MB (56 dists, markitdown excluded) | 2.8 s first (extraction), 0.85 s warm | — | 74 MB / — |

The bundled variant uses an explicit
`--bundle-requirements examples/g4f_e2e/requirements-bundle.txt`
(`g4f[slim]` itself for distribution metadata, plus the packages
provider submodules load dynamically, which auto-bundling cannot
see in the static import graph). The file excludes markitdown
(`!markitdown`): `g4f[slim]` pulls `markitdown[all]`, whose tree
(magika/onnxruntime, pandas, pdfminer, speechrecognition,
azure-*, ...) was most of the 159 MB bundle and, via
`g4f.api -> g4f.gui -> g4f.tools.files` try-importing it, a large
part of API startup; every g4f use is optional
(`has_markitdown=False` fallback, lazy endpoint import), so all
stages print identical output without it (only document
conversion is unavailable). After the exclusion, with bundle
cleanup (test suites and dist-info bookkeeping dropped, `.so`
files stripped, zip level 9) and stripped executables, the
bundled API binary is 44.8 MB (was 168.6 MB), warm startup
1.92 s (was 3.35 s), peak RSS 105 MB (was 193 MB), first run
4.6 s (was 15.6 s). Unbundled `--ffi` with
`--exclude-module markitdown --exclude-module pandas` starts in
2.27 s / 116 MB (was 3.45 s / 203 MB); the plain unbundled binary
is 9.8 MB stripped (was 10.5 MB). Auto-bundling stage 1 alone
(57 distributions, ~150 MB archive) also runs isolated, but
`g4f.__version__` then prints `None` (the compiled package's
distribution metadata is not bundled) and dynamically loaded
providers that import unseen packages may be missing. Provider
listing loads provider submodules dynamically over the package
`__path__`, so the g4f source files must still exist at runtime;
the compiled modules are native, dynamically loaded provider
modules run in the embedded CPython. No network/provider calls
are made by these entries (app construction only).

#### Standalone g4f entries (no `--ffi`, no `--bundle`)

Measured 2026-12-14 against current xtekky/gpt4free HEAD
`f7c0f86` (268 `.py` files under `g4f`; the 264/264 recount
above was the older `1063c71`, whose source was lost in a
restart, so no fresh full 268-file recount is claimed here).
Entry programs are `examples/g4f_e2e/stage1_providers.py` and
`stage2_api.py` with the upstream `g4f` package next to the
entry, compiled standalone (clang `-O0 --no-strip`; `-O0`
because `cc` time on the ~60-70 MB generated C dominates under
this VM's ~1.5-core quota) and diffed against CPython in the
g4f venv with `PYTHONPATH` pointing at the same upstream tree.

Stage 1 (provider listing + models) compiles and runs
standalone. Native stdout:

```text
version None
providers 68
first ['AgentTools', 'Airforce', 'Antigravity', 'Arena', 'BingCreateImages']
default model
gpt-4o gpt-4o
```

CPython in the venv prints the same except `version 9.2.2`:
g4f's `VersionUtils.current_version` reads `G4F_VERSION`, then
`importlib.metadata.version("g4f")`, then git tags; the venv
has installed g4f 9.2.2 distribution metadata, the standalone
binary has none (and the staging tree has no usable `.git`),
so it prints `None`. With `G4F_VERSION=9.2.2` the native
stdout is byte-identical to CPython. Provider count (68),
first five names, and model names match exactly, so dynamic
provider loading over `__path__` works standalone.

Stage 2 (API app construction) also compiles and runs
standalone, stdout identical to CPython:

```text
FastAPI
routes 108
['/openapi.json', '/api-docs', '/docs/oauth2-redirect', '/redoc', '/v1/cdp/agent', '/json', '/json/list', '/json/new', '/json/new', '/json/close/{target_id}']
```

Both binaries link only libc/libm (`ldd`: `linux-vdso`,
`libm.so.6`, `libc.so.6`, the dynamic loader; no libpython),
and the generated C contains no `pyffi_*` code and no
`PyObject` code (grep hits are two prelude comments only).
Final builds (clang `-O0 --no-strip --no-cache`, run times
are three consecutive runs; CPython reference runs were
5.779 s for stage 1 and 3.200 s for stage 2 in the venv):

| stage | compile | binary | generated C | native run |
|---|---|---|---|---|
| providers/models | 89.436 s | 32,948,336 B | 59,693,234 B, 576,891 lines | 0.215 s, 0.165 s, 0.165 s |
| API app construction | 106.188 s | 40,269,000 B | 71,507,285 B, 675,132 lines | 0.115 s, 0.064 s, 0.064 s |

Grep of both generated C files for `pyffi|PyObject` hits only
prelude comments (lines 2051 and 5309-5310 in both): no
`pyffi_*` code and no `PyObject` code standalone. This does not
mean every provider works standalone: optional-dependency
stubs/shims raise at runtime on actual use, and network/
browser providers still need their real packages.

New in this tranche, with CPython-diffed tests: duplicate
method definitions compile with last-definition-wins semantics
(overwritten defaults still evaluate in body order;
`@overload`/`@final`/`@override` are no-ops); `yarl` URL shim
subset (no IDNA/punycode, no strict validation, `?flag` vs
`?flag=` query distinction lost); `keyword`, `itertools`,
`textwrap` (no hyphen breaking), `struct` (IEEE-754 half/
single/double by hand), `locale` (C/POSIX only, other locales
raise `locale.Error`), `decimal` (exact coefficient/exponent
arithmetic; `from_float` uses the shortest repr, not the exact
binary expansion; no transcendental methods beyond float
fallbacks), `array`, `codecs`, `pprint`, and `reprlib` shim
subsets; FastAPI/Starlette `@app.middleware("http")` and
`starlette.middleware.base.BaseHTTPMiddleware` (request and
response bodies are buffered, so streaming and inner
background tasks are not preserved) plus the
`/docs/oauth2-redirect` docs route; module-as-value objects
(`hasattr`/`getattr` on imported modules, PEP 562
`__getattr__`); class and dynamic-class `__name__` assignment;
`type(x)(...)` construction (user classes resolve by name
only, so same-named classes in different modules are
ambiguous); `staticmethod(fn)` as a value; shadowed builtin
names (static: using a builtin before a later assignment that
shadows it in the same module is unsupported); lazy
`iter(Any)`/for-loop over `Any` and comprehension unpacking of
`Any` elements; `math`/`cmath`/`re` with `Any` arguments
(`re` callable repl and compiled-pattern `Any` values are not
supported); `math.copysign`/`frexp`/`ldexp`/`hypot`/`fmod`/
`remainder`/`expm1`/`log1p`/`log2`/hyperbolics/`isfinite`;
`pow` as a builtin value (modular `pow` through `Any`
computes the full power then the modulus);
`sys.getprofile`/`setprofile`/`gettrace`/`settrace` hooks are
stored and returned but never invoked (native code has no
Python frames, so g4f's sandbox depth-limit hook does not
police depth standalone); `urllib.parse.urlencode` accepts
list-of-pairs and `doseq=True`; slice assignment on `Any`
bytearray/list values; `str()`/`repr()` of a class instance
whose `__str__`/`__repr__` return type widened to `Any`.

#### Standalone g4f API serving (models + chat/completions)

Validated 2026-12-14 with g4f 9.2.2 package source next to a
`uvicorn.run(create_app(), workers=1)` entry, compiled standalone
(default `-O2`, no `--ffi`, no `--bundle`): 37,416,472 B ELF PIE,
`ldd` only libm/libc, startup to first `GET /v1/models` 1.07 s,
RSS 117,624 KiB after the requests below. The chat provider was a
local OpenAI-compatible mock upstream (`provider:
http://127.0.0.1:18099/v1`), so the full native path API ->
custom provider -> aiohttp-shim HTTP -> mock -> JSON/SSE ran
offline. Results, compared with CPython in the g4f[slim] venv
against the same mock:

| request | native | CPython |
|---|---|---|
| `GET /v1/models` | 200, 15,012 B, 194 models, first ids `auto`, `gpt-oss-120b`, `nemotron-3.5-super-vl-120b-a12b`, `gemini-3.5-flash-lite`, `free` | 200, 15,027 B, same 194 models and first ids |
| `POST /v1/chat/completions` | 200, `Hello from mock`, provider `127001:18099`, finish_reason `stop` | 200, same content/provider/finish_reason, usage 3/3/6 |
| streaming chat | 200 SSE chunks `Hello`, ` from`, ` mock`, stop chunk, `[DONE]` | 200, same chunks/stop/`[DONE]`, usage 5/3/8 in stop chunk |
| unknown provider | 404 `{"error": {"message": "Request execution failed"}}` | 404, identical body |

Known deviation: native chat/streaming responses carry
`"usage": null` where CPython carries the usage object (the
usage chunk reaches the client layer; it is lost constructing
the completion model). Models body is 15 B smaller than
CPython's. Fixes driven by this validation, each with a
CPython-diffed test: optional imports of missing packages raise
`ModuleNotFoundError` at runtime instead of failing compilation;
unpacking `dict.get` with unknown value type; captured `cls` in
nested closures and dynamic-subclass `cls.attr`/method access;
`dict.fromkeys`; FastAPI pydantic body-model construction
(annotation objects, closure endpoint parameter metadata,
scalar parameters not filled from the JSON body); class
`__mro__`/`__annotations__`/`__dict__` for pydantic field
discovery; instance attributes shadowing class variables;
type-alias annotations (`Messages = List[Message]`); dict
merge/`**kwargs` representation; Optional typed parameters
keeping `None`; aiohttp `TraceConfig` callbacks and
`ClientTimeout(0)`; package re-exports shadowing same-named
submodules (`from .raise_for_status import raise_for_status`);
augmented assignment on dynamic attributes
(`provider.live += 1`); bare `dict`/`list` annotations keeping
`Any` elements; `json.loads` accepting bytes; nested closures
capturing an enclosing closure's `self`; `Path` annotations
accepting `PosixPath` values; any-keyed dict keys in typed
`json.dumps`.

### Performance: caching, dead-code elimination, measurements

The `cc` step is cached by content hash: the key is the exact
generated C plus optimisation/FFI flags and compiler identity, so
invalidation is exact; warm builds skip `cc` (the dominant cost,
compiling the runtime prelude) and copy the cached binary from
`~/.cache/pyaot` (`PYAOT_CACHE_DIR` overrides; `--no-cache` or
`PYAOT_NO_CACHE=1` disables). Generated C is linked with
`-ffunction-sections -fdata-sections -Wl,--gc-sections` (falling
back to a plain link if the linker rejects it), so unreferenced
runtime-prelude and user functions are dead-code-eliminated by the
linker. Module loading/analysis is a single pass over the import
graph; the test runner parallelises across cases (below).

**Large programs.** A single translation unit compiles on one core,
and for a program the size of g4f (16 MB of C, ~7,700 functions)
gcc needs about 200 s at any `-O` level, spread over all functions.
Two things cut that:

- With gcc and at least 2 MB of C, the build adds
  `-flto=auto -flto-partition=balanced`: code generation runs in
  parallel partitions at link time, with the same optimisations
  (g4f: 165 s to 89 s per full build on 8 cores).
  `PYAOT_LTO_JOBS=N` caps the jobs, `PYAOT_NO_LTO=1` turns it off.
  clang (also zig cc and macOS cc) and cross builds keep the
  single-job build.
- At 8 MB of C or more the generated C is instead split into
  translation units (common header plus distributed function
  bodies, globals in TU 0) compiled in parallel and linked,
  because single-TU/LTO gcc OOMs on very large graphs (native
  g4f API, 89 MB of C: cc1 killed in a 6 GB cell; split into
  14 TUs at 4 jobs it builds with ~2.9 GB peak sampled RSS,
  44 MB stripped binary, libc/libm only). `--split-tu` /
  `--no-split-tu` force it on/off (`PYAOT_SPLIT_TU=1/0`),
  `--tu-jobs N` / `PYAOT_TU_JOBS` cap parallelism,
  `PYAOT_TUS` sets the TU count. TU sources/objects build
  under `~/.cache/pyaot/tu-tmp` (not small tmpfs `/tmp`).
  A split failure falls back to the single-TU build.
- The Any dispatch hooks (`py_hook_class_getattr`,
  `py_hook_method_call`, ...) are one `switch` over every class; each
  large case is emitted as its own function, because C compilers are
  superlinear in function size (about 10% of g4f's `cc` time).

The front end walks the AST many times; its walker, `is_subclass`
and the per-function scans are tuned for large import graphs (g4f's
`import g4f.client` front end: 9.2 s to 6.6 s).
`PYAOT_MODULES_REPORT=FILE` makes `--emit-c` list the local module
files the compile covered (used by `tools/recount.py`, which counts
those as compiling and keeps each module's C in
`~/.cache/pyaot/recount-c/`).
Constant expressions are folded by the C compiler at `-O2`;
strength reduction and bigint-check elision beyond that are not
implemented (the 64-bit fast path already avoids bigint work until
overflow). Measured on this machine (4 CPUs) for a hello-style
program with an unused function: cold compile 1.82 s, warm
(cached) compile 0.09 s; binary 22 KB before `--gc-sections`,
17 KB after. Test suite (108 tests, 4 workers): serial cold-cache 7m32s,
parallel cold-cache 5m48s (this VM is CPU-quota-limited to about
1.5 cores, so parallel speedup is ~1.3x here), parallel warm-cache
20s, serial warm-cache 29s. Recount: standalone g4f 246 files in
27s; `--ffi` sampled recount 325s cold for 41 files, 0.16s from the
incremental cache on re-run. Inference iterations are capped adaptively for large module
graphs (`PYAOT_INFER_ITERS` overrides), cutting a large g4f entry
point from ~32s to ~14s of codegen.

## Not supported (clear compile error with line number)

Sets of
non-scalar elements, tuple repetition, star imports from
foreign/shim modules, local imports
directly in class bodies (foreign imports there work under
`--ffi`, binding module-wide not as class attributes), and — without `--ffi` — **external
packages** (`aiohttp`, `requests`, …) and standard-library modules
without a shim (`socket`, `subprocess`, `collections`, …): pyaot
compiles only the program's own local modules plus the shims above
(with `--ffi` those imports become foreign imports, see above),
and only the listed shim functions (e.g. `json.load`, `os.urandom`,
`uuid.uuid1`, `hashlib.sha3_512` are compile errors
naming the supported set). See the feature audit below for the full
supported/partial/unsupported list. Unsupported constructs are
rejected during compilation — never silently miscompiled. Example:

```text
$ python3 -m pyaot tests/errors/import_unknown.py -o x
pyaot: error: tests/errors/import_unknown.py:line 1: cannot import 'requests': no local module file found ...
```

## Feature audit (Python 3.12 vs pyaot, current state)

This is an honest gap list, not a completeness claim: of the
59 audited feature areas below, 15 are supported,
44 are partial (work with the stated limits; some only
with the opt-in `--ffi` layer), and
0 are wholly unsupported (unsupported constructs inside a partial
area are clear compile errors with line number,
never silent miscompilation). "Support every language feature" is
**not** reached; the unsupported/partial rows are the remaining work.

| Feature | Status | Limits / notes |
|---|---|---|
| assignment / chained assignment / augmented assignment | supported |  |
| tuple/list unpacking incl. starred + nested targets | supported |  |
| walrus operator `:=` | partial | operand types in `and`/`or` must still promote |
| `if`/`while`/`for`/`break`/`continue`/loop `else` | supported |  |
| `match` statement | partial | literal/capture/wildcard/or/sequence/mapping/class patterns + guards; capture needs one static type; positional class patterns need same-module `__match_args__`/dataclass |
| `try`/`except`/`else`/`finally`/`raise`/`assert` | partial | builtin + user exceptions; `as e` binds instance for user exceptions, message str for builtin (StopIteration binds an object with `.value`/`.args`); return/break/continue run finally/with exits |
| user exception classes + chaining | partial | subclass builtin/user exceptions, custom fields, `super().__init__`; `e.args` is list[str]; `raise ... from e` cause not stored; no traceback |
| `with` / context-manager protocol | partial | `__exit__`/`close` run on normal, exception, return, and break/continue paths, with suppression; exc_type/exc are name/message strings, no traceback |
| `del` (var/attr/key/index/slice) | partial | `del x` resets to default instead of NameError on later read |
| `global` | supported |  |
| `nonlocal` / nested functions / closures | partial | shared capture cells, late binding, returned/passed closures; one closure type per variable/parameter; nested native classes lifted to module level (Any class variable; definition order/side effects and per-call class identity differ), nested foreign classes under `--ffi` |
| lambda | partial | captures supported; assigned/returned/stored or sorted/map/filter key; no comprehension-variable capture |
| function values / user decorators | partial | closure/callable-instance values; wrapper-shape user decorators inlined, other user/foreign decorators applied as callables under `--ffi` (functions, foreign-class methods/classes, native instance/static methods and property getters with stated limits), nested-function decorators applied to the closure; bare `@lru_cache` ignored, `functools.lru_cache` real under `--ffi` |
| comprehensions (list/dict/set) + genexp + async comprehensions | supported | genexp lazy with late-binding captures; walrus in genexp and genexp in default/decorator/key positions are compile errors |
| conditional expressions, chained comparisons, `in` | supported |  |
| `and`/`or` operand-value semantics | partial | operand types must promote to one type |
| slices + slice assignment | supported |  |
| f-strings (specs, conversions, nested specs) | supported |  |
| `str.format` / `format_map` | partial | literal format string only |
| `%`-formatting | partial | `%(name)s` needs homogeneous scalar dict |
| starred literals / dict unpacking `{**d}` | supported |  |
| `int` | partial | arbitrary precision (64-bit fast path, overflow promotes); `int ** int` with negative exponent is a runtime error instead of float; shift/pow results capped at 500M bits (OverflowError); `bit_length`/`bit_count`/`to_bytes`/`from_bytes`/`real`/`imag`/`numerator`/`denominator` supported, other int methods are compile errors |
| `float` / `bool` | supported |  |
| `str` | partial | byte-oriented UTF-8; len/index/slice/regex are byte-based; NUL truncates |
| `bytes` / `bytearray` | partial | literals/index/slice/methods/encode-decode utf-8+ascii, dict/set keys, binary files, hashlib/base64, bytes regex (ASCII classes); no `bytes %` formatting |
| `complex`, Ellipsis literal | partial | complex literals/arithmetic/abs/conjugate/real/imag/printing + cmath subset; Ellipsis literal unsupported |
| `list` | partial | homogeneous element type, or `list[Any]`/mixed literals as tagged values |
| `dict` | partial | scalar/bytes keys + identity class keys, homogeneous values of any type, or `dict[str, Any]`/mixed values as tagged values |
| `set` / `frozenset` | partial | scalar/bytes elements + identity class elements; insertion-order iteration |
| `tuple` | partial | fixed length, nested ok; no repetition |
| `None` / `Optional[T]` | partial |  |
| heterogeneous / `Any` tagged values | partial | standalone tagged-union runtime value: `Any` annotations, mixed list/dict/set literals, runtime dispatch for arithmetic/comparison/truthiness/len/indexing/slicing/iteration/calls/isinstance, checked conversions to typed values; unannotated reassignment to an incompatible scalar type is still a compile error; `range` through `Any` materialises a list; under `--ffi` Any/mixed containers are foreign CPython objects |
| classes: methods, fields, class vars, single inheritance, dispatch, `super()` | supported |  |
| multiple inheritance | partial | C3 MRO, diamond, cooperative zero/two-arg super() by actual MRO, super().attr, fields/class vars from all bases, issubclass, multi-base exceptions; inconsistent MRO is a compile error; no __mro__/__bases__ |
| metaclasses / descriptors (`__get__`/`__set__`) | partial | native descriptor protocol + metaclass hooks; under `--ffi` real foreign metaclasses via `__prepare__`/`__mro_entries__`/class keywords, foreign subclassing incl. `enum.Enum`/`TypedDict`/`Protocol`/`Generic`, `__init_subclass__`/`__set_name__` for real |
| `@classmethod` | partial | cls receiver dispatch for class vars, static/class methods, and construction |
| `@property` | supported | getter/setter/deleter incl. augmented assignment |
| `@dataclass` | partial | generated __init__/__repr__/__eq__ from annotated fields; `field(default=...)`/`field(default_factory=...)`/`field(init=False)`/`field(repr=False)`, `@dataclass(init=False)` (explicit `None` also gets the factory) |
| `__slots__` | partial | enforced at compile time when whole hierarchy declares slots; slots-only classes reject dynamic attributes at runtime like CPython |
| `abc` / `@abstractmethod` | partial | ABC + @abstractmethod enforced at instantiation; `abc.ABCMeta` as base/metaclass becomes a real foreign class under `--ffi`; no native virtual subclassing |
| operator dunders | partial | arithmetic/reflected/in-place + NotImplemented, comparisons, get/set/delitem, contains, call, hash, int/float; identity dict/set keys only |
| iterator protocol (`__iter__`/`__next__`, `iter()`/`next()`) | partial | list/generator/iterator/sequence-protocol iteration; `next(it[, default])`; `range` is a reusable range value, `enumerate`/`zip` are lazy iterators |
| generators (`yield`/`yield from`) | partial | truly lazy via POSIX ucontext stacks: send/throw/close/StopIteration.value/yield-from delegation/genexp; 512 KiB stack per live generator, no GC finalisation, static yield/send/return types |
| `async`/`await`/`asyncio.run` | partial | lazy coroutines; standalone asyncio shim is a real event loop (concurrent tasks, sleep timers, cancellation, wait_for timeouts, locks/queues, nonblocking TCP); run_in_executor/to_thread inline; foreign coroutines use the embedded loop |
| async generators / `async for` / `async with` | partial | `__anext__`/`asend`/`athrow`/`aclose`, user `__aiter__`/`__anext__`, native + foreign `__aenter__`/`__aexit__`; sequential, no concurrency |
| dynamic attributes (`__dict__`, computed setattr) | partial | per-instance dynamic attributes via computed-name `getattr`/`setattr`/`hasattr`/`delattr`, `vars(obj)`, `obj.__dict__` (live dynamic dict with field values merged at access; writes to field names through it do not update field slots, merged field entries can go stale), `__getattr__`/`__setattr__`/`__delattr__`, property/data-descriptor precedence, slots-only classes reject dynamic attributes; `__getattribute__` dispatch (typed and `Any` access, `super().__getattribute__`); a literal known-method call `obj.method()` uses static dispatch and does not see an instance attribute shadowing that method (getattr/Any dispatch does) |
| `getattr`/`hasattr`/`setattr`/`delattr` | partial | literal or computed names on class instances, `Any` values, and foreign objects under `--ffi` |
| `type()` / `id()` | partial | type name has no module prefix; id is address/value based |
| `isinstance` / `issubclass` | supported | user classes (incl. multiple inheritance), builtin types, builtin exceptions, tuples |
| local imports / packages / relative imports | supported | incl. circular imports with CPython partial-initialization semantics, PEP 420 namespace packages (no `__init__.py`, e.g. `g4f/Provider/extra/`) |
| star imports, function-level imports | partial | function/method/nested-function imports initialize at call time (name must not be used outside the importing top-level function/class); local star imports with __all__/public names, foreign/shim star imports unsupported |
| stdlib shims (json/os/time/random/uuid/sys/base64/math/cmath/re/hashlib/warnings/html/logging/urllib/pathlib/datetime/io/string/abc/argparse/inspect/threading/shutil/functools/contextlib/platform/binascii/secrets/copy/types/mimetypes/subprocess/socket/http/operator/ipaddress/atexit/importlib/weakref/webbrowser/xml.etree.ElementTree/collections/tempfile/email/concurrent.futures/hmac/shlex/traceback/fnmatch/posixpath/zlib/gzip/zipfile/difflib/aiohttp-client/requests/ssl/starlette/fastapi/flask/uvicorn/pydantic/a2wsgi/markitdown-stub/bs4/builtins/signal/asyncio-extras/cryptography/Crypto/werkzeug/keyword/itertools/textwrap/struct/locale/decimal/array/codecs/pprint/reprlib/yarl/starlette.middleware.base/enum/ast/token/tokenize/optparse/fractions/numbers/calendar/linecache/contextvars/bisect/pickle/copyreg/ctypes/colorsys/exceptiongroup/email.errors/sysconfig/pytest-stub/errno/glob/_thread/azure-stub/unicodedata/pty/stat/queue/configparser/asyncio.events/annotationlib/trio-stub/importlib.machinery/email.policy+parser+feedparser+generator+header+headerregistry+charset+encoders+contentmanager+iterators+mime/pathlib.types/select/heapq/concurrent.interpreters-stub/brotli/lxml.etree+lxml.html/cffi-stub/multiprocessing/h2-stub/xml.sax+xml.dom+xml.parsers.expat/et_xmlfile/pip-stub/numpy+numpy.random+numpy.linalg+numpy._core/pandas+pandas._libs-stub/zoneinfo/pydoc/pyarrow-stub/tarfile/dis/gc/simplejson/bz2/lzma/scipy-stub/numexpr-stub/onnxruntime-stub) | partial | only listed modules/functions; see shim section |
| other stdlib + third-party packages | partial | unsupported standalone; with `--ffi` foreign imports, foreign subclassing and foreign decorators via embedded CPython (see FFI section) |
| `eval`/`exec`/`compile` of arbitrary code | partial | under `--ffi` via embedded CPython with real semantics incl. globals/locals dicts (native dict written back) and code objects; standalone `exec`/`eval`/`compile` compile and raise `NotImplementedError` at runtime (no Python runtime); `globals()`/`locals()`/`vars()` return an empty snapshot dict |
| dynamic class creation `type(name, bases, dict)` | partial | runtime subclass of a native base in both modes (attrs/methods override, instantiation, isinstance/issubclass, classmethod cls); foreign base under `--ffi` makes a real CPython class; lambda namespace methods do not bind self |
| monkey-patching compiled code | partial | foreign class/object attributes under `--ffi`; native instance attributes shadow methods for getattr/Any dispatch; `setattr(NativeClass, name, value)` is visible to instance getattr/Any method dispatch via a class dynamic table, but a literal known-method call `obj.method()` and `Class.attr()` for class-variable assignment do not see every patch (see dynamic-attributes row) |
| C-extension imports | partial | unsupported standalone; with `--ffi` via embedded CPython |
| recursion / mutual recursion | supported |  |
| builtins | partial | listed subset only |

### Runtime-bound features

Some features cannot be added by extending the static compiler alone;
they need a Python runtime / FFI layer. A standalone tagged dynamic
value type now covers `Any`/heterogeneous containers and dynamic
attributes (see the audit rows), and the opt-in `--ffi` layer
(embedded CPython, see above) covers importing C-extension and
third-party packages, `eval`/`exec`/`compile`, and dynamic class
creation as foreign classes, subclassing foreign classes, and
foreign decorators (see the FFI section). Dynamic class
creation over native bases is covered standalone (see above).
Still not covered: `eval`/`exec` *as pyaot code* standalone and
monkey-patching that every
statically dispatched call site can see. A full runtime layer would
need, at minimum: reference counting or GC for the tagged values,
runtime class objects with mutable method/field dictionaries and an
MRO shared with compiled code, a bytecode interpreter (or JIT) for
dynamically supplied code that shares the same object model, an
import system that can load shared libraries against a
CPython-compatible C API (or a translation of that API), and
exception objects carrying type, args, traceback, and chaining.
Until such a layer exists the gaps above are documented with their
exact limits rather than faked.

## Known semantic differences from CPython

- `int` is arbitrary precision; overflow of `+`/`-`/`*`/unary
  `-`/`**` promotes to bigint. Shift/`**` results are capped at
  500M bits (`OverflowError` beyond that, where CPython would try
  to allocate), and a bigint exponent with base outside
  `{-1, 0, 1}` is `OverflowError`.
- `int ** int` with a negative exponent is a runtime error.
- Mixed `int`/`float` in containers, `min`/`max`, `and`/`or` promotes
  to `float` (`[1.5, 2]` prints `[1.5, 2.0]`).
- Annotations act as compiler directives and convert; CPython ignores
  them. Variables/fields are default-initialised instead of raising
  `NameError`/`AttributeError` when read before assignment.
- `dict.get(key)`/`pop(key)` without a default return `None` for
  `str`/pointer values but `0`/`0.0`/`False` for numeric/bool
  values (the result type is the value type); `setdefault`
  requires an explicit default. Dict key lookup is typed:
  `{1: 'a'}[1.0]` is a compile error, not a hit.
- Instance fields are static (assigned somewhere in the program text);
  no dynamic attribute addition. Printing an instance without
  `__str__`/`__repr__` uses the default `<Class object at 0x...>`
  form (class name without module prefix; address differs).
- `reversed()` returns a list (or string), not an iterator;
  `map`/`filter` results are materialised lists (`enumerate`/`zip`
  are lazy iterators, `range` a reusable range value).
  Set iteration order is insertion order, not hash order.
- Generators/coroutines each own a 512 KiB stack (`ucontext` on
  POSIX, a fiber on Windows; not ISO C11); abandoned suspended generators are not
  finalised, so their `finally` blocks do not run without an
  explicit `close()`. Yield/send/return types are static (see the
  generator bullet above for the `None` sentinel and `Iterator[Y]`
  widening limits), and `repr()` of a generator/coroutine is
  `<generator>`/`<coroutine>` without CPython's name/address.
  `async` code runs sequentially; there is no native event loop,
  task concurrency, or cancellation.
  `except BuiltinError as e` binds an
  exception value (`str`/`repr`/`args`/`type(e).__name__` work;
  user-defined exceptions bind the instance); `__exit__` receives
  the real exception type and value with a `None` traceback. `hash()` matches CPython for
  `int`/`float`/`complex` (so equal numeric values hash equal);
  `str`/`bytes` hashing is FNV-1a and differs from CPython (no
  hash randomisation).
- Bare `@lru_cache`/`@cache` (not imported from `functools`) is
  ignored (no memoisation); `functools.lru_cache` is real
  standalone (shim) and under `--ffi` is
  applied for real, including on nested functions and methods. `del x` resets `x` to
  its default value instead of
  making later reads raise `NameError`. `type(obj).__name__` has
  no module prefix (`Counter`, not `__main__.Counter`).
- Shim differences: `str` holds UTF-8 bytes and embedded NUL bytes
  truncate strings (C strings); `bytes`/`bytearray` are exact.
  `os.getenv(name)` / `os.environ.get(name)` return `""` instead of
  `None` when the variable is unset and no default is given (pass a
  default, or test `name in os.environ`). `os.environ.setdefault()`
  supports string keys and values. With `--ffi`, passing `os.environ`
  as a value preserves its mapping behavior. The `re` engine is
  byte-oriented/ASCII (see the shim limits above); `warnings`
  filters are no-ops
  and `warn` always prints to stderr. `os.path.expanduser`
  resolves `~`/`~/...` via `$HOME` but not `~user`. `uuid4()` returns
  a `str`, not a `UUID`. `json.loads` is stricter than CPython: the
  value must match the annotated target type, duplicate keys keep the
  last value, and error messages differ (`ValueError`, not
  `json.JSONDecodeError` with position info). `random.seed` accepts
  only `int`/`None` (no `str`/`bytes` seeds). `sys.argv[0]` is the
  native executable's path. The shims target POSIX (`os.name` is
  `"posix"`, `os.sep` is `"/"`).
- Under `--ffi`, compiled modules are registered in `sys.modules`
  as placeholder modules whose dicts are snapshots refreshed after
  module init and before `globals()`/`locals()` (which both return
  the module dict; `locals()` inside a function does not return
  local variables). Native classes/instances crossing to foreign
  code become identity-stable placeholder types/instances: instance
  fields are copied onto the placeholder (refreshed on conversion,
  cycle-safe), native methods are not visible through it, and a
  closure's `__name__` is its generated closure class name, not the
  original function name. Container element-type conversions
  (e.g. `dict[str, str]` to `dict[str, object]`) copy the
  container, so aliasing is not preserved. An intermediate parent
  package that is only reached as `a.b` in `from a.b.c import x`
  is not compiled unless it is otherwise part of the import graph.
- Memory is not freed; uncaught runtime errors print a Python-style
  message to stderr and exit 1 (no traceback).

## Examples & tests

`examples/` contains `fibonacci.py` (recursion), `fizzbuzz.py`,
`primes.py` (sieve), `floats_strings.py`, `wordcount.py` (dicts),
`classes.py` (inheritance, `super()`, `__str__`, dispatch), and
`multifile/` (a two-module program: `main.py` + `helper.py`), and
`g4f_e2e/` (the end-to-end g4f entries above; not run by the
suite, they need the g4f[slim] venv staging described there).
`tests/cases/` additionally covers kwargs/defaults/`*args`/`**kwargs`,
tuples/sets/slices, comprehensions, exceptions, str/list/set methods,
dataclasses/`with`/files, generators/async, a local package with
relative imports, the standard-library shims (`stdlib_json.py`,
`stdlib_os.py`, `stdlib_time_random.py`, `stdlib_misc.py`,
`stdlib_re.py`, `stdlib_hashlib.py`, `stdlib_html.py`,
`stdlib_logging.py`, `stdlib_urllib.py`, `stdlib_pathlib.py`,
`stdlib_datetime.py`, `stdlib_argparse_threading.py`; seeded
`random` output and
`json`/`os.path`/`re`/`hashlib` output are diffed exactly against
CPython, time/uuid values are checked by range/format), generalized
dicts (`dict_general.py`), formatting (`formatting.py`: f-string
specs, `str.format`, `%`-formatting), and language additions
(`language_b1.py`: walrus/starred/del/slice assignment/nested
tuples; `language_b3.py`: `__bool__`/`__len__`, `getattr`/`hasattr`/
`setattr`, `type`/`id`, `isinstance` with builtin types), and the
closure/match/dunder/bytes batches (`closures.py`, `match_stmt.py`,
`dunders.py`, `bytes_bytearray.py`, `property_setters.py`,
`classmethod.py`, `user_exceptions.py`), arbitrary-precision ints
(`bigint.py`: factorial(50), `2**200`, floor-div/mod signs, shifts,
bitwise on negatives, bases, CPython-compatible hash, dict keys,
exact int/float comparisons, `to_bytes`/`from_bytes`, big
`json`/`random`/`math` values) and bytes regex
(`bytes_regex.py`). `tests/ffi/` covers the
`--ffi` layer (unshimmed stdlib: statistics/fractions/collections/
itertools/decimal, callbacks, foreign exceptions/`with`, asyncio
bridging, conversions, `Any`/mixed containers, nested/class-body
foreign imports, big ints crossing the boundary both ways
(`ffi_bigint.py`), and an offline aiohttp/requests smoke test
that uses the gpt4free test venv interpreter when present and is
skipped when those packages are not importable offline).
`tests/bundle/` covers `--bundle`: the g4f-min set, the
requests+pycryptodome slim subset, g4f itself, and optional
imports, each bundled
with the test venv interpreter and run isolated (fresh `HOME`,
no `PYTHONPATH`) against CPython output, plus an unbundled
counter-proof for the min set. The suite
currently runs 114 tests (examples + cases + error cases + ffi
cases + ffi error cases + bundle cases), all passing.

```sh
python3 tests/run_tests.py        # parallel, workers = cpu_count
python3 tests/run_tests.py -j1    # serial
python3 tests/run_tests.py -j4 closures   # substring filter
```

The test runner runs cases concurrently (default workers =
`os.cpu_count()`, `-j N`/`--jobs N`, `-j1` serial; each case in its
own temp directory, FFI/bundle cases included, results printed in
stable order; an optional substring argument filters cases). It
compiles every example and every program in
`tests/cases/` (a subdirectory with a `main.py` is a multi-file
program), runs the native binary, and diffs its output against
CPython; programs in `tests/errors/` must be rejected with a line
number in the error message; programs in `tests/ffi/` are built
with `--ffi` and diffed the same way; programs in `tests/bundle/`
are built with `--bundle` under the gpt4free test venv and run
isolated.

## Layout

```text
pyaot/
  pyaot/__main__.py    CLI (python3 -m pyaot ...)
  pyaot/compiler.py    parser front-end, type inference, C codegen, cc driver
  pyaot/bundle.py      --bundle: resolve/zip foreign distributions
                       into the executable
  pyaot/shim_sources.py embedded Python sources for html/logging/urllib/
                       pathlib/datetime/io/string/abc/argparse/inspect/
                       threading/shutil shims
  examples/            sample programs
  tests/run_tests.py   parallel test runner (native vs CPython diff)
  tools/recount.py     incremental parallel compile recount
  tests/cases/         programs that must compile and match CPython
  tests/errors/        programs that must be rejected
  tests/ffi/           --ffi programs that must compile and match CPython
  tests/ffi_errors/    --ffi programs that must be rejected
  tests/bundle/        --bundle programs, run isolated
  requirements-g4f-min.txt   g4f 9.2.2 minimum requirements
  requirements-g4f-slim.txt  g4f 9.2.2 slim extra (exact metadata)
```
