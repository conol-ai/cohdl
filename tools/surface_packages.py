"""Drawing-specific bodies and PCB features checked together against CoHDL docs.

All coordinates are in the top land frame, +Y down. Features below the body
are independent solids, including the two half-rings around an acoustic port.
"""

import math


def slab(points, low, high, colour="metal"):
    return {"kind": "prism", "polygon": points, "z": [low, high], "color": colour}


def arc(x, y, r, start=0, end=24):
    return [
        [
            round(x + r * math.cos(i * math.pi / 12), 6),
            round(y + r * math.sin(i * math.pi / 12), 6),
        ]
        for i in range(start, end)
    ]


def block(x, y, w, d, bottom, top, colour="metal", cut=0):
    box = {
        "kind": "box",
        "x": [x - w / 2, x + w / 2],
        "y": [y - d / 2, y + d / 2],
        "z": [bottom, top],
        "color": colour,
    }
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


def marked_mould(w, d, h, z, dx, dy, r):
    """A pin-one index in the top skin, flush with the clearance surface."""
    ink = 0.01
    u, v = w / 2, d / 2
    out = [
        block(0, 0, w, d, z, h - ink, "body"),
        slab(arc(dx, dy, r), h - ink, h, "pin1"),
    ]
    for start, y in ((0, v), (12, -v)):
        sign = 1 if start == 0 else -1
        poly = [
            [u * sign, dy],
            *arc(dx, dy, r, start, start + 13),
            [-u * sign, dy],
            [-u * sign, y],
            [u * sign, y],
        ]
        out.append(slab(poly, h - ink, h, "body"))
    return out


def ti_son(row, footprint, pads):
    """TI DMY and DLH: check copper separately from the physical terminals."""
    table = pad_table(footprint, pads)
    w, d, h = row["body"]
    kind = row["surface"]["case"]
    for pin, pad in table.items():
        if pin == "11":
            check(pad, "rect", [0.9, 1.5], ("rect", [0.85, 1.38]))
        elif kind == "DMY":
            check(pad, "rect", [0.2, 0.2])
            if pad.get("paste") is not None:
                raise ValueError("DMY: requalify any independent aperture")
        else:
            check(pad, "rect", [0.5, 0.2])
        if float(pad.get("mask_expansion", -1)) != 0.05:
            raise ValueError(f"{kind}: unexpected mask expansion")
        if float(pad.get("corner_radius", -1)) != 0.05:
            raise ValueError(f"{kind}: PCB corner radius should be 0.05 mm")
    if kind == "DMY":
        if (w, d, h) != (0.6, 1.3, 0.4) or row["pads"] != [
            [1, -0.125, 0],
            [2, 0.125, 0.5],
            [3, 0.125, -0.5],
        ]:
            raise ValueError("DMY0003A needs 0.25 mm column spacing")
        gap = 0.021
        return marked_mould(w, d, h, gap, -0.16, -0.45, 0.06) + [
            block(x, y, 0.20, 0.20, 0, gap, "metal") for _, x, y in row["pads"]
        ]
    if kind != "DLH" or (w, d, h) != (2.2, 2, 0.8):
        raise ValueError("expected DLH0010A")
    # Add mould below the top of the lead frame only between terminals.
    # This represents both the 0.10 reference metal and 0.025 standoff.
    gap = 0.025
    t = 0.10
    out = marked_mould(w, d, h, t, -0.79, -0.69, 0.10)
    expected = [[11, 0, 0]]
    for sign in (-1, 1):
        for n in range(5):
            y = round(sign * (0.8 - 0.4 * n), 3)
            expected.append([n + (1 if sign == -1 else 6), sign * 1.05, y])
            out.append(block(sign * 0.95, y, 0.30, 0.20, 0, t))
        for y in [-0.6, -0.2, 0.2, 0.6]:
            out.append(block(sign * 0.95, y, 0.30, 0.20, gap, t, "body"))
        for y in [-0.95, 0.95]:
            out.append(block(sign * 0.95, y, 0.30, 0.10, gap, t, "body"))
        out.append(block(sign * 0.625, 0, 0.35, 2, gap, t, "body"))
        out.append(block(0, sign * 0.875, 0.90, 0.25, gap, t, "body"))
    if sorted(row["pads"]) != sorted(expected):
        raise ValueError("DLH0010A needs 2.10 mm across columns and 0.40 pitch")
    out += [
        {
            "kind": "chamfered_box",
            "x": [-0.45, 0.45],
            "y": [-0.75, 0.75],
            "z": [0, t],
            "chamfer": 0.15,
            "corners": ["-x-y"],
            "color": "metal",
        },
        slab([[-0.45, -0.75], [-0.3, -0.75], [-0.45, -0.6]], gap, t, "body"),
    ]
    return out


