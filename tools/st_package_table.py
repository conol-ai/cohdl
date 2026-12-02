# Reads XY output of tools/pdf_text.py (positional PDF text dump, stdlib only).
"""Parse ST 'LQFPn package mechanical data' tables from pdfx.py XY output.
Usage: python3 -I sttable.py FILE.xy PACKAGE   (e.g. LQFP64)
Prints JSON {symbol: [min, typ, max]} in mm (null for a blank cell), plus the page(s)."""
import json, re, sys, collections
SYMS = ["ccc", "HD", "HE", "ZD", "ZE", "A1", "A2", "D1", "D3", "E1", "E3", "L1", "A", "b", "c", "D", "E", "e", "K", "L"]
rows = collections.defaultdict(list)
for line in open(sys.argv[1], encoding="utf-8", errors="replace"):
    m = re.match(r"p(\d+) x([-\d.]+) y([-\d.]+): (.*)$", line.rstrip("\n"))
    if m:
        rows[int(m.group(1))].append((float(m.group(3)), float(m.group(2)), m.group(4).strip()))
pkg = sys.argv[2]
title = re.compile(r"^(Table \d+\.\s*(LQPF|LQFP)%s\b(?!.*\. \. \.).*|(LQPF|LQFP)%s\b.*[Mm]echanical(\s*data)?\s*(\(continued\))?\s*)$"
                   % (re.escape(pkg[4:]), re.escape(pkg[4:])))
tables, out, pages, active = [], {}, [], False
for page in sorted(rows):
    # A table row can be split into several text items (mm cells, then the
    # inch cells); join the items that share a baseline, left to right.
    lines = collections.defaultdict(list)
    for y, x, t in rows[page]:
        lines[round(y)].append((x, t))
    items = [(y, 0, "".join(t for _, t in sorted(lines[y]))) for y in sorted(lines, reverse=True)]
    for y, x, t in items:
        if title.search(t.replace("  ", " ")):
            if "continued" not in t and out:
                tables.append({"pages": pages, "mm": out})
                out, pages = {}, []
            active = True
            pages.append(page)
            continue
        if active and re.match(r"^Table \d+\.", t) and not title.search(t):
            active = False
        if not active:
            continue
        hits = []
        for sym in SYMS:  # a basic (exact) or reference value: a nominal with no tolerance
            if not t.startswith(sym):
                continue
            b = re.match(r"^\s*(\d+\.\d+)\s*(BSC|REF)\s*(\d+\.\d{4})\s*(BSC|REF)\s*$", t[len(sym):])
            if b and abs(float(b.group(1)) / 25.4 - float(b.group(3))) < 0.0006:
                hits.append((sym, float(b.group(1))))
        if len(hits) > 1:
            sys.exit("ambiguous basic row %r: %s" % (t, hits))
        if hits:
            if hits[0][0] not in out:
                out[hits[0][0]] = [None, hits[0][1], None]
            continue
        row = re.sub(r"-{3,}", "--", t.replace(" ", ""))  # typesetting: "-- -" is two blank cells
        cell_mm, cell_in = r"(-|\d+\.\d{2,3})", r"(-|\d+\.\d{4})"
        full = re.compile("^" + cell_mm * 3 + cell_in * 3 + "$")
        found = []
        for sym in SYMS:
            if not row.startswith(sym):
                continue
            m = full.match(row[len(sym):])
            if not m:
                continue
            mm = [None if v == "-" else float(v) for v in m.groups()[:3]]
            inch = [None if v == "-" else float(v) for v in m.groups()[3:]]
            # The inch columns must restate the mm ones (ST rounds some to 3 places: +-0.0006 in).
            if all((a is None) == (c is None) and (a is None or abs(a / 25.4 - c) < 0.0006) for a, c in zip(mm, inch)):
                found.append((sym, mm))
        if len(found) == 1 and found[0][0] not in out:
            out[found[0][0]] = found[0][1]
        elif len(found) > 1:
            sys.exit("ambiguous row %r: %s" % (t, found))
if out:
    tables.append({"pages": pages, "mm": out})
# A table continued over pages is one table: merge consecutive pieces (first value wins).
merged = []
for t in tables:
    if merged and merged[-1]["pages"] and t["pages"] and t["pages"][0] - merged[-1]["pages"][-1] <= 2 \
            and not (set(t["mm"]) & set(merged[-1]["mm"])):
        merged[-1]["pages"] += t["pages"]
        merged[-1]["mm"].update(t["mm"])
    else:
        merged.append(t)
for t in merged:
    m = t["mm"]
    hd = "HD" in m  # ST's older convention: D/E are the body, HD/HE the lead span
    t["span"] = m.get("HD" if hd else "D")
    t["body"] = m.get("D" if hd else "D1")
    t["span_e"] = m.get("HE" if hd else "E")
    t["body_e"] = m.get("E" if hd else "E1")
print(json.dumps({"package": pkg, "tables": merged}))
