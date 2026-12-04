"""The W3 sampled-inference rule for chip resistors and MLCCs.

Tony accepted the rule on 2026-11-09 for the non-polar chip resistors and MLCCs of
``lib/passive`` only (https://github.com/conol-ai/cohdl/pull/79#issuecomment-6734040188),
decided on 2026-11-10 that a sample whose model is not drawn does not block its
group, and on 2026-11-11 accepted the sample limits, the zero-stock rule and the
not-drawn rule (https://github.com/conol-ai/cohdl/pull/104#issuecomment-6784835520).
Those accepted values are ``w3-2026-11-10b``. This version, ``w3-2026-11-12``, keeps
them unchanged and adds three things, which he accepted on 2026-11-13
(https://github.com/conol-ai/cohdl/pull/112#issuecomment-6845382803 and
https://github.com/conol-ai/cohdl/pull/115#issuecomment-6845382375;
``docs/library-supplier-w3-sampling.md`` §5 and §6):

- ``body_method``: which reading of a chip body the limits apply to. Until
  2026-11-11 there was one, ``measure_preview.py``'s method 1, which reads a part's
  own silkscreen reference text together with its model
  (``jlc_previews/2026-11-11-board-4/README.md``). Method 2 reads the model alone.
- ``bias_*``: in that comment he asked that the median a residual is taken against
  include bodies of another group.
- ``not_drawn_*``: and that a group with too many members not drawn be flagged or
  paused.

``tests/library/supplier.rs`` holds the same numbers and rejects a group record
whose ``rule`` differs from ``RULE``, so a record cannot loosen its own rule.

The lands. The rule is about the non-polar two-pad chip lands of ``lib/passive``,
not about their names: ``CHIP_<EIA>`` up to passive 0.2.12, ``RESC_<EIA>`` and
``CAPC_<EIA>[_<code>]`` from 1.0.0 (RFC-035 stage 3; ``is_chip_land``). Every
reading on record was taken on a ``CHIP_*`` land, and its ``offset_limit_mm`` is that
land's. A row on a ``RESC_``/``CAPC_`` land is judged by the same criterion against
its own land's limit: ``land_offset_limit`` from the new land's pad spacing, passed
to ``sample_ok`` as ``limit_mm``. That is how the RFC-035 carry-over rule (a)
(``tools/sourcing/carry_rule.py``) re-judges the 0.2.12 readings for 1.0.0, and how
any future 1.0.0 preview is judged.
"""

from __future__ import annotations

import math
import re
import statistics

RULE = {
    "version": "w3-2026-11-12",
    "package": "passive",
    "types": ["ChipResistor", "MLCC"],
    # At least MIN_SAMPLE members or FRACTION of them, whichever is larger.
    "min_sample": 3,
    "fraction": 0.05,
    # Samples are drawn only from members with this much stock on their confirmed page.
    "min_stock": 30,
    # A sample's body must lie along its pads within this, mod 180.
    "angle_limit_deg": 10.0,
    # ... and be centred within this fraction of the per-part limit as measured, with
    # nothing taken off: the absolute check (the pilot's per-part pass line) ...
    "offset_raw_fraction": 1.0,
    # ... and within this fraction of it once the view's median body offset is taken
    # off (board_bias): the consistency check. Both must hold.
    "offset_residual_fraction": 0.5,
    "offset_bias": "board_median",
    # Which reading of a chip body the limits above apply to: a body-reading method
    # of ``frame_boards/measure_preview.py`` (BODY_METHODS). 2 is the drawn model
    # alone. A sample read any other way is not a sample under this rule, and the
    # median is taken over readings of this method only.
    "body_method": 2,
    # The residual means something only when that median is not the group's own: the
    # view must hold at least this many drawn bodies that are not the sample's group ...
    "bias_min_other_bodies": 3,
    # ... and they must be more than this share of the median's bodies. With the
    # group in the minority, the median lies between two bodies of other groups.
    "bias_other_share_above": 0.5,
    # A member with no stock on its confirmed page is not bound by inference.
    "infer_zero_stock": False,
    # A member whose model a preview did not draw is not bound by inference.
    "infer_not_drawn": False,
    # A group is paused when its part numbers not drawn are more than this share of
    # its judged members (or of its required sample, while fewer have been judged).
    "not_drawn_max_share": 0.1,
    "not_drawn_excess": "pause",
}

CHIP_LAND = re.compile(r"^(?:CHIP_\d{4}|RESC_\d{4}|CAPC_\d{4}(?:_[A-Z]{2})?)$")


def is_chip_land(name: str) -> bool:
    """A non-polar two-pad chip land of lib/passive, under either naming (CHIP_ to 0.2.12, RESC_/CAPC_ after)."""
    return CHIP_LAND.match(name) is not None


def land_offset_limit(half_mm: float) -> float:
    """The per-part centring limit of a chip land whose pad centres sit HALF_MM from its origin: the
    pilot's pass line, ``measure_preview.chip_offset_limit`` (a test holds the two equal)."""
    return min(0.25, 0.25 * half_mm)


# A record's offsets are rounded to the micrometre; its arithmetic must hold within this.
ROUNDING_MM = 0.001


def required(members: int) -> int:
    return max(RULE["min_sample"], math.ceil(RULE["fraction"] * members))


