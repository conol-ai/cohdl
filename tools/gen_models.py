"""Deterministic 3D body generator (RFC-035 waterfall rung 4).

Usage: python3 -I tools/gen_models.py SPEC.json OUT.step

A body is a list of solids, each a simple polygon extruded along Z, X or Y.
A ramp is a vertical extrusion with a plane cut across the top. Boxes,
terminations, chamfers and ball arrays all have planar faces, so the
writer stays small enough to review. Units are millimetres; the origin is the
land centre on the board surface (z = 0, +z up). Specs are written in the land
frame (+y down, as pad positions are); the file is written in KiCad's model
frame (+y up), y negated, so under an identity `model` clause KiCad shows the
body exactly where the spec puts it.

The same spec always yields the same bytes: no timestamps, no host data, a
fixed float format, entities numbered in construction order. A body's record
carries its spec (`- Generator spec: {...}`), and tools/check_models.py
regenerates the file from it, so a wrong number is fixed once, in the spec.

Spec:
  {"name": "...", "solids": [SOLID, ...]}
  SOLID = {"kind": "box", "x": [x0, x1], "y": [y0, y1], "z": [z0, z1], "color": C}
        | {"kind": "prism", "polygon": [[x, y], ...], "z": [z0, z1], "color": C}
        | {"kind": "xz_prism", "polygon": [[x, z], ...], "y": [y0, y1], "color": C}
        | {"kind": "yz_prism", "polygon": [[y, z], ...], "x": [x0, x1], "color": C}
        | {"kind": "ramp", "polygon": [[x, y], ...], "z": [base, top0, top1],
           "axis": "x" | "y", "color": C}
           (top0 at the minimum land coordinate on that axis, top1 at the maximum)
        | {"kind": "chamfered_box", "x": .., "y": .., "z": .., "chamfer": c,
           "corners": ["-x-y", "+x-y", "+x+y", "-x+y"], "color": C}
        | {"kind": "ball_array", "pitch": [px, py], "cols": n, "rows": m,
           "diameter": d, "z": [z0, z1], "omit": [[col, row], ...], "color": C}
        | {"kind": "balls", "at": [[x, y], ...], "diameter": d, "z": [z0, z1], "sides": 8 | 4, "color": C}
           (one ball per listed centre: a staggered or irregular ball map)
  C is a key in COLORS (optional; default "body").
  Optional "vertex_anchors": true selects v1.4 sharing at real solid vertices.
  Optional top-level "share_planes": true writes coplanar faces with one shared PLANE
  and collinear edges with one shared LINE (smaller files; off keeps existing bytes).
Helpers: chip(length, width, height, band) is the two-terminal chip body
(terminations at +/-x).
"""
import json
import math
import sys
from pathlib import Path

VERSION = "gen_models v1.2"
MOULD_COLORS = {"ivory": (0.93, 0.91, 0.82), "beige": (0.89, 0.83, 0.68),
                "brown": (0.25, 0.145, 0.095)}
SECTION_COLORS = {"steel": (0.68, 0.73, 0.79), "stamp": (0.36, 0.40, 0.46),
                  "insulator": (0.09, 0.12, 0.16), "gold": (0.96, 0.69, 0.22)}
COLORS = {"body": (0.15, 0.15, 0.15), "metal": (0.82, 0.82, 0.78),
          "pin1": (0.9, 0.9, 0.9), "pcb": (0.1, 0.3, 0.15), **SECTION_COLORS, **MOULD_COLORS}


def version(spec):
    """Keep the header and provenance of existing, published bodies byte-identical."""
    if spec.get("vertex_anchors"):
        # Projected construction points on extended lines can be outside
        # the outline of a ball grid with a circular pin-one spot.
        return "gen_models v1.4"
    if any(s["kind"] in ("yz_prism", "ramp") or s.get("color") in MOULD_COLORS for s in spec["solids"]):
        return "gen_models v1.4"
    if any(s["kind"] == "xz_prism" or s.get("color") in SECTION_COLORS for s in spec["solids"]):
        return "gen_models v1.3"
    return VERSION


