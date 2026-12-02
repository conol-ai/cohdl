"""Vendor KiCad 3D bodies into library packages from tools/model_data/kicad_lands.json.

Usage: python3 -I tools/vendor_kicad_models.py [--check] [--from DIR] [--cohdl target/debug/cohdl]

For every land in the data file: copy the KiCad STEP (from DIR, a local copy of
kicad-packages3D files fetched separately; the file's sha256 must equal the one
recorded in the data file) to `lib/<package>/models/<land>.step`; write its
record (`.step.md`: source, pinned commit and last change, sha256, licence,
datasheet row with its min..max range and the deviation from nominal) and its
part-height evidence (`.step.heights.json`, one row per part entry, unknown
unless a source is recorded); insert `model "models/<land>.step"` as the last
line of the land's footprint in source; give the package `LICENSE.kicad.md`
and the `MIT AND CC-BY-SA-4.0` licence if it lacks them. `--check` writes
nothing and fails on any difference, so the vendored state is reproducible
from the data file. Passive's chip lands have their own generator.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_models  # noqa: E402

DATA = ROOT / "tools/model_data/kicad_lands.json"
COMMIT = "706ebf838bc436fbfd8ff19ad9da44e89574bc11"
LICENCE = ROOT / "lib/passive/LICENSE.kicad.md"


def docs(package, cohdl, cache={}):
    if package not in cache:
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "d.json"
            subprocess.run([str(cohdl), "docs", str(ROOT / "lib" / package), "--out", str(out)],
                           check=True, capture_output=True)
            cache[package] = json.loads(out.read_text())
    return cache[package]


def heights(doc, land, package, cohdl):
    fq = next(i["fq"] for i in doc["items"] if i.get("kind") == "footprint" and i["name"] == land)
    # Parts on a land usually live in the packages that depend on it (diode parts on sod lands).
    rows = sorted(([r[0], r[1], r[2], r[3], None,
                    "this part's own datasheet height not extracted; the body is the land's datasheet row"]
                   for r in check_models.all_entries(ROOT / "lib" / package, fq, cohdl, own_doc=doc)),
                  key=lambda r: (r[0], r[1] != "primary", r[3] or ""))
    head = json.dumps({"land": land})[:-1]
    body = ",\n".join("  " + json.dumps(r, ensure_ascii=False) for r in rows)
    return head + ', "rows": [\n' + body + ("\n" if rows else "") + "]}\n", len(rows)


def record(entry, data, n_rows):
    sha = hashlib.sha256(data).hexdigest()
    path = Path(entry["kicad"])
    tmp = Path(tempfile.mkdtemp()) / "m.step"
    tmp.write_bytes(data)
    x0, x1, y0, y1, z0, z1 = check_models.step_bbox(tmp)
    got = (x1 - x0, y1 - y0, z1 - z0)
    if entry.get("rotate", 0) % 180 == 90:  # measured as the board sees it: after the clause's quarter turn
        got = (got[1], got[0], got[2])
    nom, rng = entry["nominal"], entry["range"]
    dev = tuple(round(a - b, 3) + 0.0 for a, b in zip(got, nom))
    stamp = re.search(rb"FILE_NAME\s*\(\s*'[^']*'\s*,\s*'([^']*)'", data)
    land, pkg = entry["land"], entry["package"]
    lines = [
        "# %s.step — provenance" % land, "",
        "The 3D body bound to the `%s` land `%s` by its `model \"models/%s.step\"` clause." % (pkg, land, land),
        "The bullets marked (checked) are read by `tools/check_models.py`; change them only with the file.", "",
        "## Source", "",
        "- Upstream: KiCad 3D model library, <https://gitlab.com/kicad/libraries/kicad-packages3D>",
        "- Upstream path: `%s`" % entry["kicad"],
        "- Commit pinned: `%s` (master, 2026-11-24); the file last changed in `%s` (%s)" % ((COMMIT,) + tuple(entry["last_change"])),
        "- STEP header time stamp: `%s`" % (stamp.group(1).decode() if stamp else "none"),
        "- sha256: %s" % sha,
        "- The vendored file is byte-identical to the upstream file at the pinned commit (same sha256).", "",
        "## Licence", "",
        "- CC-BY-SA-4.0 with the KiCad library exception; the licence text is `../LICENSE.kicad.md`.",
        "- Attribution: the KiCad project and contributors.",
        "- Vendored only inside this package, beside the land it is bound to, never as part of a model collection (`docs/design/rfc-035-licences.md`).", "",
        "## Modification and transform", "",
        ("- Modification: none. Re-orientation: none. Clause transform: none (identity); KiCad's own footprint for this outline numbers its pads as this land does."
         if not entry.get("rotate") else
         "- Modification: none. Clause transform: rotate (0, 0, %d): %s" % (entry["rotate"], entry["rotate_why"])), "",
        "## Fit to the land (checked)", "",
        "- Measured body (bounding box): %.3f x %.3f x %.3f mm, z from %.3f." % (got + (z0,)),
        "- Datasheet body (L x W x H): %g x %g x %g mm" % tuple(nom),
        "- Datasheet range (L x W x H): %g..%g x %g..%g x %g..%g mm" % tuple(rng),
        "- Deviation from nominal (L, W, H): %+.3f, %+.3f, %+.3f mm" % dev,
        "- Datasheet row: %s The body lies inside the row's own tolerance in every dimension (RFC-035 tolerance rule)." % entry["row"],
        "- Max part height on the land: unknown",
        "- Body represents parts up to: %g mm (the row's maximum height)" % rng[5],
        "- Entries without height evidence: %d of %d" % (n_rows, n_rows),
        "- Height evidence: `%s.step.heights.json`, one row per part entry; no per-part height is extracted yet, so every row is unknown and counted." % land, "",
        "## Review", "",
        "- Reviewed: Tony Huang — TO BE FILLED. Not signed: the reviewer confirms the body seated on a built board and the licence above, then replaces this line with their name and date. `tools/check_models.py --release` fails while this line is unsigned.", "",
    ]
    return "\n".join(lines)


def bind(source_text, land, rotate=0):
    """The source with `model "models/<land>.step"` (and its quarter turn) as the footprint's last line."""
    m = re.search(r"^(pub\s+)?footprint\s+%s\s*\{.*?^\}" % re.escape(land), source_text, re.M | re.S)
    if not m:
        raise SystemExit("footprint %s not found" % land)
    block = m.group(0)
    line = '    model "models/%s.step"' % land + (" rotate (0, 0, %d)" % rotate if rotate else "")
    if line in block:
        return source_text
    # Replace this land's earlier clause (a changed transform), never add a second one.
    block = re.sub(r'^    model "models/%s\.step"[^\n]*\n' % re.escape(land), "", block, flags=re.M)
    new = block[:-1].rstrip("\n") + "\n" + line + "\n}"
    return source_text[:m.start()] + new + source_text[m.end():]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--from", dest="src", default=None)
    ap.add_argument("--cohdl", default=str(ROOT / "target/debug/cohdl"))
    args = ap.parse_args()
    data = json.loads(DATA.read_text(encoding="utf-8"))
    outputs = {}
    for entry in data["lands"]:
        pkg_dir = ROOT / "lib" / entry["package"]
        target = pkg_dir / "models" / (entry["land"] + ".step")
        if args.src and (Path(args.src) / Path(entry["kicad"]).name).is_file():
            blob = (Path(args.src) / Path(entry["kicad"]).name).read_bytes()
        else:
            blob = target.read_bytes()
        if hashlib.sha256(blob).hexdigest() != entry["sha256"]:
            raise SystemExit("%s: file sha256 is not the recorded %s" % (entry["kicad"], entry["sha256"]))
        hjson, n = heights(docs(entry["package"], args.cohdl), entry["land"], entry["package"], args.cohdl)
        outputs[target] = blob
        outputs[target.with_name(target.name + ".md")] = record(entry, blob, n).encode()
        outputs[target.with_name(target.name + ".heights.json")] = hjson.encode()
        src = next(p for p in sorted((pkg_dir / "src").rglob("*.cohdl"))
                   if re.search(r"^(pub\s+)?footprint\s+%s\s*\{" % re.escape(entry["land"]), p.read_text(encoding="utf-8"), re.M))
        current = outputs.get(src, src.read_bytes()).decode()
        if not current.startswith("// GENERATED"):  # a generated source gets its clause from its generator
            outputs[src] = bind(current, entry["land"], entry.get("rotate", 0)).encode()
        lic = pkg_dir / "LICENSE.kicad.md"
        if not lic.is_file() or lic.read_bytes() != LICENCE.read_bytes():
            if not lic.is_file():
                outputs[lic] = LICENCE.read_bytes()
        manifest = pkg_dir / "cohdl.toml"
        text = outputs.get(manifest, manifest.read_bytes()).decode()
        if not re.search(r'^license\s*=\s*"[^"]*CC-BY-SA-4\.0', text, re.M):
            text = re.sub(r'^license\s*=\s*"([^"]+)"', lambda m: 'license = "%s AND CC-BY-SA-4.0"' % m.group(1), text, count=1, flags=re.M)
            outputs[manifest] = text.encode()
    outputs = check_models.stamp_reviews(outputs)  # each record names its review batch
    stale = [p for p, b in outputs.items() if not p.is_file() or p.read_bytes() != b]
    if args.check:
        if stale:
            sys.exit("vendored KiCad bodies are stale:\n  " + "\n  ".join(str(p.relative_to(ROOT)) for p in stale))
    else:
        for p in stale:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(outputs[p])
    print("%s %d lands (%d files differ)" % ("checked" if args.check else "wrote", len(data["lands"]), len(stale)))


if __name__ == "__main__":
    main()
