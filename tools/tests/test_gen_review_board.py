"""The review-board tool's helpers: every seated review depends on them."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import gen_review_board as rb  # noqa: E402


def device(*groups):
    return {"device": {"pins": list(groups)}}


class ReviewBoardTests(unittest.TestCase):
    def test_a_note_with_quotes_and_backslashes_is_a_valid_kicad_string(self):
        # A refusal note quoting a table title broke a board's S-expression once.
        self.assertEqual(rb.sexp_text('Table 85 "Standard WLCSP36" a\\b'), 'Table 85 \\"Standard WLCSP36\\" a\\\\b')

    def test_a_varianted_device_binds_only_its_parts_variant_pins(self):
        dev = device({"variant": "SOIC8", "pins": [{"name": "CS"}, {"name": "VCC"}]},
                     {"variant": "WSON8", "pins": [{"name": "CS"}, {"name": "VCC"}, {"name": "EP"}]})
        self.assertEqual(rb.pins_of(dev, "SOIC8"), ["CS", "VCC"])
        self.assertEqual(rb.pins_of(dev, "WSON8"), ["CS", "VCC", "EP"])

    def test_a_plain_device_lists_each_pin_once(self):
        dev = device({"name": "A"}, {"pins": [{"name": "B"}, {"name": "A"}]})
        self.assertEqual(rb.pins_of(dev), ["A", "B"])

    def test_a_pin_less_device_gets_no_nc_statement(self):
        self.assertIsNone(rb.nc_line(3, []))
        self.assertEqual(rb.nc_line(3, ["A", "B"]), "    nc: t3.A, t3.B")


if __name__ == "__main__":
    unittest.main()
