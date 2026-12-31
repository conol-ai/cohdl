"""Two antenna modules from the dimensioned top views and land drawings.

Called by gen_module_models.py. The WROOM-32E model in the KiCad library
still fails the seating test. No component from it is installed or moved.
Optional independent XY cross-check (gmsh): python3 -I tools/esp32_drawing.py FILE.step
"""
import hashlib
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_models  # noqa: E402
import gen_models  # noqa: E402

W32 = "FP_ESP32_WROOM_32E"
W06 = "FP_ESP8685_WROOM_06"
DRAWINGS = {
    W32: {
        "name": "ESP32-WROOM-32E",
        "document": "ESP32-WROOM-32E & WROOM-32UE v2.1, Figs. 10 and 13, pp. 40, 43",
        "file": "esp32-wroom-32e_esp32-wroom-32ue_datasheet_en.pdf",
        "sha": "4c7a345d1c1bfec34c38665639e39a7f43b79a35a12f6adcc2c7c0f83850f8b8",
        "size": [18, 25.5, 3.10], "pcb": 0.8, "y": [-14.5, 11],
        "shield": [[-7.9, 7.9], [-7.65, 9.95]], "antenna": 6.19, "radius": 0.275,
        "parts": ["H4", "N4", "N8", "N16"],
        "basis": ("The 7.49 from the antenna end to pad 1 and 25.50 total depth give "
                  "−7.01 − 7.49 = −14.50 through +11.00. The 15.80 × 17.60 shield "
                  "ends 1.05 from the lower end. Its centred X position is checked "
                  "against the manufacturer's standalone drawing in plan. The bottom "
                  "row's nominal centres differ by 0.005 mm from the rounded land centres."),
    },
    W06: {
        "name": "ESP8685-WROOM-06",
        "document": "ESP8685-WROOM-06 v1.1, Figs. 10-1 and 11-1, pp. 32–33",
        "file": "esp8685-wroom-06_datasheet_en.pdf",
        "sha": "dabada3f19f42e3bf3df1b8bf35d58b0884ed1f4899a847dabc6d9da3aa9acec",
        "size": [15.8, 20.3, 2.70], "pcb": 1.0, "y": [-10.15, 10.15],
        "shield": [[-6.17, 6.18], [-3.93, 6.22]], "antenna": 5.57, "radius": 0.35,
        "parts": ["H2", "H4"],
        "basis": ("Pin 1 is 14.20 from the bottom: −4.05 + 14.20 = 10.15. "
                  "The 12.35 × 10.15 shield ends at x = 7.90 − 1.72 and "
                  "y = 10.15 − 2.80 − 1.13. The 0.70 × 1.00 inner land and the "
                  "second pad down on the right both carry number 20."),
    },
}
STEP = "https://www.espressif.com/sites/default/files/3dmodel/ESP32-WROOM-32E_20210903_0.STEP"
STEP_SHA = "61d2387d13ad6bb6889a490e8c7e621853620a148d3fdaec9d6de667b060e863"


def projection(land):
    """One (pad, x, y, width, depth) per copper feature. Keep repeated numbers."""
    if land == W32:
        for i in range(14):
            y = -7.01 + i * 1.27
            yield 1 + i, -8.75, y, 1.5, .9
            yield 38 - i, 8.75, y, 1.5, .9
        for i in range(10):
            yield 15 + i, -5.72 + i * 1.27, 10.75, .9, 1.5
        for i in range(3):
            for j in range(3):
                yield 39, -2.9 + 1.4 * i, -.69 + 1.4 * j, .9, .9
    elif land == W06:
        for i in range(7):
            y = -4.05 + 1.4 * i
            yield 1 + i, -7.315, y, 2.17, 1
            yield 21 - i, 7.315, y, 2.17, 1
            yield 8 + i, -5.4 + 1.8 * i, 8.925, 1, 3.45
        yield 20, 3.53, 3.27, .7, 1
        for i in range(3):
            for j in range(3):
                yield 22, -.895 + 1.075 * i, 1.805 + .995 * j, .6, .6
    else:
        raise ValueError(land)


