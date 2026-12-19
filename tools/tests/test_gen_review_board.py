"""The review-board tool's helpers: every seated review depends on them."""

from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import gen_review_board as rb  # noqa: E402


def device(*groups):
    return {"device": {"pins": list(groups)}}


class ReviewBoardTests(unittest.TestCase):
    def test_grid_covers_an_offset_courtyard_on_both_sides_of_the_origin(self):
        # The SEI solder tails used to disappear under their label. A Type-C
        # socket extends the other way, clipping its reference at the edge.
        for at, size, expected in (
                (["0", "2.65"], ["21.3", "7.70"], (21.3, 13.0)),
                (["0", "-3.85"], ["12.6", "8.70"], (12.6, 16.4)),
                (["1.25", "0"], ["4"], (6.5, 4.0)),
                (["0", "0"], ["6", "3"], (6.0, 3.0))):
            items = [
                {"fq": "p::L", "name": "L", "kind": "footprint",
                 "footprint": {"courtyard": {"size": size, "at": at}}},
                {"fq": "p::D", "kind": "device", "device": {"pins": []}},
                {"fq": "p::P", "kind": "part",
                 "part": {"device": "p::D", "primary": {"footprint": "p::L"}}},
            ]
            with self.subTest(at=at), patch.object(rb, "docs", return_value={"items": items}), \
                    patch.object(rb, "dependents", return_value=[]):
                self.assertEqual(rb.land_part("p", "L", None)[2:4], expected)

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


BOARD = (
    '(kicad_pcb\n\t(footprint "lib:L"\n\t\t(property "Reference" "U5")\n\t\t(pad "1" smd rect)\n\t)\n'
    '\t(footprint "lib:M"\n\t\t(property "Reference" "U6")\n\t\t(model "x.step")\n\t)\n)\n')


class RefusalTileTests(unittest.TestCase):
    def test_a_refusal_with_nothing_to_show_keeps_its_row_and_its_note(self):
        # The branch whose failure would only appear as a missing row in a picture.
        text, note = rb.refusal(BOARD, "U5", {"step": None, "note": 'no body: "A" row'}, 1.0, 2.0)
        self.assertEqual(text, BOARD)
        self.assertIn('(gr_text "no body: \\"A\\" row" (at 1.0 2.0 0)', note)

    def test_a_refusal_with_a_source_body_attaches_exactly_one_clause(self):
        entry = {"step": "/src/KiCad.step", "offset": [0, 0, 0], "rotate": [0, 0, 0], "note": "refused"}
        text, _ = rb.refusal(BOARD, "U5", entry, 0, 0)
        block = text[text.index('(footprint "lib:L"'):text.index('(footprint "lib:M"')]
        self.assertEqual(block.count("(model "), 1)
        self.assertIn("refused__KiCad.step", block)

    def test_a_land_that_already_has_a_model_cannot_be_a_refusal(self):
        entry = {"step": "/src/KiCad.step", "offset": [0, 0, 0], "rotate": [0, 0, 0], "note": "refused"}
        with self.assertRaises(ValueError):
            rb.refusal(BOARD, "U6", entry, 0, 0)


if __name__ == "__main__":
    unittest.main()
