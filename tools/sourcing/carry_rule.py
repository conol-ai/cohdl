"""RFC-035 stage 3 carry-over rule (a): which passive 0.2.12 CHIP_* frame rows hold for the 1.0.0 RESC/CAPC lands.

Usage: python3 -I tools/sourcing/carry_rule.py [--check] [--json]

Decided by the owner on #149 (ZhangHanDong's question 1, option (a)): a frame row
recorded for `passive` 0.2.12 land `CHIP_<EIA>` is accepted for the 1.0.0 land its
part now names only when that land provably keeps the old land's seating
invariants, read from the two `footprints.cohdl` files (the pinned 0.2.12 tree
`PASSIVE_0_2_12_TREE` and `lib/passive/src`), never asserted:

- pad order: exactly pads 1 and 2, pad 1 at -x and pad 2 at +x;
- pad axis: the axis through the two pad centres, compared mod 180 between the
  old land and the new one (the old rows recorded the body axis against it);
- origin: the land origin at the centre of the pad pair.

A row failing any of them is refused, naming the invariant. Then the offset
tolerance is re-derived from the new pad spacing with the measuring tool's own
formula, `measure_preview.chip_offset_limit(half) = min(0.25, 0.25 * half)` mm
where `half` is half the pad-centre distance. When the new limit is not smaller
than the old one, every reading that passed under the old limit passes under the
new one, so the row carries without re-reading. When it is smaller, the row's
recorded readings are re-judged against it under the W3 rule's own fractions
(raw offset within 1.0 of the limit, residual within 0.5; `w3_rule.RULE`): for a
row inferred from a W3 group, every sample reading (and every copy) of that
group; for a previewed row, every placed copy of its own part (the record's BOM
for designators, its method-2 body readings). A row whose readings fail is
refused on `tolerance`. A row with no body reading to re-judge is `unmeasured`:
it never faced the tolerance, so it is never filed under it, and the two counts
are reported apart.

A part whose 0.2.12 binding names no part in 1.0.0 (dropped, or bound to a land
outside the chip families) is counted separately: it has no row to carry.

Writes tools/sourcing_data/carry_rule.json (one outcome per row, each carried row
with its formula and number) and, for every carried row, one frame row in
jlc_frames.json for the new land at the current passive version, with the
`carried` evidence kind: `{row, rule, record, note}`, the note stating the old
land, the new land, the three invariants it kept and the re-derived limit. Rows
that are unmeasured or name no part get no frame row; carry_rule.json lists them
by part number. Re-running rewrites the carried rows in place, so it moves no
byte; --check fails if either file is stale.
"""

from __future__ import annotations

import argparse
import collections
import csv
import json
import math
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# Only tools/ goes on the path: tools/sourcing holds http.py, which would shadow the standard
# library's `http` for every module imported after this one.
sys.path.insert(0, str(ROOT / "tools"))
from sourcing import w3_rule  # noqa: E402
from sourcing.bindings import PASSIVE_0_2_12_TREE  # noqa: E402

FRAMES = ROOT / "tools/sourcing_data/jlc_frames.json"
RULE_ID = "rfc035-carry-a"
RECORD = "tools/sourcing_data/carry_rule.json"
CARRIED_FIELD = "carried"
OUT = ROOT / "tools/sourcing_data/carry_rule.json"
NEW_SRC = ROOT / "lib/passive/src"
OLD_VERSION = "0.2.12"
# The release rule (a) was decided for (#149). The rule is evaluated, and its rows keyed, at this
# version, read from the git history that shipped it, whatever passive ships now; later versions
# are reached only by frame_carry's proved hops (tools/frame_carry.py), so the rule and the hop
# chain never both write the same key.
RULE_VERSION = "1.0.0"
INVARIANTS = ("pad-order", "pad-axis", "origin")
# Four outcomes, never merged: a row is refused only by a check it actually faced. "unmeasured" is a row
# whose limit shrank but which has no body reading to re-judge; it never met the tolerance.
OUTCOMES = ("carried", "refused", "unmeasured", "no-part")
EPS = 1e-9


def old_tree() -> str:
    """The pinned passive 0.2.12 tree: the one constant the validator uses (sourcing.bindings)."""
    return PASSIVE_0_2_12_TREE


def git_show(tree: str, path: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), "show", "%s:%s" % (tree, path)],
                          capture_output=True, text=True, check=True).stdout


def git_ls(tree: str) -> list[str]:
    return subprocess.run(["git", "-C", str(ROOT), "ls-tree", "-r", "--name-only", tree],
                          capture_output=True, text=True, check=True).stdout.split()


def chip_offset_limit(half: float) -> float:
    """The W3 rule's per-land limit (w3_rule.land_offset_limit = measure_preview.chip_offset_limit)."""
    return w3_rule.land_offset_limit(half)


