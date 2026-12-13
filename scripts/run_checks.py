#!/usr/bin/env python3
"""Run every weed check in scripts/checks. An empty directory passes."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

CHECKS = Path(__file__).resolve().parent / "checks"


def main() -> int:
    if not CHECKS.is_dir():
        print("no scripts/checks directory")
        return 0
    scripts = sorted(path for path in CHECKS.glob("*.py") if not path.name.startswith("_"))
    if not scripts:
        print("no weed checks")
        return 0
    failed = False
    for script in scripts:
        print(f"== {script.name} ==")
        result = subprocess.run([sys.executable, str(script)])
        if result.returncode != 0:
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
