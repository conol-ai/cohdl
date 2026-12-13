"""Generated 3D bodies for ST ball-grid lands — bga and csp (RFC-035 rung 4).

Usage: python3 -I tools/gen_ball_models.py [--check] [--cohdl target/debug/cohdl]

ST forbids redistributing its CAD (docs/design/rfc-035-licences.md), so each
land whose ledger row (tools/model_data/st_bga.json,
tools/model_data/st_wlcsp_progress.json; written by tools/st_ball_ledger.py)
has status "body" gets a body generated from ST's own package table:

- the package: D x E (typ, or the range midpoint), from the ball stand-off A1
  up to the maximum height A (maximum envelope; ST states A as a maximum);
- one ball per pad of this land, a square prism of side b (typ, or midpoint;
  square keeps the largest arrays under the 1 MB size policy), from the board
  to A1 (typ; else the midpoint; else the one bound the table states). The balls
  are the land's own pads, so sparse and staggered maps stay exactly the land's.
  Explicit page readings add an A1 index, use eight flats where space permits
  and check the labelled map independently against the outline.

Before generating, the land's pads are checked against its name (ball count,
centring) and the name against the table (body, pitch); any difference stops
the run. Writes <package>/models/<land>.step, .step.md and .step.heights.json,
the evidence record <package>/docs/st-ball-tables.evidence.md, and the `model`
clauses (the bga and csp KiCad-derived sources are generator-owned: their
clauses come from tools/gen_stm32_footprints.py, which binds every land whose
body exists).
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
import gen_models  # noqa: E402
import st_ball_ledger  # noqa: E402
import st_ball_pages  # noqa: E402

LEDGERS = [ROOT / "tools/model_data/st_bga.json", ROOT / "tools/model_data/st_wlcsp_progress.json"]
EVIDENCE = "docs/st-ball-tables.evidence.md"


def mid(cell):
    """typ; else the midpoint of min..max; else the one bound stated."""
    lo, typ, hi = cell
    if typ is not None:
        return typ
    if lo is not None and hi is not None:
        return round((lo + hi) / 2, 4)
    return lo if lo is not None else hi


def nominal_side(cell):
    """The side's nominal: typ, else the midpoint, else the one bound stated."""
    return mid(cell)


def side(cell):
    """A body side: typ (or midpoint); but where the minimum is unverified (null) and a
    maximum is stated, the maximum - a maximum-only range sizes a generated body at it."""
    lo, typ, hi = cell
    if lo is None and hi is not None:
        return hi
    return mid(cell)


def side_word(cell):
    lo, typ, hi = cell
    if lo is None and hi is not None:
        return "its stated maximum; the minimum is not stated or not restated in inches, so the range is maximum-only"
    return which(cell)


def which(cell):
    lo, typ, hi = cell
    if typ is not None:
        return "typ"
    if lo is not None and hi is not None:
        return "midpoint of min..max"
    return "its stated minimum; the table states a minimum only" if lo is not None else \
        "its stated maximum; the table states a maximum only"


def docs(package, cohdl, _cache={}):
    if package not in _cache:
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "d.json"
            subprocess.run([str(cohdl), "docs", str(ROOT / "lib" / package), "--out", str(out)],
                           check=True, capture_output=True)
            _cache[package] = json.loads(out.read_text())
    return _cache[package]


def facts(land, row):
    """(balls, body_x, body_y, pitch) the land's name encodes."""
    if "name" in row:  # IPC-7351 names, decoded in the bga README
        n = row["name"]
        return (n["balls"], n["body"], n["body"], n["pitch"])
    return st_ball_ledger.name_facts(land)


def axes(land, row):
    """(x_key, y_key) in {('D', 'E'), ('E', 'D')} mapping ST's D/E table columns onto the land's x/y.

    ST usually draws D horizontally (along x) and E vertically (along y), but on several staggered
    WLCSP drawings (e.g. WLCSP27/41/42/52) D runs vertically along the ball rows and E horizontally
    across the columns. When the land name encodes body_x x body_y, match it in order rather than as
    an unordered set so the die box matches the land's orientation while the balls stay on the pads."""
    parsed = facts(land, row)
    if parsed is None or parsed[1] is None:
        return ("D", "E")
    _, bx, by, _ = parsed
    dn, en = round(nominal_side(row["D"]), 3), round(nominal_side(row["E"]), 3)
    want = (round(bx, 3), round(by, 3))
    if want == (dn, en):
        return ("D", "E")
    if want == (en, dn):
        return ("E", "D")
    raise SystemExit("%s: the table's body %s x %s is not the name's %s x %s" % (land, dn, en, bx, by))


