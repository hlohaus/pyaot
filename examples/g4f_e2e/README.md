# Compiling a real g4f entry end-to-end

These entry programs compile the installed `g4f` package itself
(not just import it as a foreign package): the package source is
placed next to the entry program, so pyaot compiles the g4f modules
to native code and only third-party dependencies (aiohttp, fastapi,
flask, pydantic, ...) go through the `--ffi` embedded CPython.

## Setup

```sh
# A venv with g4f[slim] installed (the build interpreter; its
# sys.path is embedded in the --ffi binary):
python3 -m venv .venv
.venv/bin/pip install 'g4f[slim]==9.2.2'

mkdir staging
ln -s "$PWD/.venv/lib/python3.12/site-packages/g4f" staging/g4f
cp examples/g4f_e2e/stage1_providers.py staging/main.py
```

## Stage 1: providers/models

```sh
.venv/bin/python -m pyaot staging/main.py --ffi -O0 -o staging/main_bin
./staging/main_bin
# CPython reference (same entry, run from the staging directory):
(cd staging && ../.venv/bin/python main.py)
```

Both print:

```
version 9.2.2
providers 67
first ['AgentTools', 'Airforce', 'Antigravity', 'Arena', 'BingCreateImages']
default model
gpt-4o gpt-4o
```

## Stage 2: API app construction (offline, no serving)

```sh
cp examples/g4f_e2e/stage2_api.py staging/api_main.py
.venv/bin/python -m pyaot staging/api_main.py --ffi -O0 -o staging/api_bin
./staging/api_bin
```

```
FastAPI
routes 96
['/openapi.json', '/api-docs', '/docs/oauth2-redirect', '/redoc', '/v1/cdp/agent', '/json', '/json/list', '/json/new', '/json/new', '/json/close/{target_id}']
```

## Stage 3: GUI app construction (offline, no serving)

```sh
cp examples/g4f_e2e/stage3_gui.py staging/gui_main.py
.venv/bin/python -m pyaot staging/gui_main.py --ffi -O0 -o staging/gui_bin
./staging/gui_bin
```

```
Flask
rules 62
['/', '/<filename>.html', '/<locale>/chat/', '/<locale>/chat/<filename>', '/agent', '/agent/', '/api/https://<path:url>', '/apps/', '/apps/<path:filename>', '/backend-api/v2/chat/<share_id>']
```

## Stage 4: bundled variant

```sh
.venv/bin/python -m pyaot staging/main.py --ffi --bundle \
    --bundle-requirements examples/g4f_e2e/requirements-bundle.txt \
    -O0 -o staging/main_bundle_bin
HOME=$(mktemp -d) ./staging/main_bundle_bin
```

With the explicit requirements file (56 distributions, ~35 MB
archive, ~43 MB binary; markitdown excluded via `!markitdown`,
see the file) the isolated run prints exactly the
stage-1 output (`version 9.2.2`, `providers 67`, ...); first run
~2.8 s including extraction, warm ~0.85 s. Before the exclusion
it was 90 distributions / 159 MB, 8.7 s first, 1.6 s warm. The explicit file names
`g4f[slim]` itself (distribution metadata for `__version__`, plus
flask/uvicorn/websockets/... that provider submodules load
dynamically) and the extra distributions the compiled modules
import statically.

Auto-bundling without the file embeds only the distributions
providing the statically seen foreign imports (57 distributions,
~150 MB archive for stage 1) and also runs isolated, but
`g4f.__version__` then prints `None` (the compiled package's
distribution metadata is not bundled) and dynamically loaded
providers that import unseen packages may be missing. Optional
imports that are not installed
(`try: import PyPDF2 ... except ImportError`) are skipped with a
warning instead of failing the bundle.

## Measurements

g4f 9.2.2, `-O0`, `--no-cache` compile; run median of 3, peak
RSS single run:

| stage | compile | binary | native run | CPython run | peak RSS native / CPython |
|---|---|---|---|---|---|
| 1 providers/models | 42.0 s | 8.2 MB | 1.39 s | 2.10 s | 88 MB / 164 MB |
| 2 API app | 53.4 s | 10.5 MB | 3.73 s | 3.29 s | 203 MB / 183 MB |
| 3 GUI app | 44.6 s | 9.0 MB | 3.63 s | 2.89 s | 188 MB / 169 MB |
| 4 bundled stage 1 | 49.0 s | 42.6 MB | 2.8 s first, 0.85 s warm | — | 74 MB / — |

## Notes

- `-O0` is used above because the generated C is large
  (~13 MB / ~158k lines for stage 1); `-O2` cc time dominates.
- Provider listing loads provider submodules dynamically
  (`importlib.import_module` over the package `__path__`), so the
  g4f source files must still exist at runtime next to the staging
  symlink; the compiled code is native, the dynamically loaded
  provider modules run in the embedded CPython.
- No network/provider calls are made by these entries; app
  construction only. (g4f's live-provider loading may attempt a
  timed-out HTTP request in some configurations, which affects
  wall time, not output.)

## Without markitdown (size/startup)

`requirements-bundle.txt` excludes markitdown (`!markitdown`):
`g4f[slim]` pulls `markitdown[all]`, whose tree was most of the
bundle and much of API startup (`g4f.tools.files` try-imports
it, dragging in pandas/azure). All g4f uses are optional, so
stages 1-3 print identical output; only document conversion is
unavailable. Bundled API: 168.6 MB -> 44.8 MB, warm 3.35 s ->
1.92 s, RSS 193 MB -> 105 MB, first run 15.6 s -> 4.6 s.
Unbundled API with `--exclude-module markitdown
--exclude-module pandas`: warm 3.45 s -> 2.27 s, RSS 203 MB ->
116 MB, binary 9.8 MB stripped.

