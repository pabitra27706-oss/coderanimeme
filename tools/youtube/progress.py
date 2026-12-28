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
from typing import Dict, TextIO, Tuple


def format_bytes(n: float) -> str:
    value = float(n)
    for unit in ("B", "KB", "MB", "GB"):
        if value < 1024 or unit == "GB":
            text = f"{value:.0f}" if value == int(value) and unit == "B" else f"{value:.1f}"
            return f"{text} {unit}"
        value /= 1024
    return f"{value:.1f} GB"  # pragma: no cover


SPINNER_FRAMES = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"


def _format_eta(seconds: float) -> str:
    total = int(round(seconds))
    if total < 60:
        return f"{total}s"
    if total < 3600:
        return f"{total // 60}m {total % 60:02d}s"
    return f"{total // 3600}h {(total % 3600) // 60}m"


class ProgressUI:
    """Stage lines + throttled progress bars on a text stream (stderr)."""

    def __init__(
        self,
        *,
        enabled: bool = True,
        stream: TextIO | None = None,
        force: bool = False,
        min_interval: float = 0.15,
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
        self._transfers: Dict[str, Tuple[float, float]] = {}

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
        self._newline_if_needed()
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
        now = self._clock()
        start = self._transfers.get(label)
        if start is None:
            start = (now, 0.0)
            self._transfers[label] = start
        text = f"{format_bytes(done)}/{format_bytes(total)}"
        elapsed = now - start[0]
        if elapsed >= 0.2 and done > start[1] and done < total:
            speed = (done - start[1]) / elapsed
            if speed > 0:
                eta = (total - done) / speed
                text += f" · {format_bytes(speed)}/s · ~{_format_eta(eta)} left"
        if suffix:
            text = f"{text} · {suffix}"
        if done >= total:
            self._transfers.pop(label, None)
        self.bar(label, done, total, suffix=text, force=done >= total)

    def wait(self, seconds: float, label: str, sleeper=time.sleep) -> None:
        """Sleep in slices while redrawing a spinner countdown line.

        Keeps long waits (processing polls, retry backoff) visibly alive.
        When disabled, delegates entirely to ``sleeper``. Duration is
        accounted by slice sizes, so fake sleepers stay deterministic.
        """
        if seconds <= 0:
            sleeper(seconds)
            return
        if not self.enabled:
            sleeper(seconds)
            return
        self._newline_if_needed()
        remaining = float(seconds)
        frame = 0
        while remaining > 0:
            step = min(0.2, remaining)
            sleeper(step)
            remaining -= step
            spin = SPINNER_FRAMES[frame % len(SPINNER_FRAMES)]
            frame += 1
            self.stream.write(f"\r{label} {spin} {remaining:.0f}s")
            self.stream.flush()
            self._last_key = label
        self.stream.write("\r" + " " * (len(label) + 24) + "\r")
        self.stream.flush()
        self._last_key = ""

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