def lands(text: str) -> dict[str, list[tuple[str, float, float]]]:
    out = {}
    for m in re.finditer(r"^pub footprint (\w+) \{(.*?)^\}", text, re.M | re.S):
        out[m.group(1)] = [(n, float(x), float(y)) for n, x, y in
                           re.findall(r"pad (\w+): \w+ at \((-?[\d.]+)mm, (-?[\d.]+)mm\)", m.group(2))]
    return out


def entries(text: str):
    """(mpn, land, lcsc pn or None) per AVL entry; an `alt` inherits its part's primary land."""
    land = None
    for m in re.finditer(r"\b(primary|alt)\s*\{([^{}]*)\}", text):  # an entry may wrap onto several lines
        kind, body = m.groups()
        f = re.search(r"footprint:\s*(\w+)", body)
        if kind == "primary":
            land = f.group(1) if f else None
        mpn = re.search(r'mpn:\s*"([^"]+)"', body)
        pn = re.search(r'supplier\s+lcsc\s+"(C\d+)"', body)
        yield (mpn.group(1) if mpn else None, f.group(1) if f else land, pn.group(1) if pn else None)


def invariants(pads) -> dict[str, bool]:
    by = {n: (x, y) for n, x, y in pads}
    order = sorted(by) == ["1", "2"] and by["1"][0] < -EPS and by["2"][0] > EPS
    if sorted(by) != ["1", "2"]:
        return {"pad-order": False, "pad-axis": False, "origin": False}
    (x1, y1), (x2, y2) = by["1"], by["2"]
    origin = abs((x1 + x2) / 2) < EPS and abs((y1 + y2) / 2) < EPS
    return {"pad-order": order, "origin": origin}


def axis_deg(pads) -> float:
    by = {n: (x, y) for n, x, y in pads}
    (x1, y1), (x2, y2) = by["1"], by["2"]
    return math.degrees(math.atan2(y2 - y1, x2 - x1)) % 180.0


def half_spacing(pads) -> float:
    by = {n: (x, y) for n, x, y in pads}
    return math.dist(by["1"], by["2"]) / 2


def readings(sample: dict):
    yield sample
    yield from sample.get("other_copies", [])


def preview_readings(row: dict):
    """A previewed row's own method-2 body readings, every placed copy of its part number on its record's board,
    as (readings, description). The record's BOM maps designators to LCSC numbers; the readings file is the
    record's method-2 re-measure when it has one, else its measurements.json when that was read by method 2."""
    rec = ROOT / row["evidence"]["record"] if row.get("evidence") else None
    if rec is None:
        return [], "no evidence record"
    d = rec.parent
    boms = sorted(d.glob("*-lcsc-bom.csv")) + sorted(d.glob("package/*-lcsc-bom.csv"))
    refs = set()
    for bom in boms:
        for rec_ in csv.DictReader(bom.open(encoding="utf-8")):
            if rec_.get("LCSC Part #") == row["pn"]:
                refs |= {x.strip() for x in rec_["Designator"].split(",")}
    m2 = sorted(d.glob("remeasure-*method-2.json"))
    src = m2[0] if m2 else d / "measurements.json"
    if not refs or not src.is_file():
        return [], "no machine-readable reading (%s)" % ("no BOM row for the part" if not refs else "no readings file")
    out = []
    for m in json.loads(src.read_text(encoding="utf-8")):
        b = m.get("body") or {}
        if m.get("ref") in refs and b.get("method", 2 if m2 else None) == 2 and "offset_mm" in b:
            out.append({"raw_offset_mm": b["offset_mm"], "residual_offset_mm": 0.0, "ref": m["ref"]})
    return out, "its own preview readings, %d copies in %s" % (len(out), src.relative_to(ROOT))


def judge(readings_, limit: float):
    """The first reading that fails under LIMIT, or None when every reading holds. A W3 sample
    reading is judged by the W3 rule itself (w3_rule.sample_ok with the new land's limit: method,
    angle, raw offset, residual, arithmetic); a previewed row's own reading by its offset."""
    for r in readings_:
        if "body_method" in r and not w3_rule.sample_ok(r, limit):
            return "W3 reading fails w3_rule.sample_ok at limit %.4f (raw %.3f, residual %.3f, angle %s)" % (
                limit, r["raw_offset_mm"], r["residual_offset_mm"], r.get("angle_deg"))
    raw_max = w3_rule.RULE["offset_raw_fraction"] * limit
    res_max = w3_rule.RULE["offset_residual_fraction"] * limit
    for r in readings_:
        if r["raw_offset_mm"] > raw_max + EPS:
            return "raw offset %.3f mm > %.3f mm (1.0 x %.4f)" % (r["raw_offset_mm"], raw_max, limit)
        if r["residual_offset_mm"] > res_max + EPS:
            return "residual offset %.3f mm > %.3f mm (0.5 x %.4f)" % (r["residual_offset_mm"], res_max, limit)
    return None