def board_bias(offsets: list[tuple[float, float]]) -> tuple[float, float]:
    """The median body-centre offset over every drawn chip body of one preview view.

    Hypothesis, not established: that this shift belongs to the export rather than
    to the models. The evidence below is from method 1 readings; read by method 2
    the pilot's median is (+0.011, -0.010) mm and board 3's large CHIP_2010 offset is
    0.031-0.068 mm, so most of what it describes was the parts' reference text
    (``docs/library-supplier-w3-sampling.md`` §6). For it: on the 2026-11-07 pilot the three groups, two makers and
    both part types sat about 0.077 mm off along board -y (Yageo CC 0.061, Yageo RC
    0.079, Vishay CRCW 0.067), with a spread of 0.01-0.03 mm about it. Against it,
    or at least not for it: every pilot body was placed at 0 deg on one land, so a
    land-level offset that every maker's model shares on CHIP_0402 would look the
    same; and on C2 board 3, the one record with chip parts at two rotations, the
    large CHIP_2010 offset turns with the part, as a model's would, and not with the
    board (``docs/library-supplier-w3-sampling.md`` §5).

    So taking the median off proves only that a sample agrees with the other bodies
    of its view, not that it is centred. The rule therefore also bounds the raw
    offset (``offset_raw_fraction``): a view whose bodies all sit off by the same
    amount passes only while that amount is within the per-part limit itself.
    """
    if not offsets:
        raise ValueError("no drawn chip bodies to take a bias from")
    return (round(statistics.median(x for x, _ in offsets), 4),
            round(statistics.median(y for _, y in offsets), 4))


def sample_reading(angle_deg: float, offset_xy_mm: tuple[float, float], offset_limit_mm: float,
                   bias: tuple[float, float], view: str | None = None, bodies: int = 0,
                   other_bodies: int = 0, *, body_method: int = 1) -> dict:
    """The record entry for one sample: the method its body was read by, its angle,
    its raw offset (vector and size), the view's bias taken off it, and what is left
    (the residual). BODY_METHOD is the reading's own (``measure_preview.body_method``:
    a reading that names none is method 1). With VIEW, also where the bias came
    from: the view (a preview record and a board side), how many drawn bodies its
    median was taken over, and how many of them are not the sample's group."""
    raw = (round(offset_xy_mm[0], 3), round(offset_xy_mm[1], 3))
    reading = {"body_method": body_method,
               "angle_deg": round(angle_deg, 1),
               "offset_limit_mm": round(offset_limit_mm, 3),
               "raw_offset_xy_mm": list(raw),
               "raw_offset_mm": round(math.hypot(*raw), 3),
               "bias_xy_mm": [bias[0], bias[1]],
               "residual_offset_mm": round(math.hypot(raw[0] - bias[0], raw[1] - bias[1]), 3)}
    if view is not None:
        reading.update(bias_view=view, bias_bodies=bodies, bias_other_bodies=other_bodies)
    return reading


def sample_ok(reading: dict, limit_mm: float | None = None) -> bool:
    """A reading within the rule: read by the rule's method (one that names none is
    method 1), the angle, the raw offset and the residual each within their limits,
    and the raw size and the residual what its vectors give. The offset limit is the
    reading's own land's (``offset_limit_mm``), unless LIMIT_MM names the land the row
    binds: a reading taken on a CHIP_* land judged for a RESC_/CAPC_ land."""
    limit = reading["offset_limit_mm"] if limit_mm is None else limit_mm
    (rx, ry), (bx, by) = reading["raw_offset_xy_mm"], reading["bias_xy_mm"]
    method = reading.get("body_method", 1)
    return (isinstance(method, int) and not isinstance(method, bool) and method == RULE["body_method"]
            and abs(reading["angle_deg"]) <= RULE["angle_limit_deg"]
            and abs(reading["raw_offset_mm"] - math.hypot(rx, ry)) <= ROUNDING_MM
            and abs(reading["residual_offset_mm"] - math.hypot(rx - bx, ry - by)) <= ROUNDING_MM
            and reading["raw_offset_mm"] <= RULE["offset_raw_fraction"] * limit
            and reading["residual_offset_mm"] <= RULE["offset_residual_fraction"] * limit)


def _count(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def bias_supported(reading: dict) -> bool:
    """Whether the median taken off a reading says anything about its group: the
    view is named, and enough of the bodies in its median belong to other groups.

    On a view the group fills, the median is the group's own, and a small residual
    shows only that the group agrees with itself (Tony, 2026-11-11). While the
    group's bodies are fewer than the others, at least one body of another group
    lies on each side of the median, so the group cannot move it past them.
    """
    view, bodies, other = (reading.get("bias_view"), reading.get("bias_bodies"),
                           reading.get("bias_other_bodies"))
    return (isinstance(view, str) and bool(view.strip()) and _count(bodies) and _count(other)
            and other <= bodies
            and other >= RULE["bias_min_other_bodies"]
            and other > RULE["bias_other_share_above"] * bodies)


def views_consistent(samples: list[dict]) -> bool:
    """Whether a group's samples describe each view alike: one median and one body
    count per view, and no more samples in a view than it has bodies of the group."""
    views: dict[str, list[dict]] = {}
    for sample in samples:
        views.setdefault(sample["bias_view"], []).append(sample)
    return all(
        all((s["bias_xy_mm"], s["bias_bodies"], s["bias_other_bodies"])
            == (first["bias_xy_mm"], first["bias_bodies"], first["bias_other_bodies"]) for s in rest)
        and 1 + len(rest) <= first["bias_bodies"] - first["bias_other_bodies"]
        for first, *rest in views.values())


def not_drawn_excess(not_drawn: int, judged: int, members: int) -> bool:
    """Whether a group has too many part numbers not drawn: more than
    ``not_drawn_max_share`` of its judged members. While fewer members have been
    judged than the group's required sample, the share is taken of the required
    sample, so one model missing among the first few readings is not yet an excess.

    A part number not drawn is never inferred, but the members around it are, and a
    library with many holes in a series is where inferring across part numbers is
    weakest (Tony, 2026-11-11).
    """
    return not_drawn > RULE["not_drawn_max_share"] * max(judged, required(members))