def cross_check(land, row, footprint):
    """Stop unless the land's pads, its name and the table agree; returns the ball centres."""
    balls, bx, by, pitch = facts(land, row)
    xk, yk = axes(land, row)
    pads = footprint["pads"]
    xs = [float(p["x"]) for p in pads]
    ys = [float(p["y"]) for p in pads]
    if len(pads) != balls:
        raise SystemExit("%s: %d pads, the name says %d balls" % (land, len(pads), balls))
    if bx is not None:
        # An _OFFCENTER land puts its origin at the body centre with the ball array
        # offset (KiCad's convention); the fit check below covers it.
        if "OFFCENTER" not in land and (abs((min(xs) + max(xs)) / 2) > 1e-6 or abs((min(ys) + max(ys)) / 2) > 1e-6):
            raise SystemExit("%s: the ball map is not centred on the land origin" % land)
        if "e" in row and abs(mid(row["e"]) - pitch) > 0.0015:
            raise SystemExit("%s: the table's pitch %s is not the name's %s" % (land, mid(row["e"]), pitch))
    # Every land, named or die-named: the table must describe this ball map. The
    # nearest-neighbour spacing is the pitch e (on a staggered grid too: the
    # neighbour in the next row is exactly e away), and every ball lies in the body.
    pts = list(zip(xs, ys))
    nearest = min(((ax - bx) ** 2 + (ay - by) ** 2) ** 0.5 for i, (ax, ay) in enumerate(pts) for bx, by in pts[i + 1:])
    if "e" in row and abs(nearest - mid(row["e"])) > 0.0015:
        raise SystemExit("%s: the land's ball spacing is %.4f mm, the table's pitch e is %s mm" % (land, nearest, mid(row["e"])))
    half_b = mid(row["b"]) / 2
    reach = (max(abs(x) for x in xs) + half_b, max(abs(y) for y in ys) + half_b)
    hx, hy = side(row[xk]) / 2 + 0.001, side(row[yk]) / 2 + 0.001
    if not (reach[0] <= hx and reach[1] <= hy):
        raise SystemExit("%s: the balls reach %.3f x %.3f mm from the origin, outside the %s x %s mm body"
                         % (land, reach[0], reach[1], side(row[xk]), side(row[yk])))
    if "reading" in row:
        st_ball_pages.check_map(land, row, footprint)
        return [[x, y] for x, y in pts]
    return [[round(x, 4), round(y, 4)] for x, y in zip(xs, ys)]


def spec(land, row, centres):
    xk, yk = axes(land, row)
    dx, dy = side(row[xk]), side(row[yk])
    a1 = mid(row["A1"])
    if "reading" in row:
        return st_ball_pages.solids(land, row, centres, dx, dy, a1)
    return {"name": land, "solids": [
        {"kind": "box", "x": [-dx / 2, dx / 2], "y": [-dy / 2, dy / 2], "z": [a1, row["A"][2]]},
        {"kind": "balls", "at": centres, "diameter": mid(row["b"]), "z": [0, a1], "sides": 4, "color": "metal"}]}


def rng(cell):
    """min..max for the record; a typ-only (basic) value is its own range; a blank bound stays blank."""
    lo, typ, hi = cell
    if lo is None and hi is None:
        return "%g..%g" % (typ, typ)
    return "%s..%s" % ("" if lo is None else "%g" % lo, "%g" % hi if hi is not None else "")


