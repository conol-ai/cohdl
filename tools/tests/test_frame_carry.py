"""Supplier-frame evidence carries across versions only on proved-equal land geometry.

Each case builds a real one-land package at two versions, extracts both with
the real compiler (`cohdl docs`), and asks tools/frame_carry.py whether the
evidence measured at the first version reaches the second, then asks
tools/sourcing/bindings.py whether the generator would emit the binding.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


TOOLS = Path(__file__).resolve().parents[1]
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))

import frame_carry  # noqa: E402
from sourcing.bindings import Bindings  # noqa: E402

COHDL = ROOT / "target" / "debug" / "cohdl"
REQUIRE_BINARY = os.environ.get("COHDL_REQUIRE_BINARY") == "1"
STD = frame_carry.version_of((ROOT / "lib" / "std" / "cohdl.toml").read_text(encoding="utf-8"))

SOURCE = """pub pad P_CARRY {{
    shape: rect
    size: (0.6mm, 0.7mm)
    layer: top_copper
    plating: smd
}}

pub footprint FP_CARRY {{
    pad 1: P_CARRY at ({x}, 0mm)
    pad 2: P_CARRY at (-0.5mm, 0mm)
    courtyard {{ shape: rect, at: (0mm, 0mm), size: (2mm, 1mm) }}
{model}}}
"""


def package(root: Path, version: str, x: str = "0.5mm", model: bool = False) -> Path:
    """A one-land package `ci_carry` at VERSION under ROOT/VERSION."""
    pkg = root / version / "ci_carry"
    (pkg / "src").mkdir(parents=True)
    (pkg / "cohdl.toml").write_text(
        '[package]\nname = "ci_carry"\nversion = "%s"\nlicense = "MIT"\n\n[dependencies]\nstd = "%s"\n'
        % (version, STD),
        encoding="utf-8")
    clause = ""
    if model:
        (pkg / "models").mkdir()
        (pkg / "models" / "FP_CARRY.step").write_text("ISO-10303-21;\nEND-ISO-10303-21;\n", encoding="utf-8")
        clause = '    // A comment the comparison must not see.\n    model "models/FP_CARRY.step"\n'
    (pkg / "src" / "main.cohdl").write_text(SOURCE.format(x=x, model=clause), encoding="utf-8")
    return pkg


def docs(pkg: Path) -> dict:
    out = pkg.parent / "docs.json"
    subprocess.run([str(COHDL), "docs", str(pkg), "--out", str(out)], check=True, capture_output=True)
    return json.loads(out.read_text(encoding="utf-8"))


def write(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


@unittest.skipUnless(COHDL.exists() or REQUIRE_BINARY, "needs target/debug/cohdl")
class FrameCarryTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def carry(self, **new):
        """Measure at 1.0.0, ship 1.1.0 built with NEW; return (rows, breaks, binding at 1.1.0)."""
        old = package(self.root, "1.0.0")
        shipped = package(self.root, "1.1.0", **new)
        extracted = {"1.0.0": docs(old), "1.1.0": docs(shipped)}

        def sha_at(_package, version, footprint):
            return frame_carry.geometry_sha(extracted[version], footprint)

        rows, _added, breaks = frame_carry.extend(
            [], {("ci_carry", "FP_CARRY", "1.0.0")}, {"ci_carry": "1.1.0"}, sha_at)

        repo = self.root / "repo"
        (repo / "evidence.txt").parent.mkdir(parents=True)
        (repo / "evidence.txt").write_text("preview reading\n", encoding="utf-8")
        data = repo / "tools" / "sourcing_data"
        write(data / "lcsc_map.json", {"schema_version": 1, "supplier": "lcsc", "rows": [{
            "mfr": "Maker", "mpn": "MPN-1", "pn": "C1", "rule": "exact", "category": "basic",
            "snapshot_sha256": "0" * 64, "date": "2026-12-01"}]})
        write(data / "jlc_frames.json", {"schema_version": 1, "rows": [{
            "id": "carry", "package": "ci_carry", "package_version": "1.0.0", "footprint": "FP_CARRY",
            "supplier": "lcsc", "pn": "C1", "mapping": {"dx_mm": 0, "dy_mm": 0, "rotate_deg": 90},
            "measured": None, "exception": "the supplier's frame is a quarter turn from the land's",
            "evidence": {"method": "preview", "date": "2026-12-01", "record": "evidence.txt"},
            "evidence_ref": None}]})
        write(data / "frame_carry.json", {"schema_version": 1, "rows": rows})
        binding = Bindings(repo).clause(shipped / "cohdl.toml", "FP_CARRY", "Maker", "MPN-1")
        return rows, breaks, binding

    def test_a_model_clause_and_a_comment_keep_the_chain_and_the_binding(self):
        rows, breaks, binding = self.carry(model=True)
        self.assertEqual(breaks, [])
        self.assertEqual([(r["from_version"], r["to_version"]) for r in rows], [("1.0.0", "1.1.0")])
        self.assertEqual(binding, 'supplier lcsc "C1" rotate 90')

    def test_a_pad_moved_by_ten_microns_breaks_the_chain_and_drops_the_binding(self):
        rows, breaks, binding = self.carry(x="0.51mm")
        self.assertEqual(rows, [])
        self.assertEqual(len(breaks), 1)
        self.assertIn("geometry changed", breaks[0])
        self.assertEqual(binding, "")

    def test_the_unchanged_land_hashes_equal_and_the_moved_land_does_not(self):
        same = frame_carry.geometry_sha(docs(package(self.root, "2.0.0")), "FP_CARRY")
        modelled = frame_carry.geometry_sha(docs(package(self.root, "2.0.1", model=True)), "FP_CARRY")
        moved = frame_carry.geometry_sha(docs(package(self.root, "2.0.2", x="0.51mm")), "FP_CARRY")
        self.assertEqual(same, modelled)
        self.assertNotEqual(same, moved)

    def test_without_a_recorded_hop_an_earlier_version_row_binds_nothing(self):
        _rows, _breaks, binding = self.carry(model=True)
        self.assertTrue(binding)
        write(self.root / "repo" / "tools" / "sourcing_data" / "frame_carry.json", {"schema_version": 1, "rows": []})
        shipped = self.root / "1.1.0" / "ci_carry" / "cohdl.toml"
        self.assertEqual(Bindings(self.root / "repo").clause(shipped, "FP_CARRY", "Maker", "MPN-1"), "")


class BoardFitTest(unittest.TestCase):
    def test_joining_slots_invalidates_a_proof_and_order_does_not(self):
        body = {"pads": []}
        doc = {"items": [{"kind": "footprint", "name": "L", "fq": "p::L", "footprint": body}]}
        before = frame_carry.geometry_sha(doc, "L")
        body["plated_elbows"] = ["SH1", "SH2"]
        joined = frame_carry.geometry_sha(doc, "L")
        self.assertNotEqual(before, joined)
        body["plated_elbows"].reverse()
        self.assertEqual(joined, frame_carry.geometry_sha(doc, "L"))

    def test_profile_constraint_needs_a_fresh_proof(self):
        body = {"pads": []}
        doc = {"items": [{"kind": "footprint", "name": "L", "fq": "p::L", "footprint": body}]}
        before = frame_carry.geometry_sha(doc, "L")
        body["board_fit"] = [{"kind": "thickness", "dimensions": ["0.8"]}]
        constrained = frame_carry.geometry_sha(doc, "L")
        self.assertNotEqual(before, constrained)
        body["board_fit"][0]["dimensions"] = ["0.6"]
        self.assertNotEqual(constrained, frame_carry.geometry_sha(doc, "L"))


class PolygonPadTest(unittest.TestCase):
    def test_a_land_with_a_polygon_pad_can_never_be_proved(self):
        # `cohdl docs` gives a polygon pad's shape but not its vertices: two different
        # polygons would hash equal, so the proof must refuse rather than carry.
        doc = {"items": [
            {"kind": "footprint", "name": "L", "fq": "p::L",
             "footprint": {"pads": [{"number": "1", "pad": "p::P", "x": "0", "y": "0"}]}},
            {"kind": "pad", "name": "P", "fq": "p::P", "pad": {"shape": "polygon", "layer": "top_copper"}}]}
        with self.assertRaises(frame_carry.Unprovable):
            frame_carry.canonical_geometry(doc, "L")
        rows, added, breaks = frame_carry.extend(
            [], {("p", "L", "1.0.0")}, {"p": "1.1.0"},
            lambda _p, _v, f: frame_carry.geometry_sha(doc, f))
        self.assertEqual((rows, added), ([], 0))
        self.assertIn("cannot be proved", breaks[0])

    def test_polygon_pads_with_vertices_are_proved_by_them(self):
        def doc(vertices):
            return {"items": [
                {"kind": "footprint", "name": "L", "fq": "p::L",
                 "footprint": {"pads": [{"number": "1", "pad": "p::P", "x": "0", "y": "0"}]}},
                {"kind": "pad", "name": "P", "fq": "p::P",
                 "pad": {"shape": "polygon", "size": ["1", "1"], "vertices": vertices}}]}
        a = frame_carry.geometry_sha(doc([["-0.5", "0"], ["0.5", "0"], ["0", "0.5"]]), "L")
        same = frame_carry.geometry_sha(doc([["-0.5", "0"], ["0.5", "0"], ["0", "0.5"]]), "L")
        moved = frame_carry.geometry_sha(doc([["-0.5", "0"], ["0.5", "0"], ["0", "0.51"]]), "L")
        self.assertEqual(a, same)
        self.assertNotEqual(a, moved)


if __name__ == "__main__":
    unittest.main()
