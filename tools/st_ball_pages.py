"""Checks for the small set of ST package tables transcribed from rendered pages.

Ordinary automatic reads continue to need inch corroboration. A page record
is tied to a document, an order-code set and a fully labelled grid. To
recheck the page readings with the original PDFs (no network needed):

    python3 -I tools/st_ball_pages.py /path/to/pdfs

Each file there should have the basename used by ST. A visual check of
the cited drawings is still necessary before signing a review.
"""

import argparse
from hashlib import sha256
import json
from math import isclose, sqrt
from pathlib import Path
import re
import subprocess
from urllib.parse import urlparse

import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import surface_packages as shapes  # noqa: E402

DATA = Path(__file__).resolve().parent / "model_data"
SYMBOLS = ("D", "E", "A", "A1", "b", "e")
ROW_NAMES = "ABCDEFGHJKLMNPRT"


def pitch(row):
    return row["e"][1]


def labelled_grid(row):
    """Apply the package drawing in the library top view. Return mm."""
    rule = row["reading"]
    cols, rows = rule["array"]
    missing = set(rule.get("omitted", []))
    xstep = ystep = pitch(row)
    offset = 0
    pattern = rule.get("layout", "grid")
    if pattern == "stagger-x":
        xstep /= 2
        ystep *= sqrt(3) / 2
    elif pattern == "stagger-y":
        xstep *= sqrt(3) / 2
        ystep /= 2
        # Fig. 84 locates the second row via G. In this top frame
        # A1 is half a pitch above it. Do not re-centre the array.
        offset = rule["G"] - row["E"][1] / 2 + (rows - 3) * ystep / 2
    elif pattern != "grid":
        raise ValueError("unknown ST ball grid")
    out = {}
    for j in range(rows):
        for i in range(cols):
            name = ROW_NAMES[j] + str(i + 1)
            if name in missing or (pattern != "grid" and (i + j) % 2):
                continue
            out[name] = (
                (i - (cols - 1) / 2) * xstep,
                (j - (rows - 1) / 2) * ystep + offset,
            )
    return out


def check_map(land, row, fp):
    expected = labelled_grid(row)
    if len(fp["pads"]) != len(expected) or len(expected) != int(
        re.search(r"\d+", row["code"])[0]
    ):
        raise ValueError(f"{land}: ball count does not agree with outline")
    for p in fp["pads"]:
        name = str(p["number"])
        target = expected.pop(name, None)
        if target is None or any(
            abs(float(p[k]) - v) > 0.00000051 for k, v in zip(("x", "y"), target)
        ):
            raise ValueError(f"{land}: ball {name} disagrees with labelled ST grid")
    if expected:
        raise ValueError(f"{land}: incomplete ball map")


def check_row(land, row, documents, entries):
    reading = row["reading"]
    if not row.get("note", "").strip() or not reading.get("page_facts"):
        raise ValueError(f"{land}: missing page evidence")
    if sorted({e[3] for e in entries}) != sorted(reading["mpns"]):
        raise ValueError(f"{land}: order codes changed, recheck package selection")
    if land.endswith("_DIE417") and any(
        not re.fullmatch(r"STM32L05[12]T[68]Y[67]TR", mpn) for mpn in reading["mpns"]
    ):
        raise ValueError(
            "DIE417: Y selects the standard package, check the ordering tables"
        )
    if (
        reading["sources"][0]["doc"] != row["doc"]
        or reading["sources"][0]["pages"] != row["pages"]
    ):
        raise ValueError(f"{land}: mismatched table reference")
    for src in reading["sources"]:
        document = documents[src["doc"]]
        if src["sha256"] != document["sha256_served"]:
            raise ValueError(f"{land}: drawing hash changed")
    for symbol in SYMBOLS:
        values = [v for v in row[symbol] if v is not None]
        if not values or min(values) <= 0 or values != sorted(values):
            raise ValueError(f"{land}: invalid {symbol} limits")
        if (
            symbol in reading["page_facts"]
            and row[symbol] != reading["page_facts"][symbol]["mm"]
        ):
            raise ValueError(f"{land}: mismatch with rendered {symbol} row")
    if row["A"][2] is None or row["A"][2] <= row["A1"][1 if row["A1"][1] else 2]:
        raise ValueError(f"{land}: check overall and ball height")
    for side in ("D", "E"):
        if side in reading.get("edge_check", {}):
            span, margin = reading["edge_check"][side]
            if not isclose(span + 2 * margin, row[side][1], abs_tol=0.0011):
                raise ValueError(f"{land}: check {side} against margins and pitch span")