def eta(row, footprint, pads):
    """ETA5060 pp. 2, 10. Rotate the broad tab to -Y, then locate pin 1."""
    table = pad_table(footprint, pads)
    if row["body"] != [4.5, 4.095, 1.5] or row["pads"] != [
        [1, -1.5, 1.75],
        [2, 0, 0.125],
        [3, 1.5, 1.75],
        [4, 1.5, -1.75],
        [5, -1.5, -1.75],
    ]:
        raise ValueError("ETA SOT89-5: check orientation against the wide tab")
    for number, pad in table.items():
        if number != "2":
            check(pad, "rect", [0.7, 1.4])
            continue
        check(pad, "polygon", [1.9, 4.65])
        polygon = [[float(v) for v in pt] for pt in pad.get("vertices", [])]
        if polygon != [
            [-0.95, -2.325],
            [0.95, -2.325],
            [0.95, 0.925],
            [0.4, 0.925],
            [0.4, 2.325],
            [-0.4, 2.325],
            [-0.4, 0.925],
            [-0.95, 0.925],
        ]:
            raise ValueError("ETA pin 2 requires the full stepped thermal land")
    width, span, _ = row["body"]
    height = row["height_evidence"]["maximum"]
    lead, metal = 1.05, 0.395
    edge = span / 2
    bottom = edge - lead
    top = bottom - 2.45
    # Four leads extend into the mould, terminating beside the wider plate.
    solids = []
    for x in [-1.5, 1.5]:
        for lo, hi in [(-edge, top + 0.38), (bottom - 0.38, edge)]:
            solids.append(block(x, (lo + hi) / 2, 0.42, hi - lo, 0, metal))
    tab = [
        [-0.775, -edge + 0.22],
        [-0.555, -edge],
        [0.555, -edge],
        [0.775, -edge + 0.22],
        [0.775, bottom],
        [0.24, bottom],
        [0.24, edge],
        [-0.24, edge],
        [-0.24, bottom],
        [-0.775, bottom],
    ]
    solids.append(slab(tab, 0, metal))
    centre = (top + bottom) / 2
    case = marked_mould(width, 2.45, height, metal, -1.7, 0.58 - centre, 0.16)
    for item in case:
        if "polygon" in item:
            item["polygon"] = [[x, y + centre] for x, y in item["polygon"]]
        else:
            item["y"] = [y + centre for y in item["y"]]
    return solids + case


def bead(row, footprint, pads):
    """Murata p. 4 electrode lengths, p. 8 gap, span and width."""
    table = pad_table(footprint, pads)
    if row["body"] != [1, 0.5, 0.50] or row["pads"] != [[1, -0.425, 0], [2, 0.425, 0]]:
        raise ValueError("BLM15PD: check length and land centres")
    for pad in table.values():
        check(pad, "rect", [0.45, 0.50])
    return [
        block(0, 0, 0.50, 0.46, 0.02, 0.53, "body", 0.015),
        *[block(x, 0, 0.25, 0.50, 0, 0.55, "metal", 0.02) for x in [-0.375, 0.375]],
    ]


def wlp(row, footprint, pads):
    """MMC5603NJ. Use pre-reflow bounds without assuming a collapse ratio."""
    table = pad_table(footprint, pads)
    if row["pads"] != [
        ["A1", -0.2, -0.2],
        ["A2", 0.2, -0.2],
        ["B1", -0.2, 0.2],
        ["B2", 0.2, 0.2],
    ]:
        raise ValueError("WLP4: check top vs bottom view")
    for pad in table.values():
        check(pad, "circle", [0.23])
    if row["body"] != [0.82, 0.82, 0.54] or not math.isclose(
        row["height_evidence"]["maximum"], 0.43 + 0.17
    ):
        raise ValueError("WLP4: reproduce the unmounted upper envelope")
    out = marked_mould(0.82, 0.82, 0.60, 0.17, -0.20, -0.20, 0.065)
    out.extend(slab(arc(x, y, 0.11), 0, 0.17) for _, x, y in row["pads"])
    return out


