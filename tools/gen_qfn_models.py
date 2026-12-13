"""Generated 3D bodies for QFN lands sized from the chip maker's package drawing (RFC-035 rung 4).

Usage: python3 -I tools/gen_qfn_models.py [--check] [--cohdl target/debug/cohdl]

For each land in tools/model_data/espressif_qfn.json (Espressif's chips, in
lib/qfn) and tools/model_data/chip_qfn.json (other chip makers' QFNs, in the
package that data file names):

- the moulded body: D x E (typ, or the range midpoint), from the lead-frame
  thickness A3 up to the overall height's maximum A (maximum envelope);
- one terminal per perimeter pad of this land: L long (typ) from the body edge
  inward, b wide (typ), from the board to A3, centred on the pad; and the
  exposed pad D2 x E2 (typ) from the board to A3. The terminals are the land's
  pads, so the body seats on its own copper.

Before generating, the land is checked against its table: its perimeter pad
count must equal the package's, its pad pitch the table's e, and its name's
body size the table's D/E; any difference stops the run. Writes
lib/qfn/models/<land>.step, .step.md and .step.heights.json, the evidence
record lib/qfn/docs/espressif-qfn-outline.evidence.md, and the `model`
clauses.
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

DATA = ROOT / "tools/model_data/espressif_qfn.json"
PKG = ROOT / "lib/qfn"
EVIDENCE = PKG / "docs/espressif-qfn-outline.evidence.md"
# Chip makers' own outlines for QFN lands in other packages: the data file names
# its package and evidence record, each document says how it was read.
CHIP_DATA = [ROOT / "tools/model_data/chip_qfn.json", ROOT / "tools/model_data/chip_qfn_lib.json",
             ROOT / "tools/model_data/pico_v3.json"]


def a3_of(row):
    """The terminal thickness: a number, or a toleranced [min, typ, max] cell (its typ or midpoint)."""
    a3 = row["A3"]
    return mid(a3) if isinstance(a3, list) else a3


def land_eps(land, row, footprint, items, pads):
    """Exposed pads drawn where the land has them, each checked against a range the drawing states.

    Only for rows that carry `eps` (a list of {"w": cell, "h": cell}, the drawing's exposed
    pads): every land pad that is not a perimeter terminal must match one of them, in either
    orientation, within its min..max; anything else stops the run."""
    perim = {n for n, _, _ in pads}
    # One exposed pad per pad number: its largest placement. Smaller placements under the
    # same number (paste-window rectangles, thermal vias) lie on it and are not the package's pad.
    largest = {}
    for p in footprint["pads"]:
        if p["number"] in perim:
            continue
        size = [float(v) for v in items[p["pad"]]["pad"]["size"]]
        area = size[0] * size[-1]
        if p["number"] not in largest or area > largest[p["number"]][0]:
            largest[p["number"]] = (area, p)
    out = []
    for _, p in sorted(largest.values(), key=lambda t: t[1]["number"]):
        size = [float(v) for v in items[p["pad"]]["pad"]["size"]]
        w, h = (size[0], size[-1])
        if int(float(p.get("rotate", 0))) % 180 == 90:
            w, h = h, w
        def fits(v, cell):
            lo, typ, hi = cell
            lo = lo if lo is not None else typ
            hi = hi if hi is not None else typ
            return lo - 1e-6 <= v <= hi + 1e-6
        if not any((fits(w, e["w"]) and fits(h, e["h"])) or (fits(h, e["w"]) and fits(w, e["h"])) for e in row["eps"]):
            raise SystemExit("%s: the land's exposed pad %s (%g x %g) is not one the drawing states %s" % (land, p["number"], w, h, row["eps"]))
        x, y = float(p["x"]), float(p["y"])
        out.append([round(x - w / 2, 4), round(x + w / 2, 4), round(y - h / 2, 4), round(y + h / 2, 4)])
    return sorted(out)



def mid(cell):
    """typ; else the midpoint of min..max; else the one bound stated."""
    lo, typ, hi = cell
    if typ is not None:
        return typ
    if lo is not None and hi is not None:
        return round((lo + hi) / 2, 4)
    return hi if hi is not None else lo


def rng(cell):
    """The record's range for one axis: min..max, ..max for a maximum only, NOM n for a
    basic (untoleranced) value."""
    lo, typ, hi = cell
    if lo is None and hi is None:
        return "NOM %g" % typ
    return "%s..%g" % ("" if lo is None else "%g" % lo, hi)


def perimeter(land, row, footprint):
    """One placement per perimeter pad number: the placement farthest from the centre."""
    best = {}
    for p in footprint["pads"]:
        x, y = float(p["x"]), float(p["y"])
        r = max(abs(x), abs(y))
        if p["number"] not in best or r > best[p["number"]][0]:
            best[p["number"]] = (r, x, y)
    half = mid(row["D"]) / 2
    pads = [(n, x, y) for n, (r, x, y) in best.items() if r > half - mid(row["L"]) - 0.05]
    if len(pads) != row["count"]:
        raise SystemExit("%s: %d perimeter pads, the package has %d" % (land, len(pads), row["count"]))
    m = re.search(r"QFN(\d+)\w*?_0P(\d+)_(\d+)", land)
    if m and abs(float("0." + m.group(2)) - row["e"]) > 1e-6:
        raise SystemExit("%s: the name's pitch is not the table's e %s" % (land, row["e"]))
    if m and abs(float(m.group(3)) - mid(row["D"])) > 0.0015:
        raise SystemExit("%s: the name's body %s mm is not the table's D %s" % (land, m.group(3), mid(row["D"])))
    # Neighbouring perimeter pads along one side sit e apart: the smallest spacing between
    # pads that share a row (same y) or a column (same x), whatever the body's aspect.
    lines = {}
    for _, x, y in pads:
        lines.setdefault(("y", round(y, 3)), []).append(x)
        lines.setdefault(("x", round(x, 3)), []).append(y)
    gaps = [round(b - a, 4) for vals in lines.values() for a, b in zip(sorted(vals), sorted(vals)[1:]) if b - a > 1e-6]
    if gaps and abs(min(gaps) - row["e"]) > 0.0015:
        raise SystemExit("%s: the land's pad pitch %s is not the table's e %s" % (land, min(gaps), row["e"]))
    return pads


def check_pico_v3(footprint, items, row):
    """Fig. 14 has one paddle. Its nine PCB islands share number 49 with sixteen vias."""
    lands = {p["fq"]: p["pad"] for p in items if p.get("kind") == "pad"}
    axis = [(n - 5.5) * row["e"] for n in range(12)]
    centres = [(-3.3625, v) for v in axis] + [(v, 3.3625) for v in axis]
    centres += [(3.3625, -v) for v in axis] + [(-v, -3.3625) for v in axis]
    outer, islands, vias = {}, set(), set()
    for pad, (x0, x1, y0, y1) in zip(footprint["pads"], check_models.pad_rects(footprint, lands), strict=True):
        number = int(pad["number"])
        x, y = float(pad["x"]), float(pad["y"])
        if number == 49:
            via = lands[pad["pad"]]["shape"] == "circle"
            side = .50 if via else 1.45
            if (abs(x1 - x0 - side) > 1e-5 or abs(y1 - y0 - side) > 1e-5
                    or max(abs(x), abs(y)) >= mid(row["D2"]) / 2):
                raise ValueError("PICO-V3 thermal pad outside paddle or wrong size")
            (vias if via else islands).add((x, y))
        else:
            radial, cross = (x1 - x0, y1 - y0) if abs(x) > abs(y) else (y1 - y0, x1 - x0)
            tip = mid(row["D"]) / 2 - mid(row["L1"])
            if (abs(cross - mid(row["b"])) > 1e-5 or abs(radial - .675) > 1e-5
                    or abs(max(abs(x), abs(y)) - tip + mid(row["L"]) / 2) + mid(row["L"]) / 2 > radial / 2 + 1e-5):
                raise ValueError("PICO-V3 terminal does not register on its land")
            outer[number] = (x, y)
    grid = { (x, y) for x in (-1.975, 0, 1.975) for y in (-1.975, 0, 1.975) }
    half = (0, -.9875, .9875, -1.975, 1.975)
    if (outer != dict(enumerate(centres, 1)) or islands != grid or len(footprint["pads"]) != 73
            or vias != {(x, y) for x in half for y in half} - grid):
        raise ValueError("PICO-V3 requires the 48 numbered pins and the full pad-49 array")


def spec(land, row, pads, eps=None):
    d, e_ = mid(row["D"]), mid(row["E"])
    # Without a terminal thickness the terminals are drawn through the A1 stand-off only.
    a3, top = a3_of(row) if row["A3"] is not None else mid(row["A1"]), row["A"][2]
    b, ln = mid(row["b"]), mid(row["L"])
    solids = [{"kind": "box", "x": [-d / 2, d / 2], "y": [-e_ / 2, e_ / 2], "z": [a3, top]}]
    if eps is None:
        solids.append({"kind": "box", "x": [-mid(row["D2"]) / 2, mid(row["D2"]) / 2], "y": [-mid(row["E2"]) / 2, mid(row["E2"]) / 2],
                       "z": [0, a3], "color": "metal"})
        if "ep_chamfer" in row:
            solids[-1].update(kind="chamfered_box", chamfer=row["ep_chamfer"], corners=["-x-y"])
    else:
        solids += [{"kind": "box", "x": [x0, x1], "y": [y0, y1], "z": [0, a3], "color": "metal"} for x0, x1, y0, y1 in eps]
    if "L1" in row:
        d, e_ = (round(side - 2 * mid(row["L1"]), 5) for side in (d, e_))
    for _, x, y in sorted(pads, key=lambda p: (round(p[1], 4), round(p[2], 4))):
        t = {"kind": "box", "z": [0, a3], "color": "metal"}
        if abs(x) >= abs(y):
            t["x"] = [round(d / 2 - ln, 4), d / 2] if x > 0 else [-d / 2, round(-d / 2 + ln, 4)]
            t["y"] = [round(y - b / 2, 4), round(y + b / 2, 4)]
        else:
            t["y"] = [round(e_ / 2 - ln, 4), e_ / 2] if y > 0 else [-e_ / 2, round(-e_ / 2 + ln, 4)]
            t["x"] = [round(x - b / 2, 4), round(x + b / 2, 4)]
        solids.append(t)
    return {"name": land, "solids": solids}


def record(land, row, doc, body_spec, data, n_rows):
    sha = hashlib.sha256(data).hexdigest()
    a = row["A"]
    lines = [
        "# %s.step — provenance" % land, "",
        "The 3D body bound to `qfn::%s` by its `model \"models/%s.step\"` clause." % (land, land),
        "The bullets marked (checked) are read by `tools/check_models.py`; change them only with the file.", "",
        "## Source", "",
        "- Kind: generated by `tools/gen_qfn_models.py` with `tools/gen_models.py` (%s) from Espressif's own package drawing." % gen_models.VERSION,
        "- Drawing: %s, %s, page %d; <%s>; served SHA-256 `%s`; read and hashed, not vendored. The drawing is an image: its Dimensional Ref. table was transcribed from the page rendered at 150 dpi (millimetres only). Evidence `../docs/espressif-qfn-outline.evidence.md`."
        % (doc["revision"], row["fig"], row["page"], doc["url"], doc["sha256_served"]),
        "- Checks: the land's perimeter pad count (%d), pitch (e %g mm) and the name's body size equal the drawing's." % (row["count"], row["e"]),
        "- Manufacturer model: Espressif publishes no model for this package (its library's only chip model is a QFN-80); %s" % row["kicad_note"],
        "- sha256: %s" % sha,
        gen_models.spec_line(body_spec), "",
    ]
    if row.get("note"):
        lines += ["- Note: " + row["note"], ""]
    lines += [
        "## Licence", "",
        "- Generated by this package; MIT like the package's other MIT-licensed files. Nothing of a third party's model is used.", "",
        "## Fit to the land (checked)", "",
        "- Body: moulded body %g x %g mm (D x E) from the lead-frame thickness %g mm (A3) to %g mm (A max); the exposed pad %g x %g mm (D2 x E2) and one terminal per perimeter pad, %g mm long (L) and %g mm wide (b), from the board to A3."
        % (mid(row["D"]), mid(row["E"]), row["A3"], a[2], mid(row["D2"]), mid(row["E2"]), mid(row["L"]), mid(row["b"])),
        "- Height: %s." % check_models.height_phrase(row["A"][0]),
        "- Datasheet body (L x W x H): %g x %g x %g mm" % (mid(row["D"]), mid(row["E"]), mid(a)),
        "- Datasheet range (L x W x H): %s x %s x %s mm" % (rng(row["D"]), rng(row["E"]), rng(a)),
        "- Deviation from nominal (L, W, H): +0.000, +0.000, %+.3f mm" % (a[2] - mid(a)),
        "- Max part height on the land: unknown",
        "- Body represents parts up to: %g mm (A, the stated maximum)" % a[2],
        "- Entries without height evidence: %d of %d" % (n_rows, n_rows),
        "- Height evidence: `%s.step.heights.json`, one row per part entry; per-part heights are not extracted, so every row is unknown and counted." % land, "",
        "## Review", "",
        "- Reviewed: TO BE FILLED.", "",
    ]
    return "\n".join(lines)


def evidence(data):
    out = ["# Espressif chip QFN package drawings — evidence record", "",
           "Source of the generated QFN bodies in `../models/` (RFC-035 library sweep), from `tools/model_data/espressif_qfn.json`. "
           + data["_provenance"]["rule"], "", "## Documents", ""]
    for k, d in sorted(data["documents"].items()):
        out.append("- %s: <%s>, served SHA-256 `%s`." % (d["revision"], d["url"], d["sha256_served"]))
    out += ["", "## Facts used (mm, [min, typ, max]; null = basic dimension only)", ""]
    for land, r in sorted(data["lands"].items()):
        out.append("- `%s` (%s, %s p. %d): A %s, A3 %s ref, D %s, E %s, D2 %s, E2 %s, b %s, L %s, e %s.%s" % (
            land, data["documents"][r["doc"]]["revision"], r["fig"], r["page"], r["A"], r["A3"], r["D"], r["E"], r["D2"], r["E2"],
            r["b"], r["L"], r["e"], " " + r["note"] if r.get("note") else ""))
    return "\n".join(out) + "\n"


def heights_text(land, rows):
    head = json.dumps({"land": land})[:-1]
    body = ",\n".join("  " + json.dumps(r, ensure_ascii=False) for r in rows)
    return head + ', "rows": [\n' + body + ("\n" if rows else "") + "]}\n"


def record_chip(fq, land, row, doc, body_spec, data, n_rows, evidence_name):
    """The record for a chip maker's QFN land outside lib/qfn."""
    sha = hashlib.sha256(data).hexdigest()
    a = row["A"]
    z0 = a3_of(row) if row["A3"] is not None else mid(row["A1"])
    lines = [
        "# %s.step — provenance" % land, "",
        "The 3D body bound to `%s` by its `model \"models/%s.step\"` clause." % (fq, land),
        "The bullets marked (checked) are read by `tools/check_models.py`; change them only with the file.", "",
        "## Source", "",
        "- Kind: generated by `tools/gen_qfn_models.py` with `tools/gen_models.py` (%s) from %s's own package outline." % (gen_models.VERSION, doc["manufacturer"]),
        (("- Drawing: %s, %s, page %d, the copy vendored as `%s` (SHA-256 `%s`). %s Evidence `../docs/%s`."
          % (doc["revision"], row["fig"], row["page"], doc["vendored"], doc["sha256"], doc["how_read"], evidence_name))
         if not doc.get("url") else
         ("- Drawing: %s, %s, page %d; <%s>; served SHA-256 `%s`; read and hashed, not vendored. %s Evidence `../docs/%s`."
          % (doc["revision"], row["fig"], row["page"], doc["url"], doc["sha256"], doc["how_read"], evidence_name))),
        "- Checks: the land's perimeter pad count (%d) and pad pitch (e %g mm) equal the drawing's." % (row["count"], row["e"]),
        "- Manufacturer model: %s" % row["maker_model"],
        "- KiCad model: %s" % row["kicad_note"],
        "- sha256: %s" % sha,
        gen_models.spec_line(body_spec), "",
    ]
    if row.get("note"):
        lines += ["- Note: " + row["note"], ""]
    lines += [
        "## Licence", "",
        "- Generated by this package; MIT like the package's other MIT-licensed files. Nothing of a third party's model is used.", "",
        "## Fit to the land (checked)", "",
        "- Body: moulded body %g x %g mm (D x E) from %s to %g mm (A max); %s and one terminal per perimeter pad, %g mm long (L) and %g mm wide (b), from the board to %g mm."
        % (mid(row["D"]), mid(row["E"]),
           ("the terminal thickness %g mm (%s)" % (z0, row["A3_text"])) if row["A3"] is not None
           else "the A1 stand-off %g mm (typ; the table gives no terminal thickness)" % z0,
           a[2], row.get("ep_text") or ("the exposed pad %g x %g mm (D2 x E2)" % (mid(row["D2"]), mid(row["E2"]))),
           mid(row["L"]), mid(row["b"]), z0),
        "- Height: %s." % check_models.height_phrase(a[0]),
        "- Datasheet body (L x W x H): %g x %g x %g mm" % (mid(row["D"]), mid(row["E"]), mid(a)),
        "- Datasheet range (L x W x H): %s x %s x %s mm" % (rng(row["D"]), rng(row["E"]), rng(a)),
        "- Deviation from nominal (L, W, H): +0.000, +0.000, %+.3f mm" % (a[2] - mid(a)),
        ("- Max part height on the land: %g mm" % a[2] if land == "FP_ESP32_PICO_V3"
         else "- Max part height on the land: unknown"),
        "- Body represents parts up to: %g mm (A, the stated maximum)" % a[2],
        "- Entries without height evidence: %d of %d" % (0 if land == "FP_ESP32_PICO_V3" else n_rows, n_rows),
        ("- Height evidence: `%s.step.heights.json`, Figure 14 A maximum." % land if land == "FP_ESP32_PICO_V3"
         else "- Height evidence: `%s.step.heights.json`, one row per part entry; per-part heights are not extracted, so every row is unknown and counted." % land), "",
        "## Review", "",
        "- Reviewed: TO BE FILLED.", "",
    ]
    return "\n".join(lines)


