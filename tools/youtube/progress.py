"""Tiny terminal progress UI for the YouTube pipeline (stderr only).

Everything renders to stderr so stdout stays clean JSON for the pipeline
result. Auto-disabled when stderr is not a TTY (tests, pipes, CI logs)
unless ``force=True`` — see ``ProgressUI.from_options``.
"""
from __future__ import annotations

import os
import shutil
import sys
import time
from typing import TextIO


def format_bytes(n: float) -> str:
    value = float(n)
    for unit in ("B", "KB", "MB", "GB"):
        if value < 1024 or unit == "GB":
            text = f"{value:.0f}" if value == int(value) and unit == "B" else f"{value:.1f}"
            return f"{text} {unit}"
        value /= 1024
    return f"{value:.1f} GB"  # pragma: no cover


class ProgressUI:
    """Stage lines + throttled progress bars on a text stream (stderr)."""

    def __init__(
        self,
        *,
        enabled: bool = True,
        stream: TextIO | None = None,
        force: bool = False,
        min_interval: float = 0.25,
        clock=time.monotonic,
    ) -> None:
        self.stream: TextIO = stream if stream is not None else sys.stderr
        if force:
            self.enabled = enabled
        else:
            is_tty = False
            try:
                is_tty = bool(self.stream.isatty())
            except Exception:
                is_tty = False
            self.enabled = bool(
                enabled and is_tty and os.environ.get("TERM", "") != "dumb"
            )
        self.min_interval = min_interval
        self._clock = clock
        self._last_render = 0.0
        self._last_key = ""

    # -- stage lines -------------------------------------------------------
    def stage(self, label: str) -> None:
        if not self.enabled:
            return
        self._newline_if_needed()
        self.stream.write(f"▶ {label}\n")
        self.stream.flush()
        self._last_key = ""

    def done(self, label: str) -> None:
        if not self.enabled:
            return
        self.stream.write(f"✓ {label}\n")
        self.stream.flush()
        self._last_key = ""

    def fail(self, label: str, message: str) -> None:
        if not self.enabled:
            return
        self._newline_if_needed()
        self.stream.write(f"✗ {label}: {message}\n")
        self.stream.flush()
        self._last_key = ""

    def info(self, label: str) -> None:
        if not self.enabled:
            return
        self._newline_if_needed()
        self.stream.write(f"  {label}\n")
        self.stream.flush()

    # -- bars --------------------------------------------------------------
    def bar(
        self,
        label: str,
        done: float,
        total: float,
        *,
        suffix: str = "",
        force: bool = False,
    ) -> None:
        if not self.enabled or total <= 0:
            return
        now = self._clock()
        key = label
        complete = done >= total
        if not force and not complete and key == self._last_key:
            if now - self._last_render < self.min_interval:
                return
        pct = max(0.0, min(100.0, done / total * 100.0))
        width = self._bar_width(label)
        filled = int(round(pct / 100.0 * width))
        bar = "█" * filled + "░" * (width - filled)
        extra = f" {suffix}" if suffix else ""
        line = f"\r{label} [{bar}] {pct:5.1f}%{extra}"
        self.stream.write(line)
        self.stream.flush()
        self._last_render = now
        self._last_key = key
        if complete:
            self.stream.write("\n")
            self.stream.flush()
            self._last_key = ""

    def finish_bar(self, label: str) -> None:
        if not self.enabled:
            return
        self.bar(label, 1, 1, force=True)

    def bytes_bar(self, label: str, done: float, total: float, suffix: str = "") -> None:
        text = f"{format_bytes(done)}/{format_bytes(total)}"
        if suffix:
            text = f"{text} · {suffix}"
        self.bar(label, done, total, suffix=text, force=done >= total)

    # -- helpers ------------------------------------------------------------
    def _bar_width(self, label: str) -> int:
        try:
            columns = shutil.get_terminal_size().columns
        except Exception:
            columns = 80
        # label + " [" + bar + "] 100.0%" + slack
        room = columns - len(label) - 16
        return max(8, min(36, room))

    def _newline_if_needed(self) -> None:
        if self._last_key:
            self.stream.write("\n")
            self._last_key = ""