def check_antenna(land, fp, width, ymin, depth):
    """Check the whole approved keepout, including the copper and component bans."""
    keep, = fp["keepouts"]
    box = keep["region"]
    prohibited = {"tracks", "vias", "pads", "copper_pours", "components"}
    dims = [float(v) for v in box["at"] + box["size"]]
    if (box["shape"] != "rect" or keep["layers"] != "all_copper"
            or set(keep["prohibits"]) != prohibited
            or dims != [0, round(ymin + depth / 2, 5), width, depth]):
        raise ValueError(f"{land}: antenna keepout changed")


def check(land, fp, pads):
    d = DRAWINGS[land]

    def key(n, *vals):
        return (int(n), *(round(v, 6) for v in vals))

    rects = check_models.pad_rects(fp, pads)
    got = sorted(key(p["number"], float(p["x"]), float(p["y"]), x1 - x0, y1 - y0)
                 for p, (x0, x1, y0, y1) in zip(fp["pads"], rects, strict=True))
    if got != sorted(key(*row) for row in projection(land)):
        raise ValueError(f"{land}: land pattern disagrees with {d['document']}")
    width, depth, _ = d["size"]
    ymin, ymax = d["y"]
    antenna = d["antenna"]
    check_antenna(land, fp, width, ymin, antenna)
    if (abs(ymax - ymin - depth) > .00001 or min(p[2] for p in rects) <= ymin + antenna
            or d["shield"][1][0] <= ymin + antenna):
        raise ValueError(f"{land}: check the antenna projection and contacts")


def edges(land):
    """Ordered from upper left, down the left, across the bottom and up the right.

    Each tuple gives edge direction, pitch position, width and depth.
    The plated edges are simplified as solid terminal-coloured regions.
    """
    if land == W32:
        for i in range(14):
            yield "left", -7.01 + i * 1.27, .90, .85
        for i in range(10):
            yield "bottom", -5.715 + i * 1.27, .90, .85
        for i in range(14):
            yield "right", 9.50 - i * 1.27, .90, .85
    else:
        for i in range(7):
            yield "left", -4.05 + i * 1.40, 1., .75
        for i in range(7):
            yield "bottom", -5.40 + i * 1.80, 1., 2.80
        for i in range(7):
            yield "right", 4.35 - i * 1.40, 1., .75


def spec(land):
    d = DRAWINGS[land]
    half = d["size"][0] / 2
    ymin, ymax = d["y"]
    h, r = d["pcb"], d["radius"]
    xmax = {"left": [-half, ymax], "bottom": [half, ymax], "right": [half, ymin]}
    rim = [[-half, ymin]]
    contacts = []
    last = None
    for side, pos, width, depth in edges(land):
        if side != last and last is not None:
            rim.append(xmax[last])
        last = side

        def point(u, v, side=side, pos=pos):
            x, y = {"left": (-half + v, pos + u), "bottom": (pos + u, ymax - v),
                    "right": (half - v, pos - u)}[side]
            return [round(x, 6), round(y, 6)]

        cut = [point(-width / 2, 0), point(-width / 2, depth),
               point(width / 2, depth), point(width / 2, 0)]
        rim.extend(cut)
        recess = [point(r * math.cos(math.pi * i / 8), r * math.sin(math.pi * i / 8))
                  for i in range(9)]
        contacts.append({"kind": "prism", "polygon": cut + recess, "z": [0, h], "color": "gold"})
    rim.append(xmax["right"])
    shield = d["shield"]
    body = {"kind": "prism", "polygon": rim, "z": [0, h], "color": "pcb"}
    can = {"kind": "box", "x": shield[0], "y": shield[1], "z": [h, round(d["size"][2] + .15, 4)],
           "color": "steel"}
    # Slanted walls: use vertex origins. v1.3 plane-sharing would
    # emit construction points outside the outline at these cuts.
    return {"name": land, "solids": [body, can] + contacts}


