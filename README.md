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

- **Types:** `int` (64-bit, overflow-checked), `float` (double),
  `bool`, `str`, `list[V]` (homogeneous; `V` can be any pyaot type,
  including nested containers and classes), `dict[K, V]` (`K` is
  `int`/`float`/`bool`/`str`; `V` is any pyaot type, so
  `dict[str, list[int]]` and dicts of dicts/classes work),
  `set[V]` (`V` is `int`/`float`/`bool`/`str`), tuples (heterogeneous,
  fixed length, nesting supported), user classes, `None`/`Optional[T]`
  (prints as `None`, `is None` checks), regex pattern/match objects,
  hash objects, type objects from `type()`, and file handles from
  `open()`. Annotations are honoured, including
  `typing` forms (`Optional[X]`, `Union[...]`, `List[X]`, `Dict[K, V]`,
  `X | None`, `Any` = inferred) and `from __future__ import annotations`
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
  encode decode` (utf-8 only; identity, since `str` holds UTF-8 bytes
  and there is no `bytes` type).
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
  clauses and `if` filters; generator expressions inside
  `sum/any/all/min/max/list(...)`.
- **Classes:** `__init__`, instance attributes, methods, passing/
  returning instances, class variables, single inheritance with
  override + dynamic dispatch, `super()`, `__str__`/`__repr__`,
  `__eq__` (used by `==`), `__bool__`/`__len__` (truthiness and
  `len()`), `isinstance` (user classes, builtin types, and tuples of
  them), `@staticmethod`, `@property` (getter only), `@dataclass` (generated `__init__`/`__repr__`/`__eq__`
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
  `asyncio` (`run`/`sleep`, executed synchronously — see below), and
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
    `cpu_count`, `sep`/`name`/`linesep`/`pathsep`/`curdir`/`pardir`;
    `path.join/basename/dirname/splitext/split/exists/isfile/isdir/
    abspath/expanduser/normpath/getsize` with POSIX `posixpath`
    semantics. Filesystem errors raise `OSError`.
  - `time`: `time`, `monotonic`, `perf_counter`, `time_ns`,
    `monotonic_ns`, `perf_counter_ns`, `sleep(seconds)`.
  - `random`: `seed([int])`, `random`, `randint`, `uniform`,
    `choice(list/tuple/str)`, `randrange`, `shuffle(list)`,
    `getrandbits(k)` for `k <= 63`. This is MT19937 with
    CPython-compatible seeding, so seeded sequences match CPython
    exactly. `seed()`/`seed(None)` seeds from OS entropy.
  - `uuid`: `uuid4()` returns a `str` in canonical version-4 format
    (not a `UUID` object; no `.hex` etc.).
  - `sys`: `platform`, `argv` (`list[str]`), `maxsize`, `byteorder`,
    `exit([code-or-message])`.
  - `base64`: `b64encode`/`b64decode` and the `urlsafe_` variants,
    `str` in and `str` out (there is no `bytes` type; see below),
    `b64decode(..., validate=True)` supported as a literal.
  - `re`: `search`, `match`, `fullmatch`, `findall`, `finditer`
    (materialised list of match objects), `sub`, `subn`, `split`,
    `compile`, `escape`; pattern objects with the same methods plus
    `.pattern`/`.flags`/`.groups`/`.groupindex`; match objects with
    `.group(n|name|...)`, `.groups()`, `.groupdict()`,
    `.start/.end/.span`, `.expand`, `m[n]`, `.re`/`.string`/`.pos`/
    `.endpos`/`.lastindex`/`.lastgroup`. Flags `IGNORECASE`,
    `MULTILINE`, `DOTALL`, `VERBOSE`, `ASCII`, `UNICODE` (and
    `I/M/S/X/A/U`), also via `from re import ...`. The engine is a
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
    `str` (its UTF-8 bytes; `"...".encode()` is the identity, so the
    usual `hashlib.sha256(s.encode()).hexdigest()` works and matches
    CPython). Hash objects support `.update(str)`, `.hexdigest()`,
    `.digest()` (raw digest as `str`; embedded NUL bytes truncate
    later string operations), `.copy()`, `.name`, `.digest_size`,
    `.block_size`. `usedforsecurity=` is accepted and ignored.
  - `warnings`: `warn(message[, category])` prints
    `Category: message` to stderr; `filterwarnings`/`simplefilter`
    are accepted no-ops (no filter state is kept, `warn` always
    prints); `catch_warnings()` works as a context manager but does
    not record warnings.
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
  oct bin open input type id`, plus `getattr`/`hasattr`/`setattr`
  with a literal attribute name on class instances (known fields and
  property getters; `getattr` default supported). `type(x)` returns
  a type object that prints as `<class 'int'>`, has `.__name__`, and
  compares equal to another `type(...)` of the same type; `id(x)` is
  the object address for heap values (identity comparisons work).

## Not supported (clear compile error with line number)

