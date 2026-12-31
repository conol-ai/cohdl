import contextlib
import hashlib
import io
import json
import os
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "frame_boards"))
import preview_package as pp

ROOT = Path(__file__).resolve().parents[2]
COHDL = ROOT / "target/debug/cohdl"
KICAD = Path(os.environ.get("KICAD_APP", "/Applications/KiCad/KiCad.app")) / "Contents"
KICAD_CLI = KICAD / "MacOS/kicad-cli"
KICAD_PYTHON = KICAD / "Frameworks/Python.framework/Versions/Current/bin/python3"

MANIFEST = {"rows": [{"pn": "C1"}, {"pn": "C2"}]}
# U3's BOM line is an alt (P-2TR) of its unbound primary P-2.
BOM = 'Comment,Designator,Footprint,LCSC Part #\n"P-1","U1,U2","FP","C1"\n"P-2TR","U3","FP","C2"\n'
NEUTRAL = ("Designator,Mid X,Mid Y,Layer,Rotation\n"
           "U1,0mm,0mm,Top,0\nU2,9mm,0mm,Bottom,180\nU3,0mm,9mm,Top,0\n")
COMP = '(comp (ref "%s") (value "x") (fields (field (name "MPN") "%s") (field (name "MFR") "M")%s))'


def net(*comps):
    return "(export (version \"E\") (components\n%s))\n" % "\n".join(
        COMP % (ref, mpn, ' (field (name "LCSC") "%s")' % lcsc if lcsc else "") for ref, mpn, lcsc in comps)


NET = net(("U1", "P-1", "C1"), ("U2", "P-1", "C1"), ("U3", "P-2", None))


