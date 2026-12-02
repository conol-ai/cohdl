"""Paths as committed provenance records them."""

from __future__ import annotations

import atexit
import io
import os
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path

# A tool that reads the passive package reads lib/passive, unless
# COHDL_PASSIVE_TREE names a git tree of it: then it reads that tree. Tests
# whose subject is evidence measured on an earlier release (the W3 groups and
# records, the preview boards of passive 0.2.12) pin it this way, so the
# evidence keeps meaning what it meant; nothing in the shipped tool depends on it.
PASSIVE_TREE_ENV = "COHDL_PASSIVE_TREE"
_extracted: dict[str, Path] = {}


def passive_tree() -> str | None:
    """The pinned git tree of the passive package, or None for lib/passive."""
    return os.environ.get(PASSIVE_TREE_ENV) or None


def passive_dir(root: Path) -> Path:
    """lib/passive, or the pinned tree extracted once per process."""
    tree = passive_tree()
    if tree is None:
        return root / "lib/passive"
    if tree not in _extracted:
        target = Path(tempfile.mkdtemp(prefix="cohdl-passive-"))
        atexit.register(shutil.rmtree, target, True)
        data = subprocess.run(["git", "-C", str(root), "archive", "--format=tar", tree],
                              capture_output=True, check=True).stdout
        with tarfile.open(fileobj=io.BytesIO(data)) as tar:
            tar.extractall(target, filter="data")
        _extracted[tree] = target
    return _extracted[tree]


def library_file(root: Path, relative: str | Path) -> Path:
    """A repository path, with lib/passive/... resolved through `passive_dir`."""
    parts = Path(relative).parts
    if parts[:2] == ("lib", "passive"):
        return passive_dir(root).joinpath(*parts[2:])
    return root / relative


def repo_relative(path: Path, root: Path) -> str:
    """Return ``path`` relative to the repository, as POSIX text.

    Provenance is committed and diffed between checkouts, so it must never
    carry an absolute path (and with it a maintainer's account name).  A file
    outside the repository is recorded by name only; its hash identifies it.
    """
    try:
        return Path(path).resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return "<outside repository>/" + Path(path).name
