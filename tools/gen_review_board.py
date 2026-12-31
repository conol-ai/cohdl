"""Seated-body review boards for the RFC-035 model sweep, rendered by KiCad itself.

Usage:
  python3 -I tools/gen_review_board.py SPEC.json OUT_DIR [--cohdl target/debug/cohdl] [--no-render]

A review board is a real CoHDL design: one instance of a part on each land under
review, every pin `nc`, placed on a labelled grid inside a DXF board outline, then
built with `cohdl build --emit kicad_pcb` (or `kicad_review` for split plated
elbows, for rendering only). The board KiCad renders is therefore the
file a user would open, carrying the emitter's own `model` clauses; nothing about
the bodies is re-derived here. The generator adds only review furniture to the
emitted board, each piece labelled on the board itself:

- a silkscreen label under every land naming it;
- for each `refused` entry, the manufacturer's own model attached to that land
  under the manufacturer's own KiCad clause, in a marked row, so a placement the
  library refused (a body floating above the board, a body that measures
  differently) is seen on the board rather than described.

Rendering uses KiCad's own headless renderer, `kicad-cli pcb render` (KiCad 10, the
official `kicad/kicad:10.0` image through docker): a perspective three-quarter view,
a top view and, for each `detail` entry, a close view of that land.

SPEC.json:
  {"name": "review_passive",
   "lands": ["passive/CAPC_0402", ...],                  # package path below lib/ + land
   "refused": [{"land": "passive/RESC_0805", "step": "/path/R_0805.step" (or null: no body to show),
                "offset": [0, 0, 0], "rotate": [0, 0, 0], "note": "..."}],
   "detail": [{"land": "passive/CAPC_0402", "zoom": 14, "offset": [0, 0]}]}

A single-land review with a board overhang may also supply
"edge_coupon": {"thickness_mm": 1.6, "profile_mm": [[-20,-12,0],[20,-12,0],
[20,6.5,0],[-20,6.5,0]]}. Each triple gives local x, y, and the outgoing DXF
bulge. The review tool places the part at the origin and its label along the
rear (minimum-y) margin. The compiler still verifies the footprint's rules.
A fixture_note in the coupon documents choices specific to the review.
The tool displays it alongside the project path, never in PCB artwork.
An optional "overview" supplies camera settings for "iso" and "top".
The pan vector uses kicad-cli camera units. It never moves a land.

OUT_DIR receives the project, `out/<name>.kicad_pcb` and `<name>-*.png`. Review
boards are artefacts, never library content; this generator is what is committed.
"""
import argparse
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IMAGE = "kicad/kicad:10.0"
MARGIN = 3.0  # mm between courtyards
LABEL_GAP = 1.5  # mm from a courtyard to its label


def nc_line(index, pins):
    """The `nc:` statement leaving instance t<index>'s pins unconnected; None for a
    pin-less device (a mounting hole), where an empty `nc:` would not parse."""
    return "    nc: " + ", ".join("t%d.%s" % (index, p) for p in pins) if pins else None


def sexp_text(text):
    """TEXT as the body of a KiCad S-expression string: backslash and quote escaped."""
    return text.replace("\\", "\\\\").replace('"', '\\"')


def docs(package, cohdl, cache={}):
    if package not in cache:
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "d.json"
            subprocess.run([str(cohdl), "docs", str(ROOT / "lib" / package), "--out", str(out)],
                           check=True, capture_output=True)
            cache[package] = json.loads(out.read_text())
    return cache[package]


def manifest(package):
    text = (ROOT / "lib" / package / "cohdl.toml").read_text(encoding="utf-8")
    name = re.search(r'^name\s*=\s*"([^"]+)"', text, re.M).group(1)
    version = re.search(r'^version\s*=\s*"([^"]+)"', text, re.M).group(1)
    return name, version


