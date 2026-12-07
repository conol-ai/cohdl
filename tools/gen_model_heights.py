"""Part-height evidence for the passive lands that carry a 3D model.

Usage: python3 -I tools/gen_model_heights.py [--check] [--cohdl target/debug/cohdl]

For every land in passive that binds a model, writes
lib/passive/models/<land>.step.heights.json: one row per part entry on the land
(primary and every alternate), with the entry's maximum height in mm (nominal
plus tolerance) and the evidence for it, or null when no source in the
repository establishes it. tools/check_models.py compares the body against the
tallest known row and counts the unknown ones; neither tool guesses a height.

Entries come from the real compiler's `cohdl docs` JSON, so the rows are
exactly the entries the shipped package carries.
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PASSIVE = ROOT / "lib/passive"
YAGEO_MLCC = ROOT / "tools/passive_data/yageo_mlcc_thickness.json"
YAGEO_CONFIRMED = ROOT / "tools/passive_data/yageo_confirmed.json"

# Code prefix the dimension codes of each size carry (Table 1, p. 3 of the X7R/X5R sheets).
SIZE_CODE_PREFIX = {"0201": "B", "0402": "C", "0603": "D", "0805": "E", "1206": "F"}
DIELECTRIC = {"NPO": "C0G", "X7R": "X7R", "X5R": "X5R"}
SAMSUNG_SIZE = {"03": "0201", "05": "0402", "10": "0603", "21": "0805", "31": "1206"}
# Samsung CL thickness codes (docs/samsung_mlcc_catalog_2025-12.pdf p. 7, as
# transcribed in lib/passive/docs/samsung_mlcc_catalog_2025-12.digest.md): max mm, or None
# where the catalog gives no tolerance.
SAMSUNG_T = {
    "0201": {"3": ("0.30 ±0.03", 0.33)},
    "0402": {"5": ("0.50 ±0.05", 0.55), "3": ("0.30, low-profile design L, no tolerance on record", None)},
    "0603": {"8": ("0.80 ±0.10", 0.90), "5": ("0.50 +0/-0.1, design L", 0.50)},
    "0805": {"A": ("0.65 ±0.10", 0.75), "C": ("0.85 ±0.10", 0.95), "F": ("1.25 ±0.10", 1.35)},
    "1206": {"C": ("0.85 ±0.15", 1.00), "F": ("1.25 ±0.15", 1.40), "H": ("1.6 ±0.20", 1.80)},
}
RESISTOR_H = {
    # RC_L Table 1, docs/yageo_rc_series_datasheet_en.pdf V.14 p. 4.
    ("Yageo", "0201"): ("Yageo RC_L Table 1 (V.14 p. 4): RC0201 H 0.23 ±0.03", 0.26),
    ("Yageo", "0402"): ("Yageo RC_L Table 1 (V.14 p. 4): RC0402 H 0.35 ±0.05", 0.40),
    ("Yageo", "0603"): ("Yageo RC_L Table 1 (V.14 p. 4): RC0603 H 0.45 ±0.10", 0.55),
    ("Yageo", "0805"): ("Yageo RC_L Table 1 (V.14 p. 4): RC0805 H 0.50 ±0.10", 0.60),
    ("Yageo", "1206"): ("Yageo RC_L Table 1 (V.14 p. 4): RC1206 H 0.55 ±0.10", 0.65),
    ("Yageo", "1210"): ("Yageo RC_L Table 1 (V.14 p. 4): RC1210 H 0.55 ±0.10", 0.65),
    ("Yageo", "2010"): ("Yageo RC_L Table 1 (V.14 p. 4): RC2010 H 0.55 ±0.10", 0.65),
    ("Yageo", "2512"): ("Yageo RC_L Table 1 (V.14 p. 4): RC2512 H 0.55 ±0.10", 0.65),
    # docs/vishay_crcw0201_e3_datasheet.pdf p. 2 and docs/vishay_d_crcw_e3_datasheet.pdf p. 11.
    ("Vishay", "0201"): ("Vishay CRCW0201 e3 (p. 2): H 0.23 ±0.03", 0.26),
    ("Vishay", "0402"): ("Vishay D/CRCW e3 (p. 11): CRCW0402 H 0.35 ±0.05", 0.40),
    ("Vishay", "0603"): ("Vishay D/CRCW e3 (p. 11): CRCW0603 H 0.45 ±0.05", 0.50),
    ("Vishay", "0805"): ("Vishay D/CRCW e3 (p. 11): CRCW0805 H 0.5 ±0.10", 0.60),
    ("Vishay", "1206"): ("Vishay D/CRCW e3 (p. 11): CRCW1206 H 0.55 ±0.05", 0.60),
    ("Vishay", "1210"): ("Vishay D/CRCW e3 (p. 11): CRCW1210 H 0.55 ±0.05", 0.60),
    ("Vishay", "2010"): ("Vishay D/CRCW e3 (p. 11): CRCW2010 H 0.6 ±0.10", 0.70),
    ("Vishay", "2512"): ("Vishay D/CRCW e3 (p. 11): CRCW2512 H 0.6 ±0.10", 0.70),
}


def tmax(entry):
    """'0.5±0.20' -> 0.7."""
    m = re.match(r"^([\d.]+)±([\d.]+)$", entry)
    return round(float(m.group(1)) + float(m.group(2)), 3) if m else None


def yageo_cc(mpn, args, size, data):
    """(basis, max mm) for a Yageo CC part from its grid cell; None when the
    cell was not resolved (the size's Table 1 then only bounds it, which is
    not a known height)."""
    m = re.search(r"(NPO|X7R|X5R)", mpn)
    cap = re.match(r"^([\d.]+)(pF|nF|uF)$", args[0])
    volts = re.match(r"^([\d.]+)V$", args[1])
    if not (m and cap and volts):
        return "Yageo part not decoded", None
    diel = DIELECTRIC[m.group(1)]
    pf = float(cap.group(1)) * {"pF": 1, "nF": 1e3, "uF": 1e6}[cap.group(2)]
    cells = data["cells"].get("%s|%s|%s|%s" % (size, diel, volts.group(1), "%g" % round(pf, 6)))
    prov = data["_provenance"]
    codes = prov["codes"]
    found = []
    for cell in cells or []:
        entry, page = cell.split("@")
        if entry in codes and entry.startswith(SIZE_CODE_PREFIX[size]):
            found.append(("%s %s (%s %s)" % (entry, codes[entry], diel, page), tmax(codes[entry])))
        elif tmax(entry) is not None:
            found.append(("%s (%s %s)" % (entry, diel, page), tmax(entry)))
    if found:
        basis, value = max(found, key=lambda f: f[1])
        return "Yageo grid: " + basis, value
    tallest = prov["table1_tallest"][diel][size]
    return ("Yageo grid cell not resolved by the extraction; the tallest %s %s Table 1 row, %s, bounds it"
            % (diel, size, tallest)), None


def confirmed_height(mpn, confirmed):
    """(basis, max mm) from the part's own specsheet, when that page was read."""
    row = confirmed.get(mpn)
    if not row or row.get("t_max") is None:
        return None
    return ("Yageo specsheet for this part number: T %s mm" % row["dims"]["T"], row["t_max"])