def air780(row, footprint, pads):
    """LGA faces plus the external envelope shared by Air780E and EG."""
    from luat_decal import registered

    outline, term = registered()
    if row["body"] != [15.8, 17.7, 2.3] or row["pads"] != [list(p[:3]) for p in term]:
        raise ValueError("Air780: re-check the model against the two decal archives")
    table = pad_table(footprint, pads)
    parts = []
    for num, x, y, w, d in term:
        check(table[str(num)], "rect", [w, d])
        parts.append(block(x, y, w, d, 0, 0.025, "gold"))
    # Keep the entire layer-126 outline to the top. The interface between
    # laminate and cover, their colours and the top film are illustrative.
    # Dividing the top skin adds a pin 1 mark without raising its highest point.
    edge = -7.22
    parts.extend(
        [
            slab(outline, 0.025, 0.42, "pcb"),
            slab(outline, 0.42, 2.25, "stamp"),
            slab(outline, 2.25, 2.29, "steel"),
            slab(
                [[-7.9, edge], [-7.9, -8.15], [-7.2, -8.85], [-6.27, -8.85]],
                2.29,
                2.30,
                "gold",
            ),
            slab(
                [[-7.9, 8.85], [7.9, 8.85], [7.9, -8.85], [-6.27, -8.85], [-7.9, edge]],
                2.29,
                2.30,
                "steel",
            ),
        ]
    )
    return parts


def t520(row, footprint, pads):
    """KEMET p. 8 D case. Use density B (Table 2) on the board."""
    if (
        row["pads"] != [[1, -3.12, 0], [2, 3.12, 0]]
        or row["body"] != [7.3, 4.3, 2.8]
        or row["case_max"] != 3.1
    ):
        raise ValueError("T520 case D, check polarity, height and density")
    for pad in pad_table(footprint, pads).values():
        check(pad, "rect", [2.37, 2.43])
    # S = 1.30 wrap including a 0.13 upright at each end. The rolled
    # electrodes meet the mould at X = +/-3.52.
    out = []
    for x in (-3.0, 3.0):
        out.append(block(x, 0, 1.3, 2.4, 0, 0.13, "metal"))
        out.append(block(math.copysign(3.585, x), 0, 0.13, 2.4, 0.13, 1.36, "metal"))
    out.extend([block(0, 0, 7.04, 4.3, 0.13, 3.08, "body", 0.15)])
    # Pale anode stripe across the top, inset from the positive end.
    for left, right, colour in [
        (-3.52, -2.91, "body"),
        (-2.91, -2.46, "pin1"),
        (-2.46, 3.52, "body"),
    ]:
        strip = block((left + right) / 2, 0, right - left, 4.3, 3.08, 3.1, colour)
        if colour == "body":
            edge = "-x" if left < -3 else "+x"
            strip.update(
                kind="chamfered_box", chamfer=0.15, corners=[edge + "-y", edge + "+y"]
            )
        out.append(strip)
    return out


def mff2(row, footprint, pads):
    """Truphone p. 6 top, turned clockwise. Only eight electrical contacts."""
    if row["body"] != [6, 5, 0.9] or row.get("case_max") != 1:
        raise ValueError("MFF2 DFN8-specific case dimensions")
    order = {}
    ep = []
    for p in footprint["pads"]:
        number = int(p["number"])
        x, y = float(p["x"]), float(p["y"])
        pad = pads[p["pad"]]
        if p.get("rotate", 0):
            raise ValueError("MFF2 land must be unrotated")
        if number == 9:
            ep.append((x, y))
            if x == 0 and y == 0 and pad.get("paste") == "none":
                check(pad, "rect", [3.40, 4.20])
            else:
                check(pad, "rect", [0.80 if x else 1.20, 1.20])
                if "paste" in pad:
                    raise ValueError("EP helper must print its full aperture")
        else:
            check(pad, "rect", [0.90, 0.50], ("rect", [0.80, 0.40]))
            order[number] = (x, y)
    expected = {(x, y) for x in (-1.25, 0, 1.25) for y in (-1.45, 0, 1.45)}
    if sorted(ep) != sorted([*expected, (0, 0)]) or set(order) != set(range(1, 9)):
        raise ValueError(
            "MFF2 requires one continuous EP plus nine windows and eight contacts"
        )
    out = marked_mould(6, 5, 1, 0.020, -2.5, -1.95, 0.16)
    # The central heat feature is separate from all the signal lands.
    out.append(block(0, 0, 3.40, 4.20, 0, 0.020, "metal"))
    for n, (x, y) in sorted(order.items()):
        sign = -1 if n <= 4 else 1
        i = n if n <= 4 else 9 - n
        if x != sign * 2.85 or y != round((i - 2.5) * 1.27, 3):
            raise ValueError("MFF2 face or pitch disagrees with C5 at top left")
        # Round 0.4-wide inner tip. Reflect the local positive-X terminal.
        poly = [[3, y - 0.2], [3, y + 0.2], *arc(2.60, y, 0.20, 6, 19)]
        out.append(slab([[sign * u, v] for u, v in poly], 0, 0.020, "metal"))
    return out


