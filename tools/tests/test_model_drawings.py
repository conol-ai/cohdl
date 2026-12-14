"""Drawing-specific checks that an envelope or a list of pad centres cannot prove."""
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_models as cm
import gen_connector_models as drawn

LIB = cm.ROOT / "lib"
COHDL = cm.ROOT / "target/debug/cohdl"


def copper(package, land):
    doc = cm.docs(LIB / package, COHDL)
    pads = {i["fq"]: i["pad"] for i in doc["items"] if i["kind"] == "pad"}
    fp = next(i["footprint"] for i in doc["items"] if i["kind"] == "footprint" and i["name"] == land)
    return [(str(p["number"]), rect) for p, rect in zip(fp["pads"], cm.pad_rects(fp, pads))]


class DrawingTolerance(unittest.TestCase):
    def test_relaxed_pad_check_requires_a_finite_bound_and_explanation(self):
        row = {"pads": [["1", 0, 0]], "pad_tol": 0.15, "pad_tol_why": "extended copper"}
        footprint = {"pads": [{"number": "1", "x": 0, "y": -0.15}]}
        drawn.check_pads("T", row, footprint)
        for value in [None, True, 0, -1, float("nan"), float("inf")]:
            with self.subTest(value=value), self.assertRaisesRegex(SystemExit, "pad_tol"):
                drawn.check_pads("T", dict(row, pad_tol=value), footprint)
        with self.assertRaisesRegex(SystemExit, "reason"):
            drawn.check_pads("T", dict(row, pad_tol_why="  "), footprint)
        with self.assertRaisesRegex(SystemExit, "not within"):
            drawn.check_pads("T", dict(row, pad_tol=0.149), footprint)


@unittest.skipUnless(COHDL.exists() or os.environ.get("COHDL_REQUIRE_BINARY") == "1", "needs cohdl")
class DrawingChecks(unittest.TestCase):
    def test_jae_front_is_datum_for_pad_edges(self):
        # MB-0282-1 pp. 3-4. In this land +Y runs from the board edge to the rear.
        name = "FP_JAE_SF72S006"
        shell = json.loads(drawn.DATA.read_text())["lands"][name]["solids"][0]
        front, rear = shell["y"]
        self.assertAlmostEqual(rear - front, 14.35)
        offsets = {"C1": 2.25, "C5": 5.42, "SH": 0.45}
        checked = []
        for pin, (_, _, y0, y1) in copper("connectors", name):
            if pin in offsets and (pin != "SH" or round(y1 - y0, 3) == 2.9):
                self.assertAlmostEqual(y0 - front, offsets[pin], msg=pin)
                checked.append(pin)
        self.assertCountEqual(checked, ["C1", "C5", "SH", "SH"])

    def test_panasonic_chamfers_face_pad_one(self):
        # SVPC p. 1 bottom view marks the two cut corners with +.
        name = "FP_PANASONIC_OSCON_C6"
        base = json.loads(drawn.DRAWN.read_text())["lands"][name]["solids"][0]["polygon"]
        x0, x1, _, _ = dict(copper("passive", name))["1"]
        anode = (x0 + x1) / 2
        corners = [(x, y) for x, y in base if abs(y) == 3.3]
        self.assertEqual(len(corners), 4)
        for x, y in corners:
            self.assertEqual(abs(x) < 3.3, x * anode > 0, (x, y))

    def test_hro_individual_tails_land_on_their_own_copper(self):
        # TYPE-C-31-M-12 p. 4. The outer four pairs share copper, not metal tails.
        name = "FP_USB_C_Receptacle_HRO_TYPE_C_31_M_12"
        row = json.loads(drawn.DRAWN.read_text())["lands"][name]
        rects = dict(copper("usb", name))
        pins = "A1 B12 A4 B9 B8 A5 B7 A6 A7 B6 A8 B5 B4 A9 B1 A12".split()
        self.assertEqual(len({rects[p] for p in pins}), 12)
        spans = [0.50, 1.50, 2.50, 3.50, 4.55, 5.05, 6.15, 6.65]
        centres = sorted(sign * span / 2 for span in spans for sign in (-1, 1))
        tails = sorted(row["solids"][1:], key=lambda s: s["x"][0])
        self.assertEqual(len(tails), len(pins))
        recorded = {pin: (x, y) for pin, x, y in row["pads"]}
        for pin, x, tail in zip(pins, centres, tails):
            self.assertEqual(recorded[pin], (x, -3.9))
            self.assertEqual(tail["y"], [-4.1, -3.7])
            self.assertAlmostEqual(tail["x"][0], x - 0.1)
            self.assertAlmostEqual(tail["x"][1], x + 0.1)
            left, right, top, bottom = rects[pin]
            self.assertTrue(left <= tail["x"][0] < tail["x"][1] <= right, pin)
            self.assertTrue(top <= tail["y"][0] < tail["y"][1] <= bottom, pin)

    def test_unqualified_copper_stays_pending(self):
        # Check the axis missed by a same-side pitch test (TI DLH0010A p. 30)
        # and the gap missed by a span test (Murata JENF243A-0018AJ-01 p. 8).
        pending = cm.read_pending()
        key = "@contrib/charger/FP_TI_DLH0010A"
        rects = dict(copper(*key.rsplit("/", 1)))
        columns = [round((rects[str(i)][0] + rects[str(i)][1]) / 2, 5) for i in range(1, 11)]
        if columns != [-1.05] * 5 + [1.05] * 5:
            self.assertIn(key, pending)
        key = "passive/FP_Murata_BLM15PD_1005Metric"
        left, right = sorted(r for _, r in copper(*key.rsplit("/", 1)))
        gap, span = round(right[0] - left[1], 5), round(right[1] - left[0], 5)
        if gap != 0.4 or not 1.2 <= span <= 1.4:
            self.assertIn(key, pending)