def num(v):
    """A STEP REAL in a fixed, platform-independent form (always with a point)."""
    v = round(float(v), 6)
    if v == 0:
        return "0."
    s = ("%.6f" % v).rstrip("0")
    return s if not s.endswith(".") else s


def ccw(poly):
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))
    if area == 0:
        raise ValueError("degenerate polygon %r" % (poly,))
    return poly if area > 0 else list(reversed(poly))


def box_poly(x, y):
    return [[x[0], y[0]], [x[1], y[0]], [x[1], y[1]], [x[0], y[1]]]


def chamfered_poly(x, y, c, corners):
    out = []
    for corner, (px, py) in zip(["-x-y", "+x-y", "+x+y", "-x+y"], box_poly(x, y)):
        if corner not in corners:
            out.append([px, py])
            continue
        sx = 1 if px == x[0] else -1
        sy = 1 if py == y[0] else -1
        a, b = [px, py + sy * c], [px + sx * c, py]
        out += [a, b] if corner in ("-x-y", "+x+y") else [b, a]
    return out


def octagon(cx, cy, d):
    r = d / 2 / math.cos(math.pi / 8)  # circumscribed: the flats sit on the ball diameter
    return [[cx + r * math.cos(math.pi / 8 + k * math.pi / 4), cy + r * math.sin(math.pi / 8 + k * math.pi / 4)]
            for k in range(8)]


def prisms(solid):
    """[(section, start, end, color)] for one spec solid."""
    color = solid.get("color", "body")
    kind = solid["kind"]
    if kind == "box":
        return [(box_poly(solid["x"], solid["y"]), solid["z"][0], solid["z"][1], color)]
    if kind in ("prism", "ramp"):
        return [(solid["polygon"], solid["z"][0], solid["z"][1], color)]
    if kind == "xz_prism":
        return [(solid["polygon"], solid["y"][0], solid["y"][1], color)]
    if kind == "yz_prism":
        return [(solid["polygon"], solid["x"][0], solid["x"][1], color)]
    if kind == "chamfered_box":
        return [(chamfered_poly(solid["x"], solid["y"], solid["chamfer"], solid["corners"]),
                 solid["z"][0], solid["z"][1], color)]
    if kind == "ball_array":
        px, py = solid["pitch"]
        cols, rows = solid["cols"], solid["rows"]
        omit = {tuple(o) for o in solid.get("omit", [])}
        out = []
        for row in range(rows):
            for col in range(cols):
                if (col, row) in omit:
                    continue
                cx = (col - (cols - 1) / 2) * px
                cy = (row - (rows - 1) / 2) * py
                out.append((octagon(cx, cy, solid["diameter"]), solid["z"][0], solid["z"][1], color))
        return out
    if kind == "balls":
        d = solid["diameter"]
        if solid.get("sides", 8) == 4:  # a square ball, its sides on the diameter: a quarter of the size
            return [(box_poly([x - d / 2, x + d / 2], [y - d / 2, y + d / 2]), solid["z"][0], solid["z"][1], color)
                    for x, y in solid["at"]]
        return [(octagon(x, y, d), solid["z"][0], solid["z"][1], color) for x, y in solid["at"]]
    raise ValueError("unknown solid kind %r" % kind)


def chip(length, width, height, band):
    """A two-terminal chip: metal terminations of length `band` at +/-x around the body."""
    h, w = length / 2, width / 2
    return [
        {"kind": "box", "x": [-h, -h + band], "y": [-w, w], "z": [0, height], "color": "metal"},
        {"kind": "box", "x": [-h + band, h - band], "y": [-w, w], "z": [0, height], "color": "body"},
        {"kind": "box", "x": [h - band, h], "y": [-w, w], "z": [0, height], "color": "metal"},
    ]


