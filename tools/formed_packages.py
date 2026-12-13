"""Lead and mould profiles for dimensioned two-sided SOT, MSOP and switch packages.

The dimensions live in model_data/chip_drawn.json. The lead count and pitch,
finished span, and terminal width come from the outline, independently of
the footprint. Check the flat ends against the actual copper. The intermediate
bends, mould draft and pin-one ink are symbolic, not forming instructions.
"""

import math

import check_models


def box(x, y, z, colour="body"):
    return {"kind": "box", "x": x, "y": y, "z": z, "color": colour}


def _mould(data, height):
    """Separate any extra envelope required by A max from the physical moulding."""
    a1 = data["stand_off"]
    a2 = data["mould_thickness"]
    if not (0 <= a1[0] <= a1[1] and 0 < a2[0] <= a2[1]):
        raise ValueError("invalid mould height or stand-off")
    top = round(a1[1] + a2[1], 6)
    allowance = data.get("envelope_allowance", 0)
    if allowance < 0 or abs(top + allowance - height) > 1e-8:
        raise ValueError("A1 and A2 do not match the reported height")
    x, y = data["width"] / 2, data["length"] / 2
    z = a1[1]
    d = min(x * 0.09, 0.10)
    # Positive z is up. Remove an extra bevel beside the pin-one row.
    section = [
        [-x + d, z],
        [x - d, z],
        [x, z + d],
        [x, top - d],
        [x - d, top],
        [-x + 1.6 * d, top],
        [-x, top - 1.6 * d],
        [-x, z + d],
    ]
    solids = [{"kind": "xz_prism", "polygon": section, "y": [-y, y], "color": "body"}]
    if allowance:
        solids.append(box([-x + 1.6 * d, x - d], [-y, y], [top, height], "insulator"))
    # A very thin spot on top is included within, not on top of, the height.
    # Trim the whole upper surface to leave room for it.
    ink = 0.01
    if allowance:
        solids[-1]["z"][1] -= ink
    else:
        for point in section:
            if point[1] == top:
                point[1] -= ink
    r = min(x * 0.15, 0.16)
    mark = [
        [
            round(-x + 1.6 * d + 1.65 * r + r * math.cos(i * math.pi / 6), 6),
            round(-y + 1.8 * r + r * math.sin(i * math.pi / 6), 6),
        ]
        for i in range(12)
    ]
    solids.append(
        {"kind": "prism", "polygon": mark, "z": [height - ink, height], "color": "pin1"}
    )
    # Close the two halves of the top skin around the mark. A machined
    # envelope must reach the specified height even away from the pin dot.
    xmin, xmax = -x + 1.6 * d, x - d
    cy = mark[0][1]
    for arc, edge in [(mark[:7], y), ([mark[0], *mark[11:5:-1]], -y)]:
        poly = [[xmax, cy], *arc, [xmin, cy], [xmin, edge], [xmax, edge]]
        solids.append(
            {
                "kind": "prism",
                "polygon": poly,
                "z": [height - ink, height],
                "color": "insulator" if allowance else "body",
            }
        )
    return solids


def _button(data, height):
    """PTS636 SM25, two G leads. Raised insulating plunger at its free limit."""
    x, y = data["width"] / 2, data["length"] / 2
    v = [
        box([-x, x], [-y, y], [0.05, 1.17], "insulator"),
        box([-x + 0.04, x - 0.04], [-y + 0.03, y - 0.03], [1.17, 1.36], "steel"),
        {
            "kind": "chamfered_box",
            "x": [-2.24, 2.24],
            "y": [-1.41, 1.41],
            "z": [1.36, 1.58],
            "chamfer": 0.28,
            "corners": ["-x-y", "+x-y", "-x+y", "+x+y"],
            "color": "steel",
        },
        {
            "kind": "chamfered_box",
            "x": [-2.05, 2.05],
            "y": [-1.21, 1.21],
            "z": [1.58, 1.9],
            "chamfer": 0.22,
            "corners": ["-x-y", "+x-y", "-x+y", "+x+y"],
            "color": "metal",
        },
        box([-1.45, 1.45], [-0.75, 0.75], [1.9, 1.95], "insulator"),
        box([-1.35, 1.35], [-0.65, 0.65], [1.95, height], "pin1"),
    ]
    for sign in (-1, 1):
        for end in (-1, 1):
            v.append(
                box(
                    sorted([sign * 2.47, sign * 2.86]),
                    sorted([end * 1.16, end * 1.53]),
                    [1.36, 1.55],
                    "body",
                )
            )
    return v


def body(land, row, footprint, pads):
    g = row["formed"]
    span, length, _ = row["body"]
    height = row["height_evidence"]["maximum"]
    if g["length"] != length:
        raise ValueError(f"{land}: inconsistent length")
    solids = _button(g, height) if g.get("actuator") else _mould(g, height)
    n = g["leads"]
    left = (n + 1) // 2
    # Numbering starts on the left at -Y. Right row runs backwards.
    expected = {}
    for num in range(1, n + 1):
        side = -1 if num <= left else 1
        yc = (
            num - 1 - (left - 1) / 2
            if side == -1
            else (n - left - 1) / 2 - (num - left - 1)
        ) * g["pitch"]
        expected[str(num)] = (side, yc)
    rects = check_models.pad_rects(footprint, pads)
    if sorted(str(p["number"]) for p in footprint["pads"]) != sorted(expected):
        raise ValueError(f"{land}: lead numbers differ")
    a = g["width"] / 2
    b = span / 2
    c = g["gauge"]
    heel = b - g["foot"]
    h = g["exit"]
    if not (0 < a < heel < b and 0 < c < h < height - c / 2 and g["lead_width"] > 0):
        raise ValueError(f"{land}: invalid lead profile")
    # Faceted elbows; the measured part of the foot is the flat toe.
    run = heel - a
    section = [
        [a, h - c / 2],
        [a + run * 0.16, h - c / 2],
        [a + run * 0.60, c * 0.20],
        [heel, 0],
        [b, 0],
        [b, c],
        [heel, c],
        [a + run * 0.86, c * 1.18],
        [a + run * 0.45, h + c * 0.30],
        [a + run * 0.20, h + c / 2],
        [a, h + c / 2],
    ]
    for pad, (x0, x1, y0, y1) in zip(footprint["pads"], rects):
        number = str(pad["number"])
        side, y = expected[number]
        width = g["lead_width"] / 2
        u, v = sorted([side * heel, side * b])
        if (
            pads[pad["pad"]].get("shape", "rect") != "rect"
            or float(pad.get("rotate", 0)) % 90
            or abs(float(pad["y"]) - y) > 1e-6
            or min(u - x0, x1 - v, y - width - y0, y1 - y - width) < -1e-6
        ):
            raise ValueError(f"{land}: toe {number} is not fully seated on its own pad")
        solids.append(
            {
                "kind": "xz_prism",
                "polygon": [[side * r, z] for r, z in section],
                "y": [y - width, y + width],
                "color": "metal",
            }
        )
    return solids
