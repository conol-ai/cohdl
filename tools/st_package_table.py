# Reads XY output of tools/pdf_text.py (positional PDF text dump, stdlib only).
"""Parse ST '<PACKAGE> package mechanical data' tables from pdfx.py XY output.
Usage: python3 -I st_package_table.py FILE.xy PACKAGE   (e.g. LQFP64, UFBGA100, WLCSP49)
Prints JSON {symbol: [min, typ, max]} in mm (null for a blank cell), plus the page(s)."""
import json, re, sys, collections
# Longest first, so `A1` is never read as `A` followed by a 1.
SYMS = ["aaa", "bbb", "ccc", "ddd", "eee", "fff", "HD", "HE", "ZD", "ZE", "A1", "A2", "A3", "A4", "D1", "D3", "E1",
        "E3", "L1", "e1", "e2", "A", "b", "c", "D", "E", "e", "F", "G", "K", "L"]
rows = collections.defaultdict(list)
for line in open(sys.argv[1], encoding="utf-8", errors="replace"):
    m = re.match(r"p(\d+) x([-\d.]+) y([-\d.]+): (.*)$", line.rstrip("\n"))
    if m:
        rows[int(m.group(1))].append((float(m.group(3)), float(m.group(2)), m.group(4).strip()))
pkg = sys.argv[2]
DEBUG = "--debug" in sys.argv[3:]  # report rows inside a table that no rule read
family, count = re.match(r"^([A-Z]+?)(\d+.*)$", pkg).groups()
# ST once typeset LQFP as LQPF; the misspelling is matched for LQFP only.
names = "(LQPF|LQFP)" if family == "LQFP" else re.escape(family)
# Titles name the package as `WLCSP49`, `WLCSP, 64-ball`, `WLCSP - 49 ball`, `WLCSP 180-bump` or with a
# one-letter variant suffix (`WLCSP100L`); two tables matching one land is caught downstream.
# A one-word variant may precede the family (`Standard WLCSP36`, `Thin WLCSP41`): two
# variants of one package are two tables, and a land that cannot choose stays unresolvable.
title = re.compile(r"^(Table \d+\.\s*(?:[A-Z][a-z]+\s+)?%s[\s,\-\u2013]*%s[A-Z]?\b(?!.*\. \. \.).*|(?:[A-Z][a-z]+\s+)?%s[\s,\-\u2013]*%s[A-Z]?\b.*[Mm]echanical(\s*data)?\s*(\(continued\))?\s*)$"
                   % (names, re.escape(count), names, re.escape(count)))
MM, INCH = r"\d+\.\d{1,4}", r"\d+\.\d{3,5}"


def cells(text, pattern, n):
    """Every way to read TEXT as exactly N cells, each `-` or a PATTERN number."""
    if n == 0:
        return [[]] if text == "" else []
    out = []
    if text.startswith("-"):
        out += [[None] + rest for rest in cells(text[1:], pattern, n - 1)]
    for k in range(len(text), 0, -1):
        head = text[:k]
        if re.fullmatch(pattern, head):
            out += [[float(head)] + rest for rest in cells(text[k:], pattern, n - 1)]
    return out


def restates(mm, inch):
    # ST rounds inches to 3 or 4 places; 0.0006 in covers both and the mm rounding.
    return abs(mm / 25.4 - inch) < 0.0006


def readings(text):
    """The distinct [min, typ, max] mm readings of a row whose inch cells restate them.

    The usual row is three mm cells then three inch cells; a present inch cell
    must restate its mm cell, and a mm value whose inch cell is a dash is left
    unverified (null), never used. Some tables lose the dashes of blank inch
    cells; then the inch values present pair, in order, with the mm values
    present. A mm dash beside an inch value is a contradiction.
    """
    found = []
    for split in range(len(text) + 1):
        for mm in cells(text[:split], MM, 3):
            values = [v for v in mm if v is not None]
            if not values:
                continue
            rest = text[split:]
            for inch in cells(rest, INCH, 3):
                if any(a is None and c is not None for a, c in zip(mm, inch)):
                    continue
                if not all(c is None or restates(a, c) for a, c in zip(mm, inch)):
                    continue
                kept = [a if c is not None else None for a, c in zip(mm, inch)]
                if any(v is not None for v in kept):
                    found.append(kept)
            for n in (1, 2, 3):
                for inch in cells(rest, INCH, n):
                    present = [c for c in inch if c is not None]
                    if len(present) == len(values) and len(values) < 3 and len(inch) < 3 \
                            and all(restates(a, c) for a, c in zip(values, present)):
                        found.append(mm)
    # A row of exactly one millimetre value and one inch value restating it, with no
    # dashes, is ST's single nominal (printed in the Typ column): read it as typ.
    lone = re.fullmatch(r"(%s)(%s)" % (MM, INCH), text)
    if lone and not found:
        for k in range(1, len(text)):
            a, c = text[:k], text[k:]
            if re.fullmatch(MM, a) and re.fullmatch(INCH, c) and restates(float(a), float(c)):
                found.append([None, float(a), None])
    distinct = []
    for mm in found:
        if mm not in distinct:
            distinct.append(mm)
    return distinct


tables, out, pages, active, heading = [], {}, [], False, None
for page in sorted(rows):
    # A table row can be split into several text items (mm cells, then the
    # inch cells); join the items that share a baseline, left to right.
    # Baselines within 1 pt are one line: some tables set the symbol a fraction
    # of a point below its values, while footnote marks sit 2 pt or more above
    # and rows 15 pt or more apart, so neither joins a row it does not belong to.
    lines = []
    for y, x, t in sorted(rows[page], key=lambda r: -r[0]):
        if lines and lines[-1][0] - y <= 1.0:
            lines[-1][1].append((x, t))
        else:
            lines.append((y, [(x, t)]))
    # Cells join with no separator (a number may be split across items); a title is
    # matched on the space-joined line, since its words may sit in separate items.
    items = [(y, " ".join(t for _, t in sorted(cells)), "".join(t for _, t in sorted(cells))) for y, cells in lines]
    for y, spaced, t in items:
        if title.search(re.sub(r"\s+", " ", spaced)) or title.search(t.replace("  ", " ")):
            if "continued" not in t and out:
                tables.append({"pages": pages, "mm": out, "title": heading})
                out, pages = {}, []
            if not out:  # a title with no rows yet (a contents entry) starts over
                pages, heading = [], re.sub(r"\s+", " ", spaced).strip()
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
        # typesetting: "-- -" is two blank cells; a ball's symbol may carry a diameter mark ("Ø b").
        row = re.sub(r"-{3,}", "--", t.replace(" ", "")).lstrip("Ø")
        found = []
        for sym in SYMS:
            if row.startswith(sym):
                found += [(sym, mm) for mm in readings(row[len(sym):])]
        if not found and DEBUG and any(row.startswith(sym) for sym in SYMS):
            print("p%d unread: %r" % (page, row), file=sys.stderr)
        if len(found) == 1 and found[0][0] not in out:
            out[found[0][0]] = found[0][1]
        elif len(found) > 1:
            sys.exit("ambiguous row %r: %s" % (t, found))
if out:
    tables.append({"pages": pages, "mm": out, "title": heading})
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
