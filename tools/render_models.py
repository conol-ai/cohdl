"""Headless import check + render of STEP bodies via gmsh's OpenCASCADE kernel.

Optional reviewer tool, not run by CI: it needs a venv with the gmsh, numpy and
matplotlib wheels (`python3 -m venv V && V/bin/pip install gmsh numpy matplotlib`).
It is the stand-in for opening a body in KiCad's 3D viewer when no KiCad is
installed: OpenCASCADE (the kernel KiCad itself uses) imports the file.

Usage: V/bin/python tools/render_models.py OUT_DIR STEP:xmin,xmax,ymin,ymax,zmin,zmax:solids ...
Asserts per file: imports, solid count, every solid volume > 0, each solid's
boundary mesh watertight (every triangle edge shared by exactly two
triangles), mesh-node extents equal the spec to 1e-6 mm. Renders a PNG.
"""
import collections
import sys
from pathlib import Path

import gmsh
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
failed = False
for arg in sys.argv[2:]:
    path, ext, nsol = arg.split(":")
    want = [float(v) for v in ext.split(",")]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("Mesh.MeshSizeMax", 0.2)
    gmsh.option.setNumber("Geometry.OCCImportLabels", 1)  # read the STEP's own colours
    problems = []
    try:
        gmsh.model.occ.importShapes(path)
        gmsh.model.occ.synchronize()
    except Exception as e:
        problems.append("import failed: %s" % e)
    vols = gmsh.model.getEntities(3)
    if len(vols) != int(nsol):
        problems.append("solids %d, expected %s" % (len(vols), nsol))
    gmsh.model.mesh.generate(2)
    tris_all, centers = [], []
    for _, v in vols:
        volume = gmsh.model.occ.getMass(3, v)
        if not volume > 0:
            problems.append("solid %d volume %g" % (v, volume))
        edges = collections.Counter()
        for _, s in gmsh.model.getBoundary([(3, v)], oriented=False):
            types, _, nodes = gmsh.model.mesh.getElements(2, abs(s))
            for t, n in zip(types, nodes):
                if t != 2:
                    continue
                for tri in np.asarray(n).reshape(-1, 3):
                    for a, b in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
                        edges[(min(a, b), max(a, b))] += 1
                    tris_all.append((abs(s), tri))
        open_edges = sum(1 for c in edges.values() if c != 2)
        if open_edges:
            problems.append("solid %d boundary not watertight: %d edges not shared by exactly two triangles" % (v, open_edges))
    tags, coords, _ = gmsh.model.mesh.getNodes()
    xyz = np.asarray(coords).reshape(-1, 3)
    node = dict(zip(tags, xyz))
    got = [xyz[:, 0].min(), xyz[:, 0].max(), xyz[:, 1].min(), xyz[:, 1].max(), xyz[:, 2].min(), xyz[:, 2].max()]
    if any(abs(a - b) > 1e-6 for a, b in zip(got, want)):
        problems.append("extents %s, spec %s" % ([round(g, 7) for g in got], want))
    total = sum(gmsh.model.occ.getMass(3, v) for _, v in vols)
    # Render: orthographic three-quarter views from above and below, each solid in
    # the colour its STEP file carries, faces shaded by normal, mm axes.
    base = {}
    colored = 0
    for _, srf in gmsh.model.getEntities(2):
        r, g, b, _a = gmsh.model.getColor(2, srf)
        if (r, g, b) == (0, 0, 255):  # gmsh's "no colour"
            base[srf] = (0.55, 0.6, 0.7)
        else:
            base[srf] = (r / 255, g / 255, b / 255)
            colored += 1
    if colored == 0:
        problems.append("no face carries a colour")
    light = np.array([0.4, -0.5, 0.75]) / np.linalg.norm([0.4, -0.5, 0.75])
    polys, cols = [], []
    for v, tri in tris_all:
        p = np.array([node[t] for t in tri])
        nrm = np.cross(p[1] - p[0], p[2] - p[0])
        nn = np.linalg.norm(nrm)
        k = 0.45 + 0.55 * abs(float(np.dot(nrm / nn, light))) if nn else 0.7
        polys.append(p)
        cols.append(tuple(min(1.0, c * k + 0.08) for c in base[v]))
    span = max(got[1] - got[0], got[3] - got[2], got[5] - got[4])
    mid = [(got[0] + got[1]) / 2, (got[2] + got[3]) / 2, (got[4] + got[5]) / 2]
    name = Path(path).stem
    fig = plt.figure(figsize=(12, 6), dpi=130)
    for i, (elev, label) in enumerate(((28, "from above"), (-32, "from below"))):
        ax = fig.add_subplot(1, 2, i + 1, projection="3d", proj_type="ortho")
        ax.add_collection3d(Poly3DCollection(polys, facecolors=cols, edgecolors="none"))
        for j, setlim in enumerate((ax.set_xlim, ax.set_ylim, ax.set_zlim)):
            setlim(mid[j] - span * 0.6, mid[j] + span * 0.6)
        ax.set_box_aspect((1, 1, 1))
        ax.view_init(elev=elev, azim=-55)
        ax.set_xlabel("x (mm)")
        ax.set_ylabel("y (mm)")
        ax.set_zlabel("z (mm)")
        ax.set_title(label, fontsize=9)
    fig.suptitle("%s: %d solids, volume %.4f mm3, extents x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f"
                 % ((name, len(vols), total) + tuple(got)), fontsize=9)
    png = out / (name + ".png")
    fig.savefig(png, facecolor="white")
    plt.close(fig)
    gmsh.finalize()
    print("%s: %s -> %s" % (name, "FAIL " + "; ".join(problems) if problems else "OK (solids %d, volume %.6f)" % (len(vols), total), png))
    failed |= bool(problems)
sys.exit(1 if failed else 0)