def evidence_chip(data):
    out = ["# Chip makers' QFN package outlines — evidence record", "",
           "Source of the generated QFN bodies named below (RFC-035 library sweep), from `tools/model_data/%s`. " % data["_file"]
           + data["_provenance"]["rule"], "", "## Documents", ""]
    for _, d in sorted(data["documents"].items()):
        out.append("- %s: %s; %s, SHA-256 `%s`. %s" % (d["manufacturer"], d["revision"],
                   ("vendored as `%s`" % d["vendored"]) if not d.get("url") else ("<%s>, read and hashed, not vendored" % d["url"]), d["sha256"], d["how_read"]))
    out += ["", "## Facts used (mm, [min, typ, max]; null = not printed)", ""]
    for land, r in sorted(data["lands"].items()):
        out.append("- `%s` (%s p. %d, %s): A %s, A1 %s, A3 %s, D %s, E %s, D2 %s, E2 %s, b %s, L %s, e %s.%s" % (
            land, data["documents"][r["doc"]]["manufacturer"], r["page"], r["fig"], r["A"], r["A1"],
            r["A3_text"] or "not given", r["D"], r["E"], r["D2"], r["E2"], r["b"], r["L"], r["e"], " " + r["note"] if r.get("note") else ""))
    return "\n".join(out) + "\n"


