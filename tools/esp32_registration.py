"""Register Espressif's standalone module STEP measurements on the compiled lands.

No board transforms are inferred from a rendered image. The dimensions in
esp32_data/registered_modules.json use the vendor drawings and two axes of
the contact arrays. Recheck the source solids locally with
`python3 -I tools/esp32_registration.py DIRECTORY` and gmsh 4.15.2. Use the
unmodified files named at the URLs in the ledger. No network in this tool.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_models  # noqa: E402
import gen_models  # noqa: E402

DATA = ROOT / "tools/esp32_data/registered_modules.json"
C5 = "FP_ESP32_C5_MINI_1"
S3 = "FP_ESP32_S3_WROOM_1"


def load():
    records = json.loads(DATA.read_text(encoding="utf-8"))
    for name, m in records.items():
        if not m["document"].startswith("https://"):
            if hashlib.sha256((ROOT / m["document"]).read_bytes()).hexdigest() != m["document_sha256"]:
                raise ValueError(f"{name}: unexpected drawing revision")
    return records


def remeasure(directory):
    import measure_models  # optional gmsh dependency, never imported by the generator
    for name, m in load().items():
        path = directory / m["url"].rsplit("/", 1)[1]
        if not path.is_file():
            path = path.with_suffix(".step")
        if hashlib.sha256(path.read_bytes()).hexdigest() != m["sha256"]:
            raise ValueError(f"{name}: wrong manufacturer STEP")
        src = measure_models.measure(str(path), m["offset"], m["rotate"])
        # Bottom metallisation on the contact plane only. The small
        # antenna-end solids lower down on C5 are not mating contacts.
        plane = {C5: -0.00071, S3: 0.0}[name]
        contacts = sorted(b for _, b in src["parts"] if abs(b[4] - plane) < 1e-6)
        if (src["solids"] != m["solids"] or src["overall"] != m["overall"]
                or src["parts"][:2] != m["parts"] or contacts != m["contacts"]):
            raise ValueError(f"{name}: measured extents changed")
        print(name, src["solids"], "solids,", len(contacts), "contact boxes")


def match(name, m, footprint, pads):
    """Require a bijection and check the offsets left over after registration."""
    slab, can = [b for _, b in m["parts"]]
    width, depth, height = m["nominal"]
    if (abs(slab[1] - slab[0] - width) > 1e-5 or abs(slab[3] - slab[2] - depth) > 1e-5
            or abs(can[5] - height) > m["tolerance"][2]):
        raise ValueError(f"{name}: drawing and measured outline disagree")
    keep, = footprint["keepouts"]
    y = float(keep["region"]["at"][1])
    edge = y + float(keep["region"]["size"][1]) / 2
    if abs(can[2] - edge - m["antenna_gap"]) > 1e-5 or edge >= 0:
        raise ValueError(f"{name}: antenna end or shield inset changed")
    if name == C5:
        count, vias, first, thermal = 73, 0, (-7, -5.95), "61"
    elif name == S3:
        count, vias, first, thermal = 49, 12, (-8.75, -5.26), "41"
    else:
        raise ValueError(f"unreviewed contact layout {name}")
    boxes = m["contacts"]
    if (len(boxes), m["contact_count"], m["thermal_vias"]) != (count, count, vias):
        raise ValueError(f"{name}: contact count")
    assigned = set()
    holes = set()
    firsts = []
    for p, rect in zip(footprint["pads"], check_models.pad_rects(footprint, pads), strict=True):
        x, y = float(p["x"]), float(p["y"])
        pad = pads[p["pad"]]
        if pad.get("shape") == "circle" and pad.get("plating") == "plated_through_hole":
            if p["number"] != thermal or pad.get("drill") != {"round": "0.25"}:
                raise ValueError(f"{name}: unexpected via")
            holes.add((x, y))
            continue
        if p["number"] == "1":
            firsts.append((x, y))
        hits = [i for i, (x0, x1, y0, y1, *_) in enumerate(boxes)
                if min(rect[1], x1) > max(rect[0], x0) + 1e-6
                and min(rect[3], y1) > max(rect[2], y0) + 1e-6]
        if len(hits) != 1 or hits[0] in assigned:
            raise ValueError(f"{name}: contact assignment at {p['number']}")
        i = hits[0]
        assigned.add(i)
        x0, x1, y0, y1, z0, z1 = boxes[i]
        dx, dy = abs(x - (x1 + x0) / 2), abs(y - (y1 + y0) / 2)
        if name == C5:
            valid = max(dx, dy) < 1e-5 and abs(z0 + .00071) < 1e-6
        elif p["number"] == thermal:
            valid = max(dx, dy) <= .006 and abs(z1 - .035) < 1e-5
        else:
            # A 1.50 mm PCB pad extends past a 0.85 mm castellation.
            # The displacement is normal to its edge and never along it.
            normal, along = (dx, dy) if abs(x) > 8 else (dy, dx)
            valid = along < 1e-5 and abs(normal - .175) < 1e-5 and abs(z1 - .8) < 1e-5
        if not valid or z1 <= z0 or abs(z0) > .001:
            raise ValueError(f"{name}: contact offset at {p['number']}")
    if (firsts != [first] or len(assigned) != count or len(holes) != vias
            or len(footprint["pads"]) != count + vias):
        raise ValueError(f"{name}: contact coverage, thermal vias or pin 1")


def spec(name, m):
    """Keep measured contact outlines. Use the drawing's upper height."""
    slab, can = [b for _, b in m["parts"]]
    maximum = round(m["nominal"][2] + m["tolerance"][2], 4)

    def box(b, z0, z1, colour):
        return {"kind": "box", "x": b[:2], "y": b[2:4], "z": [z0, z1], "color": colour}

    # On S3 the shield spans the top copper layer (0.035 mm). Seat its
    # simplified box on the substrate, keeping the edge terminals visible.
    solids = [box(slab, slab[4], slab[5], "pcb"),
              box(can, slab[5], maximum, "steel")]
    for b in m["contacts"]:
        solids.append(box(b, 0, slab[4], "gold"))
        if b[5] > slab[5]:
            solids.append(box(b, slab[5], b[5], "gold"))
    return {"name": name, "solids": solids, "share_planes": True}


