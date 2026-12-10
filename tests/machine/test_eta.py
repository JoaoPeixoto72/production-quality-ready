#!/usr/bin/env python3
"""wait-long-jobs: the helper reads a growing file and says when it ends."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ETA = ROOT / "plugins/pqr-machine/skills/wait-long-jobs/scripts/eta.py"


def run(path: Path, total: int) -> str:
    r = subprocess.run([sys.executable, str(ETA), str(path), str(total)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


class Eta(unittest.TestCase):
    def test_a_file_that_does_not_grow_is_named_as_not_running(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "a.bin"
            f.write_bytes(b"x" * 100)
            out = run(f, 1000)
        self.assertIn("not running", out)

    def test_a_finished_file_is_done(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "a.bin"
            f.write_bytes(b"x" * 100)
            self.assertTrue(run(f, 100).startswith("done"))

    def test_a_growing_folder_gives_a_rate_and_an_eta(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "part"
            f.write_bytes(b"")

            def grow():
                for _ in range(12):
                    with f.open("ab") as h:
                        h.write(b"x" * 100_000)
                    time.sleep(1)

            t = threading.Thread(target=grow)
            t.start()
            out = run(Path(d), 5_000_000)
            t.join()
        self.assertRegex(out, r"^rate [\d.]+ MB/s; left [\d.]+ GB; eta \d+ s$")


if __name__ == "__main__":
    unittest.main()
