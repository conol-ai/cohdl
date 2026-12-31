"""Generated 3D bodies for small leaded lands sized from a manufacturer's outline table (RFC-035 rung 4).

Usage: python3 -I tools/gen_leaded_models.py [--check] [--cohdl target/debug/cohdl]

For each land in tools/model_data/diodes_packages.json (SOT-23, SOD-123F, …):

- the moulded body: body_x x body_y (typ, or the range midpoint), from the
  stand-off up to the overall height's maximum. When the drawing also
  dimensions the moulding, constrain the stand-off by both A1 and A2.
- one lead per pad of this land, along the axis its pad lies on: lead width
  (typ or midpoint), thickness (typ or midpoint, raised to the drawing's
  maximum if needed to make face contact). Each lead runs from the body
  edge to half the lead span, centred on its pad.

The data file records each value's symbol and the document it came from (URL,
printed revision, served SHA-256). The guard measures the result against the
table's own min..max (lead span x body length x overall height). Writes
lib/<package>/models/<land>.step, .step.md and .step.heights.json, the evidence
record lib/<package>/docs/<doc>-outline.evidence.md, and the `model` clauses.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_models  # noqa: E402
import gen_models  # noqa: E402

DATA = [ROOT / "tools/model_data/diodes_packages.json", ROOT / "tools/model_data/leaded_packages.json",
        ROOT / "tools/model_data/chip_leaded.json"]


def mid(cell):
    """typ; else the midpoint of min..max; else the one value stated."""
    lo, typ, hi = cell
    if typ is not None:
        return typ
    if lo is not None and hi is not None:
        return round((lo + hi) / 2, 4)
    return hi if hi is not None else lo


def word(cell):
    lo, typ, hi = cell
    if typ is not None:
        return "typ"
    if lo is not None and hi is not None:
        return "midpoint of min..max"
    return "the one value stated"


def rng(cell):
    lo, typ, hi = cell
    if lo is None and hi is None:
        return "%g..%g" % (typ, typ)
    return "%s..%s" % ("" if lo is None else "%g" % lo, "%g" % (hi if hi is not None else typ))


def vertical_dimensions(land, row):
    """Keep the maximum envelope and make each lead meet the moulding."""
    z0 = mid(row["standoff"]["cell"]) if row.get("standoff") else 0
    top = row["height"]["cell"][2]
    c = mid(row["lead_thickness"]["cell"])
    if "body_thickness" in row:
        if not row.get("standoff") or top is None:
            raise SystemExit("%s: A2 requires a stand-off range and a maximum height" % land)
        a1_min, _, a1_max = row["standoff"]["cell"]
        a2_min, _, a2_max = row["body_thickness"]["cell"]
        if None in (a1_min, a1_max, a2_min, a2_max) or a1_min < 0 or a2_min <= 0:
            raise SystemExit("%s: A1 and A2 need physical min/max bounds" % land)
        # A1 must lie in the intersection. Round away binary subtraction
        # noise where the two intervals meet at a single dimension.
        lo = max(a1_min, round(top - a2_max, 6))
        hi = min(a1_max, round(top - a2_min, 6))
        if lo > hi:
            raise SystemExit("%s: no A1 + A2 combination reaches A max %g" % (land, top))
        z0 = min(max(z0, lo), hi)
    # Straight leads need face contact even when the drawing omits A2.
    # At exactly the stand-off height they touch only the bottom edge.
    if c <= z0:
        c = row["lead_thickness"]["cell"][2]
        if c is None or c <= z0:
            raise SystemExit("%s: lead cannot reach body above stand-off %g" % (land, z0))
    return z0, top, c


def spec(land, row, footprint):
    bx, by = mid(row["body_x"]["cell"]), mid(row["body_y"]["cell"])
    z0, top, c = vertical_dimensions(land, row)
    span, b = mid(row["span"]["cell"]), mid(row["lead_width"]["cell"])
    solids = [{"kind": "box", "x": [-bx / 2, bx / 2], "y": [-by / 2, by / 2], "z": [z0, top]}]
    for pad in footprint["pads"]:
        x, y = float(pad["x"]), float(pad["y"])
        if abs(x) < bx / 2 and abs(y) < by / 2:
            continue  # an exposed (thermal) pad under the body, not a lead
        lead = {"kind": "box", "z": [0, c], "color": "metal"}
        if row.get("lead_axis", "x" if abs(x) >= abs(y) else "y") == "x":
            lead["x"] = [bx / 2, span / 2] if x > 0 else [-span / 2, -bx / 2]
            lead["y"] = [round(y - b / 2, 4), round(y + b / 2, 4)]
        else:
            lead["y"] = [by / 2, span / 2] if y > 0 else [-span / 2, -by / 2]
            lead["x"] = [round(x - b / 2, 4), round(x + b / 2, 4)]
        solids.append(lead)
    return {"name": land, "solids": solids}


def evidence_name(key):
    return "docs/%s-outline.evidence.md" % key.replace("_", "-")


def part_heights(key, row, entries):
    """Shared lands can have evidence for only some of their exact orders."""
    known = {}
    present = {(e[2], e[3]) for e in entries}
    for group in row.get("part_heights", []):
        mfr, mpns, limit, source = (group[k] for k in ("mfr", "mpns", "maximum", "source"))
        if (type(limit) not in (int, float) or not 0 < limit <= row["height"]["cell"][2]
                or not isinstance(source, str) or not source.strip()
                or not isinstance(mfr, str) or not mfr.strip()
                or not isinstance(mpns, list) or not mpns):
            raise ValueError(f"{key}: invalid part-height evidence")
        for mpn in mpns:
            if not isinstance(mpn, str) or not mpn.strip() or (mfr, mpn) not in present:
                raise ValueError(f"{key}: order absent from this land: {mfr} {mpn}")
            if (mfr, mpn) in known:
                raise ValueError(f"{key}: duplicate part height for {mfr} {mpn}")
            known[mfr, mpn] = limit, source
    unknown = (None, "per-part package height not extracted; the body is the outline's maximum envelope")
    return [[*e, *known.get((e[2], e[3]), unknown)] for e in entries]


def record(key, land, row, doc, body_spec, data, heights):
    known = [r[4] for r in heights if r[4] is not None]
    maximum = "%g mm" % max(known) if known else "unknown"
    note = ("only explicitly listed manufacturer orders have a maximum" if known
            else "per-part heights are not extracted, so every row is unknown and counted")
    sha = hashlib.sha256(data).hexdigest()
    h = row["height"]["cell"]
    h_nom = mid(h)
    s, bx, by = row["span"], row["body_x"], row["body_y"]
    # L and W are the board's x and y extents: the leads' span lies along the lead axis.
    L, W = (s, by) if row.get("lead_axis", "x") == "x" else (bx, s)
    where = ("vendored as `%s`" % doc["vendored"]) if doc.get("vendored") else "read and hashed, not vendored (fetch it and verify the SHA-256)"
    lines = [
        "# %s.step — provenance" % land, "",
        "The 3D body bound to `%s::%s` by its `model \"models/%s.step\"` clause." % (row["package"], land, land),
        "The bullets marked (checked) are read by `tools/check_models.py`; change them only with the file.", "",
        "## Source", "",
        "- Kind: generated by `tools/gen_leaded_models.py` with `tools/gen_models.py` (%s) from %s's own package outline table." % (gen_models.VERSION, doc["manufacturer"]),
        "- Table: %s, %s, page %d; %s; served SHA-256 `%s`; %s. Evidence `../%s`." % (
            doc["title"], doc["revision"], row["page"], ("<%s>" % doc["url"]) if doc["url"].startswith("http") else doc["url"],
            doc["sha256_served"], where, evidence_name(row["doc"])),
        "- Manufacturer model: none redistributable (`docs/design/rfc-035-licences.md`); %s" % row.get(
            "kicad_note", "KiCad's body for this outline was refused (see `tools/models_pending.txt` history and `docs/design/rfc-035-licences.md`)."),
        "- sha256: %s" % sha,
        gen_models.spec_line(body_spec), "",
    ]
    if row.get("note"):
        lines += ["- Note: " + row["note"], ""]
    z0, top, c = vertical_dimensions(land, row)
    lead_rule = word(row["lead_thickness"]["cell"])
    if c != mid(row["lead_thickness"]["cell"]):
        lead_rule = "maximum for face contact with the moulding"
    stand = "the board"
    if "body_thickness" in row:
        stand = "the stand-off %g mm (A1 constrained by A2)" % z0
        lines += ["- Stack: A1 %g mm + A2 %g mm = A max %g mm. A1 must be in %s mm and A2 in %s mm." %
                  (z0, top - z0, top, rng(row["standoff"]["cell"]), rng(row["body_thickness"]["cell"])), ""]
    elif row.get("standoff"):
        stand = "the stand-off %g mm (%s %s)" % (z0, row["standoff"]["sym"], word(row["standoff"]["cell"]))
    lines += [
        "## Licence", "",
        "- Generated by this package; MIT like the package's other MIT-licensed files. Nothing of a third party's model is used.", "",
        "## Fit to the land (checked)", "",
        "- Body: moulded body %g mm (%s, %s) x %g mm (%s, %s) from %s to %g mm (%s max, the overall height); one lead per pad of this land, %g mm wide (%s %s) and %g mm thick (%s %s), from the body edge out to the lead span %g mm (%s %s)." % (
            mid(bx["cell"]), bx["sym"], word(bx["cell"]), mid(by["cell"]), by["sym"], word(by["cell"]),
            stand,
            h[2], row["height"]["sym"], mid(row["lead_width"]["cell"]), row["lead_width"]["sym"], word(row["lead_width"]["cell"]),
            c, row["lead_thickness"]["sym"], lead_rule, mid(s["cell"]), s["sym"], word(s["cell"])),
        "- Height: %s." % check_models.height_phrase(h[0]),
        "- Datasheet body (L x W x H): %g x %g x %g mm" % (mid(L["cell"]), mid(W["cell"]), h_nom),
        "- Datasheet range (L x W x H): %s x %s x %s mm" % (rng(L["cell"]), rng(W["cell"]), rng(h)),
        "- Deviation from nominal (L, W, H): +0.000, +0.000, %+.3f mm" % (h[2] - h_nom),
        "- Max part height on the land: %s" % maximum,
        "- Body represents parts up to: %g mm (%s, the stated maximum)" % (h[2], row["height"]["sym"]),
        "- Entries without height evidence: %d of %d" % (len(heights) - len(known), len(heights)),
        "- Height evidence: `%s.step.heights.json`, one row per part entry; %s." % (land, note), "",
        "## Review", "",
        "- Reviewed: TO BE FILLED.", "",
    ]
    return "\n".join(lines)


def evidence(key, doc, lands, source):
    out = ["# %s — %s outline evidence record" % (doc["title"], doc["manufacturer"]), "",
           "Source of the generated bodies of %s (RFC-035 library sweep), from `tools/model_data/%s`." % (", ".join("`%s`" % l for l in lands), source),
           "", "- Document: %s, %s; %s; served SHA-256 `%s`%s." % (
               doc["title"], doc["revision"], ("<%s>" % doc["url"]) if doc["url"].startswith("http") else doc["url"], doc["sha256_served"],
               "; vendored as `%s`" % doc["vendored"] if doc.get("vendored") else "; not vendored (download it and verify the SHA-256)"),
           "- %s" % doc.get("note", "The table prints millimetres only."), "", "## Facts used (mm, [min, typ, max]; null = dash)", ""]
    for land, row in lands.items():
        out.append("- `%s`: " % land + "; ".join("%s %s %s" % (k.replace("_", " "), row[k]["sym"], row[k]["cell"])
                                                 for k in ("body_x", "body_y", "standoff", "body_thickness", "height", "span", "lead_width", "lead_thickness") if row.get(k)) + ".")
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
    outputs, by_doc, documents, sources = {}, {}, {}, {}
    rows_all = {}
    for path in DATA:
        data = json.loads(path.read_text(encoding="utf-8"))
        documents.update(data["documents"])
        for key, row in data["lands"].items():
            rows_all[key] = row
            sources[row["doc"]] = path.name
    for key, row in sorted(rows_all.items()):
        package, land = key.rsplit("/", 1)
        row = dict(row, package=package)
        pkg = ROOT / "lib" / package
        doc = check_models.docs(pkg, args.cohdl)
        item = next(i for i in doc["items"] if i.get("kind") == "footprint" and i["name"] == land)
        body_spec = spec(land, row, item["footprint"])
        blob = gen_models.generate(body_spec)
        entries = check_models.all_entries(pkg, item["fq"], args.cohdl, own_doc=doc)
        rows = sorted(part_heights(key, row, entries), key=lambda r: (r[0], r[1] != "primary", r[3] or ""))
        base = pkg / "models" / (land + ".step")
        outputs[base] = blob
        outputs[base.with_name(base.name + ".md")] = record(key, land, row, documents[row["doc"]], body_spec, blob, rows).encode()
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
        by_doc.setdefault((package, row["doc"]), {})[land] = row
        print("%-30s %7d bytes, %d entries" % (key, len(blob), len(rows)))
    for (package, key), lands in by_doc.items():
        outputs[ROOT / "lib" / package / evidence_name(key)] = evidence(key, documents[key], lands, sources[key]).encode()
    outputs = check_models.stamp_reviews(outputs)  # each record names its review batch
    stale = [p for p, b in outputs.items() if not p.is_file() or p.read_bytes() != b]
    if args.check:
        if stale:
            sys.exit("generated leaded bodies are stale:\n  " + "\n  ".join(str(p.relative_to(ROOT)) for p in stale))
    else:
        for p in stale:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(outputs[p])
    print("%s (%d files differ)" % ("checked" if args.check else "wrote", len(stale)))


if __name__ == "__main__":
    main()
