"""Regression tests for the five small-outline mechanical profiles."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import formed_packages
import gen_connector_models as drawn


class FormedPackages(unittest.TestCase):
    def setUp(self):
        self.rows = {
            k: r
            for k, r in json.loads(drawn.DRAWN.read_text())["lands"].items()
            if "formed" in r
        }
        self.name = "SOT3P100X160X80N"
        self.row = self.rows[self.name]
        self.pads = {"X": {"shape": "rect", "size": [0.51, 0.40]}}
        self.fp = {
            "pads": [
                {"number": i, "x": x, "y": y, "pad": "X"}
                for i, x, y in [(1, -0.645, -0.5), (2, -0.645, 0.5), (3, 0.645, 0)]
            ]
        }

    def build(self):
        return formed_packages.body(self.name, self.row, self.fp, self.pads)

    def test_adjacent_limits_and_separate_allowance(self):
        for name, a1, a2, lim in [
            (self.name, 0.10, 0.80, 0.90),
            ("SOT3P190X290X160N", 0.10, 1.20, 1.30),
            ("SOP8P65X490X110N", 0.15, 0.95, 1.10),
            ("FP_MAX16054_THIN_SOT23_6", 0.10, 0.9, 1.10),
        ]:
            with self.subTest(land=name):
                row = self.rows[name]
                g = dict(row["formed"])
                self.assertEqual(g["stand_off"][-1], a1)
                self.assertEqual(g["mould_thickness"][-1], a2)
                self.assertEqual(row["height_evidence"]["maximum"], lim)
                profile = formed_packages._mould(g, lim)
                self.assertAlmostEqual(min(p[1] for p in profile[0]["polygon"]), a1)
                self.assertAlmostEqual(max(s["z"][1] for s in profile if "z" in s), lim)
                with self.assertRaisesRegex(ValueError, "A1 and A2"):
                    formed_packages._mould(g, lim - 0.04)
                if name.startswith("FP_MAX"):
                    self.assertEqual(profile[1]["z"][0], 1.0)
                    del g["envelope_allowance"]
                    with self.assertRaisesRegex(ValueError, "A1 and A2"):
                        formed_packages._mould(g, lim)

    def test_real_profile_has_three_seated_feet_and_a_flush_mark(self):
        model = self.build()
        self.assertEqual(sum(s["color"] == "metal" for s in model), 3)
        self.assertEqual(sum(s["color"] == "pin1" for s in model), 1)
        for f in model[-3:]:
            self.assertEqual(min(z for x, z in f["polygon"]), 0)
            self.assertEqual(max(abs(x) for x, z in f["polygon"]), 0.80)

    def test_same_centres_but_short_copper_fails(self):
        self.pads["X"]["size"][0] = 0.25
        with self.assertRaisesRegex(ValueError, "toe 1"):
            self.build()

    def test_mirror_fails_even_when_pad_ledger_is_changed_too(self):
        for i, p in enumerate(self.fp["pads"]):
            p["x"] = -p["x"]
            self.row["pads"][i][1] = p["x"]
        drawn.check_pads(self.name, self.row, self.fp)
        with self.assertRaisesRegex(ValueError, "toe 1"):
            self.build()

    def test_pitch_and_count_checked_independently(self):
        self.row["formed"]["pitch"] = 0.5
        with self.assertRaisesRegex(ValueError, "toe 1"):
            self.build()
        self.fp["pads"][2]["number"] = 1
        with self.assertRaisesRegex(ValueError, "numbers differ"):
            self.build()