Nested functions/classes, closures (lambda captures), `nonlocal`,
user decorators, `@classmethod`, property setters, metaclasses,
descriptors, multiple inheritance, user exception classes, the
`match` statement, `bytes`/`bytearray`, `complex`, heterogeneous /
`Any`-typed containers, dicts with mixed value types, sets of
non-scalar elements, tuple repetition, star imports, imports inside
functions, and — importantly — **external packages** (`aiohttp`,
`requests`, …) and standard-library modules without a shim
(`pathlib`, `logging`, `urllib`, `html`, `datetime`, …): pyaot
compiles only the program's own local modules plus the shims above,
and only the listed shim functions (e.g. `json.load`, `os.urandom`,
`time.strftime`, `uuid.uuid1`, `hashlib.sha3_512` are compile errors
naming the supported set). See the feature audit below for the full
supported/partial/unsupported list. Unsupported constructs are
rejected during compilation — never silently miscompiled. Example:

```text
$ python3 -m pyaot tests/errors/import_unknown.py -o x
pyaot: error: tests/errors/import_unknown.py:line 1: cannot import 'requests': no local module file found ...
```

## Feature audit (Python 3.12 vs pyaot, current state)

This is an honest gap list, not a completeness claim: of the
59 audited feature areas below, 14 are supported,
25 are partial (work with the stated limits), and
20 are unsupported (clear compile error with line number,
never silent miscompilation). "Support every language feature" is
**not** reached; the unsupported/partial rows are the remaining work.

| Feature | Status | Limits / notes |
|---|---|---|
| assignment / chained assignment / augmented assignment | supported |  |
| tuple/list unpacking incl. starred + nested targets | supported |  |
| walrus operator `:=` | partial | operand types in `and`/`or` must still promote |
| `if`/`while`/`for`/`break`/`continue`/loop `else` | supported |  |
| `match` statement | unsupported |  |
| `try`/`except`/`else`/`finally`/`raise`/`assert` | partial | builtin exceptions only; `as e` binds message str; no return/break/continue in try/finally |
| user exception classes + chaining | unsupported | `raise ... from e` syntax accepted, cause not stored |
| `with` / context-manager protocol | partial | `__exit__`/`close` skipped if body raises |
| `del` (var/attr/key/index/slice) | partial | `del x` resets to default instead of NameError on later read |
| `global` | supported |  |
| `nonlocal` / nested functions / closures | unsupported |  |
| lambda | partial | assigned to a name or sorted/map/filter key; no captures |
| function values / user decorators | unsupported | only @staticmethod/@property/@dataclass/@lru_cache |
| comprehensions (list/dict/set) + genexp in aggregates | supported |  |
| conditional expressions, chained comparisons, `in` | supported |  |
| `and`/`or` operand-value semantics | partial | operand types must promote to one type |
| slices + slice assignment | supported |  |
| f-strings (specs, conversions, nested specs) | supported |  |
| `str.format` / `format_map` | partial | literal format string only |
| `%`-formatting | partial | `%(name)s` needs homogeneous scalar dict |
| starred literals / dict unpacking `{**d}` | supported |  |
| `int` | partial | 64-bit, overflow raises OverflowError; no bigint |
| `float` / `bool` | supported |  |
| `str` | partial | byte-oriented UTF-8; len/index/slice/regex are byte-based; NUL truncates |
| `bytes` / `bytearray` | unsupported |  |
| `complex`, Ellipsis literal | unsupported |  |
| `list` | partial | homogeneous element type |
| `dict` | partial | scalar keys (int/float/bool/str), homogeneous values of any type |
| `set` / `frozenset` | partial | scalar elements; insertion-order iteration |
| `tuple` | partial | fixed length, nested ok; no repetition |
| `None` / `Optional[T]` | partial |  |
| heterogeneous / `Any` tagged values | unsupported | mixed-type containers are compile errors |
| classes: methods, fields, class vars, single inheritance, dispatch, `super()` | supported |  |
| multiple inheritance | unsupported |  |
| metaclasses / descriptors (`__get__`/`__set__`) | unsupported |  |
| `@classmethod` | unsupported |  |
| `@property` | partial | getter only, no setter/deleter |
| `@dataclass` | partial | generated __init__/__repr__/__eq__ from annotated fields |
| `__slots__` | partial | accepted as a class variable, not enforced |
| `abc` / `@abstractmethod` | unsupported |  |
| operator dunders | partial | __str__/__repr__/__eq__/__bool__/__len__ work; __add__/__getitem__/__contains__/__call__/__iter__ etc. do not |
| iterator protocol (`__iter__`/`__next__`, `iter()`/`next()`) | unsupported |  |
| generators (`yield`/`yield from`) | partial | eager list; no next()/send()/infinite generators |
| `async`/`await`/`asyncio.run` | partial | sequential execution, sleep is a no-op; no concurrency/cancellation |
| async generators / `async for` / `async with` | unsupported |  |
| dynamic attributes (`__dict__`, computed setattr) | unsupported | fields are static; getattr/setattr need literal names |
| `getattr`/`hasattr`/`setattr` | partial | literal attribute name, class instances |
| `type()` / `id()` | partial | type name has no module prefix; id is address/value based |
| `isinstance` | supported | user classes, builtin types, tuples |
| local imports / packages / relative imports | supported |  |
| star imports, function-level imports | unsupported |  |
| stdlib shims (json/os/time/random/uuid/sys/base64/math/re/hashlib/warnings/...) | partial | only listed modules/functions; see shim section |
| other stdlib + third-party packages | unsupported | runtime-bound, see below |
| `eval`/`exec`/`compile` of arbitrary code | unsupported | runtime-bound, see below |
| dynamic class creation `type(name, bases, dict)` | unsupported | runtime-bound, see below |
| monkey-patching compiled code | unsupported | runtime-bound, see below |
| C-extension imports | unsupported | runtime-bound, see below |
| recursion / mutual recursion | supported |  |
| builtins | partial | listed subset only |

