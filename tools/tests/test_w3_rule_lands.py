"""tools/sourcing/w3_rule.py judges a chip land by its geometry, under either naming."""
import sys
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))  # tools/, never tools/sourcing (its http.py shadows the standard library)
sys.path.insert(0, str(TOOLS / "frame_boards"))
import measure_preview  # noqa: E402
from sourcing import w3_rule  # noqa: E402

READING = {"body_method": 2, "angle_deg": 1.6, "offset_limit_mm": 0.128, "raw_offset_xy_mm": [0.0, 0.1],
           "raw_offset_mm": 0.1, "bias_xy_mm": [0.0, 0.05], "residual_offset_mm": 0.05}


class ChipLands(unittest.TestCase):
    def test_both_namings_are_chip_lands(self):
        for name in ("CHIP_0402", "RESC_0402", "CAPC_0402", "CAPC_0201_BC", "RESC_2512"):
            self.assertTrue(w3_rule.is_chip_land(name), name)
        for name in ("FP_L_0806_2016Metric", "RESC_402", "CAPC_0201_bc", "RESC_0402_BC", "CHIP_0402_BC"):
            self.assertFalse(w3_rule.is_chip_land(name), name)

    def test_the_rules_limit_is_the_measuring_tools(self):
        for half in (0.305, 0.32, 0.465, 0.51, 0.7875, 1.0, 2.9875):
            self.assertEqual(w3_rule.land_offset_limit(half), measure_preview.chip_offset_limit(half))

    def test_a_chip_reading_is_judged_against_the_land_the_row_binds(self):
        self.assertTrue(w3_rule.sample_ok(READING))  # its own CHIP_0402 limit, 0.128
        resc_0402 = w3_rule.land_offset_limit(0.465)  # 0.11625: raw 0.1 holds, residual 0.05 holds
        self.assertTrue(w3_rule.sample_ok(READING, resc_0402))
        self.assertFalse(w3_rule.sample_ok(READING, w3_rule.land_offset_limit(0.305)))  # 0.07625: raw fails


if __name__ == "__main__":
    unittest.main()
