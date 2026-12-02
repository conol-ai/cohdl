"""tools/gen_leaded_models.py: an exposed (thermal) pad under the body grows no lead."""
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
