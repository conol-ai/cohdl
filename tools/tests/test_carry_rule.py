"""tools/sourcing/carry_rule.py: the RFC-035 carry-over rule (a) refuses on the invariant that fails."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # tools/, never tools/sourcing (its http.py)
from sourcing import carry_rule as cr  # noqa: E402

OK = [("1", -0.465, 0.0), ("2", 0.465, 0.0)]


class Invariants(unittest.TestCase):
    def test_a_two_pad_land_centred_on_x_keeps_all(self):
        self.assertEqual(cr.invariants(OK), {"pad-order": True, "origin": True})
        self.assertEqual(cr.axis_deg(OK), 0.0)

    def test_pad_one_at_plus_x_breaks_pad_order(self):
        self.assertFalse(cr.invariants([("1", 0.465, 0.0), ("2", -0.465, 0.0)])["pad-order"])

    def test_an_offset_pair_breaks_origin(self):
        self.assertFalse(cr.invariants([("1", -0.4, 0.1), ("2", 0.5, 0.1)])["origin"])

    def test_a_turned_pair_changes_the_axis(self):
        self.assertEqual(cr.axis_deg([("1", 0.0, -0.465), ("2", 0.0, 0.465)]), 90.0)

    def test_a_third_pad_fails_every_invariant(self):
        self.assertFalse(any(cr.invariants(OK + [("3", 0.0, 0.5)]).values()))


class Limit(unittest.TestCase):
    def test_limit_is_the_measuring_tools_formula(self):
        self.assertAlmostEqual(cr.chip_offset_limit(0.465), 0.11625)
        self.assertEqual(cr.chip_offset_limit(1.5), 0.25)

    def test_a_reading_is_judged_against_the_new_limit(self):
        limit = cr.chip_offset_limit(0.465)
        self.assertIsNone(cr.judge([{"raw_offset_mm": 0.11, "residual_offset_mm": 0.05}], limit))
        self.assertIn("raw offset", cr.judge([{"raw_offset_mm": 0.12, "residual_offset_mm": 0.0}], limit))
        self.assertIn("residual", cr.judge([{"raw_offset_mm": 0.05, "residual_offset_mm": 0.06}], limit))


class Outcomes(unittest.TestCase):
    def test_unmeasured_is_its_own_outcome_never_a_tolerance_refusal(self):
        self.assertIn("unmeasured", cr.OUTCOMES)
        _, out = cr.build()
        for o in out:
            if o["outcome"] == "refused" and o["invariant"] == "tolerance":
                self.assertNotIn("nothing to re-judge", o["reason"])
            if o["outcome"] == "unmeasured":
                self.assertNotIn("invariant", o)


class Committed(unittest.TestCase):
    def test_the_committed_record_and_carried_rows_are_what_the_rule_builds(self):
        import subprocess
        done = subprocess.run([sys.executable, "-I", str(Path(cr.__file__)), "--check"], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)


if __name__ == "__main__":
    unittest.main()
