"""Carry supplier-frame evidence across package versions whose land geometry is unchanged.

Usage: python3 -I tools/frame_carry.py [--update | --check] [--cohdl target/debug/cohdl]

Frame evidence (tools/sourcing_data/jlc_frames.json) is measured against one
package version. A later version inherits it for a land only when the land's
canonical geometry is byte-equal to the measured version's: the placed pads
(number, pad, position, rotation), the resolved pad definitions, the courtyard,
the reverse-mount window,
the keepouts and the mount holes, as the real compiler reports them
(`cohdl docs`). Source text never enters the comparison, so a reformat, a
comment or a `model` clause cannot change it, and a pad moved by 0.01 mm
cannot hide.

Each hop is a row in tools/sourcing_data/frame_carry.json:
  {"package", "footprint", "from_version", "to_version", "geometry_sha256"}
The chain from the measured version to the shipped one is the sequence of
hops; tools/sourcing/bindings.py follows it and never decides equality itself.

--update adds the hop from each land's last carried (or measured) version to
the package's current version when, and only when, the geometry is equal.
--check recomputes every recorded hop's geometry at both ends and fails on any
difference. An older version's package comes from the git commit that last
shipped it (its whole lib/ tree, so its pinned dependencies resolve).
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FRAMES = ROOT / "tools/sourcing_data/jlc_frames.json"
CARRY = ROOT / "tools/sourcing_data/frame_carry.json"
GEOMETRY_KEYS = ("placeholder", "pads", "courtyard", "window", "keepouts", "mount_holes")


class Unprovable(Exception):
    """The land's geometry is not fully visible in `cohdl docs`, so equality cannot be proved."""


def canonical_geometry(doc, footprint):
    """The land's frame-relevant geometry as canonical JSON bytes, or None if absent."""
    items = {i["fq"]: i for i in doc["items"] + [f for f in doc.get("foreign", []) if isinstance(f, dict)]}
    fp = next((i for i in doc["items"] if i.get("kind") == "footprint" and i["name"] == footprint), None)
    if fp is None:
        return None
    body = fp["footprint"]
    geometry = {k: body.get(k) for k in GEOMETRY_KEYS}
    # Keep historical proofs byte-stable for footprints without fit requirements.
    if "board_fit" in body:
        geometry["board_fit"] = body["board_fit"]
    if "plated_elbows" in body:
        geometry["plated_elbows"] = sorted(body["plated_elbows"])
    missing = sorted({p["pad"] for p in body.get("pads", []) if p["pad"] not in items})
    if missing:
        raise Unprovable("pad definition%s %s not in the docs" % ("s" if len(missing) > 1 else "", ", ".join(missing)))
    geometry["pad_definitions"] = {p["pad"]: items[p["pad"]]["pad"] for p in body.get("pads", [])}
    # A polygon pad is proved by its vertices; docs that lack them (a compiler before
    # vertices were reported) cannot tell two polygons apart, so the land is unprovable.
    polygons = sorted(k for k, v in geometry["pad_definitions"].items() if v.get("shape") == "polygon" and not v.get("vertices"))
    if polygons:
        raise Unprovable("polygon pad %s: these docs do not report its vertices" % ", ".join(polygons))
    return json.dumps(geometry, sort_keys=True, separators=(",", ":")).encode()


def geometry_sha(doc, footprint):
    g = canonical_geometry(doc, footprint)
    return None if g is None else hashlib.sha256(g).hexdigest()


def package_dirs():
    """{manifest name: path below lib/} for the current tree."""
    out = {}
    for m in sorted((ROOT / "lib").rglob("cohdl.toml")):
        if (m.parent / "src").is_dir():
            name = re.search(r'^name\s*=\s*"([^"]+)"', m.read_text(encoding="utf-8"), re.M).group(1)
            out[name] = m.parent.relative_to(ROOT / "lib").as_posix()
    return out


def version_of(text):
    return re.search(r'^version\s*=\s*"([^"]+)"', text, re.M).group(1)


class Docs:
    """`cohdl docs` for a package at a version: the working tree, or the commit that shipped it."""

    def __init__(self, cohdl):
        self.cohdl = cohdl
        self.cache = {}
        self.tmp = tempfile.TemporaryDirectory()

    def _run(self, package_dir, cohdl=None):
        out = Path(self.tmp.name) / ("d%d.json" % len(self.cache))
        subprocess.run([cohdl or self.cohdl, "docs", str(package_dir), "--out", str(out)], check=True, capture_output=True)
        return json.loads(out.read_text())

    def get(self, rel, version):
        key = (rel, version)
        if key in self.cache:
            return self.cache[key]
        manifest = ROOT / "lib" / rel / "cohdl.toml"
        if version_of(manifest.read_text(encoding="utf-8")) == version:
            self.cache[key] = self._run(ROOT / "lib" / rel)
            return self.cache[key]
        commits = subprocess.run(["git", "-C", str(ROOT), "log", "--format=%H", "--", "lib/%s/cohdl.toml" % rel],
                                 check=True, capture_output=True, text=True).stdout.split()
        for i, found in enumerate(commits):
            shown = subprocess.run(["git", "-C", str(ROOT), "show", "%s:lib/%s/cohdl.toml" % (found, rel)],
                                   capture_output=True, text=True)
            if shown.returncode == 0 and version_of(shown.stdout) == version:
                # The version's LAST shipped state: the package may have changed after its
                # manifest last did (a land edited without a bump), so take the state just
                # before the manifest next moved, or HEAD when it has not moved since.
                commit = "%s^" % commits[i - 1] if i > 0 else "HEAD"
                # An archived lib/ is a few hundred MB, so it is unpacked on the home disk
                # (not tmpfs) and removed as soon as its docs are read.
                scratch = Path.home() / ".cache" / "cohdl-frame-carry"
                scratch.mkdir(parents=True, exist_ok=True)
                with tempfile.TemporaryDirectory(dir=scratch) as td:
                    tree = Path(td)
                    blob = subprocess.run(["git", "-C", str(ROOT), "archive", commit, "lib"],
                                          check=True, capture_output=True).stdout
                    with tarfile.open(fileobj=BytesIO(blob)) as tar:
                        tar.extractall(tree, filter="data")
                    # The compiler finds its library root beside its own executable, so a copy
                    # placed in the archived tree resolves that commit's pinned dependencies.
                    (tree / "bin").mkdir()
                    shutil.copy2(self.cohdl, tree / "bin" / "cohdl")
                    self.cache[key] = self._run(tree / "lib" / rel, str(tree / "bin" / "cohdl"))
                return self.cache[key]
        raise SystemExit("no commit ships lib/%s at %s" % (rel, version))


