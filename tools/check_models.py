"""Vendored 3D model guard (RFC-035 library rule): the body must fit its land.

Usage: python3 -I tools/check_models.py [--cohdl target/debug/cohdl] [LIB]

LIB bounds the search for dependent packages. It defaults to this checkout's
lib/ directory. For an isolated check pass the directory containing the
staged packages, including every consumer needed to audit shared lands.

The compiler proves a `model` clause is well formed (E816) and that the file
exists inside the package (E817). It cannot prove the body is the right one
for the land, so this guard reads every vendored model and its provenance
record (`<model>.md` beside the file) and fails when:

- the recorded sha256 is not the file's;
- the STEP's length unit is not millimetres;
- the body does not sit on the board or lacks a checked window or edge opening;
- its measured L x W x H lies outside the datasheet's own stated min..max
  (`- Datasheet range` line; the deviation from nominal must then be stated in
  a `- Deviation from nominal` line), or, where the datasheet states only a
  nominal, differs from it by more than 0.02 mm (a generic body for the wrong
  part: the 3225 crystal, KiCad 0.64 mm against the ABM8's 0.80 mm max, fails);
- its height exceeds the tallest part entry (primary or alternate) on the land
  whose height is known, from `<model>.heights.json`; an entry whose maximum
  exceeds what the body represents (its datasheet row's T + tolerance) needs a
  `- Deviation:` line naming its MPN and the amount above the body's height; entries with no
  evidence are counted, never passed or failed, and the record must declare
  the count; the evidence must cover exactly the land's entries;
- the file is larger than 1 MB (the package size policy);
- with `--release`, its review is unsigned.

Library-wide: every footprint of every package under lib/ must resolve to
exactly one of a `model` clause, a `models/<land>.no-body.md` record with a
`- Reason:` line, or a `<package>/<land>` line in tools/models_pending.txt;
a pending line naming no land fails, so the list only shrinks. `--release`
(the manual pre-publish gate, never CI) also fails any pending land and any
unsigned review. A generated body's record carries `- Generator spec: {json}`
and the file must equal tools/gen_models.py's output for that spec.
- it leaves the footprint's courtyard, misses a pad (a termination off
  copper), or lies across the axis its two pads are separated on.

Footprints come from source (the `model` clause) and geometry from the real
compiler's `cohdl docs` JSON, so pads, courtyards and pad rotations are read
the way every emitter reads them. Only the transforms the guard can evaluate
exactly are accepted (any offset, rotation about z in quarter turns); any
other transform fails loudly rather than being skipped.
"""
import argparse
import hashlib
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOL = 0.01  # mm: measurement tolerance for body dimensions and seating
# RFC-035 open question 5, resolved 2026-12-02: no model file above 1 MB is
# vendored. A larger manufacturer body is measured and replaced by a generated
# one, so a package stays publishable (the registry buffers a whole package in
# a Worker: about 128 MB of heap behind a 100 MB request cap).
MAX_MODEL_BYTES = 1_000_000

MODEL = re.compile(
    r'^\s*model\s+"([^"]+)"'
    r'(?:\s+at\s+\(\s*([-\d.]+)mm\s*,\s*([-\d.]+)mm\s*,\s*([-\d.]+)mm\s*\))?'
    r'(?:\s+rotate\s+\(\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*\))?\s*$',
    re.M,
)
FOOTPRINT = re.compile(r"^(?:pub\s+)?footprint\s+(\w+)\s*\{(.*?)^\}", re.M | re.S)
POINT = re.compile(r"CARTESIAN_POINT\s*\(\s*'[^']*'\s*,\s*\(([^)]*)\)\s*\)")
# An adjustable, round panel connector has no single PCB seating height.
# Keep installed dimensions distinct from a manufacturer's part rating.
PANEL = re.compile(r"^- Panel installation: axis ([0-9]+(?:\.[0-9]+)?) mm above PCB, "
                   r"diameter ([0-9]+(?:\.[0-9]+)?) mm\.$", re.M)
RECORD = {
    "sha256": re.compile(r"^- sha256: ([0-9a-f]{64})\s*$", re.M),
    "body": re.compile(r"^- (?:Datasheet|Installed) body \(L x W x H\): ([\d.]+) x ([\d.]+) x ([\d.]+) mm\s*$", re.M),
    "max_height": re.compile(r"^- Max part height on the land: ([\d.]+ mm|unknown)\s*$", re.M),
    "represents": re.compile(r"^- Body represents parts up to: ([\d.]+) mm\b", re.M),
    "unknown": re.compile(r"^- Entries without height evidence: (\d+) of (\d+)\s*$", re.M),
    "reviewed": re.compile(r"^- Reviewed: (.+?)\s*$", re.M),
}
DEVIATION = re.compile(r"^- Deviation: (.+)$", re.M)
# Each axis is `min..max`, `..max` (a maximum only), `REF n` (a reference dimension:
# the drawing states it without a tolerance, as a reference) or `NOM n` (a bare
# nominal: no tolerance printed, so the body must be within BARE_TOL of it).
_AXIS = r"(REF [\d.]+|NOM [\d.]+|[\d.]*\.\.[\d.]+)"
RANGE = re.compile(r"^- (?:Datasheet|Installed) range \(L x W x H\): %s x %s x %s mm\s*$" % (_AXIS, _AXIS, _AXIS), re.M)
MAX_ENVELOPE = "maximum envelope; the datasheet states a maximum only"
REFERENCE = "reference value; the drawing states a reference dimension only"
TOP_OF_RANGE = "the top of the drawing's own height range, so the body never understates the part"


def height_phrase(minimum):
    """What a generated body's height at the stated maximum is: a maximum-only envelope,
    or the top of a range the drawing states in full. Never the first for the second."""
    return MAX_ENVELOPE if minimum is None else TOP_OF_RANGE
