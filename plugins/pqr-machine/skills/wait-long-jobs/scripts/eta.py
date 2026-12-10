#!/usr/bin/env python3
"""eta.py <path> <total-bytes> [--seconds 10]: the rate of a growing file or folder and the time left.

Measures the bytes under <path> twice, --seconds apart, and prints one line.
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path


def size(path: Path) -> int:
    """Bytes under a file or folder (a folder holds the partial files of a pull too)."""
    if path.is_file():
        return path.stat().st_size
    total = 0
    for f in path.rglob("*"):
        try:
            if f.is_file():
                total += f.stat().st_size
        except OSError:
            pass
    return total


def line(first: int, second: int, seconds: float, total: int) -> str:
    left = max(total - second, 0)
    if left == 0:
        return f"done: {second} of {total} bytes"
    rate = (second - first) / seconds
    if rate <= 0:
        return f"no growth in {seconds:.0f} s: {left} bytes left; the job is not running, say why"
    return f"rate {rate / 1e6:.1f} MB/s; left {left / 1e9:.2f} GB; eta {left / rate:.0f} s"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("path", type=Path)
    ap.add_argument("total", type=int, help="the size when finished, in bytes")
    ap.add_argument("--seconds", type=float, default=10.0, help="the pause between the two measures (at least 10)")
    a = ap.parse_args()
    seconds = max(a.seconds, 10.0)
    first = size(a.path)
    time.sleep(seconds)
    print(line(first, size(a.path), seconds, a.total))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
