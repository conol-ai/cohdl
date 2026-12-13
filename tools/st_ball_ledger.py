"""The ST ball-grid package-table ledger: the evidence and resume point for BGA/CSP bodies.

Usage:
  python3 -I tools/st_ball_ledger.py read LEDGER --pdf FILE --url URL --code CODE --package PKG LAND...
  python3 -I tools/st_ball_ledger.py status LEDGER [--lands FILE]

LEDGER is tools/model_data/st_bga.json (BGA lands) or
tools/model_data/st_wlcsp_progress.json (WLCSP lands). `read` hashes the
served PDF, extracts its text (tools/pdf_text.py), reads CODE's package
mechanical-data table with the strict parser (tools/st_package_table.py:
every value's inch cell must restate its millimetre cell) and writes one
ledger row per LAND, replacing any earlier row for that land:

  status "body"     the table gives A (max), A1, b, D and E, and the land's name
                    (where it encodes them) agrees with D, E and the pitch e;
  status "pending"  with a reason that starts `evidence missing:` (the table or a
                    row is absent, or a row's inch cells contradict its mm cells
                    and so cannot be read) or `unresolvable:` (the document has
                    several tables for CODE and none, or more than one, matches
                    the land).

The PDF is read and hashed but never vendored: the document row records its
URL, the revision printed on its pages and the served SHA-256, so anyone can
fetch and verify it. `status` lists each land's state, grouped by package
code, and names the first land with no row (the resume point).
"""
import argparse
import collections
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NEEDED = ("A", "A1", "b", "D", "E")
SYMS = sorted({"aaa", "bbb", "ccc", "ddd", "eee", "fff", "A1", "A2", "A3", "A4", "D1", "E1", "e1", "e2", "A", "b",
               "D", "E", "e", "F", "G"}, key=lambda s: (-len(s), s))
RULE = ("One row per land. Values are [min, typ, max] in mm (null if unavailable). The automatic path uses "
        "tools/st_package_table.py, which accepts a cell only when its inch cell restates it. Explicit page readings in "
        "rows with a reading block are separate, with source hashes, anomalies, selection evidence and independent "
        "ball-map checks. See tools/st_ball_pages.py. A document is read "
        "and hashed, not vendored (a document already vendored for another reason says where); its row records the URL, the revision printed on its pages and the served "
        "SHA-256. tools/st_ball_ledger.py status names the first land without a row: the resume point.")


def load(path):
    if Path(path).is_file():
        return json.loads(Path(path).read_text(encoding="utf-8"))
    return {"schema_version": 1, "_rule": RULE, "documents": {}, "lands": {}}


def save(path, data):
    data["documents"] = dict(sorted(data["documents"].items()))
    data["lands"] = dict(sorted(data["lands"].items()))
    Path(path).write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def name_facts(land):
    """(balls, body_x, body_y, pitch) a land name encodes; None for what it does not."""
    m = re.match(r"KICAD_(?:ST_)?(?:LF|TF|UF)?(?:BGA|WLCSP)_(\d+)_(.*)$", land)
    if not m:
        return None
    balls, rest = int(m.group(1)), m.group(2)
    dims = re.match(r"(\d+(?:_\d+)?)X(\d+(?:_\d+)?)MM_LAYOUT\w+?_P(\d+_\d+)MM", rest)
    if not dims:
        return (balls, None, None, None)
    num = lambda t: float(t.replace("_", "."))
    return (balls, num(dims.group(1)), num(dims.group(2)), num(dims.group(3)))


def nominal(cell):
    lo, typ, hi = cell
    if typ is not None:
        return typ
    if lo is not None and hi is not None:
        return round((lo + hi) / 2, 4)
    return None


def revision(xy):
    """The document id and revision printed in its page footers, e.g. `DS13195 Rev 8`.

    ST sets the id as `DS…` or `DocID…`, sometimes as a separate item from
    `Rev N`, and sometimes runs the page number on (`Rev 41/128` is revision 4,
    page 1); the revision is the most common `Rev N` that ends its item.
    """
    items = [line.split(": ", 1)[1] for line in xy.splitlines() if ": " in line]
    ids = collections.Counter(m.group(1) for t in items for m in [re.search(r"\b(DS\d{4,6}|DocID\d{5,6})\b", t)] if m)
    revs = collections.Counter(m.group(1) for t in items for m in [re.search(r"\bRev\s?(\d+)\s*$", t)] if m)
    if not ids or not revs:
        return None
    return "%s Rev %s" % (ids.most_common(1)[0][0], revs.most_common(1)[0][0])


def unread_rows(xy_path, code, pages):
    """The symbols whose rows sit in the table but were not read (contradicting or malformed)."""
    p = subprocess.run([sys.executable, "-I", str(ROOT / "tools/st_package_table.py"), str(xy_path), code, "--debug"],
                       capture_output=True, text=True)
    out = set()
    for line in p.stderr.splitlines():
        m = re.match(r"p(\d+) unread: '(.*)'$", line)
        if m and int(m.group(1)) in pages:
            row = m.group(2).replace(" ", "")
            # Longest symbol first, as the parser reads them: `A10.25` is A1, not A.
            sym = next((s for s in SYMS if row.startswith(s) and row[len(s):][:1] in tuple("-.0123456789")), None)
            if sym in NEEDED:
                out.add(sym)
    return out