def pins_of(device, variant=None):
    """The device's pin names; for a varianted device, only the pins of VARIANT (the part's own package)."""
    names = []
    for group in device["device"]["pins"]:
        if "variant" in group and variant is not None and group["variant"] != variant:
            continue
        for pin in group.get("pins", [group]):
            if pin["name"] not in names:
                names.append(pin["name"])
    return names


def dependents(package):
    """Package paths below lib/ whose manifests depend on `package` (parts often live there)."""
    name = manifest(package)[0]
    out = []
    for m in sorted((ROOT / "lib").rglob("cohdl.toml")):
        if (m.parent / "src").is_dir() and re.search(r'^\s*"?%s"?\s*=' % re.escape(name), m.read_text(encoding="utf-8"), re.M):
            out.append(m.parent.relative_to(ROOT / "lib").as_posix())
    return out


def land_part(package, land, cohdl):
    """(part fq, pin names, centred cell w, h, owning package) for the first part whose
    primary sits on the land, searching the land's package, then its dependents."""
    d = docs(package, cohdl)
    fp = next(i for i in d["items"] if i["kind"] == "footprint" and i["name"] == land)
    part = owner = None
    for pkg in [package] + dependents(package):
        dd = docs(pkg, cohdl)
        parts = sorted((i for i in dd["items"] if i["kind"] == "part" and i["part"]["primary"].get("footprint") == fp["fq"]),
                       key=lambda i: i["fq"])
        if parts:
            part, owner, items = parts[0], pkg, {i["fq"]: i for i in dd["items"] + dd.get("foreign", [])}
            break
    if part is None:
        return None
    court = fp["footprint"].get("courtyard") or {"size": ["4", "4"]}
    size = [float(v) for v in (court.get("size") or [court.get("diameter", 4)])]
    w, h = (size[0], size[0]) if len(size) == 1 else size
    # Grid cells and detail cameras are centred on the placement origin.
    # Allow for an offset courtyard before deriving the board and label positions.
    dx, dy = map(float, court.get("at", (0, 0)))
    w, h = w + 2 * abs(dx), h + 2 * abs(dy)
    return part["fq"], pins_of(items[part["part"]["device"]], part["part"].get("variant")), w, h, owner


