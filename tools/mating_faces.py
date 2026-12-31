"""Visible interfaces for headers, sockets and side-entry connectors.

Dimensions are in the land frame, in mm. The ledger and the package's
docs/README.md separate drawing dimensions from illustrative internal cuts.
The cuts show pin order, opening direction and keying on an assembly render.
Use the drawings and a real mating pair for mechanical qualification.
"""
import math


def _coords(values):
    return [round(v, 6) for v in values]


class _Body:
    def __init__(self):
        self.solids = []

    def box(self, x, y, z, color="body"):
        self.solids.append(dict(kind="box", x=_coords(x), y=_coords(y), z=_coords(z), color=color))

    def section(self, plane, polygon, span, color="body"):
        kind, axis = {"xy": ("prism", "z"), "xz": ("xz_prism", "y"), "yz": ("yz_prism", "x")}[plane]
        self.solids.append(dict(kind=kind, polygon=[_coords(p) for p in polygon],
                                color=color, **{axis: _coords(span)}))

    def ramp(self, polygon, axis, z, color="body"):
        self.solids.append(dict(kind="ramp", polygon=[_coords(p) for p in polygon],
                                axis=axis, z=_coords(z), color=color))


def _check(row, size, pads):
    def pattern(items):
        # FH12 has two identically numbered MP terminals alongside numbered signals.
        return sorted((str(n), x, y) for n, x, y in items)
    if row["body"] != _coords(size) or pattern(row["pads"]) != pattern(pads):
        raise ValueError("connector envelope or terminal pattern disagrees with the interface")