def record(land, row, doc, body_spec, data, n_rows):
    sha = hashlib.sha256(data).hexdigest()
    xk, yk = axes(land, row)
    a_max = row["A"][2]
    h_nom = row["A"][1] if row["A"][1] is not None else a_max
    used = "the audited copy, vendored as `%s`" % doc["vendored"] if doc.get("vendored") else \
        "read and hashed, not vendored (fetch it and verify the SHA-256)"
    n = facts(land, row)
    ball_description = (
        f"a square prism of side {mid(row['b']):g} mm (b {which(row['b'])}; square rather than round "
        "keeps every file under the 1 MB size policy)"
    )
    if "reading" in row:
        sides = body_spec["solids"][-1]["sides"]
        ball_description = f"a {sides}-sided prism measuring {mid(row['b']):g} mm across flats (b {which(row['b'])})"
    name_line = ("- Land name: encodes %d balls, body %g x %g mm and pitch %g mm; each equals the table, and the land's pads equal the name (count, centring), checked by the generator." % n
                 if n[1] is not None else
                 "- Land name: encodes %d balls (and the die); the land's pad count equals it, checked by the generator. The name encodes no body, so the table is the only source of the body." % n[0])
    lines = [
        "# %s.step — provenance" % land, "",
        "The 3D body bound to `%s::%s` by its `model \"models/%s.step\"` clause." % (row["package"], land, land),
        "The bullets marked (checked) are read by `tools/check_models.py`; change them only with the file.", "",
        "## Source", "",
        f"- Kind: generated by `tools/gen_ball_models.py` with `tools/gen_models.py` ({gen_models.version(body_spec)}) from STMicroelectronics' own package table.",
        "- Table: %s, %s (%s), page %s; <%s>; served SHA-256 `%s`%s; %s. Evidence `../%s`." % (
            doc["revision"], row["table"], row["code"], ", ".join(str(p) for p in row["pages"]), doc["url"],
            doc["sha256_served"], "; audited SHA-256 `%s`" % doc["sha256_audited"] if "sha256_audited" in doc else "",
            used, EVIDENCE),
        name_line,
        "- Manufacturer model: not used. ST's terms grant no redistribution of its CAD (`docs/design/rfc-035-licences.md`).",
        "- sha256: %s" % sha,
        gen_models.spec_line(body_spec), "",
    ]
    if "reading" in row:
        lines += ["- Page check: all ball labels and centres checked against the drawing in top view. A1 index ink is symbolic. See the package evidence record for the metric readings and outstanding review.", ""]
    if "note" in row:
        lines += ["- Note: " + row["note"], ""]
    lines += [
        "## Licence", "",
        "- Generated by this package; MIT like the package's other MIT-licensed files. Nothing of a third party's model is used.", "",
        "## Fit to the land (checked)", "",
        (f"- Body: package {side(row[xk]):g} mm ({xk}, {side_word(row[xk])}) x "
         f"{side(row[yk]):g} mm ({yk}, {side_word(row[yk])}) from the ball stand-off "
         f"{mid(row['A1']):g} mm (A1 {which(row['A1'])}) to {a_max:g} mm (A max); "
         f"one ball per pad of this land, {ball_description}, from the board to A1."),
        "- Height: %s." % check_models.height_phrase(row["A"][0]),
    ] + (["- Plan (%s): %s." % (", ".join(k for k in (xk, yk) if row[k][0] is None and row[k][2] is not None),
                                 check_models.MAX_ENVELOPE)]
         if any(row[k][0] is None and row[k][2] is not None for k in (xk, yk)) else []) + [
        "- Datasheet body (L x W x H): %g x %g x %g mm" % (nominal_side(row[xk]), nominal_side(row[yk]), h_nom),
        "- Datasheet range (L x W x H): %s x %s x %s mm" % (rng(row[xk]), rng(row[yk]), rng(row["A"])),
        "- Deviation from nominal (L, W, H): %+.3f, %+.3f, %+.3f mm" % (
            side(row[xk]) - nominal_side(row[xk]), side(row[yk]) - nominal_side(row[yk]), a_max - h_nom),
        "- Max part height on the land: unknown",
        "- Body represents parts up to: %g mm (A, the stated maximum)" % a_max,
        "- Entries without height evidence: %d of %d" % (n_rows, n_rows),
        "- Height evidence: `%s.step.heights.json`, one row per part entry; per-part heights are not extracted, so every row is unknown and counted." % land, "",
        "## Review", "",
        "- Reviewed: TO BE FILLED.", "",
    ]
    return "\n".join(lines)


def evidence(package, ledgers):
    out = ["# STMicroelectronics ball-grid package tables — evidence record", "",
           "Source of the generated bodies in `../models/` (RFC-035 library sweep), from the ledgers "
           "`tools/model_data/st_bga.json` and `tools/model_data/st_wlcsp_progress.json`. The automatic path in "
           "`tools/st_package_table.py` requires the inch cell to corroborate the metric one. Separately identified "
           "page readings retain the anomalies below. They require an independent review before release. "
           "Use `python3 -I tools/st_ball_pages.py PDF_DIRECTORY` to recheck the hashes and metric rows offline. "
           "Documents fetched for this "
           "record are read and hashed, not vendored; download them from the URL and verify the SHA-256.", "",
           "## Lands (mm, [min, typ, max]; null = dash or expressly excluded cell)", ""]
    for data in ledgers:
        for land, r in sorted(data["lands"].items()):
            if r["package"] != package:
                continue
            d = data["documents"][r["doc"]]
            head = "- `%s` — %s, %s <%s>, served SHA-256 `%s`" % (land, r["code"], d["revision"], d["url"], d["sha256_served"])
            if r["status"] == "body":
                out.append(head + ": %s p. %s; A %s, A1 %s, b %s, D %s, E %s, e %s." % (
                    r["table"], ", ".join(map(str, r["pages"])), r["A"], r["A1"], r["b"], r["D"], r["E"], r.get("e")))
                if "reading" in r:
                    reading = r["reading"]
                    out.append("  - Page reading. " + r["note"])
                    for field, fact in reading["page_facts"].items():
                        out.append(f"  - `{field}`. {fact['observation']}")
                    for src in reading["sources"][1:]:
                        other = data["documents"][src["doc"]]
                        pages = ", ".join(map(str, src["pages"]))
                        out.append(f"  - Cross-check. {other['revision']} table {src['table']} pp. {pages} "
                                   f"<{other['url']}> SHA-256 `{src['sha256']}`.")
                    out.append("  - Part selection. " + ", ".join(reading["mpns"]) + ".")
            else:
                out.append(head + ": **no body** — %s" % r["reason"])
    return "\n".join(out) + "\n"