def dxf_rect(x0, y0, x1, y1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    lines = ["0", "SECTION", "2", "ENTITIES", "0", "LWPOLYLINE", "8", "Edge.Cuts", "90", "4", "70", "1"]
    for x, y in pts:
        lines += ["10", "%g" % x, "20", "%g" % y]
    return "\n".join(lines + ["0", "ENDSEC", "0", "EOF"]) + "\n"


def edge_coupon(data, count, refused):
    """One connector in the local land frame. No inferred profile or stack."""
    if count != 1 or refused:
        raise ValueError("edge_coupon requires one land and no refused models")
    t, pts = data["thickness_mm"], data["profile_mm"]
    if not math.isfinite(t) or t <= 0 or len(pts) < 3:
        raise ValueError("invalid coupon thickness or profile")
    lines = ["0", "SECTION", "2", "ENTITIES", "0", "LWPOLYLINE", "8", "Edge.Cuts", "90", str(len(pts)), "70", "1"]
    for x, y, bulge in pts:
        if not all(math.isfinite(v) for v in (x, y, bulge)):
            raise ValueError("edge coupon needs finite vertices and bulges")
        lines += ["10", str(x), "20", str(y), "42", str(bulge)]
    return "\n".join(lines + ["0", "ENDSEC", "0", "EOF"]) + "\n", t, min(p[1] for p in pts) + LABEL_GAP


def uuid(seed):
    h = hashlib.sha256(seed.encode()).hexdigest()
    return "%s-%s-%s-%s-%s" % (h[:8], h[8:12], h[12:16], h[16:20], h[20:32])


def needs_split_slots(package, land, cohdl):
    return any(i["kind"] == "footprint" and i["name"] == land and i["footprint"].get("plated_elbows")
               for i in docs(package, cohdl)["items"])


def coupon_label_x(coupon):
    """An off-centre board edge can cut the label in half at the land origin."""
    xs = [x for x, _, _ in coupon["profile_mm"]]
    return (min(xs) + max(xs)) / 2


def build(spec, out, cohdl):
    rows = [(entry, False) for entry in spec["lands"]] + [(r["land"], True) for r in spec.get("refused", [])]
    cells = []
    for key, refused in rows:
        package, land = key.rsplit("/", 1)
        found = land_part(package, land, cohdl)
        if found is None:
            print("skip %s: no part sits on it" % key)
            continue
        cells.append((key, package, land, refused) + found)
    normal = [c for c in cells if not c[3]]
    marked = [c for c in cells if c[3]]
    # A cell is wide enough for its silkscreen label (0.9 mm text, ~0.75 mm per glyph).
    cw = max(max(c[6] for c in cells) + MARGIN, max(len(c[2]) for c in cells) * 0.75 + 2)
    ch = max(c[7] for c in cells) + MARGIN + 2 * LABEL_GAP
    cols = max(1, math.ceil(math.sqrt(len(normal) or 1)))
    places, labels = [], []
    for i, c in enumerate(normal):
        places.append((c, (i % cols) * cw, (i // cols) * ch))
    base = (math.ceil(len(normal) / cols) if normal else 0) * ch + (ch * 0.5 if marked else 0)
    rw = max(cw, 42.0)  # a refused cell is as wide as its note
    rcols = max(1, min(len(marked), 3))
    for i, c in enumerate(marked):
        places.append((c, (i % rcols) * rw, base + (i // rcols) * (ch + 3)))
    ys = [p[2] for p in places]
    half = [(rw if c[3] else cw) / 2 for c, _, _ in places]
    x0 = min(x - h for (_, x, _), h in zip(places, half)) - 2
    x1 = max(x + h for (_, x, _), h in zip(places, half)) + 2
    y0, y1 = min(ys) - ch / 2 - 2, max(ys) + ch / 2 + 2
    if marked:
        y1 += 4
    packages = sorted({c[1] for c in cells} | {c[8] for c in cells})
    deps = dict(manifest(p) for p in packages)
    toml = ['[package]', 'name = "%s"' % spec["name"].replace("_", "-"), 'version = "0.0.0"', '', '[dependencies]']
    toml += ['"%s" = "%s"' % (n, v) if not re.match(r"^[a-z0-9-]+$", n) else '%s = "%s"' % (n, v)
             for n, v in sorted(deps.items())]
    if "std" not in deps:
        toml.append('std = "0.3.0"')
    (out / "src").mkdir(parents=True, exist_ok=True)
    (out / "mechanical").mkdir(exist_ok=True)
    (out / "cohdl.toml").write_text("\n".join(toml) + "\n")
    coupon = spec.get("edge_coupon")
    if coupon is not None:
        outline, thickness, rear_label_y = edge_coupon(coupon, len(places), marked)
    else:
        outline = dxf_rect(x0, y0, x1, y1)
    (out / "mechanical" / "outline.dxf").write_text(outline)
    src = ["design %s {" % "".join(w.capitalize() for w in spec["name"].split("_"))]
    for i, (c, _, _) in enumerate(places):
        src.append("    inst t%d: %s" % (i, c[4]))
    for i, (c, _, _) in enumerate(places):
        line = nc_line(i, c[5])
        if line:
            src.append(line)
    src += ["    layout {", '        board_outline: "mechanical/outline.dxf"']
    if coupon is not None:
        src.append("        board_thickness: %smm" % thickness)
    for i, (c, x, y) in enumerate(places):
        src.append("        place t%d at (%smm, %smm)" % (i, round(x, 3), round(y, 3)))
    src += ["    }", "}", ""]
    (out / "src" / "main.cohdl").write_text("\n".join(src))
    # Split slots are solely for visual inspection. Keep the distinctive
    # filename even in the generated review project.
    review = any(needs_split_slots(c[1], c[2], cohdl) for c in cells)
    if review:
        print("Inspection only. Do not use KiCad drill files for plated elbows.")
    fmt = "kicad_review" if review else "kicad_pcb"
    run = subprocess.run([str(cohdl), "build", str(out), "--emit", fmt], capture_output=True, text=True)
    if run.returncode:
        sys.exit("build failed:\n" + run.stderr[-3000:])
    suffix = ".review.kicad_pcb" if review else ".kicad_pcb"
    board = out / "out" / (spec["name"].replace("_", "-") + suffix)
    text = board.read_text(encoding="utf-8")
    # The emitter's designators, from design.lock: "<Design>::t<i>" = "<ref>".
    refs = {int(m.group(1)): m.group(2) for m in
            re.finditer(r'^"[^"]*::t(\d+)" = "([^"]+)"', (out / "design.lock").read_text(), re.M)}
    extra = []
    for i, (c, x, y) in enumerate(places):
        if coupon is not None:
            x = coupon_label_x(coupon)
        label = c[2] + ("  [REFUSED]" if c[3] else "")
        extra.append('  (gr_text "%s" (at %s %s 0) (layer "F.SilkS") (uuid "%s") (effects (font (size 0.9 0.9) (thickness 0.13))))'
                     % (label, round(x, 3), round(rear_label_y if coupon is not None else y + c[7] / 2 + LABEL_GAP, 3), uuid(label + str(i))))
    if marked:
        extra.append('  (gr_text "REFUSED: source body, source placement" (at %s %s 0) (layer "F.SilkS") (uuid "%s") (effects (font (size 1.2 1.2) (thickness 0.18)) (justify left)))'
                     % (round(x0 + 1, 3), round(base - ch / 2 - 0.5, 3), uuid("refused-banner")))
    refused = {r["land"]: r for r in spec.get("refused", [])}
    for i, (c, x, y) in enumerate(places):
        if not c[3]:
            continue
        r = refused[c[0]]
        if r.get("step") is not None:
            (out / "out" / "3d").mkdir(exist_ok=True)
            shutil.copyfile(r["step"], out / "out" / "3d" / ("refused__" + Path(r["step"]).name))
        try:
            text, note = refusal(text, refs[i], r, x, y + c[7] / 2 + LABEL_GAP + 1.4)
        except ValueError as e:
            sys.exit("%s: %s" % (c[0], e))
        extra.append(note)
    text = text.rstrip()[:-1].rstrip() + "\n" + "\n".join(extra) + "\n)\n"
    board.write_text(text, encoding="utf-8")
    return board, places


def refusal(text, designator, entry, x, note_y):
    """(board text, note) for one refused land: the source's own model attached to the
    footprint `designator` under its own clause, and the note's silkscreen text.

    With no body to show (`step` is null) the board text is returned unchanged: the
    tile is the bare land and its note, never a silently missing row.
    """
    note = '  (gr_text "%s" (at %s %s 0) (layer "F.SilkS") (uuid "%s") (effects (font (size 0.7 0.7) (thickness 0.1))))' % (
        sexp_text(entry["note"]), round(x, 3), round(note_y, 3), uuid(entry["note"]))
    if entry.get("step") is None:
        return text, note
    clause = '(model "${KIPRJMOD}/3d/refused__%s" (offset (xyz %g %g %g)) (scale (xyz 1 1 1)) (rotate (xyz %g %g %g)))' % (
        (Path(entry["step"]).name,) + tuple(entry["offset"]) + tuple(entry["rotate"]))
    ref = '(property "Reference" "%s"' % designator
    if ref not in text:
        raise ValueError("no footprint carries reference %s" % designator)
    at = text.index(ref)
    start = text.rfind("(footprint ", 0, at)
    end = footprint_end(text, start)
    block = text[start:end]
    if "(model " in block:
        raise ValueError("it already carries a model; a refused entry must be a land the library left without one")
    block = block[:-1].rstrip() + "\n\t\t" + clause + "\n\t)"
    return text[:start] + block + text[end:], note


def footprint_end(text, start):
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "(":
            depth += 1
        elif text[i] == ")":
            depth -= 1
            if depth == 0:
                return i + 1
    raise ValueError("unbalanced footprint")



def render(board, out, name, args):
    rel = board.relative_to(out)
    cmd = ["docker", "run", "--rm", "--user", "%d:%d" % (__import__("os").getuid(), __import__("os").getgid()),
           "-e", "HOME=/tmp", "-v", "%s:/w" % out, "-w", "/w/" + str(rel.parent), IMAGE,
           "kicad-cli", "pcb", "render", "--quality", "high", "--background", "opaque"] + args + \
          ["-o", "/w/" + name, rel.name]
    run = subprocess.run(cmd, capture_output=True, text=True)
    if run.returncode:
        sys.exit("render failed:\n" + run.stdout[-2000:] + run.stderr[-2000:])
    return out / name


def detail_spec(spec, key):
    short = key.rsplit("/", 1)[1]
    refused = [r for r in spec.get("refused", []) if r["land"] == key]
    one = {"name": "%s_detail_%s" % (spec["name"], short.lower()),
           "lands": [] if refused else [key], "refused": refused}
    if "edge_coupon" in spec:
        # Rebuild the detail at the same datum, including stock and reliefs.
        if spec["lands"] != [key] or spec.get("refused"):
            raise ValueError("an edge detail must match its single-land coupon")
        one["edge_coupon"] = spec["edge_coupon"]
    return one


def overview_args(spec, side):
    """Keep the standard KiCad framing unless the seated body needs a wider view."""
    camera = spec.get("overview", {}).get(side, {})
    if side == "iso":
        view = ["--perspective", "--rotate", camera.get("rotate", "-55,0,25"),
                "--zoom", str(camera.get("zoom", 1.25)), "-w", "2400", "-h", "1600"]
    elif side == "top":
        view = ["--side", "top", "-w", "2400", "-h", "2000"]
        if "zoom" in camera:
            view += ["--zoom", str(camera["zoom"])]
    else:
        raise ValueError("unknown overview")
    if "pan" in camera:
        view += ["--pan", "%g,%g,%g" % tuple(camera["pan"])]
    return view


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("spec")
    parser.add_argument("out")
    parser.add_argument("--cohdl", default=str(ROOT / "target/debug/cohdl"))
    parser.add_argument("--no-render", action="store_true")
    args = parser.parse_args()
    spec = json.loads(Path(args.spec).read_text())
    out = Path(args.out).resolve()
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    board, places = build(spec, out, args.cohdl)
    print("board %s (%d lands)" % (board, len(places)))
    if note := spec.get("edge_coupon", {}).get("fixture_note"):
        print("Review fixture only.", note)
    if args.no_render:
        return
    stem = spec["name"]
    shots = [render(board, out, stem + "-" + side + ".png", overview_args(spec, side))
             for side in ("iso", "top")]
    for d in spec.get("detail", []):
        # Details rebuild a single land and can pan to e.g. a pad row.
        key = d["land"]
        short = key.rsplit("/", 1)[1]
        sub = out / ("detail-" + short)
        dboard, _ = build(detail_spec(spec, key), sub, args.cohdl)
        dx, dy = d.get("offset", [0, 0])
        rot = d.get("rotate", "-62,0,30")
        view = ["--perspective", "--rotate", rot, "--zoom", str(d.get("zoom", 12)), "-w", "1800", "-h", "1200"]
        if dx or dy:
            view += ["--pan", "%g,%g,0" % (dx / 10, -dy / 10)]
        shots.append(render(dboard, out, "%s-detail-%s.png" % (stem, short), view))
    for s in shots:
        print("rendered", s)


if __name__ == "__main__":
    main()
