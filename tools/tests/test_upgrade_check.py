"""Offline regression tests for the physical upgrade review prototype."""

import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest

TOOLS = Path(__file__).resolve().parents[1]
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
import upgrade_diff as diff  # noqa: E402

COHDL = ROOT / "target/debug/cohdl"


class ProjectionTests(unittest.TestCase):
    def setUp(self):
        self.pad = {"shape": "rect", "size": ["0.4", "0.2"], "layer": "top_copper", "plating": "smd"}
        self.place = {"number": "A1", "x": "0", "y": "0", "pad": "demo::P"}

    def project(self, pads=None, places=None, **fields):
        body = {"placeholder": False, "pads": places or [self.place], **fields}
        facts = diff.footprint(body, pads or {"demo::P": self.pad})
        return {("footprint", "demo::F"): facts}

    def areas(self, before, after):
        result, = diff.compare(before, after)
        return result["areas"]

    def test_route_identity_is_a_drilling_change(self):
        before, after = self.project(), self.project(plated_elbows=["1"])
        self.assertEqual(self.areas(before, after), ["drill"])
        self.assertEqual(diff.compare(before, after)[0]["level"], "review")

    def test_profile_constraint_requires_review_even_if_pads_match(self):
        before = self.project()
        after = self.project(board_fit=[{"kind": "thickness", "dimensions": ["0.8"]}])
        self.assertEqual(self.areas(before, after), ["board_fit"])
        self.assertEqual(diff.compare(before, after)[0]["level"], "review")

    def test_rename_reorder_and_explicit_zero_angle_are_inert(self):
        other = dict(self.place, x="1")
        old = self.project(places=[other, self.place])
        new = self.project({"demo::Q": self.pad}, [dict(p, pad="demo::Q", rotate=0) for p in [self.place, other]])
        self.assertEqual(diff.compare(old, new), [])

    def test_one_number_can_have_several_pads_including_duplicates(self):
        other = dict(self.place, x="1")
        changes, = diff.compare(self.project(places=[self.place, other, other]),
                                self.project(places=[self.place, other]))
        self.assertEqual(changes["areas"], ["copper", "mask", "paste"])
        self.assertEqual(len(changes["changes"][0]["before"]), 3)

    def test_exact_swapped_centres_without_moving_the_stencil(self):
        before = self.project(places=[self.place, dict(self.place, x="1", number="A2")])
        after = self.project(places=[dict(self.place, number="A2"), dict(self.place, x="1")])
        row, = diff.compare(before, after)
        self.assertEqual(row["areas"], ["copper"])
        self.assertEqual([(p["before"], p["after"]) for p in row["renumbered_centres"]],
                         [("A1", "A2"), ("A2", "A1")])
        # Two terminal numbers at one point cannot be paired safely.
        ambiguous = self.project(places=[self.place, dict(self.place, number="A2")])
        result, = diff.compare(ambiguous, self.project(places=[dict(self.place, number="A3")]))
        self.assertEqual(result["renumbered_centres"], [])

    def test_default_and_independent_stencils(self):
        def projected(**fields):
            return self.project({"demo::P": dict(self.pad, **fields)})
        self.assertEqual(self.areas(projected(), projected(mask_expansion="0.05")), ["mask"])
        self.assertEqual(self.areas(projected(), projected(paste="none")), ["paste"])
        for paste in ("none", {"circle": "0.1"}):
            self.assertEqual(self.areas(projected(paste=paste), projected(paste=paste, size=["0.45", "0.2"])),
                             ["copper", "mask"])

    def test_swapping_independent_apertures_between_same_number_pads(self):
        pads = {"demo::P": self.pad, "demo::Q": dict(self.pad, paste="none")}
        old = self.project(pads, [self.place, dict(self.place, pad="demo::Q", x="1")])
        new = self.project(pads, [dict(self.place, pad="demo::Q"), dict(self.place, x="1")])
        self.assertEqual(self.areas(old, new), ["paste"])

    def test_slot_and_mount_hole_have_distinct_namespaces(self):
        pth = dict(self.pad, plating="plated_through_hole", drill={"round": "0.1"})
        hole = {"number": "A1", "diameter": "1", "x": "2", "y": "3", "plating": "non_plated"}
        before = self.project({"demo::P": pth}, mount_holes=[hole])
        after = self.project({"demo::P": dict(pth, drill={"slot": ["0.1", "0.2"]})},
                             mount_holes=[dict(hole, diameter="0.8")])
        self.assertEqual(self.areas(before, after), ["drill", "mask", "mount_hole"])

    def test_polygon_and_missing_data(self):
        with self.assertRaisesRegex(ValueError, "unresolved pad"):
            self.project({"other": self.pad})
        with self.assertRaisesRegex(ValueError, "vertices"):
            self.project({"demo::P": dict(self.pad, shape="polygon")})
        shape = dict(self.pad, shape="polygon", vertices=[["0", "0"], ["1", "1"], ["1", "0"]])
        new = copy.deepcopy(shape)
        new["vertices"][1][1] = "0.99"
        self.assertIn("copper", self.areas(self.project({"demo::P": shape}), self.project({"demo::P": new})))

    def test_placement_constraints_are_separate_from_copper(self):
        region = {"shape": "rect", "at": ["0", "0"], "size": ["1", "2"]}
        zone = {"region": region, "layers": "all_copper", "prohibits": ["pads", "tracks"]}
        before = self.project(courtyard=region)
        after = self.project(courtyard=dict(region, at=["0", "0.1"]), keepouts=[zone], window=region)
        self.assertEqual(self.areas(before, after), ["courtyard", "keepout", "window"])

    def test_variants_and_multi_pad_pins(self):
        pin = {"name": "GND", "role": "power_in", "numbers": ["1", "2"], "obligation": "required"}
        def device(numbers):
            return diff.pins({"pins": [{"variant": "X", "pins": [pin]},
                                       {"variant": "Y", "pins": [dict(pin, numbers=numbers)]}]})
        self.assertEqual(device(["1", "2"]), device(["2", "1"]))
        self.assertNotEqual(device(["1", "2"]), device(["1", "3"]))

    def test_repointed_part_is_detected_even_with_identical_land_definitions(self):
        p = {"device": "a::D", "primary": {"footprint": "b::F"}}
        self.assertNotEqual(diff.binding(p), diff.binding(dict(p, primary={"footprint": "c::F"})))
        self.assertNotEqual(diff.binding(p), diff.binding(dict(p, alts=[{"fields": [], "footprint": "c::F"}])))
        self.assertEqual(diff.binding(p), diff.binding(dict(p, alts=[{"fields": []}])))