class PreviewPackageTests(unittest.TestCase):
    def test_zips_are_byte_stable(self):
        members = [("b.txt", b"two"), ("a.txt", b"one")]
        first, second = io.BytesIO(), io.BytesIO()
        pp.write_zip(first, members)
        pp.write_zip(second, list(reversed(members)))
        self.assertEqual(first.getvalue(), second.getvalue())
        with zipfile.ZipFile(first) as archive:
            self.assertEqual(archive.namelist(), ["a.txt", "b.txt"])
            self.assertEqual(archive.getinfo("a.txt").date_time, (1980, 1, 1, 0, 0, 0))

    def test_only_the_fabricated_layers_and_the_drill_file_are_uploaded(self):
        with tempfile.TemporaryDirectory() as td:
            fab = Path(td)
            for layer in pp.GERBER_LAYERS + ("F_Courtyard", "User_1", "F_Fab"):
                (fab / ("b-%s.gbr" % layer)).write_text("")
            (fab / "b.drl").write_text("")
            (fab / "b-job.gbrjob").write_text("")
            names = [path.name for path in pp.fabrication_files(fab, "b")]
            self.assertEqual(len(names), 10)
            self.assertEqual(names[-1], "b.drl")
            self.assertFalse(any("Courtyard" in n or "User" in n or "Fab" in n or "job" in n for n in names))
            (fab / "b-B_Paste.gbr").unlink()
            with self.assertRaisesRegex(pp.PackageError, "expected one B_Paste Gerber"):
                pp.fabrication_files(fab, "b")

    def test_outputs_must_list_every_placement_once_with_the_manifests_part_numbers(self):
        summary = pp.audit_outputs(MANIFEST, 3, BOM, NEUTRAL, NEUTRAL, NET)
        self.assertEqual(summary, {"placements": 3, "top": 2, "bottom": 1,
                                   "part_numbers": ["C1", "C2"], "netlist_lcsc_fields": 2})
        u3 = ("U3", "P-2", None)
        for netlist, message in [
            ("", "not a KiCad netlist"),
            (net(), "netlist does not list each placement once"),
            (net(("U1", "P-1", "C1"), u3), "netlist does not list each placement once"),
            (net(("U1", "P-1", "C1"), ("U2", "P-1", "C1"), ("U2", "P-1", "C1"), u3), "each placement once"),
            (net(("U1", "P-1", "C1"), ("U2", "P-1", "C9"), u3), "U2: the netlist's LCSC field is C9, but the supplier BOM selected P-1 C1"),
            (net(("U1", "P-1", "C1"), ("U2", "P-1", None), u3), "U2: the netlist's LCSC field is absent"),
            (net(("U1", "P-1", "C1"), ("U2", "P-1", "C1"), ("U3", "P-2", "C2")),
             "U3: .* selected P-2TR C2 as an alt of the unbound primary P-2"),
        ]:
            with self.subTest(message=message), self.assertRaisesRegex(pp.PackageError, message):
                pp.audit_outputs(MANIFEST, 3, BOM, NEUTRAL, NEUTRAL, netlist)
        cases = [
            ((BOM.replace("U1,U2", "U1"), NEUTRAL, NEUTRAL), "BOM does not list each placement once"),
            ((BOM.replace('"C2"', '"C9"'), NEUTRAL, NEUTRAL), "BOM names C1, C9, the manifest C1, C2"),
            ((BOM, NEUTRAL, NEUTRAL.replace("U3,0mm,9mm,Top,0\n", "")), "same placements once each"),
            ((BOM, NEUTRAL.replace("U3,0mm,9mm,Top,0\n", ""), NEUTRAL), "neutral CPL has 2 placements, the manifest 3"),
        ]
        for (bom, neutral, supplier), message in cases:
            with self.subTest(message=message), self.assertRaisesRegex(pp.PackageError, message):
                pp.audit_outputs(MANIFEST, 3, bom, neutral, supplier, NET)

    def test_a_failed_write_keeps_the_previous_package_and_no_partial_file(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "pkg.zip"
            out.write_bytes(b"previous")
            with mock.patch.object(pp.os, "replace", side_effect=OSError("disk full")):
                with self.assertRaisesRegex(OSError, "disk full"):
                    pp.publish_zip(out, [("a.txt", b"new")])
            self.assertEqual(out.read_bytes(), b"previous")
            self.assertEqual(sorted(p.name for p in Path(td).iterdir()), ["pkg.zip"])
            pp.publish_zip(out, [("a.txt", b"new")])
            with zipfile.ZipFile(out) as archive:
                self.assertEqual(archive.read("a.txt"), b"new")
            self.assertEqual(sorted(p.name for p in Path(td).iterdir()), ["pkg.zip"])

    def test_archived_inputs_select_the_same_library_for_both_stages(self):
        caller = {"COHDL_LIB_TREE": "other", "COHDL_LIB_TREE_DIR": "other:dir", "COHDL_PASSIVE_TREE": "other"}
        with mock.patch.dict(os.environ, caller):
            for pin in pp.HERE.glob("*/lib_pin.json"):
                with self.subTest(board=pin.parent.name):
                    self.assertIn(pin.parent.name, pp.REGENERATE)
                    env, args = pp.board_inputs(pin.parent, {})
                    self.assertEqual(env["COHDL_LIB_TREE"], json.loads(pin.read_text())["lib_tree"])
                    self.assertEqual(args[args.index("--lib-pin") + 1], str(pin))
                    self.assertNotIn("COHDL_PASSIVE_TREE", env)
                    self.assertNotIn("COHDL_LIB_TREE_DIR", env)
            self.assertEqual({k: os.environ[k] for k in caller}, caller)
        for board, name in [("c2-board-3", "packages.json"), ("preview-board-4", "packages.json"),
                            ("w3-pilot-0402", "inputs.json")]:
            _, args = pp.board_inputs(pp.HERE / board, {})
            self.assertEqual(args[args.index("--packages") + 1], str(pp.HERE / board / name))
            self.assertEqual(args[args.index("--lock") + 1], str(pp.HERE / board / "cohdl.lock"))

    def test_live_board_does_not_pick_up_archived_arguments(self):
        with tempfile.TemporaryDirectory() as td:
            checks = {}
            env, args = pp.board_inputs(Path(td), checks)
            self.assertEqual(env, dict(os.environ))
            self.assertEqual((args, checks), ([], {}))

    def test_invalid_or_ambiguous_archive_inputs_stop_before_generation(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            pin = root / "lib_pin.json"
            for text in ('{}', 'not json', '{"lib_tree":"HEAD"}', '{"lib_tree":""}',
                         json.dumps({"schema_version": 2, "lib_tree": "a" * 40})):
                pin.write_text(text)
                with self.subTest(text=text), self.assertRaises(pp.PackageError):
                    pp.board_inputs(root, {})
            pin.unlink()
            (root / "cohdl.lock").touch()
            with self.assertRaises(pp.PackageError):
                pp.board_inputs(root, {})
            for name in ("packages.json", "inputs.json"):
                (root / name).touch()
            with self.assertRaises(pp.PackageError):
                pp.board_inputs(root, {})
            (root / "cohdl.lock").unlink()
            with self.assertRaises(pp.PackageError):
                pp.board_inputs(root, {})
            (root / "packages.json").unlink()
            (root / "inputs.json").write_text('{"packages": {}}')
            with self.assertRaisesRegex(pp.PackageError, "require cohdl.lock"):
                pp.board_inputs(root, {})
            (root / "inputs.json").write_text('{"samples": []}')
            self.assertEqual(pp.board_inputs(root, {})[1], [])

    def test_a_commit_instead_of_a_library_tree_cannot_replace_the_zip(self):
        with tempfile.TemporaryDirectory() as td:
            directory = Path(td)
            (directory / "manifest.json").write_text("{}")
            (directory / "lib_pin.json").write_text(json.dumps({"schema_version": 1, "lib_tree": pp.git("rev-parse", "HEAD")}))
            out = directory / "last.zip"
            out.write_bytes(b"old")
            with self.assertRaisesRegex(pp.PackageError, "expected library tree"):
                pp.build(str(directory), out, "cohdl", "kicad-cli", "python3", True, directory)
            self.assertEqual(out.read_bytes(), b"old")

    def test_a_stale_manifest_writes_no_package(self):
        with tempfile.TemporaryDirectory() as td:
            generator = Path(td) / "gen.py"
            generator.write_text("import sys; open(sys.argv[1], 'w').write('{}')\n")
            out = Path(td) / "pkg.zip"
            with mock.patch.dict(pp.REGENERATE, {"lcsc-batch-1": str(generator)}):
                with self.assertRaisesRegex(pp.PackageError, "is not what .*gen.py writes now"):
                    pp.build("lcsc-batch-1", out, "cohdl", "kicad-cli", "python3", True, Path(td))
            self.assertFalse(out.exists())
            self.assertEqual(list(Path(td).glob("*.partial")), [])

    @unittest.skipUnless(COHDL.exists() or os.environ.get("COHDL_REQUIRE_BINARY"), "needs target/debug/cohdl")
    def test_lcsc_batch_1_replays_through_compilation_without_kicad(self):
        # Exercise the package entry point on CI too. Only the plotting step
        # should fail, after a real manifest regeneration and supplier build.
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            archive = pp.HERE / "lcsc-batch-1"
            out = root / "pkg.zip"
            with mock.patch.dict(os.environ, {"COHDL_HOME": str(root / "empty"),
                                              "COHDL_LIB_TREE": "stale", "COHDL_PASSIVE_TREE": "stale"}):
                with self.assertRaisesRegex(pp.PackageError, "intentionally-missing-kicad-cli"):
                    pp.build(archive.name, out, str(COHDL), str(root / "intentionally-missing-kicad-cli"),
                             "python3", True, root)
            self.assertEqual((root / "manifest.json").read_bytes(), (archive / "manifest.json").read_bytes())
            bom = root / "board/out/lcsc_batch_1-lcsc-bom.csv"
            self.assertTrue(hashlib.sha256(bom.read_bytes()).hexdigest().startswith("dcfe8fae"))
            self.assertFalse(out.exists())

    @unittest.skipUnless(COHDL.exists() and KICAD_CLI.exists() and KICAD_PYTHON.exists(),
                         "needs target/debug/cohdl and KiCad")
    def test_lcsc_batch_1_package(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "pkg.zip"
            log = io.StringIO()
            with mock.patch.dict(os.environ, {"COHDL_HOME": str(Path(td) / "empty"),
                                              "COHDL_LIB_TREE": "stale", "COHDL_PASSIVE_TREE": "stale"}), \
                    contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
                code = pp.main(["lcsc-batch-1", "-o", str(out), "--cohdl", str(COHDL), "--kicad-cli", str(KICAD_CLI),
                                "--kicad-python", str(KICAD_PYTHON), "--allow-dirty"])
                self.assertEqual(os.environ["COHDL_LIB_TREE"], "stale")
            self.assertEqual(code, 0, log.getvalue())
            with zipfile.ZipFile(out) as archive:
                members = {name: archive.read(name) for name in archive.namelist()}
        self.assertEqual(sorted(members), sorted([
            "CHECKLIST.md", "README.txt", "SHA256SUMS", "board.json", "cohdl.lock", "design.lock",
            "lcsc_batch_1-gerbers.zip", "lcsc_batch_1-lcsc-bom.csv", "lcsc_batch_1-lcsc-cpl.csv", "manifest.json",
            "verification.json"]))
        sums = dict(reversed(line.split("  ")) for line in members["SHA256SUMS"].decode().splitlines())
        for name, data in members.items():
            if name != "SHA256SUMS":
                self.assertEqual(sums[name], hashlib.sha256(data).hexdigest(), name)
        pin = json.loads((pp.HERE / "lcsc-batch-1" / "lib_pin.json").read_text())
        self.assertEqual(json.loads(members["verification.json"])["checks"]["lib_tree"], pin["lib_tree"])
        # The supplier files the batch's README records (tools/frame_boards/lcsc-batch-1).
        self.assertTrue(sums["lcsc_batch_1-lcsc-bom.csv"].startswith("dcfe8fae"))
        self.assertTrue(sums["lcsc_batch_1-lcsc-cpl.csv"].startswith("7a363758"))
        self.assertIn("24 placements, 6 part numbers, KiCad positions 24 of 24", log.getvalue())
        # The preview script checks each export's pin 1 marks against these footprints.
        footprints = json.loads(members["board.json"])["fps"]
        self.assertEqual(sorted(fp["ref"] for fp in footprints), sorted("U%d" % i for i in range(1, 25)))
        self.assertEqual(sum(fp["bottom"] for fp in footprints), 12)


if __name__ == "__main__":
    unittest.main()