def with_heights(name, m, rows):
    # Do not quietly extend the table to a different part on the same land.
    prefix = name[3:].replace("_", "-") + "-"
    for row in rows:
        if row[2] != "Espressif" or not (row[3] or "").startswith(prefix):
            raise ValueError(f"{name}: check the manufacturer and variant of {row[3]}")
    maximum = round(m["nominal"][2] + m["tolerance"][2], 4)
    return [row[:4] + [maximum, m["drawing"] + ", maximum module height"] for row in rows]


def record(name, m, body, blob, rows):
    dim, tol = m["nominal"], m["tolerance"]
    maximum = round(dim[2] + tol[2], 4)
    slab, can = [b for _, b in m["parts"]]
    xyz = " x ".join("%g" % n for n in dim)
    bounds = " x ".join("%g..%g" % (n - t, n + t) for n, t in zip(dim, tol))
    via = ("The 12 thermal vias are separate holes. The 40 edge contacts are offset 0.175 mm "
           "normal to the PCB pad row. The nine thermal islands differ by up to 0.006 mm per axis."
           if name == S3 else "The 73 centre pairs coincide. The hidden contacts are checked numerically.")
    evidence = m["drawing"]
    return f"""# {name}.step — provenance

The 3D body for `espressif_esp32::{name}`.

## Source

- Kind: generated by `tools/gen_esp32_models.py` with `tools/gen_models.py` ({gen_models.version(body)}) and `tools/esp32_registration.py`.
- Drawing: {evidence}, `{m['document']}`, SHA-256 `{m['document_sha256']}`.
- Manufacturer model: <{m['url']}>, SHA-256 `{m['sha256']}`, {m['bytes']} bytes, {m['solids']} solids. Standalone STEP, measured with `tools/measure_models.py` (Gmsh 4.15.2).
- Measurement: `tools/esp32_data/registered_modules.json` records the substrate, shield and contact bounds. No vendor CAD is included.
- sha256: {hashlib.sha256(blob).hexdigest()}
{gen_models.spec_line(body)}

## Licence

- Generated for this package under MIT from dimensional facts. No redistribution rights for the manufacturer's file are assumed.

## Frame

- {m['registration']} Translation before reflecting Y is {m['offset']} mm. No rotations. This transform was solved from the drawing and contacts, independent of KiCad library transforms.
- The measured substrate spans x {slab[0]}..{slab[1]} and y {slab[2]}..{slab[3]} mm. The raw Z range is {m['overall'][4]}..{m['overall'][5]} mm. Bottom contacts seat at z = 0.
- The shield spans x {can[0]}..{can[1]} and y {can[2]}..{can[3]} mm. Its nearest edge is {m['antenna_gap']} mm from the antenna keepout. Its height extends to the drawing maximum.
- Every one of the {m['contact_count']} contact rectangles matches exactly one pad. {via} Bounding boxes simplify plating, castellations and shield details. No antenna trace or hidden components are reproduced.

## Fit to the land (checked)

- Datasheet body (L x W x H): {xyz} mm
- Datasheet range (L x W x H): {bounds} mm
- Deviation from nominal (L, W, H): +0.000, +0.000, +{tol[2]:.3f} mm
- Height: {check_models.height_phrase(dim[2] - tol[2])}.
- Max part height on the land: {maximum:g} mm
- Body represents parts up to: {maximum:g} mm
- Entries without height evidence: 0 of {len(rows)}
- Height evidence: `{name}.step.heights.json`.

## Review

- Reviewed: TO BE FILLED.
"""


if __name__ == "__main__":
    remeasure(Path(sys.argv[1]))
