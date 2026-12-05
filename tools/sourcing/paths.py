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
# The same, for the whole library: COHDL_LIB_TREE names a git tree of lib/ (the
# library as a commit shipped it). An archived preview board pins the tree its
# manifest was generated from (tools/frame_boards/<board>/lib_pin.json), so its
# generator and its build read the versions the manifest names, resolved from
# git history, never today's lib/ (see tools/frame_boards/pinned_lib.py).
LIB_TREE_ENV = "COHDL_LIB_TREE"
_extracted: dict[str, Path] = {}


def lib_tree() -> str | None:
    """The pinned git tree of lib/, or None for the working tree's lib/."""
    return os.environ.get(LIB_TREE_ENV) or None


# An extracted tree is ~216 MB. It is unpacked under TMPDIR once per process tree: the
# first process to need it records "<tree>:<dir>" here and its children reuse that
# directory instead of unpacking their own copy. A process keeps at most one tree on
# disk (unpacking another removes the one it owns) and removes it at exit, so a full
# suite run holds one tree at a time, not one per test or per subprocess.
LIB_DIR_ENV = "COHDL_LIB_TREE_DIR"
_owned: dict[str, Path] = {}


def lib_root(root: Path) -> Path:
    """The directory that holds lib/: the repository, or the pinned tree extracted as <dir>/lib
    (a sibling bin/ is left for a compiler that finds lib/ beside itself; see pinned_compiler)."""
    tree = lib_tree()
    if tree is None:
        return root
    inherited = os.environ.get(LIB_DIR_ENV, "")
    if inherited.startswith(tree + ":") and (Path(inherited[len(tree) + 1:]) / "lib").is_dir():
        return Path(inherited[len(tree) + 1:])
    if tree not in _owned:
        for other in list(_owned):
            shutil.rmtree(_owned.pop(other), ignore_errors=True)
        target = Path(tempfile.mkdtemp(prefix="cohdl-lib-"))
        atexit.register(shutil.rmtree, target, True)
        data = subprocess.run(["git", "-C", str(root), "archive", "--format=tar", tree],
                              capture_output=True, check=True).stdout
        with tarfile.open(fileobj=io.BytesIO(data)) as tar:
            tar.extractall(target / "lib", filter="data")
        _owned[tree] = target
    os.environ[LIB_DIR_ENV] = "%s:%s" % (tree, _owned[tree])
    return _owned[tree]


def pinned_compiler(root: Path, cohdl: Path) -> Path:
    """COHDL itself when nothing is pinned; else that binary placed in the pinned tree's bin/, where it
    resolves the pinned lib/ (the compiler finds its library root beside its own executable). Hard-linked
    when the filesystems allow, copied otherwise."""
    if lib_tree() is None:
        return Path(cohdl)
    dest = lib_root(root) / "bin" / "cohdl"
    if not dest.exists():
        dest.parent.mkdir(exist_ok=True)
        try:
            os.link(cohdl, dest)
        except OSError:
            shutil.copy2(cohdl, dest)
    return dest


def passive_tree() -> str | None:
    """The pinned git tree of the passive package, or None for lib/passive."""
    return os.environ.get(PASSIVE_TREE_ENV) or None


def passive_dir(root: Path) -> Path:
    """lib/passive, or the pinned tree extracted once per process."""
    tree = passive_tree()
    if tree is None:
        return lib_root(root) / "lib/passive"
    if tree not in _extracted:
        target = Path(tempfile.mkdtemp(prefix="cohdl-passive-"))
        atexit.register(shutil.rmtree, target, True)
        data = subprocess.run(["git", "-C", str(root), "archive", "--format=tar", tree],
                              capture_output=True, check=True).stdout
        with tarfile.open(fileobj=io.BytesIO(data)) as tar:
            tar.extractall(target, filter="data")
        _extracted[tree] = target
    return _extracted[tree]


def package_dir(root: Path, directory: str) -> Path:
    """lib/<directory> as the pins resolve it: passive through passive_dir, every other package from lib_root."""
    return passive_dir(root) if directory == "passive" else lib_root(root) / "lib" / directory


def library_file(root: Path, relative: str | Path) -> Path:
    """A repository path, with lib/passive/... resolved through `passive_dir`."""
    parts = Path(relative).parts
    if parts[:2] == ("lib", "passive"):
        return passive_dir(root).joinpath(*parts[2:])
    if parts[:1] == ("lib",):
        return lib_root(root) / relative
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