def bind(outputs, pkg, land):
    """Add the land's `model` clause to its (hand-written) source."""
    src = next(p for p in sorted((pkg / "src").rglob("*.cohdl"))
               if re.search(r"^(pub\s+)?footprint\s+%s\s*\{" % re.escape(land), p.read_text(encoding="utf-8"), re.M))
    text = outputs.get(src, src.read_bytes()).decode()
    if not text.startswith("// GENERATED"):
        m = re.search(r"^(pub\s+)?footprint\s+%s\s*\{.*?^\}" % re.escape(land), text, re.M | re.S)
        line = '    model "models/%s.step"' % land
        if line not in m.group(0):
            text = text[:m.start()] + m.group(0)[:-1].rstrip("\n") + "\n" + line + "\n}" + text[m.end():]
        outputs[src] = text.encode()


def build(pkg, land, row, doc, cohdl, outputs, make_record):
    item = next(i for i in doc["items"] if i.get("kind") == "footprint" and i["name"] == land)
    if land == "FP_ESP32_PICO_V3":
        check_pico_v3(item["footprint"], doc["items"] + doc.get("foreign", []), row)
    pads = perimeter(land, row, item["footprint"])
    eps = None
    if row.get("ep_solids") is False:
        eps = []  # the record says why the underside pads are not drawn
    elif "eps" in row:
        items = {i["fq"]: i for i in doc["items"] + [f for f in doc.get("foreign", []) if isinstance(f, dict)]}
        eps = land_eps(land, row, item["footprint"], items, pads)
    body_spec = spec(land, row, pads, eps)
    blob = gen_models.generate(body_spec)
    if len(blob) > check_models.MAX_MODEL_BYTES:
        body_spec["share_planes"] = True
        blob = gen_models.generate(body_spec)
    entries = check_models.all_entries(pkg, item["fq"], cohdl, own_doc=doc)
    rows = sorted(([*e, None, "per-part package height not extracted; the body is the drawing's maximum envelope"]
                   for e in entries), key=lambda r: (r[0], r[1] != "primary", r[3] or ""))
    if land == "FP_ESP32_PICO_V3":
        for entry in rows:
            if entry[2:4] != ["Espressif", "ESP32-PICO-V3"]:
                raise ValueError("recheck PICO-V3 height evidence for this ordering code")
            entry[4:] = [row["A"][2], "ESP32-PICO Series v1.5 p. 56 Fig. 14 A max"]
    base = pkg / "models" / (land + ".step")
    outputs[base] = blob
    outputs[base.with_name(base.name + ".md")] = make_record(item, body_spec, blob, len(rows)).encode()
    outputs[base.with_name(base.name + ".heights.json")] = heights_text(land, rows).encode()
    bind(outputs, pkg, land)
    print("%-36s %7d bytes, %d entries" % (land, len(blob), len(rows)))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--cohdl", default=str(ROOT / "target/debug/cohdl"))
    args = ap.parse_args()
    data = json.loads(DATA.read_text(encoding="utf-8"))
    doc = check_models.docs(PKG, args.cohdl)
    outputs = {}
    for land, row in sorted(data["lands"].items()):
        build(PKG, land, row, doc, args.cohdl, outputs,
              lambda item, body_spec, blob, n, land=land, row=row: record(land, row, data["documents"][row["doc"]], body_spec, blob, n))
    outputs[EVIDENCE] = evidence(data).encode()
    for path in CHIP_DATA:
        chip = json.loads(path.read_text(encoding="utf-8"))
        chip["_file"] = path.name
        # A file names one package and its evidence record, or each row names its own package
        # and the evidence record is that package's docs/<evidence_name>.
        groups = {}
        for land, row in sorted(chip["lands"].items()):
            package = row.get("package", chip["_provenance"].get("package"))
            groups.setdefault(package, {})[land] = row
        for package, lands in sorted(groups.items()):
            pkg = ROOT / "lib" / package
            ev = (ROOT / chip["_provenance"]["evidence"]) if "evidence" in chip["_provenance"] \
                else pkg / "docs" / chip["_provenance"]["evidence_name"]
            pdoc = check_models.docs(pkg, args.cohdl)
            for land, row in lands.items():
                build(pkg, land, row, pdoc, args.cohdl, outputs,
                      lambda item, body_spec, blob, n, land=land, row=row, ev=ev: record_chip(
                          item["fq"], land, row, chip["documents"][row["doc"]], body_spec, blob, n, ev.name))
            used = {r["doc"] for r in lands.values()}
            outputs[ev] = evidence_chip(dict(chip, lands=lands, documents={k: v for k, v in chip["documents"].items() if k in used})).encode()
    outputs = check_models.stamp_reviews(outputs)  # each record names its review batch
    stale = [p for p, b in outputs.items() if not p.is_file() or p.read_bytes() != b]
    if args.check:
        if stale:
            sys.exit("generated QFN bodies are stale:\n  " + "\n  ".join(str(p.relative_to(ROOT)) for p in stale))
    else:
        for p in stale:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(outputs[p])
    print("%s (%d files differ)" % ("checked" if args.check else "wrote", len(stale)))


if __name__ == "__main__":
    main()