def entry_height(mfr, mpn, args, size, data, confirmed=None):
    if mfr == "Yageo" and mpn.startswith("CC"):
        # A part whose own page was read is cited there; the series grid is
        # the source only for the ones the tables generated.
        own = confirmed_height(mpn, confirmed or {})
        if own:
            return own
        return yageo_cc(mpn, args, size, data)
    if mfr == "Samsung":
        m = re.match(r"^CL(\d{2})[A-Z][\dR]{3}[A-Z][A-Z]([0-9A-Z])", mpn)
        if m and SAMSUNG_SIZE.get(m.group(1)) == size:
            known = SAMSUNG_T[size].get(m.group(2))
            if known:
                return "Samsung thickness code `%s`: %s" % (m.group(2), known[0]), known[1]
            return "Samsung thickness code `%s` is not defined for %s in the catalog" % (m.group(2), size), None
        return "Samsung part number not decoded", None
    if mfr == "Murata" and mpn.startswith("GRM155"):
        return "Murata GRM155: thickness code `5`, 0.5 mm nominal; tolerance not on record", None
    if (mfr, size) in RESISTOR_H:
        return RESISTOR_H[(mfr, size)]
    if mfr == "UNI-ROYAL":
        return "UNI-ROYAL chip-series datasheet not vendored; height not on record", None
    return "no height source for %s" % mfr, None


def docs(cohdl):
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "docs.json"
        subprocess.run([str(cohdl), "docs", str(PASSIVE), "--out", str(out)], check=True, capture_output=True)
        return json.loads(out.read_text())


def field(entry, name):
    return next(f["value"] for f in entry["fields"] if f["name"] == name)


def heights(doc, land, data, confirmed=None):
    size = land.split("_")[1]
    fq = "passive::" + land
    rows = []
    for item in doc["items"]:
        if item.get("kind") != "part":
            continue
        primary = item["part"]["primary"]
        footprint = primary.get("footprint")
        for role, entry in [("primary", primary)] + [("alt", a) for a in item["part"].get("alts", [])]:
            if entry.get("footprint", footprint) != fq:
                continue
            mfr, mpn = field(entry, "mfr"), field(entry, "mpn")
            basis, value = entry_height(
                mfr, mpn, item["part"]["args"], size, data, confirmed
            )
            rows.append([item["name"], role, mfr, mpn, value, basis])
    rows.sort(key=lambda r: (r[0], r[1] != "primary", r[3]))
    return {"land": land, "rows": rows}


def render(obj):
    head = json.dumps({k: v for k, v in obj.items() if k != "rows"}, ensure_ascii=False)[:-1]
    body = ",\n".join("  " + json.dumps(r, ensure_ascii=False) for r in obj["rows"])
    return head + ', "rows": [\n' + body + "\n]}\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--cohdl", default=str(ROOT / "target/debug/cohdl"))
    args = parser.parse_args()
    sys.path.insert(0, str(ROOT / "tools"))
    import gen_passive
    data = json.loads(YAGEO_MLCC.read_text(encoding="utf-8"))
    confirmed = {}
    if YAGEO_CONFIRMED.is_file():
        confirmed = {r["mpn"]: r for r in json.loads(YAGEO_CONFIRMED.read_text(encoding="utf-8"))["parts"]}
    doc = docs(args.cohdl)
    stale = []
    for land, rel in sorted(gen_passive.MODELS.items()):
        path = PASSIVE / (rel + ".heights.json")
        text = render(heights(doc, land, data, confirmed))
        if not path.is_file() or path.read_text(encoding="utf-8") != text:
            stale.append(path)
            if not args.check:
                path.write_text(text, encoding="utf-8")
    if args.check and stale:
        sys.exit("stale height evidence:\n  " + "\n  ".join(map(str, stale)))
    print("%s %d land(s)" % ("checked" if args.check else "wrote", len(gen_passive.MODELS)))


if __name__ == "__main__":
    main()