class Writer:
    def __init__(self):
        self.lines = []
        self.memo = {}  # identical points and directions are written once and shared
        # Spec option "share_planes": coplanar faces share one PLANE and collinear edges one
        # LINE, keyed by the global origin's projection, so identical geometry is
        # written once. Off by default: a body written without it keeps its exact bytes.
        self.share = False
        self.anchors = None

    def anchor(self, kind, foot, direction, vertex):
        # v1.4 keeps projected points only as keys. A projection onto an
        # infinite line or plane can be outside the part. Put the first
        # actual corner on file so shared geometry cannot inflate the box.
        if self.anchors is None:
            return self.point(foot)
        key = kind, tuple(foot), tuple(canon(v) for v in direction)
        return self.point(self.anchors.setdefault(key, vertex))

    def add(self, text):
        self.lines.append(text)
        return "#%d" % len(self.lines)

    def shared(self, text):
        if text not in self.memo:
            self.memo[text] = self.add(text)
        return self.memo[text]

    def point(self, p):
        return self.shared("CARTESIAN_POINT('',(%s));" % ",".join(num(c) for c in p))

    def direction(self, d):
        return self.shared("DIRECTION('',(%s));" % ",".join(num(c) for c in d))

    def placement(self, origin, axis, ref):
        return self.add("AXIS2_PLACEMENT_3D('',%s,%s,%s);" % (self.point(origin), self.direction(axis), self.direction(ref)))


def unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return [c / n for c in v]


def canon(v):
    """A coordinate rounded to the writer's precision, so coplanar faces key identically."""
    return float(num(v))


