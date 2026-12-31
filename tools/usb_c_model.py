"""Above-board USB 2.0 Type-C receptacles for gen_connector_models.py.

The package drawings place the shell, feet and tails. For the construction
of the visible interface see lib/usb/docs/README.md. All coordinates are
in the land frame in mm. The mouth faces +Y on both lands.
"""
import math


def body(row):
    """Expand the shell and tongue, keeping the maker-specific tail solids."""
    dimensions = row["usb_c"]
    rear, front = dimensions["shell_y"]
    axis = dimensions["axis_z"]
    stop = front - dimensions["stop_depth"]  # interface datum A
    width, depth, height = row["body"]
    tails = row["solids"]
    if not (tails and rear < stop < stop + 4.45 < front and
            all(t["y"][1] == rear and math.isclose(front - t["y"][0], depth) for t in tails)):
        raise ValueError("USB-C shell, interface and tail depths disagree")
    tabs = [(pin, x, y) for pin, x, y in row["pads"] if pin.startswith("SH")]
    if sorted(pin for pin, x, y in tabs) != ["SH1", "SH2", "SH3", "SH4"]:
        raise ValueError("USB-C shell needs four mounting tabs")

    # Both front views: 8.34 x 2.56 opening. Use the full-round option.
    inner = 2.56 / 2
    centre = 8.34 / 2 - inner
    outer = width / 2 - centre
    if not (outer > inner and axis > outer and math.isclose(axis + outer, height)):
        raise ValueError("USB-C section does not fit the recorded height")
    solids = []

    def box(x, y, z, color):
        solids.append(dict(kind="box", x=sorted(x), y=list(y), z=list(z), color=color))

    def section(poly, y, color):
        solids.append(dict(kind="xz_prism", polygon=poly, y=list(y), color=color))

    # The feet meet the round shell at its outside, without cutting into the
    # opening. Include the exact join on the arc to share the faceted boundary.
    join = -math.acos(inner / outer)
    angles = sorted({i * math.pi / 36 for i in range(-18, 19)} | {join})

    def arc(side, r):
        return [[round(side * (centre + r * math.cos(a)), 6), round(axis + r * math.sin(a), 6)]
                for a in angles]

    for side in (-1, 1):
        outside = arc(side, outer)
        section(outside + arc(side, inner)[::-1], (rear, front), "steel")
        edge = outside[angles.index(join):angles.index(0) + 1]
        foot = [[edge[0][0], 0], [edge[-1][0], 0]] + edge[::-1]
        for pin, x, y in tabs:
            if side * x < 0:
                continue
            length = 1.10 if pin in ("SH1", "SH2") else 0.80
            if not (math.isclose(side * x, centre + (inner + outer) / 2)
                    and rear <= y - length / 2 < y + length / 2 <= front):
                raise ValueError("USB-C shell tab misses its slot")
            section(foot, (y - length / 2, y + length / 2), "steel")

    box((-centre, centre), (rear, front), (axis - outer, axis - inner), "steel")
    # Flush colour panels suggest the stamp pattern in each maker's top
    # view. They create no through-holes or apparent clearance in the lid.
    def lid(start, end, marks=()):
        left = -centre
        for x1, x2 in marks:
            if not left < x1 < x2 < centre:
                raise ValueError("USB-C stamp marks overlap or exceed the flat lid")
            box((left, x1), (start, end), (axis + inner, height), "steel")
            box((x1, x2), (start, end), (axis + inner, height), "stamp")
            left = x2
        box((left, centre), (start, end), (axis + inner, height), "steel")

    lid(rear, rear + 0.55)
    lid(rear + 0.55, rear + 1.45, [(-2.65, -1.35), (1.35, 2.65)])
    lid(rear + 1.45, rear + 2)
    lid(rear + 2, rear + 2.5, dimensions["stamp_marks"])
    lid(rear + 2.5, front)

    # Rear plug of moulding and a narrow seating strip joining the tails.
    section(arc(1, inner) + arc(-1, inner)[::-1], (rear, stop), "insulator")
    box((-centre, centre), (rear, stop), (0, axis - outer), "insulator")
    # Extend the seating strip to the outermost tails at the rear.
    for side in (-1, 1):
        limit = max(side * x for t in tails for x in t["x"])
        box((side * centre, side * limit), (rear, rear + 0.20), (0, axis - outer), "insulator")

    # USB-IF Type-C R2.0 Fig 3-1. Model only the positions populated in
    # these two USB 2.0 receptacles (A/B 1, 4, 5, 6, 7, 8, 9, 12).
    half = 6.69 / 2
    root = stop + 1.37
    box((-half, half), (stop, root), (axis - 0.60, axis + 0.60), "insulator")
    side = [(half, root), (half, stop + 1.70), (half - 0.25, stop + 1.70),
            (half - 0.25, stop + 3.20), (half, stop + 3.20),
            (half, stop + 3.70), (half - 0.30, stop + 4.45)]
    outline = side + [(-x, y) for x, y in reversed(side)]
    solids.append(dict(kind="prism", polygon=outline, z=[axis - 0.30, axis + 0.30], color="insulator"))
    for sign in (-1, 1):
        for x, reach in ((0.25, 3.50), (0.75, 3.50), (1.25, 4.00), (2.75, 4.00)):
            for lo, hi in ((0.30, 0.35), (-0.35, -0.30)):
                box((sign * x - 0.125, sign * x + 0.125), (stop + 1.62, stop + reach),
                    (axis + lo, axis + hi), "gold")

    # Match the writer's resolution in the embedded, replayable spec.
    for solid in solids:
        for key in ("x", "y", "z"):
            if key in solid:
                solid[key] = [round(value, 6) for value in solid[key]]
        if "polygon" in solid:
            solid["polygon"] = [[round(x, 6), round(v, 6)] for x, v in solid["polygon"]]
    return solids + tails