def solids(land, row, centres, dx, dy, stand):
    """One symbolic A1 index in the top skin, with the envelope unchanged."""
    h = row["A"][2]
    body_z = stand
    layers = []
    if row["package"] == "bga":
        # UFBGA73 A2 is the carrier. Use the assembly's A max, not
        # a sum of thicknesses or the inconsistent inch total.
        body_z += row["reading"]["substrate"]
        layers.append(shapes.block(0, 0, dx, dy, stand, body_z, "pcb"))
    r = min(dx, dy) * 0.044
    layers.extend(
        shapes.marked_mould(dx, dy, h, body_z, -dx / 2 + 2 * r, -dy / 2 + 2 * r, r)
    )
    layers.append(
        {
            "kind": "balls",
            "at": centres,
            "diameter": row["b"][1],
            "z": [0, stand],
            "sides": 8,
            "color": "metal",
        }
    )
    return {
        "name": land,
        "solids": layers,
        "share_planes": True,
        "vertex_anchors": True,
    }


def compare_lines(name, lines, row):
    """Read only the metric cells on these already identified pages.

    This is a cross-check for a human-readable record, not a fallback
    inside the automatic table parser. Never repair a malformed number.
    """
    for sym in SYMBOLS:
        found = []
        for line in lines:
            line = re.sub(r"^\s*[øØ]\s*b", "b", line)
            tokens = re.sub(r"\(\d+\)", "", line).split()
            if not tokens or tokens[0] != sym or len(tokens) < 4:
                continue
            nums = tokens[1:4]
            if any(not re.fullmatch(r"[-–]|\d+(?:\.\d+)?", v) for v in nums):
                continue
            # Two WLCSP20 tables literally print 023 in the min column.
            # The typ ball is unambiguous. Keep the minimum unknown.
            if row["code"] == "WLCSP20" and sym == "b" and nums[0] == "023":
                nums[0] = "-"
            found.append([None if v in ("-", "–") else float(v) for v in nums])
        if found != [row[sym]]:
            raise ValueError(f"{name}: {sym}: expected {row[sym]}, found {found}")


def verify_pdf(doc, ref, directory, row):
    pdf = directory / Path(urlparse(doc["url"]).path).name
    if (
        sha256(pdf.read_bytes()).hexdigest() != ref["sha256"]
        or ref["sha256"] != doc["sha256_served"]
    ):
        raise ValueError(f"{pdf.name}: review the changed source")
    lines = []
    for n in ref["pages"]:
        page = subprocess.run(
            ["pdftotext", "-layout", "-f", str(n), "-l", str(n), str(pdf), "-"],
            capture_output=True,
            check=True,
        ).stdout.decode()
        lines.extend(page.splitlines())
    if not any(re.search(r"\bTable\s+%d\." % ref["table"], line) for line in lines):
        raise ValueError(f"{pdf.name}: page or table moved")
    compare_lines(pdf.name, lines, row)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pdf_directory", type=Path)
    args = ap.parse_args()
    seen = 0
    for name in ("st_bga", "st_wlcsp_progress"):
        ledger = json.loads((DATA / (name + ".json")).read_text(encoding="utf-8"))
        for land, row in ledger["lands"].items():
            if "reading" not in row:
                continue
            for src in row["reading"]["sources"]:
                verify_pdf(
                    ledger["documents"][src["doc"]], src, args.pdf_directory, row
                )
                seen += 1
            print(land, "OK")
    if not seen:
        raise SystemExit("no page readings to check")
    print(f"Checked {seen} source tables against the pinned PDFs.")


if __name__ == "__main__":
    main()