def _micro_fit(row):
    # SD-43045-005, p. 1. Dimension A excludes the .25 end steps.
    # D = 6.74 applies to sizes 2 through 6. The catch sticks out on
    # the peg side of the other row, opposite the row with circuit 1.
    model = row["interface"]
    keys = model["keys"]
    if not isinstance(keys, str):
        raise ValueError("expected a Micro-Fit key string")
    n = len(keys) // 2
    if n not in (1, 2, 3) or len(keys) != 2 * n or set(keys) - set("LR."):
        raise ValueError("expected two rows of Micro-Fit keys")
    width = model["A"]
    span = 3 * (n - 1)
    step, d = .25, 6.74
    front, back, h = -2.47, 4.90, 9.91
    pads = [[i + 1, 3 * (i % n), 3 * (i // n)] for i in range(2 * n)]
    _check(row, [width + 2 * step, back - front + 1.40, h], pads)
    if width != 6.65 + span:
        raise ValueError("wrong Micro-Fit housing width")

    # A recessed floor supports the contacts. Leave the webs between
    # adjacent cavities and a relieved, stepped shoulder at each end.
    b = _Body()
    floor, r = 2.0, 1.34
    left, right = (span - width) / 2, (span + width) / 2
    sides = [-1.86, span + 1.86]
    b.box([left, right], [front, back], [0, floor])
    for y in ([-1.97, -r], [r, 3 - r], [3 + r, back]):
        b.box(sides, y, [floor, h])
    dividers = [[sides[0], -r], [span + r, sides[1]]]
    dividers += [[3 * i + r, 3 * (i + 1) - r] for i in range(n - 1)]
    for x in dividers:
        for y in (0, 3):
            b.box(x, [y - r, y + r], [floor, h])

    for sign, edge in ((-1, left), (1, right)):
        def end(distance):
            return edge - sign * distance

        # The slot runs down the end face. Two shoulders flank it.
        shoulder = [(edge, floor), (end(1.465), floor), (end(1.465), h),
                    (end(1.3), h), (edge, h - 1.5)]
        for y in ([-1.97, .25], [2.75, back]):
            b.section("xz", shoulder, y)
        b.box(sorted([end(.98), end(1.465)]), [.25, 2.75], [floor, h])
        b.box(sorted([edge, end(.98)]), [.25, 2.75], [floor, 3.2])
        # Two small runners down the circuit-1 side and a .25 step.
        b.box(sorted([edge, end(1.25)]), [front, -1.97], [floor, h - 1.5])
        b.section("yz", [(front, 0), (back, 0), (back, d), (2.75, d),
                         (2.75, 2.3), (.25, 2.3), (.25, d), (front, d)],
                  sorted([edge, end(-step)]))
    c = span / 2
    b.section("yz", [(back, d - .6), (back + .25, d - .12), (back + .63, d),
                     (back + 1.4, d), (back + 1.4, d + .57), (back, h - .3)],
              [c - .7, c + .7])

    # Each key fills one corner, read looking into the header. The
    # 2-circuit version also has one square opening. Finish A is tin.
    for (_, x, y), key in zip(pads, keys):
        if key != ".":
            sign = 1 if key == "R" else -1
            a = x + sign * r
            b.section("xy", [(a, y - r), (a - sign * .70, y - r), (a, y - r + .70)],
                      [floor, h])
        b.section("xz", [(x - .32, floor), (x + .32, floor), (x + .32, 8.2),
                         (x + .12, 8.6), (x - .12, 8.6), (x - .32, 8.2)],
                  [y - .32, y + .32], "metal")
    return b.solids


def _socket(row):
    # SSW-1XX-22-XXX-X-VS-XX-X-X-XX, fig. 1. The .335 REF is plastic
    # alone. Add the .050 at the bend (note 9). The SSW catalog also
    # gives .385 overall. Work in the print's primary inch dimensions.
    pitch = 2.54
    length, width, span = (inch * 25.4 for inch in (.32, .195, .31))
    z0, h = .050 * 25.4, .385 * 25.4
    thick, radius, half = .016 * 25.4, .025 * 25.4, .031 * 25.4 / 2
    xs = [-pitch, 0, pitch]
    _check(row, [length, span, h],
           [[1 + 2 * i + side, x, y] for i, x in enumerate(xs)
            for side, y in enumerate((-2.605, 2.605))])

    b = _Body()
    # The catalog gives .250 maximum insertion and .025 square posts.
    # Four trapezoids form each lead-in, with one continuous bore below.
    floor = h - .250 * 25.4
    outer, inner = .035 * 25.4, .018 * 25.4
    lip = h - (outer - inner)
    full = [-length / 2, length / 2]
    b.box(full, [-width / 2, width / 2], [z0, floor])
    columns = [full[0]] + [u for x in xs for u in (x - outer, x + outer)] + [full[1]]
    for a, c in zip(columns[::2], columns[1::2]):
        b.box([a, c], [-width / 2, width / 2], [floor, h])
    for x in xs:
        for a, c in ((-width / 2, -pitch / 2 - outer), (-pitch / 2 + outer, pitch / 2 - outer),
                     (pitch / 2 + outer, width / 2)):
            b.box([x - outer, x + outer], [a, c], [floor, h])
        for side in (-1, 1):
            y = side * pitch / 2
            for sign in (-1, 1):
                levels = [floor, lip, h] if sign == 1 else [floor, h, lip]
                rim = [(-outer, sign * outer), (outer, sign * outer),
                       (inner, sign * inner), (-inner, sign * inner)]
                b.ramp([(x + u, y + v) for u, v in rim], "y", levels)
                b.ramp([(x + v, y + u) for u, v in rim], "x", levels)
                # Two selective gold contact faces inside the throat.
                spring = [(inner, floor), (inner, lip - .2), (.34, lip - .52),
                          (.34, floor + 1), (.39, floor)]
                b.section("xz", [(x + sign * u, v) for u, v in spring],
                          [y - .26, y + .26], "gold")

            # A faceted bend with the .025 inside radius and .016 section.
            # The flat foot reaches the cut plane at half the .31 span.
            cy, cz = pitch / 2 + thick / 2 + radius, radius + thick
            angles = [i * math.pi / 12 for i in range(7)]
            profile = [(cy - radius, z0)]
            profile += [(cy - radius * math.cos(a), cz - radius * math.sin(a)) for a in angles]
            profile += [(span / 2, thick), (span / 2, 0)]
            profile += [(cy - cz * math.cos(a), cz - cz * math.sin(a)) for a in reversed(angles)]
            profile += [(cy - cz, z0)]
            b.section("yz", [(side * u, v) for u, v in profile], [x - half, x + half], "metal")
    return b.solids


def _xh(row):
    # XH catalog pp. 2 and 5, side entry, C = 9.2. The through pins
    # sit in a row at y = 0. The plug approaches from +Y.
    rear, throat, front, h = -2.3, 2.2, 9.2, 6.1
    _check(row, [7.4, front - rear, h], [[1, -1.25, 0], [2, 1.25, 0]])
    b = _Body()
    full = [-3.7, 3.7]
    b.box(full, [1.50, throat], [0, h], "ivory")
    b.box(full, [throat, front], [0, .56], "ivory")
    # A pair of slots in the roof, with side reliefs and rear gussets.
    b.box(full, [throat, 5.6], [h - .60, h], "ivory")
    b.box([-1., 1.], [5.6, front], [h - .60, h], "ivory")
    for sign in (-1, 1):
        b.box(sorted([sign * 1.5, sign * 3.7]), [5.6, front], [h - .60, h], "ivory")
        xside = sorted([sign * 3.07, sign * 3.7])
        b.section("yz", [(throat, .56), (front, .56), (front, h - .60),
                         (8.15, h - .60), (8.15, 3.2), (7.3, 2.9),
                         (7.3, h - .60), (throat, h - .60)], xside, "ivory")
        b.section("yz", [(rear, 0), (1.5, 0), (1.5, 5.4), (rear, 2.75)], xside, "ivory")
        x = sign * 1.25
        section = [x - .32, x + .32]
        b.section("yz", [(-.32, 0), (.32, 0), (.32, 2.5), (.55, 2.73),
                         (1.5, 2.73), (1.5, 3.37), (.12, 3.37), (-.32, 2.93)],
                  section, "metal")
        b.section("yz", [(throat, 2.73), (7.95, 2.73), (8.35, 2.93),
                         (8.35, 3.17), (7.95, 3.37), (throat, 3.37)], section, "metal")
    return b.solids


def _fh12(row):
    # Hirose EDC3-150229-11 sheets 1 and 5, bottom contact, lock closed.
    # The letters here are those on the engineering drawing, not the catalogue.
    n = row["interface"]["contacts"]
    if type(n) is not int or n not in (10, 24, 26):
        raise ValueError("expected a documented FH12 row")
    span = (n - 1) * .5
    housing, mouth = (span + 3.6) / 2, (span + 1.07) / 2  # B/2, C/2
    outer, inner = (span + 4.6) / 2, (span + 2.4) / 2    # D/2, E/2
    mount = round((span + 3.8) / 2, 3)                   # (F + G) / 4
    xs = [i * .5 - span / 2 for i in range(n)]
    pads = [[i + 1, x, -1.85] for i, x in enumerate(xs)]
    pads += [["MP", x, 1.4] for x in (-mount, mount)]
    _check(row, [2 * outer, 6.4, 2.0], pads)

    # The (0.5) REF toe setback on a 1.3 land puts the toe at -2.0.
    # The 0.8 projection gives the same rear face as the hold-down
    # centre minus its 2.0 setback and half of its 1.2 depth.
    toe = -1.85 - .65 + .5
    rear = toe + .8
    lip, nose = rear + 4.6, rear + 5.6
    b = _Body()
    b.box([-housing, housing], [rear, 0], [.07, 2], "beige")
    # Section a: insertion stop at y = 0, 3.4 REF behind the lip.
    # Leave room for a .30 flex at the .55 REF contact plane.
    b.section("yz", [(0, .07), (lip, .07), (lip, .18), (lip - .24, .25),
                     (0, .25)], [-mouth, mouth], "beige")
    b.box([-mouth, mouth], [0, .74], [1.04, 2], "beige")
    for sign in (-1, 1):
        wall = sorted([sign * mouth, sign * housing])
        b.section("yz", [(0, .17), (lip, .17), (lip, 1.86), (lip - .16, 2),
                         (0, 2)], wall, "beige")
        # Tin bracket folded outside the end wall, flat under it.
        bracket = [(inner, 0), (outer - .10, 0), (outer, .10), (outer, .80),
                   (outer - .15, .80), (outer - .15, .17), (inner, .17)]
        b.section("xz", [(sign * x, z) for x, z in bracket], [.8, 2], "metal")
        # Only the ears descend to 2.0 - 1.85 at the ends of the nose.
        ear = [(lip, .15), (nose, .15), (nose, 1.70), (nose - .09, 1.90),
               (nose - .27, 1.98), (lip, 1.98)]
        b.section("yz", ear, sorted([sign * mouth, sign * (housing - .18)]), "brown")

    lock = [(.74, 1.14), (1.04, .90), (3.08, .90), (nose, 1.10),
            (nose, 1.70), (nose - .09, 1.90), (nose - .27, 1.98),
            (3.0, 1.98), (2.90, 1.90), (1.19, 1.90), (.98, 1.67), (.74, 1.67)]
    b.section("yz", lock, [-mouth, mouth], "brown")
    # The polarisation triangle is at the end nearest contact 1.
    p = xs[0]
    b.section("xy", [(p - .34, 3.2), (p + .34, 3.2), (p, 3.82)], [1.98, 2], "beige")
    for x in xs:
        lead = [x - .10, x + .10]  # (0.2) REF
        b.section("yz", [(toe, 0), (toe + .36, 0), (-1.49, .29), (rear, .29),
                         (rear, .49), (-1.60, .49), (toe + .26, .18), (toe, .18)],
                  lead, "gold")
        # One current path per signal is represented by its exposed
        # regions only. The contact point is at y = 1.3 (section a).
        finger = [(0, .25), (2.86, .25), (2.86, .34), (1.46, .45),
                  (1.30, .55), (1.17, .55), (.96, .44), (0, .37)]
        b.section("yz", finger, lead, "gold")
        b.box([x - .06, x + .06], [.74, .96], [1.67, 1.93], "gold")
    return b.solids


def _cx01(row):
    # LAIL-FPC-CX01-31P0.3-GW, Rev A, p. 1. Odd tails and the latch are
    # on the +y side. No. 1 is at -x. The rear leg projects .20 beyond
    # the 3.25 plastic, a feature that was absent from the old box.
    xs = [round(.30 * i, 2) for i in range(-15, 16)]
    pads = [[i, x, 1.4375 if i % 2 else -1.4375] for i, x in enumerate(xs, 1)]
    _check(row, [10.8, 3.25 + .20, 1.00],
           pads + [[32, 5.15, 1.0625], [33, -5.15, 1.0625]])
    rear = -1.4375 - .65 / 2 + .16
    front = rear + 3.25
    heel = rear - .20
    tab = heel + 3.20
    half = 9.65 / 2  # opening for the 9.60 flex
    b = _Body()
    b.box([-5.4, 5.4], [rear, tab], [.12, .215], "ivory")
    b.box([-5.4, 5.4], [rear, -1.03], [.215, 1], "ivory")
    b.box([-half, half], [-1.03, -.27], [.70, 1], "ivory")
    for sign in (-1, 1):
        b.section("yz", [(-1.03, .215), (tab, .215), (tab, .61), (1.22, .77),
                         (-.27, .77), (-.27, 1), (-1.03, 1)],
                  sorted([sign * half, sign * 5.4]), "ivory")
        x = sign * 5.15
        b.section("yz", [(tab - .8, 0), (tab, 0), (tab, .12), (tab - .8, .12)],
                  [x - .06, x + .06], "metal")

    # Closed actuator. The .20 flex lies over the exposed lower fingers.
    latch = [(-.27, .70), (1.13, .70), (front, .84), (front, .93),
             (front - .09, .98), (.36, .98), (.30, .94), (-.27, .94)]
    b.section("yz", latch, [-half, half])
    for i, x in enumerate(xs, 1):
        lead = [x - .06, x + .06]
        # The end bends and contact lengths are illustrative. The even
        # heel extends .04 past the copper at nominal dimensions. The
        # flat seating strip excludes the upturned part of each bend.
        if i % 2:
            toe = [(1.07, 0), (tab - .08, 0), (tab, .08), (tab, .12), (1.07, .12)]
        else:
            toe = [(heel, .08), (heel + .08, 0), (-1.25, 0), (-1.25, .12),
                   (rear, .12), (rear, .29), (heel, .29)]
        b.section("yz", toe, lead, "metal")
        b.section("yz", [(-1.03, .215), (1.26, .215), (1.26, .27), (.90, .39),
                         (.78, .39), (.61, .30), (-1.03, .30)], lead, "gold")
        b.box(lead, [-.27, .16], [.94, 1], "metal")
    return b.solids


def _sf72_lid(b, xs, start, end, front, back):
    # Model real openings, not circles drawn on a solid cover. Each strip
    # between adjacent hole centres has a semicircular notch at each end.
    # The pattern follows SJ114535. Sizes and offsets of cuts are illustrative.
    z = [1.11, 1.25]
    cursor = front
    for y, centres, r in [(-2.46, xs, .54), (-.92, xs, .54),
                          (.71, xs, .54), (2.25, xs, .54),
                          (3.88, [1.27], .68), (5.75, [-1.27, 1.27], .62)]:
        b.box([start, end], [cursor, y - r], z, "steel")
        arc = [(r * math.cos(i * math.pi / 8), r * math.sin(i * math.pi / 8))
               for i in range(-4, 5)]
        left = [(start, y - r), (start, y + r)]
        for x in centres:
            right = [(x - u, y + v) for u, v in arc]
            b.section("xy", left + right[::-1], z, "steel")
            left = [(x + u, y + v) for u, v in arc]
        b.section("xy", left + [(end, y + r), (end, y - r)], z, "steel")
        cursor = y + r
    b.box([start, end], [cursor, back], z, "steel")


def _sf72(row):
    # MB-0282-1 pp. 3-4, rotated 180 degrees. The card opening is at
    # the -y board edge. The push mechanism runs along the -x rail.
    xs = [-2.54, 0, 2.54]
    contacts = [("C%d" % (first + n), x, y) for first, y in [(1, -2.46), (5, .71)]
                for n, x in enumerate(xs)]
    switch = [("CSW", 4.27, 4.04), ("DSW", .55, 7.715)]
    # The ten SH pads have the same number. Keep their positions separate.
    left = [(-6.555, y) for y in (-3.16, 1.69, 6.84)]
    right = [(4.595, y) for y in (-3.16, 1.69)]
    rear = [(-2.20, 8.79), (2.22, 8.79)]
    ground = [(-1.22, -4.31), (1.22, -4.31)]
    shield = left + right + rear + ground + [(4.095, 5.84)]
    _check(row, [11.20, 14.35, 1.25],
           contacts + switch + [("SH", x, y) for x, y in shield])
    x0 = xs[0] - 4.04
    x1 = x0 + 11.20
    edge = -2.46 - .70 / 2 - 2.25
    end, back = edge + 14.35, edge + 13.90
    guide = x1 - 8.95
    stop = edge + 12.30 - .75  # 4FF length less the mated projection
    b = _Body()
    # Thin base, rear stop and folded wall. The 14.35 projection belongs
    # to the ejector side. Only the 13.90 portion spans the whole shell.
    b.box([x0, x1], [edge, back], [.10, .20])
    b.box([guide, x1], [stop, back], [.20, 1.11])
    b.box([x1 - .06, x1], [edge, stop], [.20, 1.11], "steel")
    _sf72_lid(b, xs, guide, x1, edge, back)
    b.box([x0, guide], [edge, end], [.20, .92])
    b.box([x0, guide], [back, end], [.10, .20])
    b.box([x0, x0 + .29], [edge, end], [.92, 1.25], "steel")
    b.box([guide - .27, guide], [edge, end], [.92, 1.25], "steel")
    rail = [x0 + .29, guide - .27]
    for lo, hi in [(edge, edge + 1), (1.44, 2.10), (7.74, end)]:
        b.box(rail, [lo, hi], [.92, 1.25], "steel")
    # Visible slider and stamped guide, without a moving spring or card.
    b.box([x0 + .40, guide - .43], [edge + 1.20, 1.22], [.92, 1.03])
    b.box([x0 + .65, x0 + .81], [edge + 1.60, 1.03], [1.03, 1.14], "metal")
    b.box([x0 + .56, guide - .53], [2.40, 7.44], [.92, 1.08], "stamp")
    b.box([x0 + .67, guide - .69], [6.82, 7.25], [1.08, 1.16], "steel")

    def foot(x, y, w, d, colour="metal"):
        b.section("yz", [(y - d / 2, 0), (y + d / 2, 0),
                         (y + d / 2, .10), (y - d / 2, .10)],
                  [x - w / 2, x + w / 2], colour)

    for _, x, y in contacts:
        foot(x, y, .54, .44, "gold")
        b.section("yz", [(y - .12, .20), (y + 1.70, .20), (y + 1.70, .29),
                         (y + 1.59, .375), (y + 1.49, .375), (y - .12, .27)],
                  [x - .25, x + .25], "gold")
    for _, x, y in switch:
        foot(x, y, .46, .42, "gold")
    for x, y in left + right:
        # Model the inboard strip of each side tab inside the shell.
        foot(x0 + .10 if x < 0 else x1 - .10, y, .20, 1.4)
    for x, y in rear:
        foot(x, y - .06, .92, .22)
    for x, y in ground:
        foot(x, y, .22, .42)
    foot(4.095, 5.84, .51, .50)
    return b.solids


def _wr_crd(row):
    """693070010811. Rear tabs at −Y. The removable card comes in from +Y."""
    xs = [round(-3.85 + 1.10 * i, 3) for i in range(8)]
    pins = [(8 - i, x, 0) for i, x in enumerate(xs)]
    tabs = [("G1", -3.03, -9.25), ("G2", 3.03, -9.25)]
    _check(row, [12.16, 11.9, 2.0], pins + tabs)
    rear = -9.25 - 1.50 / 2 + .35
    mouth = rear + 11.9
    wing = mouth - 5.6
    toe = rear + 9.90
    left, side, right = -5.43, 5.43, 6.73
    top = 2.10
    b = _Body()
    # Narrow back-stop and two soldered tabs. The 1.80 body floats
    # over the seating plane. Only the terminals reach Z = 0.
    for _, x, y in tabs:
        b.box([x - 1, x + 1], [rear, y + .40], [0, .30], "steel")
    b.box([left, side], [rear, rear + .50], [.30, top], "stamp")
    b.box([left, side], [rear + .50, rear + .90], [.30, top], "insulator")

    # The hood is pierced above the springs. Connect the webs to
    # two bridges, leaving an open centre over the solder tails.
    z = [1.94, top]
    b.box([left, side], [rear + .90, -8.0], z, "steel")
    b.box([left, side], [-3.90, -1.10], z, "steel")
    start = left
    for x in xs:
        b.box([start, x - .35], [-8.0, -3.90], z, "steel")
        start = x + .35
    b.box([start, side], [-8.0, -3.90], z, "steel")

    # Asymmetric small shoulder on pin 1 side. The 11.04 mouth and
    # the 9.80 top cutout are separate dimensions.
    a, c = -4.90, 6.14
    b.box([left, a], [rear + .90, mouth], [.30, 1.94], "stamp")
    b.box([left, a], [-1.1, mouth], z, "steel")
    b.box([5.20, side], [rear + .90, wing - 1], [.30, 1.94], "stamp")
    b.section("xy", [(5.20, wing - 1), (side, wing - 1), (right, wing),
                     (right, mouth), (c, mouth), (c, wing), (5.20, wing - .84)],
              [.30, 1.94], "stamp")
    b.section("xy", [(side, wing - 1), (right, wing), (right, mouth), (4.90, mouth),
                     (4.90, -1.1), (side, -1.1)], z, "steel")
    # One locating shelf and eight distinct stamped beams. The tips
    # project 0.25 mm past the signal-centre line. Folds are illustrative.
    b.box([a, 5.20], [rear + .90, -1.10], [.30, .48], "insulator")
    for x in xs:
        strip = [x - .175, x + .175]
        b.section("yz", [(-1.10, .30), (-.49, 0), (toe, 0), (toe, .13),
                         (-.45, .13), (-1.10, .48)], strip, "gold")
        b.section("yz", [(-1.10, .48), (-6.90, .74), (-7.34, .95), (-7.25, 1.04),
                         (-7.10, 1.04), (-6.84, .87), (-1.10, .63)], strip, "gold")
    return b.solids


def body(row):
    model = row["interface"]
    family = model.get("family")
    fields = {"family"} | {"micro_fit": {"A", "keys"}, "fh12": {"contacts"}}.get(family, set())
    builders = {"micro_fit": _micro_fit, "ssw": _socket, "xh": _xh, "fh12": _fh12,
                "cx01": _cx01, "sf72": _sf72, "wr_crd": _wr_crd}
    if family not in builders or set(model) != fields or "solids" in row or "usb_c" in row:
        raise ValueError("expected a single, complete mating interface")
    return builders[family](row)
