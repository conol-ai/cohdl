"""Contact registration must fail closed even when the module still covers every pad."""
import copy
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import esp32_drawing as drawing  # noqa: E402
import esp32_registration as reg  # noqa: E402
import gen_esp32_models as gen  # noqa: E402
import gen_qfn_models as qfn  # noqa: E402

COHDL = Path(os.environ.get("COHDL_BIN", ROOT / "target/debug/cohdl"))


@unittest.skipUnless(COHDL.is_file() or os.environ.get("COHDL_REQUIRE_BINARY") == "1", "needs cohdl")
class Registration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        doc = gen.docs(COHDL)
        cls.items = doc["items"] + doc.get("foreign", [])
        cls.lands = {p["name"]: p["footprint"] for p in doc["items"] if p.get("kind") == "footprint"}
        cls.pads = {p["fq"]: p["pad"] for p in cls.items if p.get("kind") == "pad"}
        cls.records = reg.load()

    def test_issued_measurements(self):
        for key in (reg.C5, reg.S3):
            with self.subTest(land=key):
                record, fp = self.records[key], self.lands[key]
                reg.match(key, record, fp, self.pads)
                self.assertEqual(gen.classify(key, record, fp, self.pads), ("recorded transform", ""))
                self.assertEqual(len(reg.spec(key, record)["solids"]), 75 if key == reg.C5 else 91)

    def test_missing_or_duplicate_contact_and_in_plane_shift(self):
        for key in (reg.C5, reg.S3):
            for change in ("lost", "duplicate", "shift"):
                with self.subTest(land=key, change=change), self.assertRaises(ValueError):
                    m = copy.deepcopy(self.records[key])
                    boxes = m["contacts"]
                    if change == "lost":
                        boxes.pop()
                    elif change == "duplicate":
                        boxes[1] = boxes[0]
                    else:
                        for b in boxes:
                            b[2] += .12
                            b[3] += .12
                    reg.match(key, m, self.lands[key], self.pads)

    def test_height_scope_and_underside_review(self):
        rows = [["module", "primary", "Espressif", "ESP32-C5-MINI-1-N4", None, None]]
        result = reg.with_heights(reg.C5, self.records[reg.C5], rows)
        self.assertEqual(result[0][4], 2.55)
        self.assertIsNone(rows[0][4])
        rows[0][3] = "ESP32-C5-MINI-1U-N4"
        with self.assertRaises(ValueError):
            reg.with_heights(reg.C5, self.records[reg.C5], rows)
        self.assertTrue(reg.check_models.hidden_terminals("@espressif/esp32/" + reg.C5))
        self.assertFalse(reg.check_models.hidden_terminals("@espressif/esp32/" + reg.S3))

    def test_reflected_antenna(self):
        m = copy.deepcopy(self.records[reg.S3])
        b = m["parts"][1][1]
        b[2], b[3] = -b[3], -b[2]
        fp = self.lands[reg.S3]
        self.assertEqual(gen.classify(reg.S3, m, fp, self.pads)[0], "unresolvable")
        with self.assertRaises(ValueError):
            reg.match(reg.S3, m, fp, self.pads)

    def test_circle_via_is_checked_and_not_double_counted(self):
        fp = copy.deepcopy(self.lands[reg.S3])
        via = next(p for p in fp["pads"] if self.pads[p["pad"]]["shape"] == "circle")
        m = self.records[reg.S3]
        via["x"] = "23"
        self.assertEqual(gen.classify(reg.S3, m, fp, self.pads)[0], "unresolvable")
        fp["pads"].remove(via)
        with self.assertRaises(ValueError):
            reg.match(reg.S3, m, fp, self.pads)

    def test_pico_epad_corner_and_pin_sequence(self):
        land = "FP_ESP32_PICO_V3"
        row = json.loads((ROOT / "tools/model_data/pico_v3.json").read_text())["lands"][land]
        fp = copy.deepcopy(self.lands[land])
        qfn.check_pico_v3(fp, self.items, row)
        shape = qfn.spec(land, row, qfn.perimeter(land, row, fp))
        self.assertEqual(shape["solids"][1]["corners"], ["-x-y"])
        self.assertEqual(shape["solids"][2]["x"], [-3.425, -3.025])
        fp["pads"][0]["number"], fp["pads"][1]["number"] = "2", "1"
        with self.assertRaises(ValueError):
            qfn.check_pico_v3(fp, self.items, row)
        fp = copy.deepcopy(self.lands[land])
        fp["pads"].pop()
        with self.assertRaises(ValueError):
            qfn.check_pico_v3(fp, self.items, row)

    def test_dimensioned_modules_and_antenna_limits(self):
        for key, terminals, pads in [(drawing.W32, 38, 47), (drawing.W06, 21, 31)]:
            with self.subTest(land=key):
                fp = copy.deepcopy(self.lands[key])
                drawing.check(key, fp, self.pads)
                self.assertEqual(len(list(drawing.projection(key))), pads)
                solids = drawing.spec(key)["solids"]
                self.assertEqual(len(solids), terminals + 2)
                with tempfile.TemporaryDirectory() as td:
                    path = Path(td, "drawing.step")
                    path.write_bytes(drawing.gen_models.generate(drawing.spec(key)))
                    x0, x1, y0, y1, z0, z1 = reg.check_models.step_bbox(path)
                    width, length, height = drawing.DRAWINGS[key]["size"]
                    self.assertAlmostEqual(x1 - x0, width)
                    self.assertAlmostEqual(y1 - y0, length)
                    self.assertEqual(z0, 0)
                    self.assertAlmostEqual(z1, height + .15)
                self.assertEqual(solids[0]["z"][0], 0)
                self.assertEqual(solids[0]["z"][1], solids[1]["z"][0])
                fp["keepouts"][0]["region"]["size"][1] = "5.95"
                with self.assertRaises(ValueError):
                    drawing.check(key, fp, self.pads)

    def test_wroom_06_needs_both_20s_and_nine_islands(self):
        key = drawing.W06
        for n in ("20", "22"):
            fp = copy.deepcopy(self.lands[key])
            p = next(p for p in fp["pads"] if p["number"] == n)
            p["y"] = "3"
            with self.assertRaises(ValueError):
                drawing.check(key, fp, self.pads)
        with self.assertRaises(ValueError):
            drawing.rows_for(key, [("part", "primary", "Espressif", "ESP8685-WROOM-05-H2")])

    def test_stock_floating_model_is_not_accepted_by_relaxing_tolerance(self):
        key = "FP_ESP32_WROOM_32E"
        m = json.loads(gen.MEASUREMENTS.read_text())["models"][key]
        verdict, reason = gen.classify(key, m, self.lands[key], self.pads)
        self.assertEqual(verdict, "unresolvable")
        self.assertIn("0.099", reason)


if __name__ == "__main__":
    unittest.main()
