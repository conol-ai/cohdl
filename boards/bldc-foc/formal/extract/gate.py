#!/usr/bin/env python3
"""Use the same forbidden-token and exact audit gates as the Rev B project."""
from pathlib import Path
import runpy


if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).resolve().parents[4] / "formal/extract/gate.py"), run_name="__main__")
