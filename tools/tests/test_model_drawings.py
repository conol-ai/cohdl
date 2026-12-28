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
HRO = "FP_USB_C_Receptacle_HRO_TYPE_C_31_M_12"
GCT = "FP_USB_C_GCT_USB4105"


def model_solids(package, land):
    # Inspect the expanded spec the guard replays, including the generated
    # parts of the receptacle, independently of the family generator.
    record = (LIB / package / "models" / (land + ".step.md")).read_text()
    return json.loads(cm.GENERATED.search(record).group(1))["solids"]


class ReceptacleTests(unittest.TestCase):
    def test_inconsistent_receptacle_dimensions_are_rejected(self):
        row = json.loads(drawn.DRAWN.read_text())["lands"][GCT]
        for change, reason in (({"stop_depth": 4.0}, "depths"), ({"axis_z": 1.6}, "height"),
                               ({"stamp_marks": [[-1, 1], [0, 2]]}, "overlap")):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, reason):
                drawn.usb_c_model.body(dict(row, usb_c={**row["usb_c"], **change}))
        with self.assertRaisesRegex(ValueError, "mounting tabs"):
            drawn.usb_c_model.body(dict(row, pads=[p for p in row["pads"] if p[0] != "SH1"]))

    def test_mouth_is_open_at_the_positive_y_end(self):
        for name, front, axis in ((HRO, 3.65, 1.68), (GCT, 0, 1.73)):
            # Intersect the front section with a horizontal line through
            # the centre and a vertical one at x=0. A solid box fails both.
            cuts = [[], []]
            for solid in model_solids("usb", name):
                if solid["kind"] == "prism":
                    self.assertLess(max(y for x, y in solid["polygon"]), front)
                    continue
                self.assertLessEqual(solid["y"][1], front)
                if solid["y"][1] != front:
                    continue
                if solid["kind"] == "box":
                    x, z = solid["x"], solid["z"]
                    poly = [(x[0], z[0]), (x[1], z[0]), (x[1], z[1]), (x[0], z[1])]
                else:
                    self.assertEqual(solid["kind"], "xz_prism")
                    poly = solid["polygon"]
                for (x, z), (u, v) in zip(poly, poly[1:] + poly[:1]):
                    if min(z, v) <= axis < max(z, v):
                        cuts[0].append(round(x + (u - x) * (axis - z) / (v - z), 6))
                    if min(x, u) <= 0 < max(x, u):
                        cuts[1].append(round(z - (v - z) * x / (u - x) - axis, 6))
            self.assertEqual(sorted(cuts[0]), [-4.47, -4.17, 4.17, 4.47], name)
            self.assertEqual(sorted(cuts[1]), [-1.58, -1.28, 1.28, 1.58], name)

    def test_tongue_has_eight_contacts_on_each_face(self):
        for name, axis, tip in ((HRO, 1.68, 3.25), (GCT, 1.73, -0.35)):
            solids = model_solids("usb", name)
            tongues = [s for s in solids if s["kind"] == "prism"]
            self.assertEqual(len(tongues), 1, name)
            tongue = tongues[0]
            self.assertEqual(max(y for x, y in tongue["polygon"]), tip)
            contacts = [s for s in solids if s["color"] == "gold"]
            self.assertEqual(len(contacts), 16)
            for i, side in enumerate((-1, 1)):
                face = [s for s in contacts if s["z"][1 - i] == tongue["z"][i]]
                xs = [-2.75, -1.25, -0.75, -0.25, 0.25, 0.75, 1.25, 2.75]
                self.assertEqual(sorted(sum(s["x"]) / 2 for s in face), xs)
                for s in face:
                    self.assertAlmostEqual(s["z"][i], axis + side * 0.35)
                    power = abs(sum(s["x"]) / 2) in (1.25, 2.75)
                    self.assertAlmostEqual(tip - s["y"][1], 0.45 if power else 0.95)


def copper(package, land):
    doc = cm.docs(LIB / package, COHDL)
    pads = {i["fq"]: i["pad"] for i in doc["items"] if i["kind"] == "pad"}
    fp = next(i["footprint"] for i in doc["items"] if i["kind"] == "footprint" and i["name"] == land)
    return [(str(p["number"]), rect) for p, rect in zip(fp["pads"], cm.pad_rects(fp, pads))]


