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
2. **Type inference** — a fixpoint pass over the module and every
   function. Variable types come from assignments, function parameter
   types from call sites, return types from `return` expressions.
   `int`/`float` mixing promotes to `float`. Annotations
   (`x: int = 0`, `def f(n: int) -> int:`) are honoured and can resolve
   anything inference cannot. Each variable has exactly one static type;
   assigning an incompatible type later is a compile error.
3. **C code generation** — typed variables become C locals/globals
   (`long long`, `double`, `int` for bool, `char *`, `IntList *`), user
   functions become C functions (with prototypes, so recursion and mutual
   recursion work), and a small runtime prelude implements Python
   semantics that C lacks: floor division/modulo with Python sign rules,
   `ZeroDivisionError`/`IndexError` messages, shortest-round-trip float
   formatting matching CPython `repr`, string concatenation/repetition,
   and a growable `list[int]`.
4. **Native build** — the system C compiler produces the executable.

## Supported subset

- **Types:** `int` (64-bit), `float` (double), `bool`, `str`, `list[int]`,
  with type inference as described above.
- **Literals & variables:** int/float/bool/string literals, assignment,
  multiple assignment (`a = b = 1`), tuple unpacking (`a, b = b, a`),
  augmented assignment (`+= -= *= /= //= %= **=`), annotations.
- **Operators:** `+ - * / // % **` (Python semantics, incl. negative
  `//`/`%`), unary `- + not`, comparisons `== != < <= > >=` including
  chains (`1 < x < 10`), `in` / `not in` (list and substring),
  `and`/`or` with Python truthiness and operand-value semantics,
  conditional expressions (`a if cond else b`).
- **Strings:** concatenation, repetition (`"ab" * 3`), indexing
  (incl. negative), `len`, comparisons, iteration over characters,
  f-strings with simple format specs (`.2f`, `.0%`, width, …).
- **Lists of ints:** literals, `append`, indexing/assignment (incl.
  negative indices), `len`, `in`, concatenation, iteration, printing
  (`[1, 2, 3]`), passing to/returning from functions.
- **Control flow:** `if`/`elif`/`else`, `while`, `for x in range(...)`
  (1–3 args, negative step), `for x in list`, `for ch in string`,
  `break`, `continue`, loop `else` clauses, `pass`.
- **Functions:** positional parameters, `return`, recursion and mutual
  recursion, local variables, reading module globals, `global`
  declarations. Top-level code becomes C `main`.
- **Builtins:** `print` (multiple args, `sep=`, `end=`), `len`, `int`,
  `float`, `str`, `bool`, `abs`, `min`/`max` (two args), `round`
  (banker's rounding, optional `ndigits`), `range` in for-loops.

## Not supported (clear compile error with line number)

Classes, imports, dicts/sets, comprehensions, generators, lambda,
nested functions, closures, decorators, `*args`/`**kwargs`/keyword
arguments (except `print`'s `sep`/`end`), default parameter values,
slices, tuples as values, lists of non-int, exceptions/`try`, `with`,
`input()`, attribute access other than `list.append`, `is`/`is not`,
`None` as a value, and anything else outside the subset above.
Unsupported constructs are rejected during compilation — never silently
miscompiled. Example:

```text
$ python3 -m pyaot tests/errors/class_def.py -o x
pyaot: error: tests/errors/class_def.py:line 1: unsupported construct: ClassDef statement
```

## Known semantic differences from CPython

- Integers are 64-bit; overflow wraps instead of growing to bigint.
- `int ** int` with a negative exponent is a runtime error (use a float
  base); CPython would return a float.
- `min`/`max`/`and`/`or` promote mixed `int`/`float` operands to
  `float` (e.g. `max(3.5, 9)` prints `9.0`, CPython prints `9`).
- Annotations act as compiler directives and convert
  (`x: float = 3` makes `x` a float); CPython ignores them.
- Variables are default-initialised (`0`, `0.0`, `""`, empty list), so
  reading a variable before assignment yields the default instead of
  raising `NameError`/`UnboundLocalError`. Undefined names are still a
  compile error.
- Memory is not freed (strings/lists leak); fine for short-lived
  programs, not for long-running ones.
- Runtime errors print a Python-style message to stderr and exit 1;
  there is no traceback.

## Examples & tests

`examples/` contains `fibonacci.py` (recursion), `fizzbuzz.py`,
`primes.py` (sieve with `list[int]`), and `floats_strings.py`.

```sh
python3 tests/run_tests.py        # add -v to see program output
```

The test runner compiles every example and every program in
`tests/cases/`, runs the native binary, and diffs its output against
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