def build():
    tree = old_tree()
    old_lands = lands(git_show(tree, "src/footprints.cohdl"))
    new_tree = rule_tree()
    new_lands = lands(git_show(new_tree, "src/footprints.cohdl"))
    pn_old = {}
    for path in git_ls(tree):
        if path.startswith("src/") and path.endswith(".cohdl"):
            for mpn, land, pn in entries(git_show(tree, path)):
                if pn:
                    pn_old[pn] = (mpn, land)
    mpn_new = collections.defaultdict(set)
    for path in sorted(p for p in git_ls(new_tree) if p.startswith("src/") and p.endswith(".cohdl")):
        for mpn, land, _ in entries(git_show(new_tree, path)):
            if mpn and land:
                mpn_new[mpn].add(land)
    groups, sample_of_row = {}, {}
    for rec in sorted((ROOT / "tools/sourcing_data/w3_records").glob("*.json")):
        for g in json.loads(rec.read_text(encoding="utf-8"))["groups"]:
            groups[g["id"]] = g
            for s in g.get("samples", []):
                sample_of_row[s["row"]] = s
    rows = [r for r in json.loads(FRAMES.read_text(encoding="utf-8"))["rows"]
            if CARRIED_FIELD not in r and r["package"] == "passive" and r["package_version"] == OLD_VERSION and r["footprint"].startswith("CHIP_")]
    out = []
    for r in rows:
        o = {"row": r["id"], "pn": r["pn"], "old_land": r["footprint"]}
        mpn, land = pn_old.get(r["pn"], (None, None))
        targets = sorted(mpn_new.get(mpn, ())) if mpn else []
        if mpn is None or land != r["footprint"]:
            o.update(outcome="no-part", reason="the row's part number names no %s entry on %s" % (OLD_VERSION, r["footprint"]))
        elif not targets:
            o.update(outcome="no-part", mpn=mpn, reason="%s has no entry in passive 1.0.0" % mpn)
        elif len(targets) > 1:
            o.update(outcome="no-part", mpn=mpn, reason="%s names more than one 1.0.0 land: %s" % (mpn, ", ".join(targets)))
        else:
            new = targets[0]
            o.update(mpn=mpn, new_land=new)
            op, np_ = old_lands[r["footprint"]], new_lands.get(new, [])
            iv_old, iv_new = invariants(op), invariants(np_)
            failed = [k for k in ("pad-order", "origin") if not (iv_old[k] and iv_new[k])]
            if not failed and abs(((axis_deg(op) - axis_deg(np_)) + 90) % 180 - 90) > EPS:
                failed.append("pad-axis")
            if failed:
                o.update(outcome="refused", invariant=failed[0], reason="%s on %s vs %s" % (", ".join(failed), r["footprint"], new))
            else:
                h_old, h_new = half_spacing(op), half_spacing(np_)
                l_old, l_new = chip_offset_limit(h_old), chip_offset_limit(h_new)
                o["limit"] = "min(0.25, 0.25 x %g) = %.4f mm (old land: min(0.25, 0.25 x %g) = %.4f mm)" % (h_new, l_new, h_old, l_old)
                if l_new >= l_old - EPS:
                    o.update(outcome="carried", basis="new limit not smaller than old: every passing reading still passes")
                else:
                    if r.get("sampled"):
                        g = groups.get(r["sampled"]["group"])
                        rs = [x for s in (g or {}).get("samples", []) for x in readings(s)]
                        src = "W3 group %s (%d readings)" % (r["sampled"]["group"], len(rs))
                    elif r["id"] in sample_of_row:
                        rs = list(readings(sample_of_row[r["id"]]))
                        src = "its own W3-sample readings (%d)" % len(rs)
                    else:
                        rs, src = preview_readings(r)
                    if not rs:
                        # Never measured: it did not face the tolerance, so it is not refused on it.
                        o.update(outcome="unmeasured", reason="the limit shrank and %s: nothing to re-judge" % src)
                    elif judge(rs, l_new):
                        o.update(outcome="refused", invariant="tolerance", reason="%s: %s" % (src, judge(rs, l_new)))
                    else:
                        o.update(outcome="carried", basis="re-judged: %s within the new limit" % src)
        out.append(o)
    return tree, out


def new_version() -> str:
    return RULE_VERSION


