import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_models as cm
import gen_models as g


def bbox(data):
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "m.step"
        path.write_bytes(data)
        return [round(v, 6) for v in cm.step_bbox(path)]


class GeneratorTests(unittest.TestCase):
    CHIP = {"name": "T", "solids": g.chip(1.0, 0.5, 0.35, 0.2)}

    def test_the_same_spec_gives_the_same_bytes(self):
        self.assertEqual(g.generate(self.CHIP), g.generate(dict(self.CHIP)))
        self.assertIn(b"'1970-01-01T00:00:00'", g.generate(self.CHIP))  # no wall-clock timestamp

    def test_a_chip_body_measures_its_spec_on_the_board_in_millimetres(self):
        data = g.generate(self.CHIP)
        self.assertIn(b"SI_UNIT(.MILLI.,.METRE.)", data)
        self.assertEqual(bbox(data), [-0.5, 0.5, -0.25, 0.25, 0.0, 0.35])
        self.assertEqual(data.count(b"MANIFOLD_SOLID_BREP("), 3)
        self.assertEqual(data.count(b"ADVANCED_FACE("), 18)
        self.assertEqual(data.count(b"STYLED_ITEM("), 18)  # every face carries its colour

    def test_every_reference_resolves(self):
        text = g.generate(self.CHIP).decode("ascii")
        defined = {int(n) for n in re.findall(r"^#(\d+)=", text, re.M)}
        self.assertEqual({int(n) for n in re.findall(r"#(\d+)", text)} - defined, set())

    def test_a_chamfered_corner_cuts_only_that_corner(self):
        poly = g.chamfered_poly([-1, 1], [-1, 1], 0.3, ["-x+y"])
        self.assertEqual(len(poly), 5)
        self.assertIn([-0.7, 1], poly)
        self.assertIn([-1, 0.7], poly)
        self.assertGreater(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1])), 0)

    def test_a_ball_array_places_each_ball_on_the_pitch_and_skips_omitted_ones(self):
        spec = {"name": "B", "solids": [{"kind": "ball_array", "pitch": [0.8, 0.5], "cols": 3, "rows": 2,
                                          "diameter": 0.4, "z": [0, 0.2], "omit": [[0, 0]]}]}
        data = g.generate(spec)
        self.assertEqual(data.count(b"MANIFOLD_SOLID_BREP("), 5)
        x0, x1, y0, y1, z0, z1 = bbox(data)
        self.assertAlmostEqual(x1, 1.0, places=6)  # outer ball centre 0.8 + radius 0.2 (octagon flats on the diameter)
        self.assertEqual((z0, z1), (0.0, 0.2))

    def test_an_empty_extrusion_is_refused(self):
        with self.assertRaises(ValueError):
            g.generate({"name": "E", "solids": [{"kind": "box", "x": [0, 1], "y": [0, 1], "z": [0.2, 0.2]}]})

    def test_xz_prism_faces_the_land_front_and_keeps_z_up(self):
        # A triangular rail off the origin. The end caps must point out along
        # +Y and -Y in the model, even when the section has reverse winding.
        rail = {"kind": "xz_prism", "polygon": [[1, 0.4], [3, 0.4], [1, 1.9]], "y": [2, 7]}
        spec = {"name": "Rail", "solids": [rail]}
        data = g.generate(spec)
        self.assertIn(b"gen_models v1.3", data)
        self.assertIn(b"gen_models v1.2", g.generate(self.CHIP))
        self.assertEqual(bbox(data), [1, 3, -7, -2, 0.4, 1.9])
        self.assertEqual(data.count(b"ADVANCED_FACE("), 5)
        self.assertIn(b"DIRECTION('',(0.,1.,0.))", data)
        self.assertIn(b"DIRECTION('',(0.6,0.,0.8))", data)  # sloping side normal
        rail["polygon"].reverse()
        self.assertEqual(g.generate(spec), data)
        rail["y"].reverse()
        with self.assertRaisesRegex(ValueError, "empty extrusion"):
            g.generate(spec)

    def test_yz_prism_extrudes_in_x_and_reverses_land_y_only(self):
        section = {"kind": "yz_prism", "polygon": [[1, 0.4], [3, 0.4], [1, 1.9]], "x": [2, 7]}
        spec = {"name": "Latch", "solids": [section]}
        data = g.generate(spec)
        self.assertIn(b"gen_models v1.4", data)
        self.assertEqual(bbox(data), [2, 7, -3, -1, 0.4, 1.9])
        self.assertIn(b"DIRECTION('',(0.,-0.6,0.8))", data)
        section["polygon"].reverse()
        self.assertEqual(g.generate(spec), data)
        section["x"].reverse()
        with self.assertRaisesRegex(ValueError, "empty extrusion"):
            g.generate(spec)

    def test_ramp_has_a_planar_top_in_the_land_frame(self):
        # The two parallel edges have different lengths, as in a funnel.
        lip = {"kind": "ramp", "axis": "y", "polygon": [[-2, 3], [2, 3], [1, 1], [-1, 1]],
               "z": [0, 1, 2.5]}
        spec = {"name": "Lip", "solids": [lip]}
        for share in (False, True):
            data = g.generate(dict(spec, share_planes=share))
            self.assertEqual(bbox(data), [-2, 2, -3, -1, 0, 2.5])
            self.assertIn(b"DIRECTION('',(0.,0.6,0.8))", data)
            self.assertIn(b"CARTESIAN_POINT('',(-2.,-3.,2.5))", data)
            self.assertIn(b"CARTESIAN_POINT('',(1.,-1.,1.))", data)
        lip.update(axis="x", z=[0, 4, 1])
        self.assertIn(b"DIRECTION('',(0.6,0.,0.8))", g.generate(spec))
        lip["z"][-1] = 0
        with self.assertRaisesRegex(ValueError, "empty ramp"):
            g.generate(spec)

    def test_the_record_line_round_trips_through_the_guard(self):
        line = g.spec_line(self.CHIP)
        m = cm.GENERATED.search(line + "\n")
        self.assertIsNotNone(m)
        self.assertEqual(g.generate(__import__("json").loads(m.group(1))), g.generate(self.CHIP))

    def test_the_frame_is_pinned_by_an_asymmetric_body(self):
        # A can at the +y end of the land only (land frame: +y down, as pads are).
        # The file is written in KiCad's model frame (+y up), so its raw extents
        # are the negation, and read back through the transform KiCad applies
        # it lands exactly where the spec put it. If either side flips the
        # convention, one of these fails instead of a render looking right.
        spec = {"name": "A", "solids": [{"kind": "box", "x": [-1, 1], "y": [1, 3], "z": [0, 1], "color": "metal"}]}
        raw = bbox(g.generate(spec))
        self.assertEqual(raw[2:4], [-3.0, -1.0])
        self.assertEqual([round(v, 6) for v in cm.transform(raw, (0, 0, 0), (0, 0, 0))], [-1, 1, 1, 3, 0, 1])