### Runtime-bound features

Some features cannot be added by extending the static compiler alone;
they need a Python runtime / FFI layer that pyaot does not have:
`eval`/`exec` of arbitrary code, dynamic class creation at runtime
(`type(name, bases, dict)` with runtime-built members),
monkey-patching already-compiled functions/classes, and importing
C-extension or third-party packages. A runtime layer would need, at
minimum: a tagged dynamic value type with reference counting or GC,
runtime class objects with mutable method/field dictionaries and an
MRO, a bytecode interpreter (or JIT) for dynamically supplied code
that shares the same object model as compiled code, an import system
that can load shared libraries against a CPython-compatible C API
(or a translation of that API), and exception objects carrying type,
args, traceback, and chaining. Until such a layer exists these are
documented as unsupported rather than faked.

## Known semantic differences from CPython

- Integers are 64-bit; overflow of `+`/`-`/`*`/unary `-`/`**`
  raises `OverflowError` instead of growing to bigint (it does not
  silently wrap).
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
- `@lru_cache` is ignored (no memoisation). `@property` has no
  setter. `del x` resets `x` to its default value instead of
  making later reads raise `NameError`. `type(obj).__name__` has
  no module prefix (`Counter`, not `__main__.Counter`).
- Shim differences: there is no `bytes` type — `str` holds UTF-8
  bytes, `encode()`/`decode()` are the identity, and `base64` works
  on `str`; embedded NUL bytes truncate strings (C strings).
  `os.getenv(name)` / `os.environ.get(name)` return `""` instead of
  `None` when the variable is unset and no default is given (pass a
  default, or test `name in os.environ`). The `re` engine is
  byte-oriented/ASCII (see the shim limits above); `hashlib`
  takes/returns `str`, not `bytes`; `warnings` filters are no-ops
  and `warn` always prints to stderr. `os.path.expanduser`
  resolves `~`/`~/...` via `$HOME` but not `~user`. `uuid4()` returns
  a `str`, not a `UUID`. `json.loads` is stricter than CPython: the
  value must match the annotated target type, duplicate keys keep the
  last value, and error messages differ (`ValueError`, not
  `json.JSONDecodeError` with position info). `random.seed` accepts
  only `int`/`None` (no `str`/`bytes` seeds). `sys.argv[0]` is the
  native executable's path. The shims target POSIX (`os.name` is
  `"posix"`, `os.sep` is `"/"`).
- Memory is not freed; uncaught runtime errors print a Python-style
  message to stderr and exit 1 (no traceback).

## Examples & tests

`examples/` contains `fibonacci.py` (recursion), `fizzbuzz.py`,
`primes.py` (sieve), `floats_strings.py`, `wordcount.py` (dicts),
`classes.py` (inheritance, `super()`, `__str__`, dispatch), and
`multifile/` (a two-module program: `main.py` + `helper.py`).
`tests/cases/` additionally covers kwargs/defaults/`*args`/`**kwargs`,
tuples/sets/slices, comprehensions, exceptions, str/list/set methods,
dataclasses/`with`/files, generators/async, a local package with
relative imports, the standard-library shims (`stdlib_json.py`,
`stdlib_os.py`, `stdlib_time_random.py`, `stdlib_misc.py`,
`stdlib_re.py`, `stdlib_hashlib.py`; seeded `random` output and
`json`/`os.path`/`re`/`hashlib` output are diffed exactly against
CPython, time/uuid values are checked by range/format), generalized
dicts (`dict_general.py`), formatting (`formatting.py`: f-string
specs, `str.format`, `%`-formatting), and language additions
(`language_b1.py`: walrus/starred/del/slice assignment/nested
tuples; `language_b3.py`: `__bool__`/`__len__`, `getattr`/`hasattr`/
`setattr`, `type`/`id`, `isinstance` with builtin types). The suite
currently runs 49 tests (examples + cases + error cases), all
passing.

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
