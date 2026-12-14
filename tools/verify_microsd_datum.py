"""Replay the 693070010811 registration using Würth's original footprint.

Usage: python3 -I tools/verify_microsd_datum.py FILE.kicad_mod [--cohdl PATH]
The pinned source is linked from the part's drawn-outline.evidence.md.
No vendor geometry is bundled. The STEP file is neither needed nor read.
"""
import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_models  # noqa: E402
from gen_esp32_footprints import child, children, parse_sexp  # noqa: E402

LAND = "FP_MicroSD_Wurth_693070010811"
SHA = "76ec0981181c0dfcf7652441f903105210b62c3e7676bb6e70bc47dd78edfb38"


def land_xy(point):
    x, y = map(float, point[1:3])
    return round(-x, 5), round(-3.70 - y, 5)


def verify(path, cohdl):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError(f"expected the footprint with SHA-256 {SHA}")
    src = parse_sexp(path)
    doc = check_models.docs(ROOT / "lib/@contrib/sd-card", cohdl)
    fp, = [it["footprint"] for it in doc["items"] if it.get("name") == LAND]
    pads = {p["fq"]: p["pad"] for p in doc["items"] if p.get("kind") == "pad"}
    have = []
    for pad, rect in zip(fp["pads"], check_models.pad_rects(fp, pads), strict=True):
        have.append((pad["number"], float(pad["x"]), float(pad["y"]),
                     round(rect[1] - rect[0], 5), round(rect[3] - rect[2], 5)))

    def field(node, tag):
        return child(node, tag, LAND, required=True)

    want = []
    for p in children(src, "pad"):
        pin = {"MP1": "G2", "MP2": "G1"}.get(p[1], p[1])
        if p[2:4] != ["smd", "rect"] or float(field(p, "at")[3]) != 180:
            raise ValueError(f"unexpected source geometry on pad {p[1]}")
        want.append((pin, *land_xy(field(p, "at")), *map(float, field(p, "size")[1:3])))
    if len(want) != 10 or sorted(have) != sorted(want):
        raise ValueError("pin, position or size mismatch")
    poly = [(-5.43, -9.65), (5.43, -9.65), (5.43, -4.35),
            (6.73, -3.35), (6.73, 2.25), (-5.43, 2.25)]
    fab = [sorted(land_xy(field(e, t)) for t in ("start", "end"))
           for e in children(src, "fp_line") if field(e, "layer")[1] == "F.Fab"]
    if sorted(fab) != sorted(sorted(pair) for pair in zip(poly, poly[1:] + poly[:1])):
        raise ValueError("check the side wing in the fabrication layer")
    court, = [e for e in children(src, "fp_rect") if field(e, "layer")[1] == "F.CrtYd"]
    lo, hi = (land_xy(field(court, tag)) for tag in ("start", "end"))
    ref = [min(-6.35, lo[0]), max(6.35, hi[0]), min(-10.875, lo[1]), max(1.625, hi[1])]
    x, y = map(float, fp["courtyard"]["at"])
    w, h = map(float, fp["courtyard"]["size"])
    if ref != [round(v, 5) for v in (x - w/2, x + w/2, y - h/2, y + h/2)]:
        raise ValueError("courtyard must preserve the previous and manufacturer clearances")
    print("10 pads, 6 fabrication edges, courtyard union and card direction agree.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("path", type=Path)
    ap.add_argument("--cohdl", default=str(ROOT / "target/debug/cohdl"))
    args = ap.parse_args()
    verify(args.path, args.cohdl)
