"""tools/gen_passive.py's fabrication-profile check: silent about an unknown minimum, exhaustive about a known one."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import gen_passive as gp  # noqa: E402


def profile(**fields):
    doc = {"schema_version": 1, "min_copper_spacing_mm": None, "status": "unknown", "source": None, "note": "test"}
    doc.update(fields)
    handle = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
    json.dump(doc, handle)
    handle.close()
    return Path(handle.name)


class FabProfile(unittest.TestCase):
    def test_an_unknown_profile_passes_naming_the_tight_lands(self):
        ok, message = gp.fab_check(profile_path=profile())
        self.assertTrue(ok, message)
        self.assertIn("no minimum copper spacing committed", message)
        self.assertIn("1 land(s) under 0.10 mm: CAPC_0201_BC (0.08 mm)", message)

    def test_the_committed_profile_is_a_decision_and_prints_the_margin(self):
        ok, message = gp.fab_check()
        self.assertTrue(ok, message)
        self.assertIn("minimum copper spacing 0.075 mm, decided (Owner decision, 2026-12-04", message)
        self.assertIn("NOT read from a committed fabrication rule", message)
        self.assertIn("1 land(s) under 0.10 mm: CAPC_0201_BC 0.08 mm, 5 um above", message)

    def test_a_known_minimum_lists_every_land_at_or_under_it(self):
        ok, message = gp.fab_check(profile_path=profile(min_copper_spacing_mm=0.2, status="decided", source="order X"))
        self.assertFalse(ok)
        self.assertIn("3 land(s) at or under it: CAPC_0201 (0.16 mm), CAPC_0201_BC (0.08 mm), RESC_0201 (0.2 mm)", message)

    def test_one_number_decides_capc_0201_bc_alone(self):
        ok, message = gp.fab_check(profile_path=profile(min_copper_spacing_mm=0.1, status="decided", source="order X"))
        self.assertFalse(ok)
        self.assertIn("1 land(s) at or under it: CAPC_0201_BC (0.08 mm)", message)
        ok, message = gp.fab_check(profile_path=profile(min_copper_spacing_mm=0.075, status="decided", source="order X"))
        self.assertTrue(ok, message)
        self.assertIn("CAPC_0201_BC 0.08 mm, 5 um above", message)

    def test_a_number_without_its_source_is_refused(self):
        for bad in ({"min_copper_spacing_mm": 0.1, "status": "known", "source": ""},
                    {"min_copper_spacing_mm": 0.1, "status": "unknown", "source": "x"},
                    {"min_copper_spacing_mm": 0.1, "status": "known", "source": "x"},
                    {"min_copper_spacing_mm": None, "status": "known", "source": None},
                    {"min_copper_spacing_mm": True, "status": "known", "source": "x"}):
            ok, _ = gp.fab_check(profile_path=profile(**bad))
            self.assertFalse(ok, bad)


if __name__ == "__main__":
    unittest.main()
