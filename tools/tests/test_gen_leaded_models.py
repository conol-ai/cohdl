"""Mechanical checks for the leaded package generator."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import gen_leaded_models as gl  # noqa: E402

ROW = {
    "lead_axis": "x",
    "body_x": {"sym": "E1", "cell": [3.8, 3.9, 4.0]},
    "body_y": {"sym": "D", "cell": [4.8, 4.9, 5.0]},
    "standoff": {"sym": "A1", "cell": [0.0, None, 0.1]},
    "height": {"sym": "A", "cell": [None, None, 1.7]},
    "span": {"sym": "E", "cell": [5.8, 6.0, 6.2]},
    "lead_width": {"sym": "b", "cell": [0.31, None, 0.51]},
    "lead_thickness": {"sym": "c", "cell": [0.1, None, 0.25]},
}
LEADS = [{"number": str(i + 1), "x": str(-2.7 if i < 4 else 2.7), "y": str(-1.905 + 1.27 * (i % 4))} for i in range(8)]
EP = {"number": "9", "x": "0", "y": "0"}


class BodyHeight(unittest.TestCase):
    def test_height_standoff_and_moulding_fit_the_same_stack(self):
        # SGM2554 p. 11 and ME6211 V20 p. 20 both require 0.90..1.30 mm
        # of plastic. At the 1.45 mm envelope only A1 = 0.15 works.
        rows = json.loads((gl.ROOT / "tools/model_data/chip_leaded.json").read_text())["lands"]
        for key, dx in (("load-switch/FP_SGM2554_SOT235", 1.295), ("@contrib/ldo/FP_Microne_ME6211_SOT23_5", 1.1375)):
            with self.subTest(key=key):
                pads = [{"x": x, "y": y} for x, y in ((-dx, -0.95), (-dx, 0), (-dx, 0.95), (dx, 0.95), (dx, -0.95))]
                body, *leads = gl.spec(key, rows[key], {"pads": pads})["solids"]
                self.assertEqual(len(leads), 5)
                self.assertEqual(body["z"], [0.15, 1.45])
                self.assertAlmostEqual(body["z"][1] - body["z"][0], 1.30)
                for lead in leads:
                    self.assertGreater(lead["z"][1], body["z"][0])
                    self.assertLessEqual(lead["z"][1], rows[key]["lead_thickness"]["cell"][2])

    def test_feasible_midpoint_is_kept_and_incompatible_bounds_stop_generation(self):
        def generate(lo, hi):
            row = dict(ROW, body_thickness={"sym": "A2", "cell": [lo, None, hi]})
            return gl.spec("T", row, {"pads": LEADS})["solids"][0]["z"]

        self.assertEqual(generate(1.6, 1.7), [0.05, 1.7])
        self.assertEqual(generate(1.68, 1.7), [0.02, 1.7])
        for bounds in [(1.3, 1.55), (1.75, 1.8)]:
            with self.subTest(bounds=bounds), self.assertRaisesRegex(SystemExit, "T:.*A2"):
                generate(*bounds)

    def test_reject_a_lead_that_cannot_touch_the_side_of_the_body(self):
        row = dict(ROW, body_thickness={"sym": "A2", "cell": [1.5, None, 1.6]},
                   lead_thickness={"sym": "c", "cell": [0.08, None, 0.1]})
        with self.assertRaisesRegex(SystemExit, "T:.*lead"):
            gl.spec("T", row, {"pads": LEADS})


class ThermalPad(unittest.TestCase):
    def test_a_centre_pad_adds_no_solid(self):
        plain = gl.spec("T", ROW, {"pads": LEADS})
        with_ep = gl.spec("T", ROW, {"pads": LEADS + [EP]})
        self.assertEqual(plain, with_ep)
        self.assertEqual(len(with_ep["solids"]), 1 + len(LEADS))

    def test_every_lead_lies_outside_the_body(self):
        half = gl.mid(ROW["body_x"]["cell"]) / 2
        for lead in gl.spec("T", ROW, {"pads": LEADS + [EP]})["solids"][1:]:
            self.assertTrue(min(abs(v) for v in lead["x"]) >= half - 1e-9, lead)


if __name__ == "__main__":
    unittest.main()
