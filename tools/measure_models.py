"""Measure a manufacturer STEP body in a CoHDL land's frame (rung-1 measurement).

Optional reviewer/maintainer tool, not run by CI: it needs a venv with the
gmsh wheel (`V/bin/pip install gmsh`). Its output is committed as data (for
example tools/esp32_data/model_measurements.json), so generating the bodies
from those numbers stays stdlib-only and deterministic.

Usage: V/bin/python tools/measure_models.py STEP "OX OY OZ" "RX RY RZ"

The offset/rotation are the manufacturer footprint's own KiCad `(model …)`
clause. KiCad places a model as offset + Rz(-rz)·Ry(-ry)·Rx(-rx)·p in a 3D
frame whose +y is the board's -y, so a land-frame point is (x, -y, z) of that.
Prints JSON: the solid count, the overall extents, and every solid whose
footprint is at least 0.25 mm² or whose volume is at least 0.01 mm³, each as
[volume, [x0, x1, y0, y1, z0, z1]] in the land frame, rounded to 1 µm, largest
volume first. Classifying those into a body (PCB slab, shield can, taller
parts) is the generator's job, offline, so a classification rule can change
without re-reading the manufacturer file.
"""
import itertools
import json
import math
import sys

import gmsh


def rot(axis, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    c, s = round(c, 12), round(s, 12)
    if axis == "x":
        return [[1, 0, 0], [0, c, -s], [0, s, c]]
    if axis == "y":
        return [[c, 0, s], [0, 1, 0], [-s, 0, c]]
    return [[c, -s, 0], [s, c, 0], [0, 0, 1]]


def matmul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def to_land(box, offset, rotate):
    """Axis-aligned land-frame extents of a model-frame box (exact for quarter turns)."""
    rx, ry, rz = rotate
    m = matmul(rot("z", -rz), matmul(rot("y", -ry), rot("x", -rx)))
    pts = []
    for x, y, z in itertools.product((box[0], box[3]), (box[1], box[4]), (box[2], box[5])):
        p = [sum(m[i][j] * v for j, v in enumerate((x, y, z))) + offset[i] for i in range(3)]
        pts.append((p[0], -p[1], p[2]))
    xs, ys, zs = zip(*pts)
    return [round(v, 6) for v in (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))]


def measure(path, offset, rotate):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.occ.importShapes(path)
    gmsh.model.occ.synchronize()
    solids = []
    for _, tag in gmsh.model.getEntities(3):
        box = gmsh.model.occ.getBoundingBox(3, tag)
        solids.append((gmsh.model.occ.getMass(3, tag), to_land(box, offset, rotate)))
    gmsh.finalize()
    if not solids:
        raise SystemExit("%s: no solids" % path)
    overall = [min(s[1][0] for s in solids), max(s[1][1] for s in solids), min(s[1][2] for s in solids),
               max(s[1][3] for s in solids), min(s[1][4] for s in solids), max(s[1][5] for s in solids)]
    kept = sorted(([round(v, 6), b] for v, b in solids if v >= 0.01 or (b[1] - b[0]) * (b[3] - b[2]) >= 0.25),
                  key=lambda s: (-s[0], s[1]))
    return {"solids": len(solids), "overall": overall, "parts": kept}


if __name__ == "__main__":
    print(json.dumps(measure(sys.argv[1], [float(v) for v in sys.argv[2].split()],
                             [float(v) for v in sys.argv[3].split()])))