LAND = """pub pad P {
    shape: rect
    size: (0.4mm, 0.6mm)
    layer: top_copper
    plating: smd
}
pub footprint F {
    pad 1: P at (-0.5mm, 0mm)
    pad 2: P at (0.5mm, 0mm)
    courtyard { shape: rect, at: (0mm, 0mm), size: (2mm, 1mm) }
}
"""
CHIP = """pub device Sensor {
    pins {
        required A: 1 [passive]
        required B: 2 [passive]
    }
}
impl IC for Sensor {}
pub part SENSOR: Sensor {
    primary { mfr: "Demo", mpn: "01", footprint: lands::active::pads::F }
}
"""
DESIGN = """design Review {
    inst first: acme_chip::SENSOR
    inst second: acme_chip::SENSOR
    net first_net: first.A, second.A
    net second_net: first.B, second.B
}
"""


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def fixture(root, version):
    std = ROOT / "lib/std"
    shutil.copytree(std, root / "lib/std")
    std_version = tomllib.loads((std / "cohdl.toml").read_text(encoding="utf-8"))["package"]["version"]
    for path, name, source, deps in [
        ("lib/lands", "lands", None, ""),
        ("lib/@acme/chip", "@acme/chip", CHIP, f'lands = "{version}"'),
        ("board", "sensor-board", DESIGN, f'"@acme/chip" = "{version}"'),
    ]:
        write(root / path / "cohdl.toml", f'[package]\nname = "{name}"\nversion = "{version}"\n'
              f'\n[dependencies]\nstd = "{std_version}"\n{deps}\n')
        if source:
            write(root / path / "src/main.cohdl", source)
    for module in ("active", "unused"):
        write(root / f"lib/lands/src/{module}/pads.cohdl", LAND if module == "active" else LAND.replace(" P ", " Q "))
    write(root / "board/out/do-not-use.net", "stale output")


