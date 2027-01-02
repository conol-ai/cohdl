#!/usr/bin/env python3
"""CoHDL formal-verification PoC extractor (standard library only).

Turns hardware facts into Lean 4 literals of the `CohdlVerify.Design` model.
Three front ends, one deterministic emitter:

  cohdl     --source DIR --design NAME --out FILE   (cohdl build products)
  kicad     --pcb FILE --bom CSV --design NAME --out FILE  (a released board)
  firmware  --board-rs FILE --features a,b --name NAME --out FILE

The `cohdl` front end never writes into DIR: it copies the project into
--workdir, runs `cohdl build` and `cohdl docs` there, and reads
  out/<pkg>.net        parts (ref, value, MPN, device) and nets (ref, pad)
  docs JSON            device pin tables (pad number -> pin name)
  assembly.json        DNP population, when the project has one
Determinism: every list is sorted on a total key, numbers are exact rationals
printed in lowest terms, and no timestamps or absolute paths are emitted.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

# Both standalone entry points run with python3 -I.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from board_model import Design, NetQ, extract_cohdl, write
from clauses import ClauseGenerator, write_checks, write_clauses
from lean_emit import Untranslatable, comment_text, lean_str
from proof_evidence import clause_key
from selected_parts import checked_json
from board_model import Symbols, device_pins_from_docs, kid, kids, parse_sexpr, sym


def front_cohdl(a):
    return extract_cohdl(a, install=True)


def front_kicad(a) -> Design:
    pcb = parse_sexpr(Path(a.pcb).read_text(encoding="utf-8"))
    mpn_of = {}
    with open(a.bom, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        for ref in row["Designator"].split(","):
            ref = ref.strip()
            mpn = row["Comment"].strip()
            if ref and mpn_of.setdefault(ref, mpn) != mpn:
                raise SystemExit(f"extract: conflicting BOM entries for {ref}")
    pins, by_mpn = ({}, {})
    if a.pins_from:
        pins, by_mpn = device_pins_from_docs(checked_json(Path(a.pins_from).read_bytes(), a.pins_from))
    d = Design(a.design, a.label or "released KiCad board")
    for fp in kids(pcb, "footprint"):
        props = {p[1]: p[2] for p in kids(fp, "property")}
        ref = props.get("Reference", "")
        if not ref or ref.startswith("#"):
            continue
        if ref in d.parts:
            raise SystemExit(f"extract: duplicate KiCad reference {ref}")
        attr = kid(fp, "attr") or []
        value = props.get("Value", "")
        mpn = mpn_of.get(ref, "")
        device = by_mpn.get(mpn, by_mpn.get(value, value))
        d.parts[ref] = dict(value=value, mpn=mpn, device=device, fitted="dnp" not in attr,
                            pins=dict(pins.get(device, {})))
        for pad in kids(fp, "pad"):
            num = pad[1]
            netk = kid(pad, "net")
            if not num or not netk:
                continue
            name = netk[-1] if isinstance(netk[-1], str) else ""
            if not name or name.startswith("unconnected-"):
                continue
            d.nets.setdefault(name, set()).add((ref, num))
    return d


# ------------------------------------------------------------- firmware ---

def strip_rust(src: str) -> str:
    """Remove comments and string/char literal contents, keep structure."""
    out, i, n = [], 0, len(src)
    while i < n:
        if src.startswith("//", i):
            j = src.find("\n", i)
            i = n if j < 0 else j
        elif src.startswith("/*", i):
            i = src.find("*/", i) + 2
        elif src[i] == '"':
            j = i + 1
            while src[j] != '"':
                j += 2 if src[j] == "\\" else 1
            out.append('""')
            i = j + 1
        else:
            out.append(src[i])
            i += 1
    return "".join(out)


OPEN, CLOSE = "([{", ")]}"


_CONTINUES = re.compile(r"\s*(?:[,;.)?]|else\b|as\b|$)")


def split_top(s: str, seps: str):
    """Split at depth-0 separators. A depth-0 `}` that is not continued by
    `, ; . ) ? else as` also ends an item: Rust block statements (`if …{}`,
    `unsafe {}`, bare `{}`) take no trailing `;`."""
    parts, depth, cur = [], 0, []
    for i, c in enumerate(s):
        if c in OPEN:
            depth += 1
        elif c in CLOSE:
            depth -= 1
        if depth == 0 and c in seps:
            parts.append("".join(cur))
            cur = []
            continue
        cur.append(c)
        if depth == 0 and c == "}" and ";" in seps and not _CONTINUES.match(s, i + 1):
            parts.append("".join(cur))
            cur = []
    parts.append("".join(cur))
    return [p for p in parts if p.strip()]


def eval_cfg(expr: str, feats) -> bool:
    expr = expr.strip()
    m = re.fullmatch(r'feature\s*=\s*""', expr)
    if m:  # strings were blanked; recover the feature from the side table
        raise AssertionError("unreachable")
    m = re.fullmatch(r"(not|all|any)\s*\((.*)\)", expr, re.S)
    if m:
        args = [eval_cfg(x, feats) for x in split_top(m.group(2), ",")]
        return {"not": lambda v: not v[0], "all": all, "any": any}[m.group(1)](args)
    m = re.fullmatch(r"feature\s*=\s*(\w[\w-]*)", expr)
    if m:
        return m.group(1) in feats
    raise SystemExit(f"extract: unsupported cfg expression: {expr}")


def firmware_pins(src: str, feats):
    # Keep feature names: rewrite `feature = "x"` to `feature = x` before stripping strings.
    src = re.sub(r'feature\s*=\s*"([\w-]+)"', r"feature = \1", src)
    code = strip_rust(src)
    m = re.search(r"pub async fn init\(\)\s*->\s*Board\s*\{", code)
    if not m:
        raise SystemExit("extract: `pub async fn init() -> Board` not found")
    start = m.end()
    depth, i = 1, start
    while depth:
        depth += {"{": 1, "}": -1}.get(code[i], 0)
        i += 1
    body = code[start:i - 1]
    out = []
    walk(body, "", feats, out)
    return out


def take_attrs(item: str):
    attrs, s = [], item.lstrip()
    while s.startswith("#["):
        depth, j = 0, 1
        while True:
            depth += {"[": 1, "]": -1}.get(s[j], 0)
            if depth == 0:
                break
            j += 1
        attrs.append(s[2:j])
        s = s[j + 1:].lstrip()
    return attrs, s


def walk(text, prefix, feats, out):
    for item in split_top(text, ";,"):
        attrs, rest = take_attrs(item)
        if any(a.startswith("cfg") and not eval_cfg(a[a.index("(") + 1:a.rindex(")")], feats)
               for a in attrs):
            continue
        m = re.match(r"(?:let\s+(?:mut\s+)?(\w+)\s*(?::[^=]+)?=|(\w+)\s*:(?!:))", rest)
        name = (m.group(1) or m.group(2)) if m else None
        if name:
            label = f"{prefix}{name}"
        else:  # unnamed statement: label it by its outermost callee, e.g. `forget`
            callee = re.match(r"([\w:]+)\s*\(", rest)
            label = prefix.rstrip(".") or (callee.group(1).split("::")[-1] if callee else "stmt")
        # direct pins: with brace groups removed; brace groups recurse
        direct, groups, depth, cur, flat = [], [], 0, [], []
        for c in rest:
            if c == "{":
                if depth == 0:
                    cur = []
                else:
                    cur.append(c)
                depth += 1
            elif c == "}":
                depth -= 1
                if depth == 0:
                    groups.append("".join(cur))
                else:
                    cur.append(c)
            elif depth:
                cur.append(c)
            else:
                flat.append(c)
        direct = re.findall(r"\bp\.PA(\d+)\b", "".join(flat))
        for k, pa in enumerate(direct):
            out.append((label if len(direct) == 1 else f"{label}#{k}", f"PA{int(pa):02d}"))
        for g in groups:
            walk(g, f"{label}." if name else prefix, feats, out)


def front_firmware(a):
    feats = set(x for x in a.features.split(",") if x)
    pins = firmware_pins(Path(a.board_rs).read_text(encoding="utf-8"), feats)
    seen, rows = set(), []
    for role, pa in pins:
        key = role
        k = 1
        while key in seen:
            k += 1
            key = f"{role}~{k}"
        seen.add(key)
        rows.append((key, pa))
    rows.sort()
    lines = [
        "-- GENERATED by formal/extract/extract.py; do not edit.",
        f"-- firmware pin map: {comment_text(str(a.label or a.board_rs))}, features = {comment_text(str(sorted(feats)))}",
        "import CohdlVerify.Design",
        "",
        "namespace Generated",
        "open CohdlVerify",
        "",
        f"/-- (firmware role, MCU pin) Sym pairs the image claims for `{comment_text(','.join(sorted(feats)))}`. -/",
        f"def {a.name} : FirmwarePins := [",
    ]
    syms = Symbols()
    for i, (role, pa) in enumerate(rows):
        lines.append(f"  ({syms.ref(role)}, {syms.ref(pa)}){',' if i + 1 < len(rows) else ''}")
    lines += ["]", "", f"def {a.name}Symbols : List (String × Nat) := ["]
    items = sorted(syms.used)
    for i, s_ in enumerate(items):
        lines.append(f"  ({lean_str(s_)}, {sym(s_)}){',' if i + 1 < len(items) else ''}")
    lines += ["]", "", "end Generated", ""]
    return "\n".join(lines)



class ClauseGen(ClauseGenerator):
    # USB supplied. Current sourced by U6 is negative in the pin convention.
    samples = {"OpenMicroDialRevB": {
        ("v", "USB_VBUS"): "5", ("v", "IO_3V3"): "33/10",
        ("v", "power::IO_FB"): "1/2", ("v", "power::PANEL_FB"): "1/2",
        ("i", "U6", "TS"): "-75/1000000", ("i", "U6", "BAT"): "-1/5",
    }}


def front_clauses(a):
    write_clauses(a, ClauseGen)


def front_checks(a):
    write_checks(a, operating=bool(ClauseGen.operating))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("cohdl")
    c.add_argument("--source", required=True)
    c.add_argument("--design", required=True)
    c.add_argument("--out", required=True)
    c.add_argument("--const", required=True)
    c.add_argument("--cohdl", default="cohdl")
    c.add_argument("--cohdl-version", default=None, help="label only")
    c.add_argument("--workdir", required=True)
    c.add_argument("--label", default=None)
    k = sub.add_parser("kicad")
    k.add_argument("--pcb", required=True)
    k.add_argument("--bom", required=True)
    k.add_argument("--design", required=True)
    k.add_argument("--out", required=True)
    k.add_argument("--const", required=True)
    k.add_argument("--pins-from", default=None, help="cohdl docs JSON supplying device pin tables")
    k.add_argument("--label", default=None)
    f = sub.add_parser("firmware")
    f.add_argument("--board-rs", required=True)
    f.add_argument("--features", required=True)
    f.add_argument("--name", required=True)
    f.add_argument("--out", required=True)
    f.add_argument("--label", default=None)
    cl = sub.add_parser("clauses")
    cl.add_argument("--contracts", required=True)
    cl.add_argument("--workdir", required=True, help="an already-built cohdl workdir (cohdl front end)")
    cl.add_argument("--design", required=True)
    cl.add_argument("--const", required=True, help="Generated.<const> the clauses are evaluated on")
    cl.add_argument("--ns", required=True)
    cl.add_argument("--out", required=True)
    cl.add_argument("--meta", required=True)
    cl.add_argument("--label", default=None)
    ck = sub.add_parser("checks")
    ck.add_argument("--meta", required=True)
    ck.add_argument("--proofs", required=True)
    ck.add_argument("--sequence-proofs", nargs=2, metavar=("PROOFS", "CHECKS"),
                    help="check sequences separately from the value-only ClauseCheck module")
    ck.add_argument("--designs", required=True)
    ck.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "cohdl":
        write(a.out, front_cohdl(a).lean(a.const))
    elif a.cmd == "kicad":
        write(a.out, front_kicad(a).lean(a.const))
    elif a.cmd == "clauses":
        front_clauses(a)
    elif a.cmd == "checks":
        front_checks(a)
    else:
        write(a.out, front_firmware(a))


if __name__ == "__main__":
    main()