NOMINAL_DEV = re.compile(r"^- Deviation from nominal \(L, W, H\): ([-+][\d.]+), ([-+][\d.]+), ([-+][\d.]+) mm\s*$", re.M)
BARE_TOL = 0.02  # mm: a datasheet nominal with no stated tolerance
EPS = 0.001  # mm: measurement noise on a range bound
GENERATED = re.compile(r"^- Generator spec: (\{.*\})\s*$", re.M)
REASON = re.compile(r"^- Reason: (\S.*)$", re.M)
PENDING = ROOT / "tools/models_pending.txt"
UNSIGNED = "TO BE FILLED"


class ModelError(Exception):
    pass


ENTITY = re.compile(r"#(\d+)\s*=\s*([A-Z0-9_]+)?\s*\((.*?)\)\s*;", re.S)


def step_bbox(path):
    """(xmin, xmax, ymin, ymax, zmin, zmax) of a STEP model, in mm, model frame.

    Every CARTESIAN_POINT counts except those that only locate a shape
    representation's own placement (the AXIS2_PLACEMENT_3D items listed in a
    *SHAPE_REPRESENTATION): those are frames, not geometry, and counting them
    pulls a body that does not span its origin out to (0, 0, 0)."""
    text = Path(path).read_text(encoding="latin-1")
    if "SI_UNIT(.MILLI.,.METRE.)" not in text.replace(" ", ""):
        raise ModelError("%s: length unit is not millimetres" % path)
    entities = {int(m.group(1)): (m.group(2) or "", m.group(3)) for m in ENTITY.finditer(text)}
    frames = set()
    for kind, body in entities.values():
        if kind.endswith("SHAPE_REPRESENTATION"):
            for ref in re.findall(r"#(\d+)", body):
                k, b = entities.get(int(ref), ("", ""))
                if k == "AXIS2_PLACEMENT_3D":
                    frames.add(int(re.search(r"#(\d+)", b).group(1)))
    points = []
    for num, (kind, body) in entities.items():
        if kind != "CARTESIAN_POINT" or num in frames:
            continue
        m = re.search(r"\(([^()]*)\)\s*$", body)
        values = [float(v) for v in m.group(1).split(",")] if m else []
        if len(values) == 3:
            points.append(values)
    if not points:
        raise ModelError("%s: no CARTESIAN_POINT" % path)
    xs, ys, zs = zip(*points)
    return min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)