def brep(w, poly, start, end, solid):
    """Write one prism as a MANIFOLD_SOLID_BREP; returns its entity id."""
    if not end > start:
        raise ValueError("empty extrusion %s..%s" % (start, end))
    # The spec is in the land frame (+y down, as pads are); a STEP model is read by
    # KiCad in its 3D frame, where +y is the board's -y. Write y negated, so the
    # body lands where the spec puts it under an identity `model` clause.
    # In an XZ section (u, v) are already model X, Z. The extrusion
    # axis is land +Y = model -Y. Rotate points AND face frames together.
    # For a YZ section, reflect land Y first, then cycle the axes so the
    # extrusion points along +X. Both changes of frame preserve handedness.
    kind = solid["kind"]

    def frame(u, v, depth):
        if kind == "xz_prism":
            return [u, -depth, v]
        if kind == "yz_prism":
            return [depth, u, v]
        return [u, v, depth]

    if kind == "yz_prism":
        poly = [[-y, z] for y, z in poly]
    elif kind != "xz_prism":
        poly = [[x, -y] for x, y in poly]
    poly = ccw(poly)
    n = len(poly)
    bottom = [frame(x, y, start) for x, y in poly]
    top = [frame(x, y, end) for x, y in poly]
    normal, ref = frame(0, 0, 1), frame(1, 0, 0)
    if kind == "ramp":
        # The side walls stay vertical. Only the top plane and the upper
        # endpoints of the vertical edges change. Land +Y is model -Y.
        axis = ("x", "y").index(solid["axis"])
        _, a, b = solid["z"]
        if not b > start:
            raise ValueError("empty ramp")
        if axis == 1:
            a, b = b, a
        lo, hi = min(p[axis] for p in poly), max(p[axis] for p in poly)
        slope = (b - a) / (hi - lo)
        for point in top:
            point[2] = a + slope * (point[axis] - lo)
        normal[axis] = -slope
        normal = unit(normal)
        ref = [0, 1, 0] if axis == 0 else [1, 0, 0]
    vb = [w.add("VERTEX_POINT('',%s);" % w.point(p)) for p in bottom]
    vt = [w.add("VERTEX_POINT('',%s);" % w.point(p)) for p in top]

    def edge(a, b, pa, pb):
        d = unit([pb[i] - pa[i] for i in range(3)])
        if w.share:
            # Identify the line through pa along d by the origin's projection onto it.
            t = sum(pa[i] * d[i] for i in range(3))
            foot = [canon(pa[i] - t * d[i]) for i in range(3)]
            line = w.shared("LINE('',%s,%s);" % (w.anchor("line", foot, d, pa),
                                                 w.shared("VECTOR('',%s,1.);" % w.direction(d))))
        else:
            line = w.add("LINE('',%s,%s);" % (w.point(pa), w.add("VECTOR('',%s,1.);" % w.direction(d))))
        return w.add("EDGE_CURVE('',%s,%s,%s,.T.);" % (a, b, line))

    eb = [edge(vb[i], vb[(i + 1) % n], bottom[i], bottom[(i + 1) % n]) for i in range(n)]
    et = [edge(vt[i], vt[(i + 1) % n], top[i], top[(i + 1) % n]) for i in range(n)]
    ev = [edge(vb[i], vt[i], bottom[i], top[i]) for i in range(n)]
    uses = {}

    def face(edges, origin, normal, ref):
        for e, sense in edges:
            uses.setdefault(e, []).append(sense)
        loop = w.add("EDGE_LOOP('',(%s));" % ",".join(w.add("ORIENTED_EDGE('',*,*,%s,%s);" % (e, s)) for e, s in edges))
        bound = w.add("FACE_OUTER_BOUND('',%s,.T.);" % loop)
        if w.share:
            dist = sum(origin[i] * normal[i] for i in range(3))
            foot = [canon(dist * normal[i]) for i in range(3)]
            plane = w.shared("PLANE('',%s);" % w.shared("AXIS2_PLACEMENT_3D('',%s,%s,%s);" % (
                w.anchor("plane", foot, normal, origin), w.direction(normal), w.direction(ref))))
        else:
            plane = w.add("PLANE('',%s);" % w.placement(origin, normal, ref))
        return w.add("ADVANCED_FACE('',(%s),%s,.T.);" % (bound, plane))

    faces = [
        face([(eb[i], ".F.") for i in reversed(range(n))], bottom[0], frame(0, 0, -1), frame(1, 0, 0)),
        face([(et[i], ".T.") for i in range(n)], top[0], normal, ref),
    ]
    for i in range(n):
        j = (i + 1) % n
        u, v = unit([poly[j][0] - poly[i][0], poly[j][1] - poly[i][1]])
        faces.append(face([(eb[i], ".T."), (ev[j], ".T."), (et[i], ".F."), (ev[i], ".F.")],
                          bottom[i], frame(v, -u, 0), frame(u, v, 0)))
    # Closed, consistently oriented shell: every edge in exactly two faces, once each way.
    bad = [e for e, s in uses.items() if sorted(s) != [".F.", ".T."]]
    if bad or len(vb) + len(vt) - len(uses) + len(faces) != 2:
        raise AssertionError("prism shell is not closed and consistently oriented")
    shell = w.add("CLOSED_SHELL('',(%s));" % ",".join(faces))
    return w.add("MANIFOLD_SOLID_BREP('',%s);" % shell), faces


