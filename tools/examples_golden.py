"""Check the tracked default example outputs against isolated, offline builds."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def projects(root):
    """Discover projects from Git even when an entire out/ has been deleted."""
    listing = subprocess.check_output(["git", "ls-files", "-z", "--", "examples/"], cwd=root)
    groups = {}
    for name in listing.split(b"\0"):
        path = Path(os.fsdecode(name))
        if len(path.parts) >= 3:
            project = Path(*path.parts[:2])
            groups.setdefault(project, set()).add(path.relative_to(project))
    return {project: files for project, files in groups.items()
            if Path("cohdl.toml") in files or any(f.parts[0] == "out" for f in files)}


def differences(source, built, tracked):
    expected = {p for p in tracked if p.parts[0] == "out"}
    actual = {p.relative_to(built) for p in (built / "out").rglob("*") if p.is_file()}
    required = {Path("cohdl.lock"), Path("design.lock"), Path("out/.cohdl-manifest")}
    for path in sorted(expected | actual | required):
        if path not in tracked or not (source / path).is_file():
            yield f"missing from tracked files: {path}"
        elif not (built / path).is_file():
            yield f"no longer generated: {path}"
        elif (source / path).read_bytes() != (built / path).read_bytes():
            yield f"content differs: {path}"


def check(root, project, files, label):
    source = root / project
    prefix = f"[{label}] {project.name}"
    if Path("cohdl.toml") not in files:
        print(f"{prefix} missing tracked cohdl.toml", file=sys.stderr)
        return False

    with tempfile.TemporaryDirectory(prefix="cohdl-golden-") as tmp:
        # Resolve /var and /tmp symlinks on macOS before asking cohdl to write.
        work = Path(tmp).resolve()
        built = work / project
        for path in sorted(files):
            if path.parts[0] != "out":
                (built / path).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source / path, built / path)

        # The development binary locates lib/ above target/debug. Keep the
        # user's registry cache, std override and untracked deps/ out of reach.
        env = dict(os.environ, COHDL_HOME=str(work / "home"), COHDL_REGISTRY="http://127.0.0.1:9")
        env.pop("COHDL_STD", None)
        for command in ("check", "build"):
            result = subprocess.run([root / "target/debug/cohdl", command, built],
                                    cwd=root, env=env, text=True, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT)
            if result.returncode:
                print(f"{prefix} {command} exit {result.returncode}\n{result.stdout}", file=sys.stderr)
                return False

        errors = list(differences(source, built, files))
        if errors:
            print(f"{prefix} diff:\n  " + "\n  ".join(errors), file=sys.stderr)
            return False
        print(f"{prefix} check exit 0 build exit 0; diff: NONE", flush=True)
        return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("worktree", type=Path, nargs="?", default=Path.cwd())
    parser.add_argument("label", nargs="?", default="golden")
    args = parser.parse_args()
    root = args.worktree.resolve()
    if not (root / "target/debug/cohdl").is_file():
        parser.error("missing target/debug/cohdl in the worktree; run cargo build first")
    try:
        examples = projects(root)
        if not examples:
            parser.error("no tracked example projects found")
        ok = True
        for project, files in sorted(examples.items()):
            if not check(root, project, files, args.label):
                ok = False
        if not ok:
            print("Rebuild the affected examples with target/debug/cohdl build examples/<name> "
                  "and review the diff. Stage any new default outputs before rechecking.", file=sys.stderr)
        return 0 if ok else 1
    except (OSError, subprocess.CalledProcessError) as error:
        print(f"cannot check example outputs: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