class CompilerTests(unittest.TestCase):
    def setUp(self):
        if not COHDL.exists() and os.environ.get("COHDL_REQUIRE_BINARY") != "1":
            self.skipTest("requires cargo build")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.old, self.new = (Path(tmp.name) / key for key in ("old", "new"))
        fixture(self.old, "0.1.0")
        fixture(self.new, "0.2.0")

    def check(self, *flags, status=0):
        def files():
            return {p: hashlib.sha256(p.read_bytes()).digest() for tree in (self.old, self.new)
                    for p in tree.rglob("*") if p.is_file()}
        original = files()
        cmd = [sys.executable, "-IB", str(TOOLS / "upgrade_check.py"), str(self.old), str(self.new), *flags]
        env = dict(os.environ, COHDL_STD=str(self.new / "bogus"), COHDL_HOME=str(self.old / "bogus"))
        run = subprocess.run(cmd, capture_output=True, text=True, env=env)
        self.assertEqual(files(), original)
        self.assertEqual(run.returncode, status, run.stderr)
        if status in (1, 2):
            self.assertEqual(run.stdout, "")
            self.assertNotIn("Traceback", run.stderr)
            return run.stderr
        return json.loads(run.stdout) if "--json" in flags else run.stdout

    def test_project_review_runs_without_supplier_tools(self):
        tools = self.old.parent / "tools"
        tools.mkdir()
        for name in ("upgrade_check.py", "upgrade_diff.py", "kicad_sexpr.py"):
            shutil.copy2(TOOLS / name, tools)
        result = subprocess.run([sys.executable, "-IB", str(tools / "upgrade_check.py"),
                                 str(self.old), str(self.new), "--project", "board",
                                 "--cohdl", str(COHDL), "--json"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["review"], 0)

    def test_transitive_land_and_real_designators(self):
        write(self.new / "lib/lands/src/active/pads.cohdl", LAND.replace("-0.5mm", "-0.51mm"))
        data = self.check("--package", "@acme/chip", "--json", "--fail-on-review", status=3)
        self.assertEqual(data["review"], 1)
        project = self.check("--project", "board", "--json")
        row, = project["findings"]
        self.assertEqual(row["name"], "lands::active::pads::F")
        self.assertEqual(row["refs_before"], ["U1", "U2"])
        self.assertEqual(row["refs_after"], row["refs_before"])
        self.assertEqual(project, self.check("--project", "board", "--json"))

    def test_matching_short_name_and_documentation_change_do_not_flag_board(self):
        write(self.new / "lib/lands/src/unused/pads.cohdl", LAND.replace(" P ", " Q ").replace("0.6mm", "0.7mm"))
        write(self.new / "lib/lands/src/active/pads.cohdl", "// documentation only\n" + LAND)
        self.assertEqual(self.check("--json")["review"], 1)
        self.assertEqual(self.check("--project", "board", "--json", "--fail-on-review")["review"], 0)

    def test_swapping_pin_numbers_only(self):
        swapped = CHIP.replace("A: 1", "A: 2").replace("B: 2", "B: 1")
        write(self.new / "lib/@acme/chip/src/main.cohdl", swapped)
        self.assertIn("pins", self.check())
        rows = self.check("--project", "board", "--json")["findings"]
        self.assertEqual([r["areas"] for r in rows], [["nets"], ["nets"]])

    def test_static_netlist_with_new_signal_at_the_same_physical_position(self):
        swapped = LAND.replace("pad 1:", "pad X:").replace("pad 2:", "pad 1:").replace("pad X:", "pad 2:")
        write(self.new / "lib/lands/src/active/pads.cohdl", swapped)
        row, = self.check("--project", "board", "--json")["findings"]
        self.assertEqual(row["areas"], ["copper"])
        left, right = row["renumbered_centres"]
        self.assertEqual(left["before"], "1")
        self.assertEqual(right["after"], "1")
        for ref in ("U1", "U2"):
            self.assertEqual(left["nets_by_ref"][ref], {"before": "first_net", "after": "second_net"})
        self.assertIn("U1 net first_net -> second_net", self.check("--project", "board"))

    def test_unscanned_nested_version_cannot_yield_a_clean_comparison(self):
        src = self.new / "lib/lands/cohdl.toml"
        write(src.parent / "0.2.0/cohdl.toml", src.read_text(encoding="utf-8"))
        self.assertIn("one library package", self.check("--json", status=1))

    def test_project_can_share_the_executable_name(self):
        for root in (self.old, self.new):
            (root / "board").rename(root / "cohdl")
        self.assertEqual(self.check("--project", "cohdl", "--json")["review"], 0)

    def test_link_in_project_path_is_rejected_before_copying(self):
        for root in (self.old, self.new):
            (root / "alias").symlink_to(root, target_is_directory=True)
        self.assertIn("links", self.check("--project", "alias/board", "--json", status=1))

    def test_no_report_on_stale_lock_or_failed_resolution(self):
        write(self.new / "board/cohdl.lock", "[[package]]\n")
        self.assertIn("lock", self.check("--project", "board", "--json", status=1))
        self.assertIn("unknown package", self.check("--package", "typo", "--json", status=1))
        self.check("--project", "../board", status=2)

    def test_invalidated_content_hash_cannot_yield_a_clean_comparison(self):
        write(self.new / "board/cohdl.lock",
              '[[package]]\nname = "lands"\nversion = "0.2.0"\nhash = "sha256:' + "0"*64 + '"\n')
        self.assertIn("E1103", self.check("--project", "board", "--json", status=1))

    def test_moved_footprint_reference_and_removed_land(self):
        write(self.new / "lib/@acme/chip/src/main.cohdl", CHIP.replace("active::", "unused::"))
        (self.new / "lib/lands/src/active/pads.cohdl").unlink()
        data = self.check("--json")
        self.assertEqual({c["kind"]: c["areas"] for c in data["findings"]},
                         {"part": ["binding"], "footprint": ["removed"]})
        project = self.check("--project", "board", "--json", "--fail-on-review", status=3)
        self.assertEqual(len([f for f in project["findings"] if f["kind"] == "instance"]), 2)