def transform(bbox, offset, rotate):
    """Land-frame extents of a model-frame box under a CoHDL `model` clause.

    A STEP model is in KiCad's model frame (+y up = the board's -y). The
    clause's `rotate` reaches KiCad unchanged and KiCad applies Rz(-rz) in the
    model frame; its `at` is in the land frame (RFC-035 §1) and the emitter
    converts it for KiCad (y negated, src/emit/models.rs). So a land-frame
    point is flip_y(Rz(-rz)·p) + at. Only quarter turns about z are evaluated."""
    rx, ry, rz = rotate
    if rx % 360 or ry % 360 or rz % 90:
        raise ModelError("rotate (%d, %d, %d) is outside what this guard evaluates exactly" % rotate)
    x0, x1, y0, y1, z0, z1 = bbox
    for _ in range((-rz % 360) // 90):  # Rz(+90) in the model frame: (x, y) -> (-y, x)
        x0, x1, y0, y1 = -y1, -y0, x0, x1
    x0, x1, y0, y1 = x0, x1, -y1, -y0  # model frame -> land frame
    dx, dy, dz = offset
    return x0 + dx, x1 + dx, y0 + dy, y1 + dy, z0 + dz, z1 + dz


def read_record(path):
    if not path.is_file():
        raise ModelError("%s: provenance record missing" % path)
    text = path.read_text(encoding="utf-8")
    out = {}
    for key, pattern in RECORD.items():
        m = pattern.search(text)
        if not m:
            raise ModelError("%s: no `%s` line" % (path, pattern.pattern))
        if key in ("sha256", "reviewed"):
            out[key] = m.group(1)
        elif key == "max_height":
            out[key] = (None if m.group(1) == "unknown" else float(m.group(1).split()[0]),)
        elif key == "unknown":
            out[key] = tuple(int(g) for g in m.groups())
        else:
            out[key] = tuple(float(g) for g in m.groups())
    out["max_height"] = out["max_height"][0]
    out["represents"] = out["represents"][0]
    out["deviations"] = DEVIATION.findall(text)
    r = RANGE.search(text)
    # A blank minimum (`..1.60`) is a dimension the datasheet states as a maximum only;
    # `REF n` / `NOM n` become ("REF", n) / ("NOM", n) in place of (min, max).
    out["range"] = None
    if r:
        rng = []
        for axis in r.groups():
            if axis[:4] in ("REF ", "NOM "):
                rng += [axis[:3], float(axis[4:])]
            else:
                lo, hi = axis.split("..")
                rng += [float(lo) if lo else None, float(hi)]
        out["range"] = tuple(rng)
    if re.search(r"^- (?:Installed |Panel installation:)", text, re.M):
        # No mixing in a datasheet range or carrying the installation
        # height into the per-MPN evidence, even on hand-edited records.
        panel = PANEL.findall(text)
        if (len(panel) != 1 or text.count("- Panel installation:") != 1
                or len(RECORD["body"].findall(text)) != 1 or len(RANGE.findall(text)) != 1
                or not re.search(r"^- Installed body ", text, re.M)
                or not re.search(r"^- Installed range ", text, re.M)):
            raise ModelError("%s: panel geometry needs one installed body, range and panel datum" % path)
        axis, diameter = map(float, panel[0])
        if (not GENERATED.search(text) or not math.isfinite(axis + diameter) or diameter <= 0
                or axis < diameter / 2 or out["max_height"] is not None
                or out["unknown"][0] != out["unknown"][1]):
            raise ModelError("%s: use a generated panel body and leave per-part heights unknown" % path)
        wanted = (diameter, axis + diameter / 2)
        if (any(abs(a - b) > EPS for a, b in zip(out["body"][1:], wanted))
                or out["range"][::2] != ("NOM", "NOM", "NOM")
                or any(abs(a - b) > EPS for a, b in zip(out["body"], out["range"][1::2]))):
            raise ModelError("%s: installed width and height must follow the panel diameter and axis" % path)
        out["panel"] = (axis, diameter)
    d = NOMINAL_DEV.search(text)
    out["nominal_dev"] = tuple(float(v) for v in d.groups()) if d else None
    out["text"] = text
    return out


def read_heights(path):
    """Rows [part, role, mfr, mpn, max mm or None, basis] for every entry on the land."""
    if not path.is_file():
        raise ModelError("%s: part-height evidence missing" % path)
    return json.loads(path.read_text(encoding="utf-8"))["rows"]


def dependents(package, lib=ROOT / "lib"):
    """Find users of a shared land only in the library being checked."""
    package = Path(package).resolve()
    if not package.is_relative_to(Path(lib).resolve()):
        raise ModelError(f"{package} lies outside the selected library {lib}")
    candidates = packages(lib)
    name = re.search(r'^name\s*=\s*"([^"]+)"', (package / "cohdl.toml").read_text(encoding="utf-8"), re.M).group(1)
    out = []
    for other in candidates:
        if other.resolve() == package:
            continue
        m = other / "cohdl.toml"
        if re.search(r'^\s*"?%s"?\s*=' % re.escape(name), m.read_text(encoding="utf-8"), re.M):
            out.append(other)
    return out


def all_entries(package, fq, cohdl, own_doc=None, *, lib=ROOT / "lib"):
    """Part entries on land `fq`, from the land's own package and every package depending on it."""
    entries = set()
    for pkg in [Path(package)] + dependents(package, lib=lib):
        doc = own_doc if (own_doc is not None and pkg == Path(package)) else docs(pkg, cohdl)
        entries |= land_entries(doc, fq)
    return entries


def land_entries(doc, fq):
    """{(part, role, mfr, mpn)} for every part entry whose footprint is `fq`."""
    entries = set()
    for item in doc["items"]:
        if item.get("kind") != "part":
            continue
        primary = item["part"]["primary"]
        for role, entry in [("primary", primary)] + [("alt", a) for a in item["part"].get("alts", [])]:
            if entry.get("footprint", primary.get("footprint")) != fq:
                continue
            fields = {f["name"]: f["value"] for f in entry["fields"]}
            entries.add((item["name"], role, fields.get("mfr"), fields.get("mpn")))
    return entries


def declared_models(package):
    """{footprint name: (relative path, offset, rotate)} from the package source."""
    found = {}
    for source in sorted((package / "src").rglob("*.cohdl")):
        for fp in FOOTPRINT.finditer(source.read_text(encoding="utf-8")):
            for m in MODEL.finditer(fp.group(2)):
                offset = tuple(float(m.group(i) or 0) for i in (2, 3, 4))
                rotate = tuple(int(m.group(i) or 0) for i in (5, 6, 7))
                found[fp.group(1)] = (m.group(1), offset, rotate)
    return found


def docs(package, cohdl, _cache={}):
    key = str(Path(package).resolve())
    if key in _cache:
        return _cache[key]
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "docs.json"
        subprocess.run([str(cohdl), "docs", str(package), "--out", str(out)], check=True, capture_output=True)
        _cache[key] = json.loads(out.read_text())
        return _cache[key]


def pad_extent(name, pad):
    """(width, height) of a pad definition as `cohdl docs` reports it, per RFC-018 shape.

    rect/oval: size is (w, h); circle: size is (d); annulus: size is (outer, inner),
    so the copper's extent is the outer diameter. A polygon's vertices are not in
    a polygon without its `vertices` in the docs cannot be measured: that is an
    error, never a guess. With them, the extent is twice the farthest vertex on
    each axis (symmetric about the pad centre, so a rotated placement stays bounded).
    """
    shape = pad.get("shape", "rect")
    size = [float(v) for v in pad.get("size", [])]
    if shape == "polygon" and pad.get("vertices"):
        # The outline's own extent, about the pad centre (the placement adds rotation).
        xs = [abs(float(x)) for x, _ in pad["vertices"]]
        ys = [abs(float(y)) for _, y in pad["vertices"]]
        return 2 * max(xs), 2 * max(ys)
    if shape in ("rect", "oval") and len(size) == 2:
        return size[0], size[1]
    if shape == "circle" and len(size) == 1:
        return size[0], size[0]
    if shape == "annulus" and len(size) == 2:
        return size[0], size[0]
    raise ModelError("pad %s: shape %r with size %s has no extent this guard can measure%s" % (
        name, shape, size, " (these docs carry no `vertices` for the polygon)" if shape == "polygon" else ""))


def pad_rects(footprint, pads):
    """Axis-aligned extents of each placed pad: (x0, x1, y0, y1)."""
    rects = []
    for placed in footprint["pads"]:
        w, h = pad_extent(placed["pad"], pads[placed["pad"]])
        a = math.radians(float(placed.get("rotate", 0)))
        hw = (abs(w * math.cos(a)) + abs(h * math.sin(a))) / 2
        hh = (abs(w * math.sin(a)) + abs(h * math.cos(a))) / 2
        x, y = float(placed["x"]), float(placed["y"])
        rects.append((x - hw, x + hw, y - hh, y + hh))
    return rects


def courtyard_problems(court, box):
    """Why the body's bounding box (x0, x1, y0, y1) leaves the courtyard; [] when it does not."""
    if not court:
        return []
    x0, x1, y0, y1 = box
    cx, cy = (float(v) for v in court["at"])
    size = [float(v) for v in court["size"]]
    if court["shape"] == "rect" and len(size) == 2:
        cw, ch = size
        inside = not (x0 < cx - cw / 2 - TOL or x1 > cx + cw / 2 + TOL or y0 < cy - ch / 2 - TOL or y1 > cy + ch / 2 + TOL)
    elif court["shape"] == "circle" and len(size) == 1:
        r = size[0] / 2
        inside = all(math.hypot(x - cx, y - cy) <= r + TOL for x in (x0, x1) for y in (y0, y1))
    else:
        return ["courtyard shape %r with size %s cannot be checked" % (court["shape"], size)]
    return [] if inside else ["body leaves the courtyard"]


EDGE_MOUNT = re.compile(r"^- Mounting: board edge, cleared by board_fit outside\s*$", re.M)


def edge_mount_problems(footprint, solids, generator):
    """Conservative proof in the land frame for a byte-reproduced generated model.

    Every complete prism that descends through the seating plane must fit in
    ONE outside rectangle. Testing vertices independently would miss an object
    bridging the board between two slots. A seat also needs positive area.
    """
    boxes = {"inside": [], "outside": []}
    for rule in footprint.get("board_fit", []):
        if rule["kind"] in boxes:
            boxes[rule["kind"]].append(tuple(map(float, rule["dimensions"])))

    def contains(which, x0, x1, y0, y1):
        return any(a <= x0 < x1 <= c and b <= y0 < y1 <= d for a, b, c, d in boxes[which])

    below = seated = False
    for i, solid in enumerate(solids):
        kind = solid["kind"]
        if kind not in {"box", "prism", "chamfered_box", "xz_prism", "yz_prism"}:
            return ["cannot prove board-edge clearance of a %s" % kind]
        for polygon, start, end, _ in generator.prisms(solid):
            # Match the generator's emitted coordinates, including STEP rounding.
            u, v = zip(*polygon)
            axes = [(min(a), max(a)) for a in (u, v)]
            axes.insert({"yz_prism": 0, "xz_prism": 1}.get(kind, 2), (start, end))
            (x0, x1), (y0, y1), (z0, _) = [(generator.canon(a), generator.canon(b)) for a, b in axes]
            if z0 < 0:
                below = True
                if not contains("outside", x0, x1, y0, y1):
                    return ["solid %d below the board lacks one enclosing `board_fit outside` rectangle" % (i + 1)]
            elif z0 == 0 and kind == "box" and contains("inside", x0, x1, y0, y1):
                seated = True
    if not below:
        return ["record declares a board edge mount but the body does not reach below the board"]
    if not seated:
        return ["board edge mount needs a flat seating box at z = 0 in `board_fit inside`"]
    return []


def check_footprint(name, footprint, pads, model_path, offset, rotate, record, heights, release=False):
    """Every reason this body does not fit this land; empty when it does.

    `heights` is the land's per-entry evidence: the body is compared against
    the tallest KNOWN entry, entries with no evidence are counted and must be
    declared in the record, and an entry taller than the body needs its own
    `- Deviation:` line naming its MPN and the amount."""
    problems = []
    size = model_path.stat().st_size
    if size > MAX_MODEL_BYTES:
        problems.append("%d bytes exceeds the package size policy (%d bytes per model file, RFC-035 open "
                        "question 5): generate a body to its measured extents instead" % (size, MAX_MODEL_BYTES))
    actual = hashlib.sha256(model_path.read_bytes()).hexdigest()
    if actual != record["sha256"]:
        problems.append("sha256 %s, the record says %s" % (actual, record["sha256"]))
    x0, x1, y0, y1, z0, z1 = transform(step_bbox(model_path), offset, rotate)
    length, width, height = x1 - x0, y1 - y0, z1 - z0
    # An ordinary body sits on the board. Reverse mounts need their own window,
    # edge mounts a generated solid proof and a checked board profile.
    reverse = bool(REVERSE.search(record.get("text", "")))
    edge = bool(EDGE_MOUNT.search(record.get("text", "")))
    if edge:
        if reverse or footprint.get("window"):
            problems.append("board edge and reverse window mounting cannot be combined")
        if any(offset) or any(rotate):
            problems.append("an edge mount requires an identity model placement")
        if not GENERATED.search(record["text"]):
            problems.append("a board edge mount requires a reproducible generator spec")
    elif z0 < -TOL:
        if not footprint.get("window"):
            problems.append("body bottom at z = %.3f mm, below the board, and the land has no window: a body may sit "
                            "below the board surface only through a window cut-out" % z0)
        elif not reverse:
            problems.append("body bottom at z = %.3f mm, below the board through the land's window, but the record does "
                            "not state '- Mounting: reverse, through the land's window'" % z0)
    elif z0 > TOL:
        problems.append("body bottom at z = %.3f mm, not on the board" % z0)
    elif reverse:
        problems.append("record states a reverse mount, but the body does not reach below the board")
    if "panel" in record:
        if any(offset) or any(rotate) or edge or reverse or abs(z0) > EPS:
            problems.append("panel installation requires an identity placement seated at z = 0")
        if any(h[4] is not None for h in heights):
            problems.append("an installed height cannot establish a part maximum")
    want = record["body"]
    got = (length, width, height)
    rng = record.get("range")
    if rng:
        # The datasheet's own tolerance decides: inside the part is a measurement,
        # outside it is a defect. The deviation from nominal must be on record.
        generated = bool(GENERATED.search(record.get("text", "")))
        for axis, value, lo, hi in zip("LWH", got, rng[0::2], rng[1::2]):
            if lo == "REF":
                # A reference dimension is the drawing's best statement of the part, not a
                # validated range: like a maximum, it can size a body we generate (exactly
                # at the reference value), but it can never validate somebody else's body.
                if not generated:
                    problems.append("body %s is unverified: the drawing states a reference dimension only (%s mm REF), "
                                    "which cannot validate a third-party body; generate the body at it instead" % (axis, hi))
                elif abs(value - hi) > EPS or REFERENCE not in record.get("text", ""):
                    problems.append("generated body %s %.3f mm must be the reference value %s mm, recorded as '%s'"
                                    % (axis, value, hi, REFERENCE))
            elif lo == "NOM":
                if abs(value - hi) > BARE_TOL + EPS:
                    problems.append("body %s %.3f mm, the datasheet's bare nominal is %s mm (no tolerance stated, "
                                    "so within %s mm is required)" % (axis, value, hi, BARE_TOL))
            elif lo is None:
                # A maximum is an envelope, not a dimension. It can size a body we
                # generate (at the maximum, never understating the part), but it
                # can never validate somebody else's body: anything shorter passes
                # "<= max", which is how the 0.64 mm crystal slipped past a 0.80 max.
                if not generated:
                    problems.append("body %s is unverified: the datasheet states a maximum only (%s mm), and a "
                                    "maximum is an envelope that cannot validate a third-party body; generate "
                                    "the body at the maximum instead" % (axis, hi))
                elif abs(value - hi) > EPS or MAX_ENVELOPE not in record.get("text", ""):
                    problems.append("generated body %s %.3f mm must be the stated maximum %s mm, recorded as '%s'"
                                    % (axis, value, hi, MAX_ENVELOPE))
            elif value < lo - EPS or value > hi + EPS:
                problems.append("body %s %.3f mm is outside the datasheet's %s..%s mm" % (axis, value, lo, hi))
        text = record.get("text", "")
        if MAX_ENVELOPE in text and None not in rng[0::2]:
            problems.append("record says '%s', but its range states a minimum on every axis; say '%s'"
                            % (MAX_ENVELOPE, TOP_OF_RANGE))
        # Each claim is tied to the axis it names: the wording and the numbers cannot disagree.
        hline = re.search(r"^- Height: (.*)$", text, re.M)
        if hline and MAX_ENVELOPE in hline.group(1) and rng[4] is not None:
            problems.append("the Height line says '%s', but the range states H min %s" % (MAX_ENVELOPE, rng[4]))
        if hline and TOP_OF_RANGE in hline.group(1) and rng[4] is None:
            problems.append("the Height line says '%s', but the range states H as a maximum only" % TOP_OF_RANGE)
        plan = re.search(r"^- Plan \(([^)]*)\): (.*)$", text, re.M)
        if plan and MAX_ENVELOPE in plan.group(2):
            for name in (a.strip() for a in plan.group(1).split(",")):
                lo = {"D": rng[0], "L": rng[0], "E": rng[2], "W": rng[2]}.get(name, "?")
                if lo is not None:
                    problems.append("the Plan line says %s is a maximum only, but the range states its minimum %s" % (name, lo))
        dev = tuple(round(a - b, 3) + 0.0 for a, b in zip(got, want))
        stated = record.get("nominal_dev")
        if stated is None or any(abs(a - b) > EPS for a, b in zip(dev, stated)):
            problems.append("deviation from nominal is %+.3f, %+.3f, %+.3f mm; the record %s"
                            % (dev + ("states %s" % (stated,) if stated else "does not state it",)))
    elif any(abs(a - b) > BARE_TOL + EPS for a, b in zip(got, want)):
        problems.append("body measures %.3f x %.3f x %.3f mm, the datasheet body is %s x %s x %s mm "
                        "(no tolerance stated, so within %s mm is required)" % (got + want + (BARE_TOL,)))
    known = [r for r in heights if r[4] is not None]
    unknown = len(heights) - len(known)
    tallest = max((r[4] for r in known), default=None)
    if tallest is None:
        if record["max_height"] is not None:
            problems.append("record says max part height %s mm, the evidence has no known entry" % record["max_height"])
    else:
        if record["max_height"] is None or abs(tallest - record["max_height"]) > TOL / 2:
            problems.append("record says max part height %s mm, the evidence's tallest known entry is %s mm"
                            % (record["max_height"], tallest))
        if z1 > tallest + TOL:
            problems.append("body height %.3f mm exceeds the land's max part height %s mm" % (z1, tallest))
    spec = GENERATED.search(record.get("text", ""))
    if spec:
        if str(Path(__file__).resolve().parent) not in sys.path:  # `python3 -I` omits the script's directory
            sys.path.insert(0, str(Path(__file__).resolve().parent))
        import gen_models
        model_spec = json.loads(spec.group(1))
        expected = gen_models.generate(model_spec)
        if model_path.read_bytes() != expected:
            problems.append("file is not the generator's output for the spec its record names")
        elif edge:
            problems += edge_mount_problems(footprint, model_spec["solids"], gen_models)
    if record["unknown"] != (unknown, len(heights)):
        problems.append("record declares %d of %d entries without height evidence, the evidence has %d of %d"
                        % (record["unknown"] + (unknown, len(heights))))
    body_h = want[2]
    if record["represents"] < body_h - TOL / 2:
        problems.append("record says the body represents parts up to %s mm, below its own height %s mm"
                        % (record["represents"], body_h))
    for row in known:
        if row[4] > record["represents"] + TOL / 2:
            amount = "%.2f mm" % (row[4] - body_h)
            if not any(row[3] in line and amount in line for line in record["deviations"]):
                problems.append("%s (%s) allows %s mm, %s taller than the body, with no `- Deviation:` line "
                                "naming it and the amount" % (row[0], row[3], row[4], amount))
    problems += courtyard_problems(footprint.get("courtyard"), (x0, x1, y0, y1))
    rects = pad_rects(footprint, pads)
    for (px0, px1, py0, py1), placed in zip(rects, footprint["pads"]):
        if px1 <= x0 or px0 >= x1 or py1 <= y0 or py0 >= y1:
            problems.append("body does not reach pad %s" % placed["number"])
    if len(rects) == 2:
        # A two-terminal body sits centred on its two pads, its length along them; a body
        # turned a quarter off that axis is the defect this catches. A body that is not
        # centred on its pads (a side-entry header: two pins at one end of a housing that
        # runs across them) is a different shape, and the rule does not apply to it.
        (ax0, ax1, ay0, ay1), (bx0, bx1, by0, by1) = rects
        ax, ay, bx, by = (ax0 + ax1) / 2, (ay0 + ay1) / 2, (bx0 + bx1) / 2, (by0 + by1) / 2
        along_x = abs(ax - bx) >= abs(ay - by)
        centred = abs((ax + bx) / 2 - (x0 + x1) / 2) <= TOL and abs((ay + by) / 2 - (y0 + y1) / 2) <= TOL
        if centred and along_x != (length >= width):
            problems.append("pads are separated along %s, the body's long axis is %s"
                            % ("x" if along_x else "y", "x" if length >= width else "y"))
    return ["%s: %s" % (name, p) for p in problems]


def check_package(package, cohdl, release=False, coverage=None, pending=frozenset(), key=None, status=None,
                  *, lib=ROOT / "lib"):
    """(checked footprint names, problems) for one package.

    Every footprint the package declares must resolve to exactly one of: a
    `model` clause (its record, evidence and body checked below), a
    `models/<land>.no-body.md` record with a `- Reason:` line, or an entry
    `<key>/<land>` in the pending list. `coverage`, when a dict, receives
    {footprint: (entries without height evidence, entries)}; `status`, when a
    dict, receives {footprint: "model" | "no-body" | "pending"}."""
    key = key or package.name
    models = declared_models(package)
    doc = docs(package, cohdl)
    items = doc["items"] + [i for i in doc.get("foreign", []) if isinstance(i, dict)]
    pads = {i["fq"]: i["pad"] for i in items if i.get("kind") == "pad"}
    prints = {i["name"]: i["footprint"] for i in doc["items"] if i.get("kind") == "footprint"}
    fqs = {i["name"]: i["fq"] for i in doc["items"] if i.get("kind") == "footprint"}
    problems = []
    for name in sorted(prints):
        no_body = package / "models" / (name + ".no-body.md")
        kinds = [k for k, present in (("model", name in models), ("no-body", no_body.is_file()),
                                      ("pending", "%s/%s" % (key, name) in pending)) if present]
        if len(kinds) != 1:
            problems.append("%s: %s" % (name, "resolves to no model, no-body record or pending entry" if not kinds
                                        else "resolves to more than one of " + ", ".join(kinds)))
        if status is not None:
            status[name] = "+".join(kinds) or "none"
        if kinds == ["no-body"] and not REASON.search(no_body.read_text(encoding="utf-8")):
            problems.append("%s: no-body record has no `- Reason:` line" % name)
    for stale in sorted(p for p in pending if p.rsplit("/", 1)[0] == key and p.rsplit("/", 1)[1] not in prints):
        problems.append("pending entry %s names no footprint in the package" % stale)
    if release:
        problems += ["%s: still pending" % p for p in sorted(pending) if p.rsplit("/", 1)[0] == key]
    for name, (rel, offset, rotate) in sorted(models.items()):
        model_path = package / rel
        try:
            record = read_record(model_path.with_name(model_path.name + ".md"))
            heights = read_heights(model_path.with_name(model_path.name + ".heights.json"))
            listed = {tuple(r[:4]) for r in heights}
            actual = all_entries(package, fqs[name], cohdl, own_doc=doc, lib=lib)
            if listed != actual:
                problems.append("%s: height evidence covers %d entries the land does not carry and misses %d it does"
                                % (name, len(listed - actual), len(actual - listed)))
            if coverage is not None:
                coverage[name] = (sum(r[4] is None for r in heights), len(heights))
            problems += check_footprint(name, prints[name], pads, model_path, offset, rotate, record, heights, release)
            problems += ["%s: %s" % (name, m) for m in review_problems("%s/%s" % (key, name), record["reviewed"], release)]
        except (ModelError, OSError, KeyError) as e:
            problems.append("%s: %s" % (name, e))
    return sorted(models), problems


REASONS = ("evidence missing:", "unresolvable:", "refused:")


def read_pending(path=PENDING):
    """{"<package>/<land>"} from the pending list. Every entry must end with a
    `# <reason>` comment starting with one of REASONS; anything else raises."""
    if not Path(path).is_file():
        return frozenset()
    out = set()
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        entry, _, reason = raw.partition("#")
        if not reason.strip().startswith(REASONS):
            raise ModelError("pending entry %s has no reason from %s" % (entry.strip(), ", ".join(REASONS)))
        out.add(entry.strip())
    return frozenset(out)


STATUS_DOCUMENT = "docs/RELEASE-STATUS.md"


def declared_pending(status_doc):
    """The lands a package's own release-status document names as pending.

    The same reading as the registry's `pendingLands` (registry/src/worker/models.ts):
    the backticked names in the paragraph starting `Pending (` inside the
    "## This package's lands" section, and nothing else in the document. The
    pending list is not shipped, so this is the only pending evidence a published
    version carries; a pending land its package's document does not name is
    reported by the registry as `none`."""
    out, in_section, in_paragraph = set(), False, False
    for line in status_doc.split("\n"):
        if line.startswith("## "):
            in_section, in_paragraph = line.strip() == "## This package's lands", False
            continue
        if not in_section:
            continue
        if line.startswith("Pending ("):
            in_paragraph = True
        elif line.strip() == "":
            in_paragraph = False
        if in_paragraph:
            out.update(re.findall(r"`([^`]+)`", line))
    return out


def lands_summary(totals, pending, lib, pending_path=PENDING):
    """The summary line: land states in this source tree, naming its scope.

    `pending` counts the pending list, which is not the number the registry
    reports: a published version can declare a land pending only through its own
    docs/RELEASE-STATUS.md. The line says how many of the pending lands are
    declared that way, so the two counts reconcile instead of looking alike."""
    shown = Path(pending_path).resolve()
    shown = shown.relative_to(ROOT).as_posix() if shown.is_relative_to(ROOT) else shown.as_posix()
    line = "lands in this source tree (pending = %s): %s" % (
        shown, ", ".join("%s %d" % kv for kv in sorted(totals.items())))
    if totals.get("pending"):
        declared = 0
        for entry in pending:
            key, _, land = entry.rpartition("/")
            doc = Path(lib) / key / STATUS_DOCUMENT
            declared += doc.is_file() and land in declared_pending(doc.read_text(encoding="utf-8"))
        line += ("; of the %d pending, %d are declared in their package's %s and %d are not, so a published "
                 "version reports only the %d as pending and the other %d as `none`"
                 % (totals["pending"], declared, STATUS_DOCUMENT, totals["pending"] - declared,
                    declared, totals["pending"] - declared))
    return line


def package_key(package, lib):
    """A package's key in the pending list: its path below lib (`passive`, `@espressif/esp32`)."""
    return Path(package).relative_to(Path(lib)).as_posix()


def packages(lib):
    # A staging tree need not be called "lib". Never derive the search
    # boundary by walking upwards from a package.
    root = Path(lib).resolve()
    if root == root.parent or not root.is_dir():
        raise ModelError(f"expected a library directory below the filesystem root, got {lib}")
    result = []
    for manifest in Path(lib).rglob("cohdl.toml"):
        src = manifest.parent / "src"
        if not src.is_dir():
            continue
        if any(p.is_symlink() and not p.resolve().is_relative_to(root) for p in (manifest, src)):
            raise ModelError(f"package metadata or sources outside {lib}: {manifest.parent}")
        result.append(manifest.parent)
    return sorted(result)


REVERSE = re.compile(r"^- Mounting: reverse, through the land's window", re.M)
PAD_TOL = re.compile(r"^- Checks: the land's pads are within [\d.]+ mm of the drawing's pin positions", re.M)
REVIEW_BATCHES = ROOT / "tools/model_data/review_batches.json"
REVIEW_LOG = ROOT / "docs/design/rfc-035-review-log.md"
REVIEW_REF = re.compile(r"review log entry `([\w-]+)`")
REVIEW_FIELDS = ("Head reviewed", "Board images reviewed", "Date", "Signed")


def review_batches(_cache={}):
    """{land key: batch id} from tools/model_data/review_batches.json."""
    if "m" not in _cache:
        data = json.loads(REVIEW_BATCHES.read_text(encoding="utf-8")) if REVIEW_BATCHES.is_file() else {"batches": []}
        _cache["m"] = {k: b["id"] for b in data["batches"] for k in b["lands"]}
    return _cache["m"]


def review_log(text=None, _cache={}):
    """{batch id: {"lands": set, field: value}} parsed from the review log."""
    if text is None:
        if "log" not in _cache:
            _cache["log"] = review_log(REVIEW_LOG.read_text(encoding="utf-8") if REVIEW_LOG.is_file() else "")
        return _cache["log"]
    out, cur = {}, None
    for line in text.splitlines():
        m = re.match(r"^## (\S+)\s*$", line)
        if m:
            cur = out.setdefault(m.group(1), {"lands": set()})
            continue
        if cur is None:
            continue
        m = re.match(r"^- Lands: (.*)$", line)
        if m:
            cur["lands"] = set(re.findall(r"`([^`]+)`", m.group(1)))
        m = re.match(r"^- (%s): (.*)$" % "|".join(map(re.escape, REVIEW_FIELDS)), line)
        if m:
            cur[m.group(1)] = m.group(2).strip()
    return out


REVIEW_LINE = ("- Reviewed: TO BE FILLED. Attests only to what a person can see on the batch's review board: the body is "
               "seated on its land. The readings behind the body (outline table, drawing, measured model, KiCad file "
               "against the datasheet range, licence) are checked by `tools/check_models.py` and the body's generator, "
               "not by this review. Signed per batch: review log entry `%s` (`docs/design/rfc-035-review-log.md`); this "
               "record counts as signed when that entry is.")


HIDDEN_TERMINALS = re.compile(r"BGA|LGA|WLCSP|CSP")  # land name says every terminal is under the body
HIDDEN_LINE = ("- Reviewed: TO BE FILLED. This is a ball- or land-grid package: the review attests only that the body sits "
               "flat and centred over its land. Its terminals are under the body and no view the renderer can produce "
               "shows them - a bottom view through a fully transparent board draws the land's copper but no balls, and a "
               "body displaced by about 60 px (half a 0.4 mm pitch on a WLCSP-100; 0.4 mm on a 0.5 mm-pitch BGA-100) "
               "renders within 13/255 and 5/255 grey levels of the correct one. Terminal-on-pad positions are proven by "
               "the body's generator and checked by `tools/check_models.py`, not by this review. Signed per batch: review "
               "log entry `%s` (`docs/design/rfc-035-review-log.md`); this record counts as signed when that entry is.")


def hidden_terminals(key):
    """Grid terminals are hidden, including the C5's 73 underside contacts."""
    return (key == "@espressif/esp32/FP_ESP32_C5_MINI_1"
            or bool(HIDDEN_TERMINALS.search(key.rsplit("/", 1)[1].upper())))


def stamp_review_line(key, text):
    """Replace the record's `- Reviewed:` line with the one truthful wording for its kind, naming its batch."""
    batch = review_batches().get(key)
    if batch is None:
        return text
    line = (HIDDEN_LINE if hidden_terminals(key) else REVIEW_LINE) % batch
    return re.sub(r"^- Reviewed: .*$", lambda m: line, text, count=1, flags=re.M)


def stamp_reviews(outputs):
    """Apply `stamp_review_line` to every `.step.md` in a generator's outputs (bytes in, bytes out)."""
    lib = ROOT / "lib"
    for path, blob in list(outputs.items()):
        if path.name.endswith(".step.md") and lib in path.parents:
            key = "%s/%s" % (path.parent.parent.relative_to(lib).as_posix(), path.name[:-len(".step.md")])
            outputs[path] = stamp_review_line(key, blob.decode("utf-8")).encode("utf-8")
    return outputs


def review_problems(key, reviewed, release, batches=None, log=None):
    """Why this record's review reference does not hold. Always: the reference must exist, name the
    land's own batch, and point at a log entry that lists the land. With --release: that entry's four
    reviewer lines must be filled."""
    batches = review_batches() if batches is None else batches
    log = review_log() if log is None else log
    m = REVIEW_REF.search(reviewed)
    want = batches.get(key)
    if not m:
        return ["review line names no review log entry%s" % (" (its batch is `%s`)" % want if want else "")]
    if want is None:
        return ["review line names entry `%s`, but the land is in no review batch" % m.group(1)]
    if m.group(1) != want:
        return ["review line names entry `%s`, but the land's batch is `%s`" % (m.group(1), want)]
    entry = log.get(want)
    if entry is None:
        return ["review line names entry `%s`, which the review log does not contain" % want]
    if key not in entry["lands"]:
        return ["review log entry `%s` does not list this land" % want]
    if release:
        open_fields = [f for f in REVIEW_FIELDS if not entry.get(f) or UNSIGNED in entry[f]]
        if open_fields:
            return ["review log entry `%s` is unsigned (%s)" % (want, ", ".join(open_fields))]
    return []


OUTCOMES = ROOT / "docs/design/rfc-035-licences.md"
OUTCOME_ROWS = (("kicad", r"Vendored from KiCad \(rung 2\)"), ("measured", r"Measured from the manufacturer's model, then generated[^|]*"),
                ("generated", r"Generated from the manufacturer's package table[^|]*"), ("no-body", r"`no-body`"), ("pending", r"Pending"))


def kicad_upstream(text):
    """Only the upstream field claims a copy. A drawing may cite KiCad for registration."""
    return bool(re.search(r"^- Upstream:\s*[^\n]*kicad-packages3D\b", text, re.MULTILINE))


def measured_upstream(text):
    """Count generated solids measured from a maker file, independently of who made it.

    The original module records predate the explicit CAD measurement field.
    Reading a model name in a citation does not make it the measurement source.
    """
    return bool(re.search(r"^- (?:CAD measurement: <https://|Kind: generated by `tools/gen_esp32_models\.py` )",
                          text, re.MULTILINE))


def outcome_problems(lib, totals, text):
    """Where the licence table's outcome counts disagree with the tree (empty when they agree).

    Separate vendored KiCad files from measured and drawing-only generated bodies."""
    records = [p.read_text(encoding="utf-8") for p in Path(lib).rglob("*.step.md")]
    kicad = sum(kicad_upstream(t) for t in records)
    measured = sum(measured_upstream(t) and not kicad_upstream(t) for t in records)
    have = {"kicad": kicad, "measured": measured, "generated": totals.get("model", 0) - kicad - measured,
            "no-body": totals.get("no-body", 0), "pending": totals.get("pending", 0)}
    out = []
    for key, label in OUTCOME_ROWS:
        m = re.search(r"^\| %s \| (\d+) \|" % label, text, re.M)
        if not m:
            out.append("outcome table has no row for %s" % key)
        elif int(m.group(1)) != have[key]:
            out.append("outcome table says %s %s, the tree has %d" % (key, m.group(1), have[key]))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("lib", nargs="?", default=str(ROOT / "lib"))
    parser.add_argument("--cohdl", default=str(ROOT / "target/debug/cohdl"))
    parser.add_argument("--release", action="store_true",
                        help="also fail on any unsigned review (run before publishing a package)")
    parser.add_argument("--pending", default=str(PENDING))
    args = parser.parse_args()
    failed = False
    pending = read_pending(args.pending)
    try:
        selected = packages(args.lib)
    except ModelError as e:
        parser.error(str(e))
    keys = {package_key(p, args.lib) for p in selected}
    for orphan in sorted(p for p in pending if p.rsplit("/", 1)[0] not in keys):
        print("pending entry %s names no package" % orphan, file=sys.stderr)
        failed = True
    totals = {}
    for package in selected:
        coverage, status = {}, {}
        checked, problems = check_package(package, args.cohdl, args.release, coverage, pending,
                                          package_key(package, args.lib), status, lib=args.lib)
        for kind in status.values():
            totals[kind] = totals.get(kind, 0) + 1
        for name, (unknown, total) in sorted(coverage.items()):
            print("%s::%s: %d of %d entries without height evidence" % (package.name, name, unknown, total))
        for line in problems:
            print("%s: %s" % (package.relative_to(Path(args.lib).parent), line), file=sys.stderr)
        if checked:
            print("%s: %d model(s) checked" % (package.name, len(checked)))
        failed |= bool(problems)
    print(lands_summary(totals, pending, args.lib, args.pending))
    # Pad-position tolerance is an opt-in relaxation of an exact check; every land that
    # used it is named here so it stays auditable.
    relaxed = sorted("%s/%s" % (r.parent.parent.relative_to(Path(args.lib)).as_posix(), r.name[:-len(".step.md")])
                     for r in Path(args.lib).rglob("*.step.md") if PAD_TOL.search(r.read_text(encoding="utf-8")))
    print("pad tolerance used: %d land(s)%s" % (len(relaxed), (": " + ", ".join(relaxed)) if relaxed else ""))
    # The published outcome table must match the tree it describes, so a stale count
    # cannot survive a commit (checked only for the real library).
    if Path(args.lib).resolve() == (ROOT / "lib").resolve() and OUTCOMES.is_file():
        for line in outcome_problems(args.lib, totals, OUTCOMES.read_text(encoding="utf-8")):
            print("docs/design/rfc-035-licences.md: %s" % line, file=sys.stderr)
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