class DrawingTolerance(unittest.TestCase):
    def test_mkp1848c_minimum_dimensions_apply_only_to_two_pins(self):
        # Vishay 26015 pp. 11–12. JP2 and JP4 share the p. 4 order row,
        # but the four-pin table gives board space and a height ceiling.
        lands = json.loads(drawn.DRAWN.read_text())["lands"]
        self.assertEqual(lands["VISHAY_MKP1848C62550JP2"]["axes"],
                         ["41..42.7", "20.5..22.2", "37.5..39"])
        for suffix, length, width, height in (("62550JP4", 42, 21.5, 38.5),
                                              ("65050JP5", 42, 30, 45),
                                              ("71050JY5", 57.5, 35, 50)):
            with self.subTest(suffix=suffix):
                row = lands["VISHAY_MKP1848C" + suffix]
                self.assertEqual(row["body"], [length, width, height])
                self.assertEqual(row["axes"], [f"NOM {length}", f"NOM {width}", f"..{height + 0.5:g}"])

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
        # Read the emitted steel shell. The ejector side projects farther
        # than the main cover, and none of these limits comes from a pad.
        shell = [s for s in model_solids("connectors", name)
                 if s["color"] == "steel" and s["kind"] == "box"]
        front = min(s["y"][0] for s in shell)
        rear = max(s["y"][1] for s in shell)
        cover = [s for s in shell if s["x"][0] < 0 < s["x"][1]]
        self.assertEqual(min(s["y"][0] for s in cover), front)
        self.assertAlmostEqual(max(s["y"][1] for s in cover) - front, 13.90)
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
        name = HRO
        row = json.loads(drawn.DRAWN.read_text())["lands"][name]
        rects = dict(copper("usb", name))
        pins = "A1 B12 A4 B9 B8 A5 B7 A6 A7 B6 A8 B5 B4 A9 B1 A12".split()
        self.assertEqual(len({rects[p] for p in pins}), 12)
        spans = [0.50, 1.50, 2.50, 3.50, 4.55, 5.05, 6.15, 6.65]
        centres = sorted(sign * span / 2 for span in spans for sign in (-1, 1))
        tails = sorted((s for s in model_solids("usb", name) if s.get("y") == [-4.1, -3.7]), key=lambda s: s["x"][0])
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

    def test_gct_has_one_tail_per_copper_area_including_four_wide_tails(self):
        copper_areas = sorted(set(rect for pin, rect in copper("usb", GCT) if not pin.startswith("SH")))
        tails = sorted(s["x"] for s in model_solids("usb", GCT) if s.get("y") == [-7.73, -7.35])
        self.assertEqual((len(tails), len(copper_areas)), (12, 12))
        for (a, b), (left, right, top, bottom) in zip(tails, copper_areas):
            self.assertAlmostEqual(a + b, left + right)
            self.assertAlmostEqual(b - a, 0.45 if abs(a + b) / 2 > 2 else 0.20)
            self.assertTrue(left <= a < b <= right and top <= -7.73 < -7.35 <= bottom)

    def test_shell_feet_meet_the_four_plated_slots(self):
        doc = cm.docs(LIB / "usb", COHDL)
        pads = {i["fq"]: i["pad"] for i in doc["items"] if i["kind"] == "pad"}
        for name in (HRO, GCT):
            fp = next(i["footprint"] for i in doc["items"] if i["kind"] == "footprint" and i["name"] == name)
            slots = sorted((float(p["x"]), float(p["y"]), pads[p["pad"]]["drill"]["slot"])
                           for p in fp["pads"] if str(p["number"]).startswith("SH"))
            feet = []
            for s in model_solids("usb", name):
                if s["kind"] == "xz_prism":
                    edge = sorted(x for x, z in s["polygon"] if z == 0)
                    if edge:
                        feet.append((edge, s["y"]))
            self.assertEqual((len(feet), len(slots)), (4, 4))
            for ((left, right), (rear, front)), (x, y, drill) in zip(sorted(feet), slots):
                width, length = map(float, drill)
                self.assertAlmostEqual((left + right) / 2, x)
                self.assertLessEqual(abs((rear + front) / 2 - y), 0.010001)
                for u in (left, right):
                    for v in (rear, front):
                        dy = max(0, abs(v - y) - (length - width) / 2)
                        self.assertLess((u - x) ** 2 + dy ** 2, (width / 2) ** 2)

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