def cross_check(path):
    """Verify the inferred X datum and contact positions. Do not seat this STEP."""
    import measure_models  # optional gmsh dependency
    if hashlib.sha256(path.read_bytes()).hexdigest() != STEP_SHA:
        raise ValueError(f"expected {STEP}")
    model = measure_models.measure(str(path), [-9, -11, 0], [0, 0, 0])
    raw = model["overall"]
    if model["solids"] != 218 or abs(raw[4] - .09929) > 1e-5:
        raise ValueError("unexpected raw WROOM-32E model")
    d = DRAWINGS[W32]
    for (_, measured), expected in zip(model["parts"][:2], [[-9, 9] + d["y"], d["shield"][0] + d["shield"][1]]):
        if any(abs(a - b) > .0002 for a, b in zip(measured, expected)):
            raise ValueError("substrate or shield projection")
    contacts = [p for _, p in model["parts"] if abs(p[4] - raw[4]) < .001]
    for n, x, y, _, _ in projection(W32):
        if n <= 14:
            x += .175
        elif n <= 24:
            # The source's bottom row has +0.009888 mm X shift
            # relative to the symmetric dimension 9 − 3.285. Track
            # it explicitly instead of moving the generated row.
            x, y = x + .005 + .009888, y - .175
        elif n <= 38:
            x -= .175
        hits = [p for p in contacts if abs(x - (p[0] + p[1]) / 2) < .0002
                and abs(y - (p[2] + p[3]) / 2) < .0002]
        if len(hits) != 1:
            raise ValueError(f"contact mismatch at pin {n}: {x}, {y}")
        contacts.remove(hits[0])
    if contacts:
        raise ValueError("unmatched contacts")
    print("WROOM-32E: XY only, board, can and 47 contact centres checked. Raw z =", raw[4])


def rows_for(land, entries):
    d = DRAWINGS[land]
    mpns = {d["name"] + "-" + suffix for suffix in d["parts"]}
    if not entries or any(mfr != "Espressif" or mpn not in mpns for _, _, mfr, mpn in entries):
        raise ValueError(f"{land}: unverified variant")
    maximum = round(d["size"][2] + .15, 4)
    return sorted(([*e, maximum, d["document"] + ", maximum overall height"] for e in entries),
                  key=lambda r: (r[0], r[1] != "primary", r[3]))


def record(land, body, blob, count):
    d = DRAWINGS[land]
    dim = " x ".join(f"{v:g}" for v in d["size"])
    intervals = " x ".join(f"{v - .15:g}..{v + .15:g}" for v in d["size"])
    maximum = round(d["size"][2] + .15, 4)
    xy = (f"""
- Independent XY check: <{STEP}>, SHA-256 `{STEP_SHA}`. Run `python3 -I tools/esp32_drawing.py FILE.step` with gmsh 4.15.2. Translate by (−9, −11, 0), then reflect Y. The substrate, can, both 14-contact side rows and nine thermal centres agree in plan within 0.0002 mm. All ten bottom contacts are shifted +0.009888 mm in X from Fig. 13 (±5.715 mm). The checker accounts for the measured shift. The generated body follows Fig. 13. Lowest Z remains +0.09929 mm. Neither that height nor the library's floating placement is used. This new body uses the manufacturer's dimensioned side view from the seating plane.""" if land == W32 else "")
    return f"""# {land}.step — provenance

The 3D body for `espressif_esp32::{land}`.

## Source

- Kind: generated by `tools/gen_module_models.py` with `tools/esp32_drawing.py` and `tools/gen_models.py` ({gen_models.version(body)}).
- Evidence: Espressif {d['document']}. <https://documentation.espressif.com/{d['file']}>, SHA-256 `{d['sha']}`.{xy}
- sha256: {hashlib.sha256(blob).hexdigest()}
{gen_models.spec_line(body)}

## Licence

- Generated from dimensions, MIT. No third-party CAD files are included.

## Fit to the land (checked)

- {d['basis']} The antenna occupies the upper {d['antenna']} mm of the module at −Y. Its trace, the underside thermal islands and internal components are omitted.
- The substrate is {d['pcb']} mm thick. {len(body['solids']) - 2} edge terminations use polygonal half holes of radius {d['radius']} mm. Gold areas identify the edge contacts through the thickness. They simplify the different copper widths on the two faces and do not represent plating thickness.
- Datasheet body (L x W x H): {dim} mm
- Datasheet range (L x W x H): {intervals} mm
- Deviation from nominal (L, W, H): +0.000, +0.000, +0.150 mm
- Height: {check_models.height_phrase(d["size"][2] - .15)}.
- Max part height on the land: {maximum:g} mm
- Body represents parts up to: {maximum:g} mm
- Entries without height evidence: 0 of {count}
- Height evidence: `{land}.step.heights.json`.

## Review

- Reviewed: TO BE FILLED.
"""


if __name__ == "__main__":
    cross_check(Path(sys.argv[1]))
