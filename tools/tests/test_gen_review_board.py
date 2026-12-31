"""The review-board tool's helpers: every seated review depends on them."""

import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import gen_review_board as rb  # noqa: E402
import review_batches  # noqa: E402


def device(*groups):
    return {"device": {"pins": list(groups)}}


class ReviewBoardTests(unittest.TestCase):
    def test_review_only_depends_on_the_selected_footprint(self):
        items = [{"kind": "footprint", "name": "A", "footprint": {"plated_elbows": ["SH1"]}},
                 {"kind": "footprint", "name": "B", "footprint": {}}]
        with patch.object(rb, "docs", return_value={"items": items}):
            self.assertTrue(rb.needs_split_slots("p", "A", None))
            self.assertFalse(rb.needs_split_slots("p", "B", None))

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

    def test_detail_retains_the_edge_profile_and_stock_of_its_own_land(self):
        coupon = {"thickness_mm": 0.6, "profile_mm": [[0, -5, 0], [10, -5, 0], [10, 1, -1], [0, 1, 0]]}
        spec = {"name": "review_1", "lands": ["p/L"], "edge_coupon": coupon}
        detail = rb.detail_spec(spec, "p/L")
        self.assertEqual(detail["edge_coupon"], coupon)
        self.assertEqual(detail["lands"], ["p/L"])
        with self.assertRaises(ValueError):
            rb.detail_spec(spec, "p/other")

    def test_full_views_keep_the_existing_camera_by_default(self):
        self.assertEqual(rb.overview_args({}, "iso"),
                         ["--perspective", "--rotate", "-55,0,25", "--zoom", "1.25",
                          "-w", "2400", "-h", "1600"])
        self.assertEqual(rb.overview_args({}, "top"), ["--side", "top", "-w", "2400", "-h", "2000"])

    def test_lemo_views_include_the_overhang_and_centre_the_rear_label(self):
        key = "connectors/FP_LEMO_ECP_2S_306_CLV_H15"
        spec = json.loads((review_batches.SPECS / "connector-63.json").read_text())
        self.assertEqual(spec["lands"], [key])
        self.assertEqual(rb.coupon_label_x(spec["edge_coupon"]), -6.5)
        for side in ("iso", "top"):
            args = rb.overview_args(spec, side)
            self.assertIn("--pan", args)
            self.assertLess(float(args[args.index("--zoom") + 1]), 1.0)
        self.assertEqual(rb.detail_spec(spec, key)["edge_coupon"], spec["edge_coupon"])

    def test_plain_details_keep_refused_controls_separate(self):
        mark = {"land": "p/M", "reason": "control"}
        spec = {"name": "review_1", "lands": ["p/L", "p/N"], "refused": [mark]}
        self.assertEqual(rb.detail_spec(spec, "p/L"),
                         {"name": "review_1_detail_l", "lands": ["p/L"], "refused": []})
        self.assertEqual(rb.detail_spec(spec, "p/M"),
                         {"name": "review_1_detail_m", "lands": [], "refused": [mark]})

    def test_single_land_edge_coupon_keeps_curves_and_board_thickness(self):
        data = {"thickness_mm": 0.6, "profile_mm": [[0, -5, 0], [10, -5, 0], [10, 1, -1], [0, 1, 0]]}
        dxf, thickness, label = rb.edge_coupon(data, 1, [])
        self.assertEqual(thickness, 0.6)
        self.assertEqual(label, -5 + rb.LABEL_GAP)
        self.assertIn("20\n1\n42\n-1\n", dxf)
        for count, marked in [(0, []), (2, []), (1, ["example"])]:
            with self.assertRaises(ValueError):
                rb.edge_coupon(data, count, marked)

    @patch.object(review_batches, "detail_view", lambda key: {"land": key})
    def test_board_spec_preserves_the_authored_mechanical_coupon(self):
        coupon = {"thickness_mm": 1.6, "profile_mm": [[0, -5, 0], [4, -5, 0], [4, 1, 0], [0, 1, 0]]}
        batch = {"id": "edge-demo", "lands": ["demo/FP_J"], "edge_coupon": coupon}
        self.assertEqual(json.loads(review_batches.spec_text(batch))["edge_coupon"], coupon)
        with self.assertRaises(ValueError):
            review_batches.spec_text(dict(batch, lands=["demo/FP_J", "demo/FP_K"]))

    def test_usb_edge_fixtures_keep_their_documented_reference_planes(self):
        # Mouth at +10.50, product face at +4.50, and +8.85 minus the reference projection.
        # Only the review coupons use these placements. TE gives no PCB-edge dimension.
        for number, thickness, face, projection in ((55, 1.6, 10.50, 3.0),
                                                    (57, 0.8, 4.50, 0),
                                                    (58, 0.8, 8.85, 0.50)):
            with self.subTest(batch=number):
                spec = json.loads((review_batches.SPECS / f"connector-{number}.json").read_text())
                data = spec["edge_coupon"]
                self.assertTrue(data["fixture_note"].strip())
                _, t, _ = rb.edge_coupon(data, len(spec["lands"]), spec["refused"])
                self.assertEqual(thickness, t)
                front = max(y for x, y, bulge in data["profile_mm"])
                self.assertAlmostEqual(projection, face - front)
                self.assertEqual(sum(y == front for x, y, bulge in data["profile_mm"]), 2)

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
