"""Build progress on stderr.

On a terminal: a live status line (spinner + elapsed time) for phases
of unknown length, and a bar for counted work (``cc [####----] 7/16
TUs``).  Not a terminal (CI, build logs): one plain line when a phase
ends and per finished unit, no carriage returns.

PYAOT_PROGRESS=0 disables it; PYAOT_PROGRESS=1 forces the line mode
even when stderr is not a terminal (=tty forces the live mode).
"""
from __future__ import annotations

import os
import sys
import threading
import time

_SPIN = "|/-\\"


def _fmt(seconds: float) -> str:
    seconds = int(seconds)
    if seconds < 60:
        return f"{seconds}s"
    minutes, seconds = divmod(seconds, 60)
    if minutes < 60:
        return f"{minutes}m{seconds:02d}s"
    hours, minutes = divmod(minutes, 60)
    return f"{hours}h{minutes:02d}m"


def _mode() -> str:
    env = os.environ.get("PYAOT_PROGRESS", "").strip().lower()
    if env in ("0", "off", "no", "false"):
        return "off"
    if env == "tty":
        return "tty"
    try:
        is_tty = sys.stderr.isatty()
    except (AttributeError, ValueError):
        is_tty = False
    return "tty" if is_tty else "lines"


class Progress:
    """Phase tracker; thread-safe ``advance`` for parallel work."""

    def __init__(self) -> None:
        self.mode = _mode()
        self.start = time.monotonic()
        self._lock = threading.Lock()
        self._phase: str | None = None
        self._phase_start = self.start
        self._total = 0
        self._done = 0
        self._unit = ""
        self._stop = threading.Event()
        self._ticker: threading.Thread | None = None

    # -- output -------------------------------------------------------
    def _write(self, text: str) -> None:
        try:
            sys.stderr.write(text)
            sys.stderr.flush()
        except (OSError, ValueError):
            pass

    def _line(self) -> str:
        now = time.monotonic()
        elapsed = _fmt(now - self._phase_start)
        total = _fmt(now - self.start)
        if self._total:
            width = 24
            filled = width * self._done // self._total
            bar = "#" * filled + "-" * (width - filled)
            return (f"[pyaot] {self._phase:<8} [{bar}] {self._done}/{self._total} "
                    f"{self._unit}  {elapsed} (total {total})")
        spin = _SPIN[int(now * 4) % len(_SPIN)]
        return f"[pyaot] {self._phase:<8} {spin} {elapsed} (total {total})"

    def _redraw(self) -> None:
        if self.mode == "tty" and self._phase:
            self._write("\r\033[K" + self._line())

    def _tick(self) -> None:
        while not self._stop.wait(0.25):
            with self._lock:
                self._redraw()

    # -- API ----------------------------------------------------------
    def phase(self, name: str, total: int = 0, unit: str = "") -> None:
        """End the current phase (if any) and start ``name``."""
        if self.mode == "off":
            return
        with self._lock:
            self._end_locked()
            self._phase = name
            self._phase_start = time.monotonic()
            self._total, self._done, self._unit = total, 0, unit
            if self.mode == "tty":
                self._redraw()
                if self._ticker is None:
                    self._ticker = threading.Thread(target=self._tick, daemon=True)
                    self._ticker.start()

    def advance(self, n: int = 1) -> None:
        if self.mode == "off":
            return
        with self._lock:
            self._done = min(self._total or self._done + n, self._done + n)
            if self.mode == "tty":
                self._redraw()
            else:
                self._write(
                    f"[pyaot] {self._phase} {self._done}/{self._total} {self._unit} "
                    f"({_fmt(time.monotonic() - self._phase_start)})\n")

    def _end_locked(self) -> None:
        if not self._phase:
            return
        took = _fmt(time.monotonic() - self._phase_start)
        if self.mode == "tty":
            self._write("\r\033[K")
        self._write(f"[pyaot] {self._phase} done in {took}\n")
        self._phase = None

    def finish(self) -> None:
        if self.mode == "off":
            return
        self._stop.set()
        with self._lock:
            self._end_locked()
            self._write(f"[pyaot] total {_fmt(time.monotonic() - self.start)}\n")


_current: Progress | None = None


def get() -> Progress:
    """The progress of the running compile (a no-op one if none)."""
    global _current
    if _current is None:
        _current = Progress()
        _current.mode = "off"
    return _current


def begin() -> Progress:
    global _current
    _current = Progress()
    return _current