def heights_text(land, rows):
    head = json.dumps({"land": land})[:-1]
    body = ",\n".join("  " + json.dumps(r, ensure_ascii=False) for r in rows)
    return head + ', "rows": [\n' + body + ("\n" if rows else "") + "]}\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--cohdl", default=str(ROOT / "target/debug/cohdl"))
    args = ap.parse_args()
    ledgers = [json.loads(p.read_text(encoding="utf-8")) for p in LEDGERS if p.is_file()]
    outputs, packages = {}, set()
    for data in ledgers:
        for land, row in sorted(data["lands"].items()):
            packages.add(row["package"])
            if row["status"] != "body":
                continue
            pkg = ROOT / "lib" / row["package"]
            doc = docs(row["package"], args.cohdl)
            item = next(i for i in doc["items"] if i.get("kind") == "footprint" and i["name"] == land)
            body_spec = spec(land, row, cross_check(land, row, item["footprint"]))
            blob = gen_models.generate(body_spec)
            if len(blob) > check_models.MAX_MODEL_BYTES and "reading" in row:
                body_spec["solids"][-1]["sides"] = 4
                blob = gen_models.generate(body_spec)
            if len(blob) > check_models.MAX_MODEL_BYTES:
                # Over the cap with one entity per face: share coplanar planes and collinear lines.
                body_spec["share_planes"] = True
                blob = gen_models.generate(body_spec)
            if len(blob) > check_models.MAX_MODEL_BYTES:
                raise SystemExit("%s: the body is %d bytes, over the 1 MB size policy; record the land pending "
                                 "(refused) in its ledger instead" % (land, len(blob)))
            entries = check_models.all_entries(pkg, item["fq"], args.cohdl, own_doc=doc)
            if "reading" in row:
                st_ball_pages.check_row(land, row, data["documents"], entries)
            rows = sorted(([*e, None, "per-part package height not extracted; the body is ST's maximum envelope"]
                           for e in entries), key=lambda r: (r[0], r[1] != "primary", r[3] or ""))
            base = pkg / "models" / (land + ".step")
            outputs[base] = blob
            outputs[base.with_name(base.name + ".md")] = record(land, row, data["documents"][row["doc"]], body_spec, blob, len(rows)).encode()
            outputs[base.with_name(base.name + ".heights.json")] = heights_text(land, rows).encode()
            src = next(p for p in sorted((pkg / "src").rglob("*.cohdl"))
                       if re.search(r"^(pub\s+)?footprint\s+%s\s*\{" % re.escape(land), p.read_text(encoding="utf-8"), re.M))
            text = outputs.get(src, src.read_bytes()).decode()
            if not text.startswith("// GENERATED"):  # generated sources get their clause from their generator
                m = re.search(r"^(pub\s+)?footprint\s+%s\s*\{.*?^\}" % re.escape(land), text, re.M | re.S)
                line = '    model "models/%s.step"' % land
                if line not in m.group(0):
                    text = text[:m.start()] + m.group(0)[:-1].rstrip("\n") + "\n" + line + "\n}" + text[m.end():]
                outputs[src] = text.encode()
            print("%-62s %7d bytes, %d entries" % (land, len(blob), len(rows)))
    for package in sorted(packages):
        outputs[ROOT / "lib" / package / EVIDENCE] = evidence(package, ledgers).encode()
    outputs = check_models.stamp_reviews(outputs)  # each record names its review batch
    stale = [p for p, b in outputs.items() if not p.is_file() or p.read_bytes() != b]
    if args.check:
        if stale:
            sys.exit("generated ball-grid bodies are stale:\n  " + "\n  ".join(str(p.relative_to(ROOT)) for p in stale))
    else:
        for p in stale:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(outputs[p])
    print("%s (%d files differ)" % ("checked" if args.check else "wrote", len(stale)))


if __name__ == "__main__":
    main()
