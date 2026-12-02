"""Measure pin 1 on an assembler placement preview against the board.

The preview marks each part's pin 1 (and a connector's locating pegs) with a
magenta dot.  This finds those dots in a screenshot of the whole board, maps
them back to board millimetres through the board outline, and compares each
with the footprint's own pad 1:

    # 1. footprint and pad positions, with KiCad's Python
    <kicad python3> -I measure_preview.py board BOARD.kicad_pcb board.json
    # 2. screenshots to uncompressed BMP (macOS)
    sips -s format bmp top.jpg --out top.bmp
    #    and the pixels that BMP holds, as a lossless PNG to keep with the record
    python3 -I measure_preview.py pixels top.bmp top.pixels.png
    # 3. measure, with any Python
    python3 -I measure_preview.py measure board.json top.bmp bottom.bmp out.json
    #    (bottom.bmp may be - on a board with no bottom parts)
    #    `measure --method 1 ...` reads chip bodies as the records made before
    #    method 2 did (BODY_METHODS); those records reproduce only that way.
    #    `measure --attribution 1 ...` gives marks to parts as the records made
    #    before attribution 2 did (ATTRIBUTION); likewise
    # 4. a connector's locating pegs against the board's own holes
    python3 -I measure_preview.py pegs board.json top.bmp bottom.bmp REF_PREFIX

The bottom screenshot is the preview's view from below, mirrored left to
right.  `delta_ccw_from_top` is how far the preview's pin 1 sits
counter-clockwise from ours, seen from the top.  The supplier map's local
`rotate` that cancels it is `(360 - delta) mod 360` rounded to 90 degrees;
seen from the top, the bottom side's delta is the mirror image of the top's.
Two-terminal polarised parts carry polarity signs instead of a dot and are
read by eye. Non-polar chip parts (`is_chip`) carry neither: their row gives
the drawn body's long axis against the pads' axis, mod 180, and its centring
(`body`). A part whose model the preview did not draw shows `"drawn": false`.

Which part a mark belongs to is decided by a numbered attribution
(`ATTRIBUTION`). Attribution 2, the current one, writes `"attribution": 2`
into each row: a row's `dots` are the marks that are this part's (`owners`),
and `mark_ok` says whether its one mark sits at pad 1 (`mark_ok`).
Attribution 1 listed every magenta cluster within a radius of the footprint
origin under every footprint in that radius, and wrote no key: a row without
one is an attribution 1 row.

A chip body is read by a numbered method (`BODY_METHODS`). Method 2, the
current one, reads the drawn model alone and writes `"method": 2` into each
`body`. Method 1 read the model together with whatever silkscreen lay in its
window, and wrote no method: a `body` without one is a method 1 reading.

The assembler's exports are JPEG data (under a `.png` name), so the pixels
measured are whatever the JPEG decoder made of them, and two decoders can
differ by a pixel at an edge. A record therefore keeps the decoded pixels
themselves (`pixels`, a `<view>.pixels.png` beside each export) and names its
decoder (`decoder()`). Every command that takes a BMP also takes such a PNG,
so a record's readings can be made again anywhere, with no JPEG decoder.

`pegs` compares a connector's peg dots with its non-plated holes as the other
view shows them through the board.  Both go through the same outline mapping,
so the comparison does not depend on how well the outline calibrates.
"""
import json
import math
import platform
import shutil
import struct
import subprocess
import sys
import zlib


def board(path, out):
    import pcbnew

    b = pcbnew.LoadBoard(path)
    box = b.GetBoardEdgesBoundingBox()
    doc = {"bbox": [pcbnew.ToMM(v) for v in (box.GetX(), box.GetY(), box.GetRight(), box.GetBottom())],
           "fps": []}
    for fp in b.GetFootprints():
        doc["fps"].append({
            "ref": fp.GetReference(), "fpid": fp.GetFPIDAsString(), "bottom": fp.IsFlipped(),
            "x": pcbnew.ToMM(fp.GetPosition().x), "y": pcbnew.ToMM(fp.GetPosition().y),
            "angle": fp.GetOrientationDegrees(),
            "pads": [{"num": p.GetNumber(), "x": pcbnew.ToMM(p.GetPosition().x),
                      "y": pcbnew.ToMM(p.GetPosition().y)} for p in fp.Pads()],
        })
    with open(out, "w") as f:
        json.dump(doc, f, indent=1)