def judge(land, tables, xy_path, code):
    """(status, table, reason) for LAND from CODE's tables in one document."""
    facts = name_facts(land)
    candidates = [t for t in tables if "D" in t["mm"] or "A" in t["mm"]]
    if facts and facts[1] is not None and len(candidates) > 1:
        candidates = [t for t in candidates if "D" in t["mm"] and nominal(t["mm"]["D"]) is not None
                      and abs(nominal(t["mm"]["D"]) - facts[1]) < 0.0015]
    if not candidates:
        return "pending", None, "evidence missing: the document has no readable %s package mechanical-data table" % code
    if len(candidates) > 1:
        return "pending", None, "unresolvable: the document has %d %s tables and the land name cannot choose one" % (len(candidates), code)
    t = candidates[0]
    mm = t["mm"]
    absent = [s for s in NEEDED if s not in mm]
    if absent:
        bad = unread_rows(xy_path, code, set(t["pages"])) & set(absent)
        parts = []
        if bad:
            parts.append("its %s row%s cannot be read: the inch cells do not restate the millimetre cells"
                         % ("/".join(sorted(bad)), "s" if len(bad) > 1 else ""))
        if set(absent) - bad:
            parts.append("it prints no %s row" % "/".join(sorted(set(absent) - bad)))
        return "pending", t, "evidence missing: %s (%s); %s" % (t["title"], "p. " + ", ".join(map(str, t["pages"])), "; ".join(parts))
    if mm["A"][2] is None:
        return "pending", t, "evidence missing: %s states no maximum height A" % t["title"]
    if facts and facts[1] is not None:
        d, e_ = nominal(mm["D"]), nominal(mm["E"])
        pitch = nominal(mm["e"]) if "e" in mm else None
        # KiCad names a body width x height; ST's D and E are the same two sides.
        sides_match = {round(d, 3), round(e_, 3)} == {round(facts[1], 3), round(facts[2], 3)}
        if not sides_match or (pitch is not None and abs(pitch - facts[3]) > 0.0015):
            return "pending", t, ("unresolvable: %s gives body %s x %s mm, pitch %s mm; the land name says %s x %s mm, pitch %s mm"
                                  % (t["title"], d, e_, pitch, facts[1], facts[2], facts[3]))
    return "body", t, None


def cmd_read(args):
    ledger = load(args.ledger)
    if any("reading" in ledger["lands"].get(land, {}) for land in args.lands):
        sys.exit("An explicit page reading exists. Use a separate ledger for an automatic re-read.")
    blob = Path(args.pdf).read_bytes()
    sha = hashlib.sha256(blob).hexdigest()
    with tempfile.TemporaryDirectory() as td:
        xy_path = Path(td) / "doc.xy"
        with open(xy_path, "w", encoding="utf-8") as fh:
            subprocess.run([sys.executable, "-I", str(ROOT / "tools/pdf_text.py"), args.pdf], stdout=fh, check=True,
                           stderr=subprocess.DEVNULL)
        xy = xy_path.read_text(encoding="utf-8", errors="replace")
        p = subprocess.run([sys.executable, "-I", str(ROOT / "tools/st_package_table.py"), str(xy_path), args.code],
                           capture_output=True, text=True)
        tables = json.loads(p.stdout)["tables"] if p.returncode == 0 else []
        key = Path(args.url).stem
        printed = revision(xy)
        if printed is None:
            sys.exit("%s: no printed document id and revision found; read it from the page and record it by hand" % args.pdf)
        ledger["documents"][key] = {"revision": printed, "url": args.url, "sha256_served": sha, "bytes": len(blob),
                                    "vendored": None}
        for land in args.lands:
            status, t, reason = judge(land, tables, xy_path, args.code)
            row = {"package": args.package, "code": args.code, "doc": key, "status": status}
            if t is not None:
                row["table"] = t["title"]
                row["pages"] = t["pages"]
                row.update({k: t["mm"][k] for k in ("A", "A1", "b", "D", "E", "e") if k in t["mm"]})
            if reason:
                row["reason"] = reason
            ledger["lands"][land] = row
            print("%-60s %-8s %s" % (land, status, reason or "%s p. %s" % (t["title"], t["pages"])))
    save(args.ledger, ledger)


def cmd_status(args):
    ledger = load(args.ledger)
    lands = Path(args.lands).read_text().split() if args.lands else sorted(ledger["lands"])
    groups = collections.defaultdict(list)
    for land in lands:
        row = ledger["lands"].get(land)
        groups[row["code"] if row else "(not read)"].append((land, row["status"] if row else "-"))
    for code in sorted(groups):
        states = collections.Counter(s for _, s in groups[code])
        print("%-14s %2d lands  %s" % (code, len(groups[code]), dict(states)))
    first = next((land for land in lands if land not in ledger["lands"]), None)
    print("resume at:", first or "(every land has a row)")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("read")
    r.add_argument("ledger")
    r.add_argument("--pdf", required=True)
    r.add_argument("--url", required=True)
    r.add_argument("--code", required=True)
    r.add_argument("--package", required=True)
    r.add_argument("lands", nargs="+")
    s = sub.add_parser("status")
    s.add_argument("ledger")
    s.add_argument("--lands")
    args = ap.parse_args()
    cmd_read(args) if args.cmd == "read" else cmd_status(args)


if __name__ == "__main__":
    main()
