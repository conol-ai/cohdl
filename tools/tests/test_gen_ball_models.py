"""Regression tests for tools/gen_ball_models.py axis orientation and ordered checks."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import check_models  # noqa: E402
import gen_ball_models as gbm  # noqa: E402


class BallModelAxisTests(unittest.TestCase):
    def test_axes_follow_land_name_order(self):
        # ST draws D vertically and E horizontally on WLCSP27 (2.34 x 2.55 mm).
        row = {
            "D": [2.52, 2.55, 2.58],
            "E": [2.31, 2.34, 2.37],
            "A": [0.50, 0.55, 0.60],
            "A1": [0.17, 0.20, 0.23],
            "b": [0.22, 0.25, 0.28],
            "e": [None, 0.40, None],
        }
        land_e_x = "KICAD_ST_WLCSP_27_2_34X2_55MM_LAYOUT9X6_P0_4MM_STAGGER"
        land_d_x = "KICAD_ST_WLCSP_27_2_55X2_34MM_LAYOUT9X6_P0_4MM_STAGGER"
        self.assertEqual(gbm.axes(land_e_x, row), ("E", "D"))
        self.assertEqual(gbm.axes(land_d_x, row), ("D", "E"))

        body = gbm.spec(land_e_x, row, [[0.0, 0.0]])
        box = body["solids"][0]
        self.assertEqual(box["x"], [-1.17, 1.17])
        self.assertEqual(box["y"], [-1.275, 1.275])
        # Ball coordinates are preserved unchanged.
        self.assertEqual(body["solids"][1]["at"], [[0.0, 0.0]])

    def test_axes_default_for_non_st_land_names(self):
        # gen_chip_ball_models.py calls spec() on non-ST land names where facts() returns None.
        row = {"D": [1.45, 1.45, 1.45], "E": [1.45, 1.45, 1.45]}
        self.assertEqual(gbm.axes("BGA9C50P3X3_145X145X50N", row), ("D", "E"))

    def test_axes_reject_mismatched_dimensions(self):
        row = {"D": [2.52, 2.55, 2.58], "E": [2.31, 2.34, 2.37]}
        with self.assertRaises(SystemExit):
            gbm.axes("KICAD_ST_WLCSP_27_2_00X2_55MM_LAYOUT9X6_P0_4MM_STAGGER", row)

    def test_cross_check_enforces_ordered_ball_reach(self):
        # 2 balls at x = +-1.10 (reach 1.225 mm) fit in 2.55 mm (half 1.275), NOT in 2.34 mm (half 1.17).
        row = {
            "D": [2.52, 2.55, 2.58],
            "E": [2.31, 2.34, 2.37],
            "A": [0.50, 0.55, 0.60],
            "A1": [0.17, 0.20, 0.23],
            "b": [0.22, 0.25, 0.28],
        }
        footprint = {"pads": [{"x": -1.10, "y": 0.0}, {"x": 1.10, "y": 0.0}]}
        land_e_x = "KICAD_ST_WLCSP_2_2_34X2_55MM_LAYOUT2X1_P2_2MM"
        with self.assertRaises(SystemExit):
            gbm.cross_check(land_e_x, row, footprint)

    def test_committed_staggered_wlcsp_bodies_match_land_name_axes(self):
        expected = {
            "KICAD_ST_WLCSP_27_2_34X2_55MM_LAYOUT9X6_P0_4MM_STAGGER": (2.34, 2.55),
            "KICAD_ST_WLCSP_41_2_98X2_76MM_LAYOUT13X7_P0_4MM_STAGGER": (2.98, 2.76),
            "KICAD_ST_WLCSP_42_2_93X2_82MM_LAYOUT12X7_P0_4MM_STAGGER": (2.93, 2.82),
            "KICAD_ST_WLCSP_52_3_09X3_15MM_LAYOUT13X8_P0_4MM_STAGGER": (3.09, 3.15),
        }
        for land, (want_x, want_y) in expected.items():
            x0, x1, y0, y1, _, _ = check_models.step_bbox(ROOT / "lib/csp/models" / f"{land}.step")
            self.assertAlmostEqual(x1 - x0, want_x, places=2, msg=land)
            self.assertAlmostEqual(y1 - y0, want_y, places=2, msg=land)


if __name__ == "__main__":
    unittest.main()
