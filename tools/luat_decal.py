"""Read just the AIR780E polygon and copper in Luat's two pinned PADS exports.

Both archives contain other decals. The terminal and pad-stack numbers in
AIR780E, plus layer 126, register the model without scaling a PDF image.
"""

from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
from zipfile import ZipFile

DOCS = Path(__file__).resolve().parents[1] / "lib" / "cellular" / "docs"
DECALS = {
    "AT": "14c6bcd01fa8aa51e78fd5d66e8d6637aa5cde3e82613807a211dcb4d6cb50dc",
    "LuaOS": "291a308036c1afc6de19d61ddd1e1006d6044f1537496005e65b416896fd6dc9",
}
UNITS = 1_500_000


def point(raw):
    x, y = map(int, raw)
    return (x / UNITS, -y / UNITS)


def read_decal(text):
    lines = text.splitlines()
    if not lines[0].startswith("!PADS-POWERPCB-V9.5-BASIC-"):
        raise ValueError("check PADS units")
    (first,) = [i for i, line in enumerate(lines) if re.match(r"^AIR780E\s+M\s+", line)]
    body = lines[first + 1 :]
    if body[0].split() != ["CLOSED", "6", "150000", "0", "126"]:
        raise ValueError("check layer 126 profile")
    border = [point(x.split()) for x in body[1:7]]
    if border[-1] != border[0]:
        raise ValueError("open module border")
    positions, stacks = {}, {}
    for i, line in enumerate(body):
        if not line.strip() or line.startswith("*"):
            break
        m = re.fullmatch(r"T(-?\d+)\s+(-?\d+)\s+-?\d+\s+-?\d+\s+(\d+)\s*", line)
        if m:
            num = int(m[3])
            if num in positions:
                raise ValueError("repeated terminal")
            positions[num] = point(m.groups()[:2])
        if not line.startswith("PAD "):
            continue
        _, idx, n = line.split()
        idx = int(idx)
        if idx in stacks:
            raise ValueError("repeated stack")
        (top,) = [
            v.split() for v in body[i + 1 : i + 1 + int(n)] if v.startswith("-2 ")
        ]
        w = int(top[1]) / UNITS
        if top[2] == "S":
            size = (w, w)
        elif top[2] == "RF" and top[3] in ("0.000", "90.000") and int(top[5]) == 0:
            length = int(top[4]) / UNITS
            size = (length, w) if float(top[3]) == 0 else (w, length)
        else:
            raise ValueError("unexpected layer -2 stack")
        stacks[idx] = size
    if (
        set(positions) != set(range(1, 110))
        or 0 not in stacks
        or set(stacks) - {0} - set(positions)
    ):
        raise ValueError("check terminals and pad stacks")
    return border[:-1], [
        (n, *positions[n], *stacks.get(n, stacks[0])) for n in sorted(positions)
    ]


def registered():
    candidates = []
    for kind, digest in DECALS.items():
        blob = (DOCS / f"Air780E_{kind}_PADS_Decal_V20241030.zip").read_bytes()
        if sha256(blob).hexdigest() != digest:
            raise ValueError("review the changed PADS source before using it")
        with ZipFile(BytesIO(blob)) as z:
            (member,) = [name for name in z.namelist() if name.endswith(".asc")]
            candidates.append(read_decal(z.read(member).decode("latin1")))
    if candidates[0] != candidates[1]:
        raise ValueError("AT and LuaOS do not agree on outline and copper")
    return candidates[0]