def load_carry():
    if not CARRY.is_file():
        return []
    data = json.loads(CARRY.read_text(encoding="utf-8"))
    return data["rows"]


def write_carry(rows):
    rows = sorted(rows, key=lambda r: (r["package"], r["footprint"], r["from_version"], r["to_version"]))
    CARRY.write_text(json.dumps({
        "schema_version": 1,
        "_rule": "A hop carries a land's supplier-frame evidence from from_version to to_version only when the "
                 "land's canonical geometry (placed pads and their definitions, courtyard, window, keepouts, mount holes, "
                 "as `cohdl docs` reports them) is byte-equal at both; geometry_sha256 is that geometry's hash. "
                 "tools/frame_carry.py --check re-proves every hop.",
        "rows": rows}, indent=1) + "\n", encoding="utf-8")


def last_version(rows, package, footprint, measured):
    """The version a land's chain currently reaches, from its measured version."""
    version, seen = measured, set()
    while True:
        nxt = [r["to_version"] for r in rows if (r["package"], r["footprint"], r["from_version"]) == (package, footprint, version)]
        if not nxt or version in seen:
            return version
        seen.add(version)
        version = nxt[0]


def extend(rows, measured, current, sha_at):
    """Add the hop from each land's chain end to its package's current version, when proved.

    MEASURED is a set of (package, footprint, version) the frames table records,
    CURRENT maps package -> shipped version, and SHA_AT(package, version,
    footprint) returns the land's canonical geometry hash (None when the land is
    absent). A hop is added only when both hashes exist and are equal. Returns
    (rows, added, breaks), breaks being human-readable lines.
    """
    rows = list(rows)
    added, breaks = 0, []
    for package, footprint, version in sorted(measured):
        if package not in current:
            continue
        to = current[package]
        start = last_version(rows, package, footprint, version)
        if start == to:
            continue
        try:
            a = sha_at(package, start, footprint)
            b = sha_at(package, to, footprint)
        except Unprovable as e:
            breaks.append("chain breaks: %s %s %s -> %s: cannot be proved: %s" % (package, footprint, start, to, e))
            continue
        if a is None or b is None or a != b:
            why = ("the land no longer exists at %s" % to if b is None
                   else "the land does not exist at %s" % start if a is None
                   else "the land's geometry changed; it needs re-measuring")
            breaks.append("chain breaks: %s %s %s -> %s: %s" % (package, footprint, start, to, why))
            continue
        rows.append({"package": package, "footprint": footprint, "from_version": start, "to_version": to,
                     "geometry_sha256": a})
        added += 1
    return rows, added, breaks


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--update", action="store_true")
    mode.add_argument("--check", action="store_true")
    ap.add_argument("--cohdl", default=str(ROOT / "target/debug/cohdl"))
    args = ap.parse_args()
    dirs = package_dirs()
    docs = Docs(args.cohdl)
    rows = load_carry()

    def sha_at(package, version, footprint):
        return geometry_sha(docs.get(dirs[package], version), footprint)

    if args.check:
        bad = 0
        for r in rows:
            try:
                a = r["package"] in dirs and sha_at(r["package"], r["from_version"], r["footprint"])
                b = r["package"] in dirs and sha_at(r["package"], r["to_version"], r["footprint"])
            except Unprovable as e:
                a = b = "unprovable (%s)" % e
            if not (a == b == r["geometry_sha256"]):
                bad += 1
                print("broken hop %s %s %s -> %s: %s / %s / recorded %s" % (
                    r["package"], r["footprint"], r["from_version"], r["to_version"], a, b, r["geometry_sha256"]), file=sys.stderr)
        print("%d hops checked, %d broken" % (len(rows), bad))
        return 1 if bad else 0
    frames = json.loads(FRAMES.read_text(encoding="utf-8"))["rows"]
    measured = {(f["package"], f["footprint"], f["package_version"]) for f in frames}
    current = {name: version_of((ROOT / "lib" / rel / "cohdl.toml").read_text(encoding="utf-8")) for name, rel in dirs.items()}
    rows, added, breaks = extend(rows, measured, current, sha_at)
    for line in breaks:
        print(line)
    write_carry(rows)
    print("%d hops added, %d chains broken, %d hops recorded" % (added, len(breaks), len(rows)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
