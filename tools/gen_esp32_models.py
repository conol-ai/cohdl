"""Generated 3D bodies for the @espressif/esp32 module lands (RFC-035 rung 4).

Usage: python3 -I tools/gen_esp32_models.py [--check] [--cohdl target/debug/cohdl]

Espressif publishes a 3D model for most modules, under a licence that permits
redistribution, but every one exceeds the 1 MB package size policy (RFC-035
open question 5). So each land gets a generated body built from the real
body's measured extents (tools/esp32_data/model_measurements.json, written by
tools/measure_models.py from Espressif's files): a PCB slab across the whole
module and the shield can on top of it, the antenna end left bare. Nothing of
Espressif's geometry is copied; only its extents are used.

Standalone C5 and S3 downloads use a different, fully checked path. See
esp32_registration.py for contact registration and datasheet limits.

Frame: Espressif's STEP origins are not our land origins. Each measurement was
taken through the `(model …)` transform of Espressif's own footprint for the
module, which our generated footprints reproduce coordinate for coordinate.
A land is modelled only when that transform lands the real body cleanly:
seated at z = 0 (within the 0.07 mm of copper and paste some models carry
below the board), inside the courtyard, over every pad, with the shield can
clear of the antenna keepout. Otherwise the land stays pending and its reason
is printed. The transform is recorded in each body's record; the generated
body itself needs none (`model` clauses carry no transform).

Writes lib/@espressif/esp32/models/<land>.step, .step.md and .step.heights.json,
and tools/esp32_data/model_lands.json, which tools/gen_esp32_footprints.py
reads to emit the `model` clauses.
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_models  # noqa: E402
import esp32_registration  # noqa: E402
import gen_models  # noqa: E402

PACKAGE = ROOT / "lib/@espressif/esp32"
MEASUREMENTS = ROOT / "tools/esp32_data/model_measurements.json"
LANDS = ROOT / "tools/esp32_data/model_lands.json"
REPO = "https://github.com/espressif/kicad-libraries"
COMMIT = "d5b68fd9269c639b3a60681e00b91df33b4db4a3"
FOOTPRINT_PIN = "1dfc3110895c9cd62daf332f49c49ee0ee200831"
SEAT_TOL = 0.07
POLICY = ("manufacturer model exists and permits redistribution; not vendored because it exceeds the "
          "package size policy")


def r3(v):
    return round(v, 3)


def split(model):
    """(slab, can, taller) boxes [x0, x1, y0, y1, z0, z1] from the measured parts."""
    parts = model["parts"]
    slab = parts[0][1]
    standing = [p[1] for p in parts[1:] if p[1][4] >= slab[5] - 0.05]
    if not standing:
        return slab, None, []
    can = max(standing, key=lambda b: ((b[1] - b[0]) * (b[3] - b[2]), b[5]))
    taller = [b for b in standing if b[5] > can[5] + 0.01]
    return slab, can, taller


def classify(land, model, footprint, pads):
    """(class, reason): 'same frame', 'recorded transform' or 'unresolvable'."""
    slab, can, taller = split(model)
    overall = model["overall"]
    if abs(overall[4]) > SEAT_TOL:
        return "unresolvable", "Espressif's transform puts the body's lowest point at z = %.3f mm, not on the board" % overall[4]
    if can is None:
        return "unresolvable", "no shield can or body stands on the PCB slab"
    if taller:
        return "unresolvable", "%d part(s) stand taller than the can; the two-box body cannot represent them" % len(taller)
    ct = footprint["courtyard"]
    cx, cy = (float(v) for v in ct["at"])
    cw, ch = (float(v) for v in ct["size"])
    if slab[0] < cx - cw / 2 - 0.01 or slab[1] > cx + cw / 2 + 0.01 or slab[2] < cy - ch / 2 - 0.01 or slab[3] > cy + ch / 2 + 0.01:
        return "unresolvable", "the body leaves the courtyard"
    # Use the same rotation, circle and annulus rules as the independent guard.
    for placed, (x0, x1, y0, y1) in zip(footprint["pads"], check_models.pad_rects(footprint, pads), strict=True):
        if not (x1 > slab[0] and x0 < slab[1] and y1 > slab[2] and y0 < slab[3]):
            return "unresolvable", "pad %s is off the body" % placed["number"]
    for keepout in footprint.get("keepouts") or []:
        region = keepout["region"]
        kx, ky = (float(v) for v in region["at"])
        kw, kh = (float(v) for v in region["size"])
        if not (can[1] <= kx - kw / 2 + 0.01 or can[0] >= kx + kw / 2 - 0.01 or
                can[3] <= ky - kh / 2 + 0.01 or can[2] >= ky + kh / 2 - 0.01):
            return "unresolvable", "the shield can covers the antenna keepout: the body is turned"
    if abs(can[5] - overall[5]) > 0.005 or max(abs(slab[i] - overall[i]) for i in range(4)) > 0.005:
        return "unresolvable", "slab and can do not reach the body's measured extents"
    identity = model["offset"] == [0.0, 0.0, 0.0] and model["rotate"] == [0.0, 0.0, 0.0]
    return ("same frame" if identity else "recorded transform"), ""


def spec(land, model):
    slab, can, _ = split(model)
    top = r3(slab[5])
    return {"name": land, "solids": [
        {"kind": "box", "x": [r3(slab[0]), r3(slab[1])], "y": [r3(slab[2]), r3(slab[3])], "z": [0, top], "color": "pcb"},
        {"kind": "box", "x": [r3(can[0]), r3(can[1])], "y": [r3(can[2]), r3(can[3])], "z": [top, r3(can[5])], "color": "metal"},
    ]}


def docs(cohdl):
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "docs.json"
        subprocess.run([str(cohdl), "docs", str(PACKAGE), "--out", str(out)], check=True, capture_output=True)
        return json.loads(out.read_text())


def entries(doc, fq):
    rows = []
    for item in doc["items"]:
        if item.get("kind") != "part":
            continue
        primary = item["part"]["primary"]
        for role, entry in [("primary", primary)] + [("alt", a) for a in item["part"].get("alts", [])]:
            if entry.get("footprint", primary.get("footprint")) != fq:
                continue
            fields = {f["name"]: f["value"] for f in entry["fields"]}
            rows.append([item["name"], role, fields.get("mfr"), fields.get("mpn"), None,
                         "Espressif module datasheet for this MPN not vendored; height tolerance not on record"])
    rows.sort(key=lambda r: (r[0], r[1] != "primary", r[3] or ""))
    return rows


def heights_text(land, rows):
    head = json.dumps({"land": land}, ensure_ascii=False)[:-1]
    body = ",\n".join("  " + json.dumps(r, ensure_ascii=False) for r in rows)
    return head + ', "rows": [\n' + body + ("\n" if rows else "") + "]}\n"


def mm(v):
    return "%.3f" % v


def record(land, model, cls, body_spec, data, rows):
    slab, can, _ = split(model)
    o = model["overall"]
    sha = __import__("hashlib").sha256(data).hexdigest()
    h = can[5]
    off, rot = model["offset"], model["rotate"]
    lines = [
        "# %s.step — provenance" % land, "",
        "The 3D body bound to `espressif_esp32::%s` by its `model \"models/%s.step\"` clause." % (land, land),
        "The bullets marked (checked) are read by `tools/check_models.py`; change them only with the file.", "",
        "## Source", "",
        "- Kind: generated by `tools/gen_esp32_models.py` with `tools/gen_models.py` (%s), from the measured extents of the manufacturer's body." % gen_models.VERSION,
        "- Manufacturer model: Espressif, <%s>, `3dmodels/espressif.3dshapes/%s` at commit `%s` (the same git blob at `%s`, the commit this land's footprint was generated from)." % (REPO, model["file"], COMMIT, FOOTPRINT_PIN),
        "- Manufacturer file sha256: %s (%d bytes, %d solids)." % (model["sha256"], model["bytes"], model["solids"]),
        "- Size policy: %s (%d bytes against 1,000,000; RFC-035 open question 5)." % (POLICY, model["bytes"]),
        "- Manufacturer licence: CC-BY-SA-4.0 with the KiCad library exception. Nothing of the file is redistributed; only its measured extents, facts about the part, are used.",
        "- sha256: %s" % sha,
        gen_models.spec_line(body_spec), "",
        "## Licence", "",
        "- The generated body is this package's own work, MIT like the rest of the package's MIT-licensed files.", "",
        "## Frame (checked by the measurement and by the guard)", "",
        "- Frame class: %s." % cls,
        "- Espressif's own footprint for this module places the model with `(offset (xyz %g %g %g)) (rotate (xyz %g %g %g))`; this land's pads are that footprint's, coordinate for coordinate, so the measurement applies that transform (KiCad's: offset + Rz(-rz)·Ry(-ry)·Rx(-rx)·p, 3D +y = board -y) and the generated body is written in the land frame. Its own `model` clause carries no transform." % tuple(off + rot),
        "- Seating: the manufacturer body's lowest point is at z = %s mm (copper and paste below the board); the generated body starts at z = 0." % mm(o[4]),
        "- Orientation: every pad lies on the PCB slab and the shield can is clear of the antenna keepout.", "",
        "## Fit to the land (checked)", "",
        "- Manufacturer body extents (land frame): x %s..%s, y %s..%s, z %s..%s mm." % tuple(mm(v) for v in o),
        "- Generated body: PCB slab x %s..%s, y %s..%s, z 0..%s mm; shield can x %s..%s, y %s..%s, z %s..%s mm (measured can bottom %s mm; the generated can rests on the slab)."
        % tuple(mm(v) for v in (slab[0], slab[1], slab[2], slab[3], slab[5], can[0], can[1], can[2], can[3], slab[5], can[5], can[4])),
        "- Datasheet body (L x W x H): %s x %s x %s mm" % (mm(slab[1] - slab[0]), mm(slab[3] - slab[2]), mm(h)),
        "- Datasheet row: the manufacturer's 3D model, measured (above); the module datasheet is not vendored.",
        "- Max part height on the land: unknown",
        "- Body represents parts up to: %s mm (the manufacturer model's height)" % mm(h),
        "- Entries without height evidence: %d of %d" % (len(rows), len(rows)),
        "- Height evidence: `%s.step.heights.json`, one row per part entry on the land; no module datasheet is vendored, so every row is unknown and counted." % land, "",
        "- Derivation proven by numbers, not by review: the body is built from the extents `tools/measure_models.py` measured on Espressif's file (sha256 above), recorded in `tools/esp32_data/model_measurements.json`; `tools/gen_esp32_models.py --check` re-derives it byte for byte, and the frame, seating and keepout lines above are checked by that measurement and by `tools/check_models.py`. No module datasheet is vendored, and the review below does not compare against one.", "",
        "## Review", "",
        "- Reviewed: TO BE FILLED.", "",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--cohdl", default=str(ROOT / "target/debug/cohdl"))
    args = parser.parse_args()
    meas = json.loads(MEASUREMENTS.read_text(encoding="utf-8"))["models"]
    registered = esp32_registration.load()
    if registered.keys() & meas.keys():
        sys.exit("multiple measurements for the same land")
    meas.update(registered)
    doc = docs(args.cohdl)
    prints = {i["name"]: i for i in doc["items"] if i.get("kind") == "footprint"}
    pads = {i["fq"]: i["pad"] for i in doc["items"] + doc.get("foreign", []) if i.get("kind") == "pad"}
    outputs, modelled, report = {}, [], []
    for land in sorted(meas):
        cls, reason = classify(land, meas[land], prints[land]["footprint"], pads)
        report.append((land, cls, reason))
        if cls == "unresolvable":
            if land in registered:
                sys.exit(f"{land}: registered module no longer fits: {reason}")
            continue
        if land in registered:
            esp32_registration.match(land, meas[land], prints[land]["footprint"], pads)
            body_spec = esp32_registration.spec(land, meas[land])
        else:
            body_spec = spec(land, meas[land])
        data = gen_models.generate(body_spec)
        rows = entries(doc, prints[land]["fq"])
        base = PACKAGE / "models" / (land + ".step")
        outputs[base] = data
        if land in registered:
            rows = esp32_registration.with_heights(land, meas[land], rows)
            text = esp32_registration.record(land, meas[land], body_spec, data, rows)
        else:
            text = record(land, meas[land], cls, body_spec, data, rows)
        outputs[base.with_name(base.name + ".md")] = text.encode()
        outputs[base.with_name(base.name + ".heights.json")] = heights_text(land, rows).encode()
        modelled.append(land)
    outputs[LANDS] = (json.dumps({"lands": modelled}, indent=1) + "\n").encode()
    outputs = check_models.stamp_reviews(outputs)  # each record names its review batch
    stale = [p for p, d in outputs.items() if not p.is_file() or p.read_bytes() != d]
    if args.check:
        if stale:
            sys.exit("stale generated ESP32 bodies:\n  " + "\n  ".join(map(str, stale)))
    else:
        (PACKAGE / "models").mkdir(exist_ok=True)
        for p in stale:
            p.write_bytes(outputs[p])
    for land, cls, reason in report:
        print("%-24s %s%s" % (land, cls, ": " + reason if reason else ""))
    print("%s %d bodies" % ("checked" if args.check else "wrote", len(modelled)))


if __name__ == "__main__":
    main()