def generate(spec):
    """The STEP file for `spec`, as bytes."""
    name = spec["name"]
    w = Writer()
    w.share = bool(spec.get("share_planes", False))
    ver = version(spec)
    if w.share and ver == "gen_models v1.4":
        w.anchors = {}
    app = w.add("APPLICATION_CONTEXT('core data for automotive mechanical design processes');")
    w.add("APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,%s);" % app)
    pcontext = w.add("PRODUCT_CONTEXT('',%s,'mechanical');" % app)
    product = w.add("PRODUCT('%s','%s','',(%s));" % (name, name, pcontext))
    w.add("PRODUCT_RELATED_PRODUCT_CATEGORY('part',$,(%s));" % product)
    formation = w.add("PRODUCT_DEFINITION_FORMATION('','',%s);" % product)
    dcontext = w.add("PRODUCT_DEFINITION_CONTEXT('part definition',%s,'design');" % app)
    definition = w.add("PRODUCT_DEFINITION('design','',%s,%s);" % (formation, dcontext))
    pds = w.add("PRODUCT_DEFINITION_SHAPE('','',%s);" % definition)
    mm = w.add("( LENGTH_UNIT() NAMED_UNIT(*) SI_UNIT(.MILLI.,.METRE.) );")
    rad = w.add("( NAMED_UNIT(*) PLANE_ANGLE_UNIT() SI_UNIT($,.RADIAN.) );")
    sr = w.add("( NAMED_UNIT(*) SI_UNIT($,.STERADIAN.) SOLID_ANGLE_UNIT() );")
    unc = w.add("UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-07),%s,'distance_accuracy_value','confusion accuracy');" % mm)
    ctx = w.add("( GEOMETRIC_REPRESENTATION_CONTEXT(3) GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT((%s)) "
                "GLOBAL_UNIT_ASSIGNED_CONTEXT((%s,%s,%s)) REPRESENTATION_CONTEXT('Context #1','3D Context with UNIT and UNCERTAINTY') );"
                % (unc, mm, rad, sr))
    origin = w.placement([0, 0, 0], [0, 0, 1], [1, 0, 0])
    solids, colored = [], []
    for solid in spec["solids"]:
        for poly, start, end, color in prisms(solid):
            sid, faces = brep(w, poly, start, end, solid)
            solids.append(sid)
            colored += [(face, color) for face in faces]
    rep = w.add("ADVANCED_BREP_SHAPE_REPRESENTATION('',(%s),%s);" % (",".join([origin] + solids), ctx))
    w.add("SHAPE_DEFINITION_REPRESENTATION(%s,%s);" % (pds, rep))
    styled = []
    rgb = {}
    # Colour every face, as KiCad's own models do: STEP readers (OpenCASCADE's
    # included) carry a face's style, but not a solid's, onto its surfaces.
    for item, color in colored:
        if color not in rgb:
            r, g, b = COLORS[color]
            col = w.add("COLOUR_RGB('',%s,%s,%s);" % (num(r), num(g), num(b)))
            fill = w.add("FILL_AREA_STYLE('',(%s));" % w.add("FILL_AREA_STYLE_COLOUR('',%s);" % col))
            side = w.add("SURFACE_SIDE_STYLE('',(%s));" % w.add("SURFACE_STYLE_FILL_AREA(%s);" % fill))
            rgb[color] = w.add("PRESENTATION_STYLE_ASSIGNMENT((%s));" % w.add("SURFACE_STYLE_USAGE(.BOTH.,%s);" % side))
        styled.append(w.add("STYLED_ITEM('color',(%s),%s);" % (rgb[color], item)))
    w.add("MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION('',(%s),%s);" % (",".join(styled), ctx))
    head = [
        "ISO-10303-21;",
        "HEADER;",
        "FILE_DESCRIPTION(('CoHDL generated body'),'2;1');",
        "FILE_NAME('%s.step','1970-01-01T00:00:00',('tools/gen_models.py'),('CoHDL'),'%s','%s','');" % (name, ver, ver),
        "FILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));",
        "ENDSEC;",
        "DATA;",
    ]
    body = ["#%d=%s" % (i + 1, line) for i, line in enumerate(w.lines)]
    return ("\n".join(head + body + ["ENDSEC;", "END-ISO-10303-21;"]) + "\n").encode("ascii")


def spec_line(spec):
    """The record line tools/check_models.py regenerates the body from."""
    return "- Generator spec: " + json.dumps(spec, sort_keys=True, separators=(",", ":"))


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__.splitlines()[2])
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    Path(sys.argv[2]).write_bytes(generate(spec))
    print(spec_line(spec))


if __name__ == "__main__":
    main()
