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
  `bool`, `str`, `bytes`, `bytearray`, `list[V]` (homogeneous; `V`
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
  (CPython groups some sequences); `re` patterns/subjects must be
  `str` (no bytes regex); only utf-8/ascii codecs.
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
  returning instances, class variables, single and multiple
  inheritance (C3 MRO, diamond inheritance, cooperative `super()`
  in zero-arg and two-arg form following the instance's actual MRO,
  `super().attr` for properties/class variables/fields, fields and
  class variables from all bases, `issubclass`, exceptions with
  multiple bases; an inconsistent MRO is a compile error naming the
  bases, as CPython raises `TypeError`. Limits: bases must be
  classes defined in the program or builtin exceptions; no
  metaclasses/descriptors; `__mro__`/`__bases__` are not provided),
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
  (returning a list, an `iter(...)` iterator, or an iterator object;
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
  nested class definitions, decorators on nested functions (other
  than ignored `@lru_cache`/`@cache`), walrus/`del` on captured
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
  module-level name, and imports inside nested functions or class
  bodies are compile errors. Star imports are not supported.
  Built-in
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
    `open(Path(...))` is not supported (use `Path.open()` or
    `str(path)`); `WindowsPath` raises `NotImplementedError`.
  - `datetime`: `timedelta`, `date`, `time`, `datetime`, `tzinfo`,
    fixed-offset `timezone` (incl. `timezone.utc`), arithmetic
    (incl. date/datetime subtraction), comparisons, `isoformat`/
    `fromisoformat`, `strftime`, `strptime` (via the `time` shim),
    `timestamp`/`fromtimestamp`, `now`/`today`/`utcnow`,
    `astimezone` for fixed offsets, `isocalendar`. Limits: no
    zoneinfo/DST rules (`astimezone()` uses the local offset);
    `replace(tzinfo=None)` keeps the existing tzinfo instead of
    clearing it; `fold` is stored but does not affect conversions.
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
    `store_true`/`store_false`/`store_const`, `append`, `count`,
    `default`, `type=int`/`float`/`str`, `choices`, `required`,
    `help`, `dest`, `nargs`, `const`, `metavar`), positionals,
    `add_subparsers`/`add_parser`, `parse_args`, `format_help`
    (approximate layout). Limits: `Namespace` values are all `str`
    (`store_true` is `"1"`/`""`, so truthiness works; `type=int`
    values are decimal strings — wrap with `int()`);
    `parse_known_args` still errors on unknown arguments.
  - `inspect`: `isclass` for builtin type values and the
    `Parameter`/`Signature` containers only; `signature`,
    `getfullargspec`, `getsource`, `currentframe`, `stack`,
    `getmembers` raise clear errors (no runtime function/frame
    objects exist in compiled programs).
  - `threading`: `Lock`/`RLock`/`Event`/`Semaphore`/
    `BoundedSemaphore` with exact single-threaded semantics,
    `current_thread`/`main_thread`/`active_count`/`get_ident`.
    `Thread.start()` raises `RuntimeError` — concurrency is not
    faked; `Event.wait()` with no timeout on an unset event raises
    instead of deadlocking.
  - `shutil`: `which` (returns `""` instead of `None` when not
    found), `copyfile`, `copymode`, `copystat`, `copy`, `copy2`,
    `copytree(dirs_exist_ok=)`, `rmtree(ignore_errors=)`, `move`,
    `Error`/`SameFileError`. Limits: `str` paths only; `copy2`
    preserves mode and times, not xattrs/ACLs; no
    `ignore`/`onerror` callbacks, `get_terminal_size`,
    `disk_usage`, or `copyfileobj`.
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
- **`async`/`yield` (synchronous subset):** `async def`/`await` execute
  sequentially in call order (`asyncio.run(coro)` runs it,
  `asyncio.sleep` is a no-op) — no concurrency. A function containing
  `yield`/`yield from` is evaluated eagerly and returns a `list` of the
  yielded values; iterating/`sum`/`list(...)` over it works.
- **Builtins:** `print` (`sep=`/`end=`/`file=`/`flush=`), `len int float str bool repr
  abs min max round range isinstance list dict set frozenset tuple
  bytes bytearray sum any all sorted reversed enumerate zip map
  filter chr ord hex oct bin open input type id hash iter next
  callable`, plus `getattr`/`hasattr`/`setattr`
  with a literal attribute name on class instances (known fields and
  property getters; `getattr` default supported). `type(x)` returns
  a type object that prints as `<class 'int'>`, has `.__name__`, and
  compares equal to another `type(...)` of the same type; `id(x)` is
  the object address for heap values (identity comparisons work).

## Not supported (clear compile error with line number)

Nested class definitions, user decorators outside the inlined
wrapper shape (see the audit row; `@staticmethod`/`@classmethod`/
`@property`/`@dataclass`/`@abstractmethod`/`@lru_cache` are also
supported), metaclasses, descriptors, `complex`, heterogeneous /
`Any`-typed containers, dicts with mixed value types, sets of
non-scalar elements, tuple repetition, star imports, imports inside
nested functions or class bodies, and — importantly — **external
packages** (`aiohttp`, `requests`, …) and standard-library modules
without a shim (`socket`, `subprocess`, `collections`, …): pyaot
compiles only the program's own local modules plus the shims above,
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
34 are partial (work with the stated limits), and
10 are unsupported (clear compile error with line number,
never silent miscompilation). "Support every language feature" is
**not** reached; the unsupported/partial rows are the remaining work.

| Feature | Status | Limits / notes |
|---|---|---|
| assignment / chained assignment / augmented assignment | supported |  |
| tuple/list unpacking incl. starred + nested targets | supported |  |
| walrus operator `:=` | partial | operand types in `and`/`or` must still promote |
| `if`/`while`/`for`/`break`/`continue`/loop `else` | supported |  |
| `match` statement | partial | literal/capture/wildcard/or/sequence/mapping/class patterns + guards; capture needs one static type; positional class patterns need same-module `__match_args__`/dataclass |
| `try`/`except`/`else`/`finally`/`raise`/`assert` | partial | builtin + user exceptions; `as e` binds instance for user exceptions, message str for builtin; no return/break/continue in try/finally |
| user exception classes + chaining | partial | subclass builtin/user exceptions, custom fields, `super().__init__`; `e.args` is list[str]; `raise ... from e` cause not stored; no traceback |
| `with` / context-manager protocol | partial | `__exit__`/`close` skipped if body raises |
| `del` (var/attr/key/index/slice) | partial | `del x` resets to default instead of NameError on later read |
| `global` | supported |  |
| `nonlocal` / nested functions / closures | partial | shared capture cells, late binding, returned/passed closures; one closure type per variable/parameter; no nested classes |
| lambda | partial | captures supported; assigned/returned/stored or sorted/map/filter key; no comprehension-variable capture |
| function values / user decorators | partial | closure/callable-instance values passed/returned/stored; user decorators inlined when they have the wrapper shape `def dec(fn): def wrapper(...): ...; return wrapper` (also factory form with constant arguments, stacked, on methods with explicit signatures; wrapper parameters must match or forward *args/**kwargs unchanged; the wrapped function must be called directly, not used as a value) |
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
| `bytes` / `bytearray` | partial | literals/index/slice/methods/encode-decode utf-8+ascii, dict/set keys, binary files, hashlib/base64; no bytes regex, no `bytes %` formatting |
| `complex`, Ellipsis literal | unsupported |  |
| `list` | partial | homogeneous element type |
| `dict` | partial | scalar/bytes keys + identity class keys, homogeneous values of any type |
| `set` / `frozenset` | partial | scalar/bytes elements + identity class elements; insertion-order iteration |
| `tuple` | partial | fixed length, nested ok; no repetition |
| `None` / `Optional[T]` | partial |  |
| heterogeneous / `Any` tagged values | unsupported | mixed-type containers are compile errors |
| classes: methods, fields, class vars, single inheritance, dispatch, `super()` | supported |  |
| multiple inheritance | partial | C3 MRO, diamond, cooperative zero/two-arg super() by actual MRO, super().attr, fields/class vars from all bases, issubclass, multi-base exceptions; inconsistent MRO is a compile error; no __mro__/__bases__ |
| metaclasses / descriptors (`__get__`/`__set__`) | unsupported |  |
| `@classmethod` | partial | cls receiver dispatch for class vars, static/class methods, and construction |
| `@property` | supported | getter/setter/deleter incl. augmented assignment |
| `@dataclass` | partial | generated __init__/__repr__/__eq__ from annotated fields |
| `__slots__` | partial | accepted as a class variable, not enforced |
| `abc` / `@abstractmethod` | partial | ABC + @abstractmethod enforced at instantiation; no virtual subclassing (register raises TypeError) |
| operator dunders | partial | arithmetic/reflected/in-place + NotImplemented, comparisons, get/set/delitem, contains, call, hash, int/float; identity dict/set keys only |
| iterator protocol (`__iter__`/`__next__`, `iter()`/`next()`) | partial | list/iterator/sequence-protocol iteration; `next(it[, default])` |
| generators (`yield`/`yield from`) | partial | eager list; no next()/send()/infinite generators |
| `async`/`await`/`asyncio.run` | partial | sequential execution, sleep is a no-op; no concurrency/cancellation |
| async generators / `async for` / `async with` | unsupported |  |
| dynamic attributes (`__dict__`, computed setattr) | unsupported | fields are static; getattr/setattr need literal names |
| `getattr`/`hasattr`/`setattr` | partial | literal attribute name, class instances |
| `type()` / `id()` | partial | type name has no module prefix; id is address/value based |
| `isinstance` / `issubclass` | supported | user classes (incl. multiple inheritance), builtin types, builtin exceptions, tuples |
| local imports / packages / relative imports | supported | incl. circular imports with CPython partial-initialization semantics |
| star imports, function-level imports | partial | function-level imports initialize at call time (name must not be used outside the importing function(s); no nested-function/class-body imports); star imports unsupported |
| stdlib shims (json/os/time/random/uuid/sys/base64/math/re/hashlib/warnings/html/logging/urllib/pathlib/datetime/io/string/abc/argparse/inspect/threading/shutil) | partial | only listed modules/functions; see shim section |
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
  `with` exit/`close` runs after the body on the normal path only; if
  the body raises, it is skipped. `return`/`break`/`continue` inside
  `try`/`finally` is rejected. `except BuiltinError as e` binds a
  string (the message), not an exception object (user-defined
  exceptions bind the instance). `hash()` values differ from
  CPython (FNV-1a for str/bytes, no hash randomisation).
- `@lru_cache` is ignored (no memoisation). `del x` resets `x` to
  its default value instead of
  making later reads raise `NameError`. `type(obj).__name__` has
  no module prefix (`Counter`, not `__main__.Counter`).
- Shim differences: `str` holds UTF-8 bytes and embedded NUL bytes
  truncate strings (C strings); `bytes`/`bytearray` are exact.
  `re` does not accept bytes patterns/subjects.
  `os.getenv(name)` / `os.environ.get(name)` return `""` instead of
  `None` when the variable is unset and no default is given (pass a
  default, or test `name in os.environ`). The `re` engine is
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
`classmethod.py`, `user_exceptions.py`). The suite currently runs
66 tests (examples + cases + error cases), all passing.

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
  pyaot/shim_sources.py embedded Python sources for html/logging/urllib/
                       pathlib/datetime/io/string/abc/argparse/inspect/
                       threading/shutil shims
  examples/            sample programs
  tests/run_tests.py   test runner (native vs CPython diff)
  tests/cases/         programs that must compile and match CPython
  tests/errors/        programs that must be rejected
```