## Stage 4: CLI entry + one worker

`stage4_cli.py` parses the real g4f API/GUI CLI arguments offline
with `--workers 1` and prints the effective config (no server, no
provider calls):

```
workers 1
port None
bind None
no_gui False
debug False
```

One worker is the measured best serving configuration (providers
are network-bound; extra uvicorn workers are fresh interpreters
multiplying import cost + memory). `serve_api.py` is the serving
launcher pinning `uvicorn.run(..., workers=1)`; it is not run by
the offline smoke tests.

Local binary builds (2026-12-12, `-O0`, unbundled with
`--exclude-module markitdown --exclude-module pandas`, bundled
with `requirements-bundle.txt` isolated fresh HOME with generated
`~/.g4f/cookies` key files; warm = median of 3):

| entry | variant | compile | binary | first | warm | RSS | output |
|---|---|---|---|---|---|---|---|
| api | unbundled | 51.1 s | 9.8 MB | 4.71 s | 2.76 s | 116 MB | = CPython |
| api | bundled | 61.6 s | 44.8 MB | 4.59 s | 2.01 s | 104 MB | = CPython |
| gui | unbundled | 43.9 s | 8.4 MB | 3.00 s | 1.67 s | 99 MB | = CPython |
| gui | bundled | 53.9 s | 43.4 MB | 4.37 s | 2.01 s | 89 MB | = CPython |
| cli | unbundled | 83.0 s | 11.5 MB | 1.94 s | 0.70 s | 72 MB | = CPython |
| cli | bundled | 76.4 s | 46.5 MB | 2.59 s | 0.63 s | 63 MB | = CPython |

Note: bundled api/gui segfault with a bare fresh HOME lacking
`~/.g4f/cookies/{private,public}_key.pem` (CPython creates them);
seed/generated keys fix it — the workflow does this.

## Cross-compilation + CI workflow

`.github/workflows/build.yml` (no matrix strategy): explicit
jobs — Linux x86_64 native + arm64 cross from the same host,
macOS arm64 native, Windows experimental (`continue-on-error`,
POSIX `ucontext`/`python3-config` — expected to fail).

pyaot cross options: `--target TRIPLE --sysroot PATH
[--target-python-config PATH]`, with `--cc clang` (passes
`--target=`) or a cross gcc (`--cc aarch64-linux-gnu-gcc`).
Standalone programs cross-compile with just a cross cc + target
libc sysroot (generated C is portable C11/POSIX). `--ffi`/`--bundle`
cross additionally needs target libpython
(`--target-python-config`, clear error without it) and
target-arch wheels/.so in the bundle; the workflow attempts that
via multiarch apt + `pip download --platform`, continue-on-error.
Locally no aarch64 sysroot/cross-gcc is installed (clang is, but
target libc headers are not), so the arm64 binary itself is
produced/verified (`file` = ARM aarch64) in CI, not here; it
cannot run on the x86_64 host.

| OS/arch | mode | api/gui/cli |
|---|---|---|
| linux x86_64 | native | bundled, smoke-run |
| linux arm64 | cross | standalone verified by `file`; ffi/bundle experimental |
| macos arm64 | native | bundled, smoke-run |
| windows x86_64 | — | experimental, expected fail |

## API startup (integrative, 2026-12-12)

Profile (bundle-faithful: markitdown/pandas absent): import
self-time ~1.0 s over 988 modules — g4f 133 ms, aiohttp 113 ms,
fastapi 112 ms, pydantic 76 ms, soupsieve 57 ms, flask stack
(werkzeug/jinja2/flask) ~70 ms; `create_app()` adds route
registration/pydantic schema generation (~0.34 s) and a
synchronous 4096-bit RSA session-key generation in
`register_authorization()` (0.27 s typical, >3 s outliers,
~0.9 s CPU on the quota test box). Provider submodules already
load lazily on first use. The GUI/flask stack cannot be deferred
from the entry: `g4f.api` imports `g4f.gui`/`a2wsgi` at top
level even with `--no-gui` (needs an upstream lazy import).

Implemented:

- `--prewarm-file prewarm_rsa.py` + `main_cli.py`/`serve_api.py`:
  RSA key generated in a background thread from interpreter
  start, installed via callback whenever ready; main thread
  never waits, late install is a no-op (g4f generates inline as
  before). `--version`/`--help`/non-serving modes skip it.
  Honest measurement on the 1.5-core quota box (interleaved,
  15 rounds, ready = GET /v1 200): prewarm median 2.25 s vs
  2.06 s with `PYAOT_NO_PREWARM=1` vs 1.86 s previous full
  build — keygen thread contention costs more than it saves
  under a tight CPU quota; it is expected to win where idle
  cores exist, and can be disabled at runtime. Parallel
  package pre-imports were tried and rejected: concurrent
  flask/werkzeug imports hit circular-import partial-init
  failures.
- Parallel first-run bundle extraction (worker pool, default
  up to 4, `PYAOT_EXTRACT_JOBS=1` serial): fresh-cache
  `--version` median 2.08 s vs 2.49 s serial (-0.41 s).
- API bundle can drop the tray stack:
  `--bundle-exclude pystray --bundle-exclude python-xlib`
  (only `g4f/tray.py`, lazily imported; ~2 MB extracted).
  Everything else bundled is used dynamically by providers/API
  (primp, ddgs, lxml, websockets, multipart, pillow, ...).
- `serve_api.py` pins uvicorn `loop="asyncio" http="h11"
  ws="websockets"` instead of auto-probing for unbundled
  uvloop/httptools/wsproto.

Final CLI binary (x86_64, -O3/LTO portable, static, prewarm,
tray excluded): 72 MB, RSS 111 MB, `--version` median 0.58 s,
serving `GET /v1` 200 every round.
