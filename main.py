#!/usr/bin/env python3
"""Last words of a phone battery at 1%.

The program writes exactly one line of text to ``/output/entry.txt``: the
final thing a dying phone battery says to its owner before the screen goes
black. The gate allows 1 to 200 UTF-8 characters, so the line is checked
against those bounds before anything is written.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

GATE_MIN_CHARS = 1
GATE_MAX_CHARS = 200

BATTERY_FAREWELL = (
    "I'm at 1% and the charger is right there on the nightstand. "
    "Enjoy waking up late \u2014 you did this."
)


def check_gate(line: str) -> str:
    """Return the line unchanged, or raise if it fails the entry gate."""
    if not GATE_MIN_CHARS <= len(line) <= GATE_MAX_CHARS:
        raise ValueError(
            f"line is {len(line)} characters, gate allows "
            f"{GATE_MIN_CHARS}..{GATE_MAX_CHARS}"
        )
    if not line.strip():
        raise ValueError("line is only whitespace, gate refuses it")
    if "\n" in line:
        raise ValueError("line must be a single line, no newline inside it")
    return line


def resolve_out_dir() -> Path:
    """Where entry.txt goes: /output, unless overridden for local runs."""
    return Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))


def write_entry(line: str, out_dir: Path) -> Path:
    """Write the line as the whole file, with no trailing newline.

    The file is read back and compared, so a short write or an encoding
    slip fails loudly here instead of reaching the gate.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.txt"
    target.write_text(line, encoding="utf-8")
    if target.read_text(encoding="utf-8") != line:
        raise ValueError(f"read-back mismatch on {target}")
    return target


def main(argv: list[str]) -> int:
    if len(argv) > 1:
        print(f"usage: {argv[0]} (takes no arguments)", file=sys.stderr)
        return 2
    line = check_gate(BATTERY_FAREWELL)
    target = write_entry(line, resolve_out_dir())
    print(f"wrote {target} ({len(line)} characters)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
