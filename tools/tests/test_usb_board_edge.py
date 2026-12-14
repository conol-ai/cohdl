"""Check the mating edge against the locating holes on the two HRO example boards."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COHDL = ROOT / "target/debug/cohdl"
sys.path.insert(0, str(ROOT / "tools"))
from jlc_frame_board import board_sexpr, children


@unittest.skipUnless(COHDL.exists() or os.environ.get("COHDL_REQUIRE_BINARY") == "1", "needs cohdl")
class ReceptacleEdge(unittest.TestCase):
    @staticmethod
    def courtyard_min(fp, axis):
        rect, = [r for r in children(fp, "fp_rect")
                 if children(r, "layer")[0][1] == "F.CrtYd"]
        return min(float(children(rect, end)[0][axis]) for end in ("start", "end"))

    def test_hro_layout_uses_the_locating_hole_datum(self):
        for name in ("rpi-pico2", "sf32-miniboard"):
            with self.subTest(board=name), tempfile.TemporaryDirectory() as td:
                project = Path(td) / name
                shutil.copytree(ROOT / "examples" / name, project, ignore=shutil.ignore_patterns("out"))
                result = subprocess.run([COHDL, "build", project, "--emit", "kicad_pcb"],
                                        text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                self.assertEqual(result.returncode, 0, result.stdout)
                board = board_sexpr((project / "out" / (name + ".kicad_pcb")).read_text())
                usb, = [fp for fp in children(board, "footprint")
                        if fp[1].endswith("FP_USB_C_Receptacle_HRO_TYPE_C_31_M_12")]
                _, x, y, angle = children(usb, "at")[0]
                self.assertEqual(float(angle) % 360, 270)
                self.assertEqual(children(usb, "layer")[0][1], "F.Cu")
                # Both receptacles open to the left. Intersect the centreline
                # with the straight cut, excluding arcs at the board corners.
                edges = []
                for line in children(board, "gr_line"):
                    if children(line, "layer")[0][1] != "Edge.Cuts":
                        continue
                    a, b = (list(map(float, children(line, k)[0][1:])) for k in ("start", "end"))
                    if a[0] == b[0] < float(x) and min(a[1], b[1]) < float(y) < max(a[1], b[1]):
                        edges.append(a[0])
                edge, = edges
                # HRO TYPE-C-31-M-12 sheet 4. Local +Y maps to board -X.
                pads = children(usb, "pad")
                holes = [p for p in pads if p[2] == "np_thru_hole"]
                self.assertEqual(len(holes), 2)
                for p in holes:
                    self.assertAlmostEqual(float(x) - float(children(p, "at")[0][2]) - edge, 5.79)
                # Include the outer half of the oval, not just its centre.
                tabs = [p for p in pads if p[1] in ("SH3", "SH4")]
                self.assertEqual(len(tabs), 2)
                for p in tabs:
                    center = float(x) - float(children(p, "at")[0][2])
                    half = float(children(p, "size")[0][2]) / 2
                    self.assertGreaterEqual(center - half - edge, 0.5)
                # Moving just the SF32 connector would overlap the ESD array.
                # The two front courtyards must remain separated along X.
                esd, = [fp for fp in children(board, "footprint")
                        if fp[1] == "esd-FP_SOT_23_6"]
                at = children(esd, "at")[0]
                self.assertEqual(children(esd, "layer")[0][1], "F.Cu")
                self.assertEqual(float(at[3]) % 360 if len(at) > 3 else 0, 0)
                usb_right = float(x) - self.courtyard_min(usb, 2)
                esd_left = float(at[1]) + self.courtyard_min(esd, 1)
                self.assertGreater(esd_left, usb_right)
