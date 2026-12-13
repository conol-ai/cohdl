"""Drawing-specific bodies and PCB features checked together against CoHDL docs.

All coordinates are in the top land frame, +Y down. Features below the body
are independent solids, including the two half-rings around an acoustic port.
"""

import math


def slab(points, low, high, colour="metal"):
    return dict(kind="prism", polygon=points, z=[low, high], color=colour)


def arc(x, y, r, start=0, end=24):
    return [
        [
            round(x + r * math.cos(i * math.pi / 12), 6),
            round(y + r * math.sin(i * math.pi / 12), 6),
        ]
        for i in range(start, end)
    ]


def block(x, y, w, d, bottom, top, colour="metal", cut=0):
    box = dict(
        kind="box",
        x=[x - w / 2, x + w / 2],
        y=[y - d / 2, y + d / 2],
        z=[bottom, top],
        color=colour,
    )
    if cut:
        box.update(
            kind="chamfered_box", chamfer=cut, corners=["-x-y", "+x-y", "-x+y", "+x+y"]
        )
    return box


def pad_table(footprint, pads):
    return {str(p["number"]): pads[p["pad"]] for p in footprint["pads"]}


def check(pad, shape, size, paste=None):
    if pad["shape"] != shape or [float(v) for v in pad["size"]] != size:
        raise ValueError(f"unexpected {shape} land geometry, expected {size}")
    if paste:
        kind, values = paste
        saved = pad.get("paste", {}).get(kind, [])
        if kind == "circle" and isinstance(saved, str):
            saved = [saved]
        if [float(v) for v in saved] != values:
            raise ValueError(f"expected a {kind} stencil with dimensions {values}")


def microphone(row, footprint, pads):
    data = row["surface"]
    width, depth, _ = row["body"]
    height = row["height_evidence"]["maximum"]
    a, b = width / 2, depth / 2
    x, y = data["port"]
    hole, bore = data["pcb_hole"], data["port_diameter"]
    # Mount holes and the numbered terminal are distinct in both inputs.
    holes = footprint.get("mount_holes", [])
    if (
        len(holes) != 1
        or holes[0]["plating"] != "non_plated"
        or holes[0]["shape"] != "circle"
        or [float(holes[0][k]) for k in ("x", "y", "diameter")] != [x, y, hole]
        or not 0 < bore < hole < data["ring"][1] < data["ring"][0]
    ):
        raise ValueError("check the location and diameters of the acoustic path")
    lands = pad_table(footprint, pads)
    check(
        lands["3"], "annulus", data["ring"], ("segmented_annulus", data["ring_paste"])
    )
    terminal = 0.025
    base = data["substrate"]
    solids = []
    for pin, cx, cy in row["pads"]:
        if str(pin) == "3":
            if [cx, cy] != [x, y]:
                raise ValueError("annular ground must surround the acoustic path")
            continue
        shape, size, aperture = data["signals"][str(pin)]
        check(lands[str(pin)], shape, size, (shape, aperture))
        if shape == "circle":
            solids.append(slab(arc(cx, cy, size[0] / 2), 0, terminal, "gold"))
        else:
            solids.append(block(cx, cy, *size, 0, terminal, "gold"))
    outer, inner = data["ring"]
    for start, end, edge in [(0, 12, b), (12, 24, -b)]:
        outside = arc(x, y, outer / 2, start, end + 1)
        inside = arc(x, y, inner / 2, start, end + 1)
        solids.append(slab(outside + inside[::-1], 0, terminal, "gold"))
        side = arc(x, y, bore / 2, start, end + 1)
        # The through-port reaches the cover. Its outer wall is not an
        # approximation by a central solid pad or a hole in the copper alone.
        sign = 1 if start == 0 else -1
        outline = [
            [a * sign, y],
            *side,
            [-a * sign, y],
            [-a * sign, edge],
            [a * sign, edge],
        ]
        solids.append(slab(outline, terminal, base, "insulator"))
    w, d = data["cover"]
    solids += [
        block(0, 0, w, d, base, base + 0.085, "stamp", 0.16),
        block(0, 0, w - 0.055, d - 0.055, base + 0.085, height - 0.05, "steel", 0.22),
        block(0, 0, w - 0.14, d - 0.14, height - 0.05, height - 0.01, "metal", 0.23),
    ]
    # Printed pin-one index, in the top 10 µm of the overall envelope.
    solids.append(slab(arc(*data["dot"], 0.105), height - 0.01, height, "insulator"))
    return solids


def body(land, row, footprint, pads):
    if any(float(p.get("rotate", 0)) % 360 for p in footprint["pads"]):
        raise ValueError(f"{land}: the checked lands have no rotated pads")
    if row["surface"]["type"] == "microphone":
        return microphone(row, footprint, pads)
    raise ValueError(f"{land}: unrecognised drawing")