def load_bmp(path):
    with open(path, "rb") as f:
        d = f.read()
    off = struct.unpack_from("<I", d, 10)[0]
    w, h = struct.unpack_from("<ii", d, 18)
    bpp = struct.unpack_from("<H", d, 28)[0] // 8
    stride = (w * bpp + 3) & ~3
    up, h = h > 0, abs(h)
    rows = []
    for y in range(h):
        r = h - 1 - y if up else y
        rows.append(d[off + r * stride: off + r * stride + w * bpp])
    return w, h, bpp, rows


PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def load_png(path):
    """An 8-bit RGB, non-interlaced PNG as `load_bmp` gives a BMP (rows of BGR)."""
    with open(path, "rb") as f:
        d = f.read()
    pos, idat, head = 8, [], None
    while pos < len(d):
        size, kind = struct.unpack_from(">I4s", d, pos)
        if kind == b"IHDR":
            head = struct.unpack_from(">IIBBBBB", d, pos + 8)
        elif kind == b"IDAT":
            idat.append(d[pos + 8:pos + 8 + size])
        pos += 12 + size
    w, h, depth, colour, _, _, interlace = head
    if (depth, colour, interlace) != (8, 2, 0):
        sys.exit("measure_preview.py: %s is not an 8-bit RGB, non-interlaced PNG" % path)
    raw = zlib.decompress(b"".join(idat))
    stride = w * 3
    prev, rows = bytearray(stride), []
    for y in range(h):
        kind = raw[y * (stride + 1)]
        row = bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        if kind == 1:
            for i in range(3, stride):
                row[i] = (row[i] + row[i - 3]) & 255
        elif kind == 2:
            for i in range(stride):
                row[i] = (row[i] + prev[i]) & 255
        elif kind == 3:
            for i in range(stride):
                row[i] = (row[i] + (((row[i - 3] if i >= 3 else 0) + prev[i]) >> 1)) & 255
        elif kind == 4:
            for i in range(stride):
                a, b, c = (row[i - 3] if i >= 3 else 0), prev[i], (prev[i - 3] if i >= 3 else 0)
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                row[i] = (row[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        elif kind != 0:
            sys.exit("measure_preview.py: %s: row %d has unknown filter %d" % (path, y, kind))
        prev = row
        bgr = bytearray(row)
        bgr[0::3], bgr[2::3] = row[2::3], row[0::3]
        rows.append(bytes(bgr))
    return w, h, 3, rows


def load_pixels(path):
    """The pixels to measure: a BMP, or the lossless PNG kept of one (`pixels`).
    Anything else is refused, a JPEG above all: decoding one is the step a record
    has to name (`decoder`), so it is never done silently here."""
    with open(path, "rb") as f:
        magic = f.read(8)
    if magic[:2] == b"BM":
        return load_bmp(path)
    if magic == PNG_MAGIC:
        return load_png(path)
    sys.exit("measure_preview.py: %s is neither a BMP nor a PNG (an export is JPEG data, whatever its name: "
             "convert it with `sips -s format bmp`, and keep the result with `pixels`)" % path)


def pixels(src, out):
    """Write OUT, a lossless PNG of the pixels of SRC (a BMP, or such a PNG): 8-bit
    RGB, alpha dropped, every row unfiltered, so the same pixels always give the
    same file."""
    w, h, bpp, rows = load_pixels(src)
    raw = bytearray()
    for row in rows:
        rgb = bytearray(w * 3)
        rgb[0::3], rgb[1::3], rgb[2::3] = row[2::bpp], row[1::bpp], row[0::bpp]
        raw += b"\0" + rgb

    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))

    with open(out, "wb") as f:
        f.write(PNG_MAGIC + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def decoder():
    """What turns an export's JPEG data into pixels on this machine, for a record to
    name: `sips -s format bmp` and the versions that decide its output."""
    if not shutil.which("sips"):
        return {"command": None, "note": "no sips on this machine; measure a record's .pixels.png instead"}
    def said(*argv):
        return subprocess.run(argv, check=True, capture_output=True, text=True).stdout.strip()
    return {"command": "sips -s format bmp", "sips": said("sips", "--version"),
            "os": "macOS %s (%s)" % (platform.mac_ver()[0], said("sw_vers", "-buildVersion"))}


def is_green(px):  # BGR
    return px[1] > 80 and px[1] > px[2] + 40 and px[1] > px[0] + 30


def is_magenta(px):
    return px[2] > 170 and px[0] > 170 and px[1] < 110


def is_hole(px):
    return max(px[0], px[1], px[2]) < 60


# An edge of the board's bounding box must show in at least this many rows (or
# columns) of the export, and in at least 1/EDGE_SHARE of them.
EDGE_ROWS, EDGE_SHARE = 8, 64


def _extent(firsts, lasts):
    """Where the green starts and ends along one axis, from each line's first and
    last green pixel: the outermost position that enough lines reach."""
    need = max(EDGE_ROWS, len(firsts) // EDGE_SHARE)
    reached = sorted(v for v in firsts if v is not None)
    if len(reached) < need:
        sys.exit("measure_preview.py: the export shows no board (too little green)")
    return reached[need - 1], sorted((v for v in lasts if v is not None), reverse=True)[need - 1] + 1


class View:
    """An export, calibrated to board millimetres through the board outline.

    The green board's bounding box is the outline's. Each edge of it is read
    over the whole export, not on one line: the board need not be a rectangle,
    and a part may overhang or cover an edge, as long as the edge shows bare
    in enough rows or columns (`_extent`). A few stray green pixels outside
    the board do not move an edge. A bottom export is the view from below,
    mirrored left to right, so its x runs from the right edge.
    """

    def __init__(self, path, outline, bottom):
        self.outline, self.bottom = outline, bottom
        x0, y0, x1, y1 = outline
        w, h, self.bpp, self.rows = load_pixels(path)
        bpp, rows = self.bpp, self.rows

        def ends(n, green):
            first = next((i for i in range(n) if green(i)), None)
            return first, first if first is None else next(i for i in range(n - 1, -1, -1) if green(i))

        across = [ends(w, lambda x, row=row: is_green(row[x * bpp:x * bpp + 3])) for row in rows]
        down = [ends(h, lambda y, at=x * bpp: is_green(rows[y][at:at + 3])) for x in range(w)]
        self.left, self.right = _extent(*zip(*across))
        self.top, self.low = _extent(*zip(*down))
        self.sx, self.sy = (self.right - self.left) / (x1 - x0), (self.low - self.top) / (y1 - y0)

    def px(self, x, y):
        """The pixel (BGR) under the image point x, y."""
        return self.rows[y][x * self.bpp:x * self.bpp + 3]

    def to_board(self, x, y):
        x0, y0 = self.outline[:2]
        return (x0 + ((self.right - x) if self.bottom else (x - self.left)) / self.sx, y0 + (y - self.top) / self.sy)

    def around(self, cx, cy, r):
        """The image points within R mm of the board point cx, cy, with their board offsets."""
        x0, y0 = self.outline[:2]
        ix = (self.right - (cx - x0) * self.sx) if self.bottom else (self.left + (cx - x0) * self.sx)
        iy = self.top + (cy - y0) * self.sy
        for y in range(int(iy - r * self.sy) - 1, int(iy + r * self.sy) + 2):
            for x in range(int(ix - r * self.sx) - 1, int(ix + r * self.sx) + 2):
                bx, by = self.to_board(x + 0.5, y + 0.5)
                if math.hypot(bx - cx, by - cy) <= r:
                    yield x, y, bx - cx, by - cy


def dots(path, outline, bottom, pred=is_magenta, size=(6, None)):
    """Clusters of `pred` pixels, magenta by default, in board millimetres: (x, y, pixels)."""
    view = path if isinstance(path, View) else View(path, outline, bottom)
    return [c[:3] for c in clusters(view, pred, size)]


def clusters(view, pred=is_magenta, size=(6, None)):
    """Clusters of `pred` pixels in VIEW: (x, y, pixels, area in mm2, the longer side
    of its bounding box in mm), x and y in board millimetres."""
    x0, y0, x1, y1 = view.outline
    bottom = view.bottom
    left, right, top, low, sx, sy = view.left, view.right, view.top, view.low, view.sx, view.sy
    hits = {(x, y) for y in range(top, low) for x in range(left, right)
            if pred(view.px(x, y))}
    found, seen = [], set()
    for start in hits:
        if start in seen:
            continue
        seen.add(start)
        stack, pts = [start], []
        while stack:
            p = stack.pop()
            pts.append(p)
            for n in ((p[0] + dx, p[1] + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                if n in hits and n not in seen:
                    seen.add(n)
                    stack.append(n)
        if len(pts) < size[0] or (size[1] and len(pts) > size[1](sx)):
            continue
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        wide = (max(p[0] for p in pts) - min(p[0] for p in pts) + 1) / sx
        high = (max(p[1] for p in pts) - min(p[1] for p in pts) + 1) / sy
        found.append((x0 + ((right - cx) if bottom else (cx - left)) / sx, y0 + (cy - top) / sy, len(pts),
                      len(pts) / (sx * sy), max(wide, high)))
    return found


def outline(doc):
    """The board outline's centre line, from a `board` document's bounding box."""
    half = 0.05  # half the Edge.Cuts stroke
    x0, y0, x1, y1 = doc["bbox"]
    return (x0 + half, y0 + half, x1 - half, y1 - half)


def reach(fp):
    """Attribution 1: how far from a footprint's origin its pin 1 mark can sit: its farthest pad, plus a margin."""
    return max(math.hypot(p["x"] - fp["x"], p["y"] - fp["y"]) for p in fp["pads"] if p["num"]) + 1.2


# The library's chip-passive land prefixes: RESC_*/CAPC_* since passive 1.0.0
# (RFC-035 stage 3), and CHIP_* for the boards measured on passive 0.2.x, whose
# recorded footprint names keep the retired form.
CHIP_LAND_PREFIXES = ("passive-RESC_", "passive-CAPC_", "passive-CHIP_")


def is_chip(fp):
    """A non-polar two-terminal chip part: the library's passive chip lands, two pads.

    The preview gives these no pin 1 mark; their body is read instead (`body`).
    """
    return fp.get("fpid", "").startswith(CHIP_LAND_PREFIXES) and len([p for p in fp["pads"] if p["num"]]) == 2


# How a mark is given to a part. A row names its attribution (`row["attribution"]`);
# one without the key is attribution 1, the only one there was until 2026-11-12.
#
# 1: every magenta cluster of at least 6 px is a mark, and belongs to every
#    footprint within `reach` of whose origin it lies (`measure`), or to the
#    nearest such origin (`jlc_preview.unmarked`), chip parts included.
# 2: `marks` and `owners`, below.
ATTRIBUTION = 2

# A magenta cluster larger than this is a piece of a model, not a mark: a
# model can have a magenta part of its own, millimetres long. The 184 clusters
# of the six archived records that have a board.json (2026-11-05 to
# 2026-11-11) are at most 0.745 mm2 and 1.34 mm on their longer side. The
# limits are twice and one and a half times the largest of them.
MARK_AREA_MAX_MM2 = 1.5
MARK_SIDE_MAX_MM = 2.0
# A part's marks lie within this of the square about its pads (`beyond`). Of
# those 184, the farthest lies 1.39 mm outside it (a SOT-223's, beyond pad 1).
MARK_MARGIN_MM = 2.0
# A part's one mark is at pad 1 when its direction from the footprint origin is
# within this of pad 1's. In those records, the marks of parts placed right
# read at most 11.4 deg; a part a quarter or half turn off reads 85 or more.
# What lies between is not decided here: a model whose mark is not drawn at
# pad 1 can read anything, placed right or not, and goes to manual review.
MARK_ANGLE_TOL = 20.0
# Two-terminal parts with no pin 1: resistors, inductors and ferrite beads by
# their designator, and the passive library's two-pad lands.
NON_POLAR_REFS = ("R", "L", "FB")
# Two-terminal polarised parts, by their designator: their models carry signs (a '+',
# a '-' or band, an arrow), not a pin 1 mark, and a lone sign at pad 1 may be the '+'.
SIGNED_REFS = ("D", "LED")


def signed(fp):
    """Whether FP is a two-terminal polarised part (SIGNED_REFS) whose one mark at pad 1
    proves nothing: preview board 20 drew 13 Zeners' '+' over our pad 1, and on five
    copies found no '-'."""
    return (len({p["num"] for p in numbered(fp)}) <= 2
            and fp["ref"].rstrip("0123456789") in SIGNED_REFS)


def numbered(fp):
    return [p for p in fp["pads"] if p["num"]]


def pad_1(fp):
    """Pad 1; ball A1 on a BGA."""
    return next((p for p in numbered(fp) if p["num"] in ("1", "A1")), None)


def marks(view):
    """The pin 1 marks an export shows (attribution 2): its magenta clusters, less
    those too large to be a mark (MARK_AREA_MAX_MM2, MARK_SIDE_MAX_MM)."""
    return [c for c in clusters(view) if c[3] <= MARK_AREA_MAX_MM2 and c[4] <= MARK_SIDE_MAX_MM]


def expects_mark(fp):
    """Whether the preview can show a pin 1 mark for this part: it has a pad 1, and
    it is neither a chip part (`is_chip`) nor another two-terminal part with no
    pin 1 (NON_POLAR_REFS, or a two-pad land of the passive library)."""
    if pad_1(fp) is None or is_chip(fp):
        return False
    two = len({p["num"] for p in numbered(fp)}) <= 2
    return not (two and (fp["ref"].rstrip("0123456789") in NON_POLAR_REFS
                         or fp.get("fpid", "").startswith("passive-")))


def beyond(fp, x, y):
    """How far the board point lies outside the square about the footprint's pads, in
    mm; 0 inside it.

    The square is the box of the numbered pads' centres in the footprint's own
    frame, widened to its longer side: a model a quarter turn off still lies in
    it, and it does not depend on where the footprint origin is, so a model
    placed with an offset keeps its mark.
    """
    a = math.radians(fp.get("angle", 0.0))

    def own(px, py):
        dx, dy = px - fp["x"], py - fp["y"]
        return dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a)

    pts = [own(p["x"], p["y"]) for p in numbered(fp)]
    lo_x, hi_x = min(p[0] for p in pts), max(p[0] for p in pts)
    lo_y, hi_y = min(p[1] for p in pts), max(p[1] for p in pts)
    half = max(hi_x - lo_x, hi_y - lo_y) / 2
    mx, my = own(x, y)
    return max(abs(mx - (lo_x + hi_x) / 2) - half, abs(my - (lo_y + hi_y) / 2) - half, 0.0)


def owners(found, fps):
    """Attribution 2: {ref: [mark, ...]} for the marks FOUND (`marks`) among FPS, the
    footprints of one side whose models are drawn.

    Only a part that expects a mark (`expects_mark`) can own one: a chip part or
    an inductor never does, however near it is. A mark belongs to a part when it
    lies within MARK_MARGIN_MM of the square about the part's pads (`beyond`).
    Where that holds for several parts, it belongs to the one with a pad nearest
    to it: a mark is drawn at a pad of its own part. Each mark has at most one
    owner. A part may come out owning several (a BGA's two, a connector's pegs,
    a neighbour's that it cannot be told from); only a part with exactly one has
    its pin 1 read from it, so a second mark never stands in for a missing one.
    """
    own = {fp["ref"]: [] for fp in fps}
    expecting = [fp for fp in fps if expects_mark(fp)]
    for mark in found:
        near = [(min(math.hypot(mark[0] - p["x"], mark[1] - p["y"]) for p in numbered(fp)), fp["ref"])
                for fp in expecting if beyond(fp, mark[0], mark[1]) <= MARK_MARGIN_MM]
        if near:
            own[min(near)[1]].append(mark)
    return own


def delta_ccw(fp, pad, mark):
    """How far MARK sits counter-clockwise from PAD about the footprint origin, seen
    from the top, in degrees."""
    def angle(dx, dy):  # seen from the top, +y up, counter-clockwise
        return math.degrees(math.atan2(-dy, dx)) % 360
    return round((angle(mark[0] - fp["x"], mark[1] - fp["y"]) - angle(pad["x"] - fp["x"], pad["y"] - fp["y"])) % 360, 1)


# A mark's direction is read about the footprint origin (`delta_ccw`), so pad 1
# must sit away from it: where pad 1 is at the origin (a Micro-Fit header, a test
# point) the angle of pad 1 is undefined and any mark east of the origin would
# read as "at pad 1". Such a part goes to manual review instead.
PAD1_MIN_OFFSET_MM = 0.1


def angle_readable(fp, pad):
    """Whether PAD (pad 1) lies far enough from FP's origin for `delta_ccw` to mean anything."""
    return math.hypot(pad["x"] - fp["x"], pad["y"] - fp["y"]) >= PAD1_MIN_OFFSET_MM


def mark_ok(delta):
    """Whether a part's one mark, DELTA degrees from pad 1 (`delta_ccw`), is at pad 1."""
    return min(delta, 360 - delta) <= MARK_ANGLE_TOL


def drawn(view, fp):
    """False when the preview drew no model: the checkered centroid marker shows at the origin.

    A drawn model covers the marker. The marker is half black, half white; a
    drawn part's centre is never both.
    """
    px = [view.px(x, y) for x, y, dx, dy in view.around(fp["x"], fp["y"], 0.3 * math.sqrt(2))
          if abs(dx) <= 0.3 and abs(dy) <= 0.3]
    black = sum(max(p) < 40 for p in px)
    white = sum(min(p) > 215 for p in px)
    return not (black >= 0.3 * len(px) and white >= 0.3 * len(px))


def _board_px(b, g, r):
    return g > r + 15 and g >= b


def _copper(b, g, r):
    return r > 140 and r > g + 30 and b > 80 and abs(g - b) < 45


def _core(b, g, r):  # a chip body's own colour: a resistor's grey, an MLCC's tan, the red reference
    grey = max(r, g, b) - min(r, g, b) < 30 and 35 < max(r, g, b) < 130
    tan = r > 120 and 70 < g < 180 and b < 70
    red = r > 180 and g < 60 and b < 60
    return grey or tan or red


# A chip body passes when its long axis is within this of the pads' axis (mod 180),
# its centre within the offset limit of the footprint origin, and it is clearly
# longer than wide. Single readings scatter by a few degrees.
CHIP_ANGLE_TOL = 10.0
CHIP_ELONGATION_MIN = 1.1
CHIP_FILL_MIN = 0.1


def chip_offset_limit(half):
    """The centring tolerance in mm for a chip whose pad centres sit HALF mm from its origin."""
    return min(0.25, 0.25 * half)


def _axis(pts, pads):
    """Centroid, long axis against the pads' axis (mod 180) and elongation of PTS,
    board-frame offsets from the footprint origin. PADS are pad 1 and pad 2."""
    (ax, ay), (bx, by) = pads
    mx, my = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    sxx = sum((p[0] - mx) ** 2 for p in pts)
    syy = sum((p[1] - my) ** 2 for p in pts)
    sxy = sum((p[0] - mx) * (p[1] - my) for p in pts)
    long_ = (sxx + syy) / 2 + math.sqrt(((sxx - syy) / 2) ** 2 + sxy ** 2)
    short = max(sxx + syy - long_, 1e-12)
    axis = math.degrees(0.5 * math.atan2(2 * sxy, sxx - syy))
    delta = (axis - math.degrees(math.atan2(by - ay, bx - ax)) + 90) % 180 - 90
    return mx, my, delta, math.sqrt(long_ / short)


def body_all_pixels(view, fp):
    """Method 1: the long axis and centring of everything in a chip part's window.

    The body is every pixel within 1.5 pad half-spacings of the origin that is
    neither board nor bare copper nor marker black. `fill` is the area of body
    colour over the half-spacing squared; a model that is not drawn leaves
    almost none.

    That window also holds whatever silkscreen lies in it. A part's own white
    reference text sits beside it and turns with it, so this reads the model and
    part of its text together (jlc_previews/2026-11-11-board-4/README.md). Kept
    so that the records made with it still reproduce byte for byte.
    """
    pads = [(p["x"], p["y"]) for p in fp["pads"] if p["num"]]
    half = math.dist(*pads) / 2
    pts, core = [], 0
    for x, y, dx, dy in view.around(fp["x"], fp["y"], 1.5 * half):
        b, g, r = view.px(x, y)
        if _board_px(b, g, r) or _copper(b, g, r) or max(b, g, r) < 30:
            continue
        pts.append((dx, dy))
        core += _core(b, g, r)
    fill = core / (view.sx * view.sy) / half ** 2
    if len(pts) < 5:
        return {"fill": round(fill, 3)}
    mx, my, delta, elongation = _axis(pts, pads)
    # offset_xy_mm is the same offset as a board-frame vector. W3 bounds it raw and
    # also after taking off the view's median, on the hypothesis that a shift every
    # body shares may be the export's (tools/sourcing/w3_rule.py, board_bias).
    return {"delta_mod_180": round(delta, 1), "offset_mm": round(math.hypot(mx, my), 3),
            "offset_xy_mm": [round(mx, 3), round(my, 3)],
            "offset_limit_mm": round(chip_offset_limit(half), 3),
            "elongation": round(elongation, 2), "fill": round(fill, 3)}


# Method 2 starts from the pixels this close to the footprint origin.
MODEL_SEED_MM = 0.15
_PLUS = ((1, 0), (-1, 0), (0, 1), (0, -1))
_RING = tuple((i, j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j)


def _percentile(values, q):
    values = sorted(values)
    return values[min(len(values) - 1, max(0, int(q * len(values))))]


def _model_pixels(view, fp):
    """Method 2's pixels: {image point: board offset} of the model, and how many
    pixels method 1 would have read in the same window."""
    pads = [(p["x"], p["y"]) for p in fp["pads"] if p["num"]]
    half = math.dist(*pads) / 2
    kind = {}

    def copper(x, y):  # also asked just outside the window, for the opening
        if (x, y) not in kind:
            kind[(x, y)] = _copper(*view.px(x, y))
        return kind[(x, y)]

    seen_px = {}
    for x, y, dx, dy in view.around(fp["x"], fp["y"], 1.5 * half):
        b, g, r = view.px(x, y)
        if not _board_px(b, g, r):
            seen_px[(x, y)] = (dx, dy, max(b, g, r) >= 30 and not _copper(b, g, r))
    # Copper cores: the centre of a 3 x 3 block of copper colour. A pad is its cores grown by one.
    cores = {p for p in seen_px if copper(*p) and all(copper(p[0] + i, p[1] + j) for i, j in _RING)}
    pad = cores | {(x + i, y + j) for x, y in cores for i, j in _RING}
    window = {p: v for p, v in seen_px.items() if not (copper(*p) and p in pad)}
    counted = {p for p, (_, _, lit) in window.items() if lit or copper(*p)}
    walk = {p for p in window if all((p[0] + i, p[1] + j) in window for i, j in _PLUS)}
    stack = [p for p in walk if math.hypot(*window[p][:2]) <= MODEL_SEED_MM]
    model = set(stack)
    while stack:
        x, y = stack.pop()
        for i, j in _RING:
            n = (x + i, y + j)
            if n in walk and n not in model:
                model.add(n)
                stack.append(n)
    model |= {(x + i, y + j) for x, y in model for i, j in _RING if (x + i, y + j) in window}
    return ({p: window[p][:2] for p in sorted(model & counted)},
            sum(v[2] for v in seen_px.values()))


def body_model(view, fp):
    """Method 2: the long axis and centring of the drawn model alone.

    The same window as method 1 (1.5 pad half-spacings about the origin), but only
    what is joined to the origin counts:

    1. Board green is not the model. Neither is a pad's bare copper: a
       copper-coloured pixel that belongs to a copper area at least 3 px across
       (it survives a 3 x 3 opening of the copper-coloured pixels). A thinner run
       of copper colour is not a pad: it is the export's blend where the red
       designator meets a white terminal, inside the model, and stays.
    2. Of what is left, the model is the part joined to the origin by a path at
       least 3 px wide: the pixels whose four neighbours are also left, flooded
       from those within MODEL_SEED_MM of the origin, then grown back by one
       pixel. Reference text that only grazes the model (a bridge 1 or 2 px wide)
       is cut off; so is anything beside the model with board between them.
    3. Marker black joins but is not counted, as in method 1.

    Also given: `size_mm`, the model's extent along and across the pads (0.5th to
    99.5th percentile); `window_px`, what method 1 would have read, and
    `model_px`, how much of it is the model. `fill` is the model's area over the
    half-spacing squared.

    What this cannot tell apart: silkscreen that overlaps the model or touches it
    along 3 px or more is read as model, and so is any other drawn thing joined
    to it. A model the export draws in pieces with board between them is read as
    its piece at the origin only. The red designator printed over the body is
    part of the reading.
    """
    pads = [(p["x"], p["y"]) for p in fp["pads"] if p["num"]]
    half = math.dist(*pads) / 2
    (ax, ay), (bx, by) = pads
    ux, uy = (bx - ax) / (2 * half), (by - ay) / (2 * half)
    model, window_px = _model_pixels(view, fp)
    pts = list(model.values())
    out = {"method": 2, "window_px": window_px, "model_px": len(pts),
           "fill": round(len(pts) / (view.sx * view.sy) / half ** 2, 3)}
    if len(pts) < 5:
        return out
    mx, my, delta, elongation = _axis(pts, pads)
    along = [p[0] * ux + p[1] * uy for p in pts]
    across = [-p[0] * uy + p[1] * ux for p in pts]
    out.update({"delta_mod_180": round(delta, 1), "offset_mm": round(math.hypot(mx, my), 3),
                "offset_xy_mm": [round(mx, 3), round(my, 3)],
                "offset_limit_mm": round(chip_offset_limit(half), 3),
                "size_mm": [round(_percentile(along, 0.995) - _percentile(along, 0.005), 2),
                            round(_percentile(across, 0.995) - _percentile(across, 0.005), 2)],
                "elongation": round(elongation, 2)})
    return out


# How a chip body is read. A reading names its method (`body["method"]`); one
# without the key is method 1, the only one there was until 2026-11-11.
BODY_METHODS = {1: body_all_pixels, 2: body_model}
BODY_METHOD = 2


def body_method(reading):
    """The method a `body` reading was made with."""
    return reading.get("method", 1)


def body(view, fp, method=BODY_METHOD):
    """The drawn body of a chip part: its long axis against the pads' axis, mod 180,
    and its centring, read by METHOD (BODY_METHODS)."""
    return BODY_METHODS[method](view, fp)


def body_ok(reading):
    return ("delta_mod_180" in reading and reading["fill"] >= CHIP_FILL_MIN
            and abs(reading["delta_mod_180"]) <= CHIP_ANGLE_TOL
            and reading["offset_mm"] <= reading["offset_limit_mm"]
            and reading["elongation"] >= CHIP_ELONGATION_MIN)


def measure(board_json, top_bmp, bottom_bmp, out, method=BODY_METHOD, attribution=ATTRIBUTION):
    """Write OUT. METHOD is how chip bodies are read and ATTRIBUTION how marks are given
    to parts; 1 and 1 write exactly what this tool wrote before it had either."""
    with open(board_json) as f:
        doc = json.load(f)
    # A board with no bottom parts may pass "-" for the bottom view, which it does not export.
    shots = {False: top_bmp, True: bottom_bmp}
    if bottom_bmp == "-" and any(fp["bottom"] for fp in doc["fps"]):
        sys.exit("measure_preview.py: the board has bottom parts, so it needs the bottom view")
    views = {bottom: View(path, outline(doc), bottom) for bottom, path in shots.items() if path != "-"}
    shown = {fp["ref"]: drawn(views[fp["bottom"]], fp) for fp in doc["fps"]}
    if attribution == 1:
        found = {bottom: dots(view, outline(doc), bottom) for bottom, view in views.items()}
    else:
        owned = {}
        for bottom, view in views.items():
            owned.update(owners(marks(view), [fp for fp in doc["fps"] if fp["bottom"] == bottom and shown[fp["ref"]]]))

    rows = []
    for fp in sorted(doc["fps"], key=lambda f: (f["ref"].rstrip("0123456789"), int(f["ref"].lstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ") or 0))):
        pads = [p for p in fp["pads"] if p["num"]]
        if attribution == 1:
            near = [d for d in found[fp["bottom"]] if math.hypot(d[0] - fp["x"], d[1] - fp["y"]) <= reach(fp)]
        else:
            near = owned.get(fp["ref"], [])
        pad1 = pad_1(fp)
        row = {"ref": fp["ref"], "side": "bottom" if fp["bottom"] else "top", "kicad_angle": fp["angle"],
               "pad1": [round(pad1["x"] - fp["x"], 3), round(pad1["y"] - fp["y"], 3)] if pad1 else None,
               "dots": [[round(d[0] - fp["x"], 2), round(d[1] - fp["y"], 2)] for d in near]}
        # Keys only where they apply, so earlier records still reproduce byte for byte.
        if attribution != 1:
            row["attribution"] = attribution
        if not shown[fp["ref"]]:
            row["drawn"] = False
        elif is_chip(fp):
            row["body"] = body(views[fp["bottom"]], fp, method)
            row["body_ok"] = body_ok(row["body"])
        if pad1 and len(near) == 1 and not is_chip(fp):
            row["delta_ccw_from_top"] = delta_ccw(fp, pad1, near[0])
            if attribution != 1:
                row["mark_ok"] = angle_readable(fp, pad1) and mark_ok(row["delta_ccw_from_top"])
        rows.append(row)
    with open(out, "w") as f:
        json.dump(rows, f, indent=1)
        f.write("\n")


def pegs(board_json, top_bmp, bottom_bmp, prefix):
    """Each footprint's peg dots and, from the other view, its holes."""
    with open(board_json) as f:
        doc = json.load(f)
    hole = (10, lambda sx: int((0.9 * sx) ** 2))  # smaller than a 0.9 mm square
    views = {bottom: (dots(path, outline(doc), bottom), dots(path, outline(doc), bottom, is_hole, hole))
             for bottom, path in ((False, top_bmp), (True, bottom_bmp))}
    for fp in doc["fps"]:
        if not fp["ref"].startswith(prefix):
            continue
        def near(found):
            return sorted((round(d[0] - fp["x"], 2), round(d[1] - fp["y"], 2)) for d in found
                          if math.hypot(d[0] - fp["x"], d[1] - fp["y"]) < 6)
        print(json.dumps({"ref": fp["ref"], "side": "bottom" if fp["bottom"] else "top",
                          "kicad_angle": fp["angle"], "dots": near(views[fp["bottom"]][0]),
                          "holes": near(views[not fp["bottom"]][1])}))


if __name__ == "__main__":
    args, how = sys.argv[1:], {}
    while len(args) > 2 and args[0] == "measure" and args[1] in ("--method", "--attribution") and args[2] in ("1", "2"):
        how[args[1][2:]] = int(args[2])
        del args[1:3]
    if len(args) == 3 and args[0] == "board":
        board(args[1], args[2])
    elif len(args) == 5 and args[0] == "measure":
        measure(*args[1:], **how)
    elif len(args) == 3 and args[0] == "pixels":
        pixels(args[1], args[2])
    elif len(args) == 1 and args[0] == "decoder":
        print(json.dumps(decoder(), indent=1))
    elif len(args) == 5 and args[0] == "pegs":
        pegs(*args[1:])
    else:
        sys.exit(__doc__)