def opsco(row, footprint, pads):
    """Seat at the lens-side lead face. X runs along the leads."""
    if (
        row["body"] != [5.88, 2.8, 1.78]
        or row.get("reverse_depth") != 0.84
        or row["height_evidence"]["maximum"] != 1.88
    ):
        raise ValueError("OPSCO reverse seat and envelope")
    cut = footprint.get("window") or {}
    if (
        cut.get("shape") != "rect"
        or list(map(float, cut.get("at", []))) != [0, 0]
        or list(map(float, cut.get("size", []))) != [3.4, 3]
    ):
        raise ValueError("reverse LED requires the centred 3.4 by 3.0 aperture")
    expected = {
        "1": (2.725, -0.75),
        "2": (2.725, 0.75),
        "3": (-2.725, 0.75),
        "4": (-2.725, -0.75),
    }
    actual = {
        str(p["number"]): (float(p["x"]), float(p["y"]))
        for p in footprint["pads"]
        if not p.get("rotate", 0)
    }
    if actual != expected or len(footprint["pads"]) != 4:
        raise ValueError("OPSCO die-down pinout")
    for p in pad_table(footprint, pads).values():
        check(p, "rect", [1.35, 0.82])
    # Upper step, core and lens. Cavity, chamfer, rear land and exposed
    # lead thickness are visual features, not manufacturing dimensions.
    out = [
        block(0, 0, 3.2, 2.8, -0.82, 0.63, "pin1", 0.06),
        block(0, 0, 2.94, 2.67, 0.63, 0.91, "ivory", 0.09),
        block(0, 0, 1.60, 2.44, 0.91, 1.04, "pin1", 0.10),
        slab(arc(0, 0, 1.12), -0.84, -0.82, "ivory"),
    ]
    for number, (x, y) in expected.items():
        if number == "1":
            out.append(
                slab(
                    [
                        [1.60, -1.09],
                        [2.71, -1.09],
                        [2.94, -0.86],
                        [2.94, -0.41],
                        [1.60, -0.41],
                    ],
                    0,
                    0.15,
                )
            )
        else:
            out.append(block(math.copysign(2.27, x), y, 1.34, 0.68, 0, 0.15))
    return out


def abm8_scd(row, footprint, pads):
    """456603/p. 4 terminals, ABM8 Table 2, no chamfer as a polarity cue."""
    if row["height_evidence"]["maximum"] != 0.80 or row["body"] != [3.2, 2.5, 0.80]:
        raise ValueError("ABM8 272 height must use the 0.80 mm series envelope")
    for p in pad_table(footprint, pads).values():
        check(p, "rect", [1.30, 1.05])
    assert_centres = [
        (1, -1.15, 0.875),
        (2, 1.15, 0.875),
        (3, 1.15, -0.875),
        (4, -1.15, -0.875),
    ]
    actual = sorted(
        (int(p["number"]), float(p["x"]), float(p["y"]))
        for p in footprint["pads"]
        if not p.get("rotate", 0)
    )
    if actual != assert_centres or len(footprint["pads"]) != 4:
        raise ValueError("ABM8 land orientation disagrees with the top view")
    out = [
        block(0, 0, 3.20, 2.50, 0.04, 0.50, "insulator", 0.13),
        block(0, 0, 3.18, 2.48, 0.50, 0.57, "stamp", 0.14),
        block(0, 0, 3.13, 2.43, 0.57, 0.68, "metal", 0.13),
        block(0, 0, 2.82, 2.17, 0.68, 0.80, "steel", 0.15),
    ]
    # 1.20 / 0.70 clear gaps between terminals, not centre spacings.
    for _, x, y in assert_centres:
        out.append(
            block(
                math.copysign(1.05, x),
                math.copysign(0.75, y),
                0.90,
                0.80,
                0,
                0.04,
                "gold",
                0.09,
            )
        )
    return out


def body(land, row, footprint, pads):
    if any(float(p.get("rotate", 0)) % 360 for p in footprint["pads"]):
        raise ValueError(f"{land}: the checked lands have no rotated pads")
    if row["surface"]["type"] == "microphone":
        return microphone(row, footprint, pads)
    if row["surface"]["type"] == "ti_son":
        return ti_son(row, footprint, pads)
    if row["surface"]["type"] == "eta":
        return eta(row, footprint, pads)
    if row["surface"]["type"] == "bead":
        return bead(row, footprint, pads)
    if row["surface"]["type"] == "wlp":
        return wlp(row, footprint, pads)
    if row["surface"]["type"] == "air780":
        return air780(row, footprint, pads)
    if row["surface"]["type"] == "t520":
        return t520(row, footprint, pads)
    if row["surface"]["type"] == "mff2":
        return mff2(row, footprint, pads)
    if row["surface"]["type"] == "opsco":
        return opsco(row, footprint, pads)
    if row["surface"]["type"] == "abm8_scd":
        return abm8_scd(row, footprint, pads)
    raise ValueError(f"{land}: unrecognised drawing")