def rule_tree() -> str:
    """The lib/passive tree as passive RULE_VERSION last shipped it: the working tree when it ships that
    version, else the state just before the manifest next moved (frame_carry.Docs uses the same rule)."""
    def version_at(ref):
        text = subprocess.run(["git", "-C", str(ROOT), "show", "%s:lib/passive/cohdl.toml" % ref],
                              capture_output=True, text=True).stdout
        m = re.search(r'^version\s*=\s*"([^"]+)"', text, re.M)
        return m.group(1) if m else None
    commits = subprocess.run(["git", "-C", str(ROOT), "log", "--format=%H", "--", "lib/passive/cohdl.toml"],
                             capture_output=True, text=True, check=True).stdout.split()
    for i, commit in enumerate(commits):
        if version_at(commit) == RULE_VERSION:
            ref = "%s^" % commits[i - 1] if i > 0 else "HEAD"
            return subprocess.run(["git", "-C", str(ROOT), "rev-parse", "%s:lib/passive" % ref],
                                  capture_output=True, text=True, check=True).stdout.strip()
    sys.exit("carry_rule: no commit ships passive %s" % RULE_VERSION)


def carried_rows(out, frames) -> list[dict]:
    """One frame row per carried row, in the order of the rows they carry."""
    by_id = {r["id"]: r for r in frames["rows"]}
    version = new_version()
    rows = []
    for o in out:
        if o["outcome"] != "carried":
            continue
        src = by_id[o["row"]]
        rows.append({
            "id": "carry-" + src["id"],
            "package": "passive",
            "package_version": version,
            "footprint": o["new_land"],
            "supplier": "lcsc",
            "pn": src["pn"],
            "mapping": src["mapping"],
            "measured": None,
            "exception": None,
            "evidence": None,
            "evidence_ref": None,
            CARRIED_FIELD: {
                "row": src["id"],
                "rule": RULE_ID,
                "record": RECORD,
                "note": "%s (passive %s) -> %s (passive %s); kept pad order, pad axis and origin (both footprints.cohdl); "
                        "offset limit %s; %s" % (o["old_land"], OLD_VERSION, o["new_land"], version, o["limit"], o["basis"]),
            },
        })
    return rows


def frames_with(frames, rows) -> bytes:
    kept = [r for r in frames["rows"] if CARRIED_FIELD not in r]
    doc = dict(frames, rows=kept + rows)
    return (json.dumps(doc, indent=2, ensure_ascii=False) + "\n").encode()


def summary(out):
    c = collections.Counter(o["outcome"] for o in out)
    by_inv = collections.Counter(o["invariant"] for o in out if o["outcome"] == "refused")
    assert all(o["outcome"] != "refused" or o.get("invariant") in (*INVARIANTS, "tolerance") for o in out)
    lands_ = collections.Counter(o["new_land"] for o in out if o["outcome"] == "carried")
    return c, by_inv, lands_


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    tree, out = build()
    c, by_inv, lands_ = summary(out)
    doc = {"schema_version": 1, "rule": "rfc035-carry-a", "old_tree": tree, "old_version": OLD_VERSION,
           "invariants": list(INVARIANTS), "limit_formula": "min(0.25, 0.25 * half_pad_spacing_mm)",
           "counts": {"rows": len(out), **{k: c[k] for k in OUTCOMES},
                      "refused_by_invariant": {k: by_inv[k] for k in (*INVARIANTS, "tolerance")}},
           "carried_by_land": dict(sorted(lands_.items())), "rows": out}
    doc["not_carried"] = {k: sorted(o["pn"] for o in out if o["outcome"] == k) for k in ("refused", "unmeasured", "no-part")}
    blob = (json.dumps(doc, indent=1, ensure_ascii=False) + "\n").encode()
    frames = json.loads(FRAMES.read_text(encoding="utf-8"))
    fblob = frames_with(frames, carried_rows(out, frames))
    stale = (not OUT.is_file() or OUT.read_bytes() != blob) or FRAMES.read_bytes() != fblob
    print("rows %d: carried %d, refused %d, unmeasured %d, no part %d"
          % (len(out), c["carried"], c["refused"], c["unmeasured"], c["no-part"]))
    print("refused by invariant: " + ", ".join("%s %d" % (k, by_inv[k]) for k in (*INVARIANTS, "tolerance")))
    print("lands carrying rows by rule: %d: %s" % (len(lands_), ", ".join("%s (%d)" % kv for kv in sorted(lands_.items()))))
    print("not carried, by part number: " + "; ".join("%s %s" % (k, " ".join(v) or "-") for k, v in doc["not_carried"].items()))
    if args.check:
        if stale:
            sys.exit("carry_rule.json or the carried rows of jlc_frames.json are stale")
    elif stale:
        OUT.write_bytes(blob)
        FRAMES.write_bytes(fblob)


if __name__ == "__main__":
    main()
