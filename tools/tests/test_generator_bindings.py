"""Offline regression tests for generator-side RFC-034 supplier bindings."""

from __future__ import annotations

import difflib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


TOOLS = Path(__file__).resolve().parents[1]
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))

from sourcing.bindings import FRAME_FIELDS, Bindings, _evidence, package_metadata  # noqa: E402
from sourcing.w3_rule import RULE as W3_RULE  # noqa: E402
import gen_esp32  # noqa: E402
import gen_passive  # noqa: E402
import gen_stm32  # noqa: E402


MPN = "RC0201JR-070RL"
from sourcing_test_support import frame_chain_end, pinned_passive_env  # noqa: E402

PASSIVE_VERSION = package_metadata(ROOT / "lib" / "passive" / "cohdl.toml")[1]


def map_row(pn="C00000"):
    return {
        "mfr": "Yageo",
        "mpn": MPN,
        "pn": pn,
        "rule": "exact",
        "category": "basic",
        "snapshot_sha256": "0" * 64,
        "date": "2026-10-30",
    }


def frame_row(version=PASSIVE_VERSION):
    return {
        "id": "chip-0201",
        "package": "passive",
        "package_version": version,
        # The land the generator gives 0201 resistors since passive 1.0.0.
        "footprint": "RESC_0201",
        "supplier": "lcsc",
        "pn": "C00000",
        "mapping": {"dx_mm": 0.1, "dy_mm": -0.2, "rotate_deg": 90},
        "measured": None,
        "exception": "supplier preview uses a different frame",
        "evidence": {
            "method": "preview",
            "date": "2026-10-30",
            "record": "evidence/preview.txt",
        },
        "evidence_ref": None,
    }


class PassiveCopy:
    """Copy passive inputs, never its generated output; the tables start absent."""

    def __init__(self, test):
        self.tempdir = tempfile.TemporaryDirectory()
        test.addCleanup(self.tempdir.cleanup)
        self.root = Path(self.tempdir.name)
        shutil.copytree(
            TOOLS,
            self.root / "tools",
            ignore=shutil.ignore_patterns("tests", "__pycache__", "*.pyc"),
        )
        # Start from no tables, so the real ones' bindings stay out of the baseline.
        for table in ("lcsc_map.json", "jlc_frames.json"):
            (self.root / "tools" / "sourcing_data" / table).unlink()
        package = self.root / "lib" / "passive"
        (package / "src").mkdir(parents=True)
        shutil.copy2(ROOT / "lib" / "passive" / "cohdl.toml", package / "cohdl.toml")
        (self.root / "evidence").mkdir()
        (self.root / "evidence" / "preview.txt").write_text("offline test evidence\n")
        self.output = package / "src" / "resistors_0201.cohdl"
        self.env = dict(os.environ, PYTHONPATH=str(self.root / "tools"))
        self.run()

    def write_tables(self, mappings, frames):
        data = self.root / "tools" / "sourcing_data"
        data.mkdir(exist_ok=True)
        (data / "lcsc_map.json").write_text(
            json.dumps({"schema_version": 1, "supplier": "lcsc", "rows": mappings})
        )
        (data / "jlc_frames.json").write_text(
            json.dumps({"schema_version": 1, "rows": frames})
        )

    def run(self):
        subprocess.run(
            [sys.executable, "-B", str(self.root / "tools" / "gen_passive.py")],
            env=self.env,
            check=True,
            capture_output=True,
            text=True,
        )
        return self.output.read_text()


class GeneratorBindingTests(unittest.TestCase):
    def test_fake_tables_add_exactly_one_clause_with_nonzero_mapping(self):
        copy = PassiveCopy(self)
        before = copy.output.read_text()
        copy.write_tables([map_row()], [frame_row()])
        after = copy.run()
        changes = [
            line
            for line in difflib.ndiff(before.splitlines(), after.splitlines())
            if not line.startswith("  ")
        ]
        self.assertEqual(len([line for line in changes if line.startswith("- ")]), 1)
        self.assertEqual(len([line for line in changes if line.startswith("+ ")]), 2)
        self.assertEqual(after.count('supplier lcsc "C00000"'), 1)
        self.assertIn('supplier lcsc "C00000" at (0.1mm, -0.2mm) rotate 90', after)
        self.assertIn('pub part R_0R_J_0201:', after.split('supplier lcsc')[0].split("#[doc")[-1])
        subprocess.run(
            [sys.executable, "-B", str(copy.root / "tools" / "gen_passive.py"), "--check"],
            env=copy.env,
            check=True,
            capture_output=True,
        )

    def test_alt_only_mapping_inherits_primary_footprint(self):
        copy = PassiveCopy(self)
        mapping = map_row("C54321")
        mapping.update(mfr="Vishay", mpn="CRCW02011R00FKED")
        frame = frame_row()
        frame.update(pn="C54321")
        copy.write_tables([mapping], [frame])
        after = copy.run()
        self.assertEqual(after.count('supplier lcsc "C54321"'), 1)
        self.assertNotIn('supplier lcsc "C00000"', after)
        declaration = after[after.index("pub part R_1R_F_0201:"):]
        declaration = declaration[:declaration.index("\n}\n")]
        self.assertIn(
            'alt { mfr: "Vishay", mpn: "CRCW02011R00FKED",\n'
            '          supplier lcsc "C54321" at (0.1mm, -0.2mm) rotate 90 }',
            declaration,
        )
        self.assertNotIn("supplier lcsc", declaration.split("alt {", 1)[0])

    def test_duplicate_pn_and_stale_frame_version_do_not_generate(self):
        for duplicate, stale in ((True, False), (False, True)):
            with self.subTest(duplicate=duplicate, stale=stale):
                copy = PassiveCopy(self)
                mappings = [map_row(), map_row("C00001")] if duplicate else [map_row()]
                version = "0.0.1" if stale else PASSIVE_VERSION
                copy.write_tables(mappings, [frame_row(version)])
                self.assertNotIn("supplier lcsc", copy.run())

    def test_missing_tables_and_invalid_evidence_are_silent(self):
        copy = PassiveCopy(self)
        self.assertNotIn("supplier lcsc", copy.output.read_text())
        row = frame_row()
        row["evidence"]["record"] = "missing.txt"
        copy.write_tables([map_row()], [row])
        self.assertNotIn("supplier lcsc", copy.run())
        for extra in ({"note": " "}, {"note": 1}, {"by": "someone"}):
            with self.subTest(extra=extra):
                row = frame_row()
                row["evidence"].update(extra)
                copy.write_tables([map_row()], [row])
                self.assertNotIn("supplier lcsc", copy.run())

    def test_an_evidence_note_is_accepted(self):
        copy = PassiveCopy(self)
        row = frame_row()
        row["evidence"]["note"] = "non-polar chip part: orientation known mod 180 only"
        copy.write_tables([map_row()], [row])
        self.assertIn('supplier lcsc "C00000"', copy.run())

    def test_integral_numeric_rotation_is_canonical_and_invalid_angles_are_silent(self):
        for rotate in (90, 90.0):
            with self.subTest(rotate=rotate, valid=True):
                copy = PassiveCopy(self)
                frame = frame_row()
                frame["mapping"]["rotate_deg"] = rotate
                copy.write_tables([map_row()], [frame])
                self.assertIn('supplier lcsc "C00000" at (0.1mm, -0.2mm) rotate 90', copy.run())
        for rotate in (90.5, -1, 360, float("inf"), float("nan"), True):
            with self.subTest(rotate=rotate, valid=False):
                copy = PassiveCopy(self)
                frame = frame_row()
                frame["mapping"]["rotate_deg"] = rotate
                copy.write_tables([map_row()], [frame])
                self.assertNotIn("supplier lcsc", copy.run())

    def test_cross_package_footprint_uses_owner_package_and_version(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for package, version in (("@espressif/esp32", "0.3.1"), ("qfn", "0.2.1")):
                manifest = root / "lib" / package / "cohdl.toml"
                manifest.parent.mkdir(parents=True)
                manifest.write_text(
                    f'[package]\nname = "{package}"\nversion = "{version}"\n'
                )
            bindings = Bindings(root)
            bindings._by_identity[("Espressif", "ESP32-D0WDQ6")] = ["C12345"]
            for package, version, expected in (
                ("qfn", "0.2.1", 'supplier lcsc "C12345"'),
                ("@espressif/esp32", "0.3.1", ""),
                ("qfn", "0.2.0", ""),
            ):
                key = (package, version, "ESPRESSIF_QFN48E_0P4_6", "C12345")
                bindings._frames = {
                    key: {
                        "mapping": {"dx_mm": 0, "dy_mm": 0, "rotate_deg": 0},
                        "exception": None,
                    }
                }
                self.assertEqual(
                    bindings.clause(
                        root / "lib/@espressif/esp32/cohdl.toml",
                        "qfn::ESPRESSIF_QFN48E_0P4_6",
                        "Espressif",
                        "ESP32-D0WDQ6",
                    ),
                    expected,
                )

    def test_nested_scoped_and_hyphenated_owners_resolve_through_package_roots(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for package in ("@espressif/esp32", "load-switch", "usb", "local"):
                manifest = root / "lib" / package / "cohdl.toml"
                manifest.parent.mkdir(parents=True)
                manifest.write_text(f'[package]\nname = "{package}"\nversion = "1.0.0"\n')
            bindings = Bindings(root)
            bindings._by_identity[("M", "N")] = ["C1"]
            zero = {"mapping": {"dx_mm": 0, "dy_mm": 0, "rotate_deg": 0}, "exception": None}
            local = root / "lib/local/cohdl.toml"
            for reference, package in (
                ("espressif_esp32::FP_E", "@espressif/esp32"),
                ("load_switch::FP_L", "load-switch"),
                ("usb::connectors::type_c::FP_C", "usb"),
                ("modules::FP_M", "local"),
                ("FP_B", "local"),
            ):
                with self.subTest(reference=reference):
                    short = reference.rsplit("::", 1)[-1]
                    bindings._frames = {(package, "1.0.0", short, "C1"): zero}
                    self.assertEqual(bindings.clause(local, reference, "M", "N"), 'supplier lcsc "C1"')

    def test_stm32_overlay_allows_new_optional_keys(self):
        data = {
            "schema_version": gen_stm32.PARTS_SCHEMA,
            "documents": [],
            "package_variants": [],
            "parts": [],
            "future_optional": {"anything": True},
        }
        with tempfile.TemporaryDirectory() as directory:
            with mock.patch.object(gen_stm32, "PARTS", Path(directory) / "parts.json"):
                gen_stm32.PARTS.write_text(json.dumps(data))
                with mock.patch.object(gen_stm32, "PARTS_SHA256", gen_stm32.hashlib.sha256(gen_stm32.PARTS.read_bytes()).hexdigest()):
                    loaded = gen_stm32.load_audited_parts(
                        {"models": [], "pinouts": []},
                        {"rows": [], "by_identity": {}},
                    )
        self.assertEqual(loaded, [])

    def test_generated_clause_compiles(self):
        compiler = ROOT / "target" / "debug" / "cohdl"
        if not compiler.is_file():
            if os.environ.get("COHDL_REQUIRE_BINARY") == "1":
                self.fail("target/debug/cohdl is not built")
            self.skipTest("target/debug/cohdl is not built")
        copy = PassiveCopy(self)
        mapping = map_row("C54321")
        mapping.update(mfr="Vishay", mpn="CRCW02011R00FKED")
        frame = frame_row()
        frame.update(pn="C54321")
        copy.write_tables([mapping], [frame])
        generated = copy.run()
        declaration = generated[generated.index("#[doc", generated.index("pub part R_0R_J_0201") - 20):]
        declaration = declaration[:declaration.index("\n}\n") + 3]
        source = """
pub footprint RESC_0201 {}
pub device ChipResistor_0ohm_5pct_R0201 { pins { A: 1 [passive], B: 2 [passive] } }
pub part R_0R_J_0201: ChipResistor_0ohm_5pct_R0201 {
""" + declaration[declaration.index("    primary"):]
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            (project / "src").mkdir()
            (project / "cohdl.toml").write_text('[package]\nname = "binding_test"\nversion = "0.1.0"\n')
            (project / "src" / "main.cohdl").write_text(source)
            result = subprocess.run(
                [str(compiler), "check", str(project), "--no-std"],
                capture_output=True,
                text=True,
            )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_every_generated_entry_with_a_clause_is_in_fmt_canonical_form(self):
        """Every AVL entry each generator can emit, with a binding, is fmt-clean.

        A binding is forced onto every entry, in a short and a long form, so
        the entries wrap at every position `cohdl fmt` can choose.
        """
        compiler = ROOT / "target" / "debug" / "cohdl"
        if not compiler.is_file():
            if os.environ.get("COHDL_REQUIRE_BINARY") == "1":
                self.fail("target/debug/cohdl is not built")
            self.skipTest("target/debug/cohdl is not built")

        class Every:
            def clause(self, manifest, footprint, mfr, mpn):
                if sum(map(ord, mpn)) % 2:
                    return f'supplier lcsc "C{len(mpn)}"'
                return f'supplier lcsc "C{len(mpn) * 7919}" at (0.125mm, -0.25mm) rotate 270'

        bindings = Every()
        outputs = {}
        verified = gen_passive.load_verified()
        for size in gen_passive.R_POWER:
            outputs[f"resistors_{size}"] = gen_passive.emit_resistors(size, verified, bindings)
        available = gen_passive.load_mlcc()
        samsung = gen_passive.load_samsung()
        for size in sorted({key.split("|")[0] for key in available}):
            outputs[f"capacitors_{size}"] = gen_passive.emit_capacitors(
                size, available, gen_passive.VERIFIED_ALTERNATES, samsung, verified, bindings
            )
        selector = gen_esp32.load_snapshot(gen_esp32.SELECTOR_SNAPSHOT, gen_esp32.SELECTOR_SNAPSHOT_SHA256)
        kicad = gen_esp32.load_snapshot(gen_esp32.SYMBOL_SNAPSHOT, gen_esp32.SYMBOL_SNAPSHOT_SHA256)
        selected, _ = gen_esp32.classify(gen_esp32.validate_selector(selector), gen_esp32.symbol_map(kicad))
        outputs["esp32"] = gen_esp32.render_parts(selected, bindings)
        stm32 = gen_stm32.generated_sources(
            gen_stm32.load_snapshot(), gen_stm32.load_kicad_part_catalog(), bindings
        )
        outputs.update((f"stm32_{Path(name).stem}", text) for name, text in stm32.items())
        with tempfile.TemporaryDirectory() as directory:
            for name, text in outputs.items():
                Path(directory, f"{name}.cohdl").write_text(text)
            result = subprocess.run(
                [str(compiler), "fmt", directory, "--check"], capture_output=True, text=True
            )
        self.assertEqual(result.returncode, 0, result.stdout[:4000] + result.stderr)
        joined = "".join(outputs.values())
        self.assertGreater(joined.count("supplier lcsc"), 4000)
        self.assertIn("\n          supplier lcsc", joined)


class CommittedTablesTests(unittest.TestCase):
    """The real tables against the committed, published library sources."""

    DATA = TOOLS / "sourcing_data"

    def test_committed_generated_sources_match_the_real_tables(self):
        # A row added to jlc_frames.json for a published package version binds at
        # once and rewrites that version's sources (the W3 pilot rows did, in 21c4ca5).
        for generator in ("gen_passive.py", "gen_esp32.py", "gen_stm32.py"):
            with self.subTest(generator=generator):
                result = subprocess.run(
                    [sys.executable, "-I", "-B", str(TOOLS / generator), "--check"],
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(result.returncode, 0, result.stderr + result.stdout)

    # Every archive under jlc_previews/*/frames.json, with the row ids it must hold.
    # A new archive has to be listed here, so its rows are checked, not just found.
    ARCHIVED = {
        "2026-11-07-w3-pilot-0402": None,  # 88 w3p- rows, checked by count and prefix
        "2026-11-08-probe": [
            "probe-diom5336x265n-c19077561",
            "probe-diom7959x261n-c19077609",
            "probe-sodfl3818x120n-c19077510",
        ],
        "2026-11-08-reverify": [
            "rv1-sod2613x110n-c7420331",
            "rv1-diom5026x241n-c7420365",
            "rv1-sod1608x70n-c7420320",
        ],
    }

    # Archived rows that a library part has since adopted: archived id -> the id of
    # its copy in jlc_frames.json. The archive keeps the row as it was read.
    ADOPTED = {
        "2026-11-08-probe": {
            "probe-diom5336x265n-c19077561": "w4d-diom5336x265n-c19077561",
            "probe-diom7959x261n-c19077609": "w4d-diom7959x261n-c19077609",
            "probe-sodfl3818x120n-c19077510": "w4d-sodfl3818x120n-c19077510",
        },
        "2026-11-08-reverify": {
            "rv1-sod2613x110n-c7420331": "w4d-sod2613x110n-c7420331",
            "rv1-diom5026x241n-c7420365": "w4d-diom5026x241n-c7420365",
            "rv1-sod1608x70n-c7420320": "w4d-sod1608x70n-c7420320",
        },
    }

    def adopted_rows(self, name, source, clause_tail):
        """Each archived row of `name` with its adopted copy, after checking the binding.

        The part number must be bound exactly once in the library, in `source`, on the
        archived row's land, with `clause_tail` after the part number; and the bound
        table must hold exactly one row for it, re-keyed to the land package's version.
        """
        archive = self.DATA / "jlc_previews" / name
        rows = json.loads((archive / "frames.json").read_text(encoding="utf-8"))["rows"]
        self.assertEqual([row["id"] for row in rows], list(self.ADOPTED[name]))
        frames = json.loads((self.DATA / "jlc_frames.json").read_text(encoding="utf-8"))["rows"]
        sources = sorted((ROOT / "lib").rglob("*.cohdl"))
        self.assertGreater(len(sources), 100)
        pairs = []
        for row in rows:
            self.assertEqual(row["package_version"], "0.1.0", row["id"])
            needle = f'"{row["pn"]}"'
            listed = [
                str(source.relative_to(ROOT))
                for source in sources
                if needle in source.read_text(encoding="utf-8")
            ]
            self.assertEqual(listed, [source], row["id"])
            text = (ROOT / source).read_text(encoding="utf-8")
            clause = f'footprint: {row["package"]}::{row["footprint"]}, supplier lcsc {needle}{clause_tail}'
            self.assertEqual(text.count(needle), 1, row["id"])
            self.assertIn(clause, " ".join(text.split()), row["id"])
            bound = [
                frame for frame in frames
                if (frame["supplier"], frame["pn"]) == ("lcsc", row["pn"])
            ]
            self.assertEqual([frame["id"] for frame in bound], [self.ADOPTED[name][row["id"]]])
            adopted = bound[0]
            # The copy is keyed to the land package version it was adopted at, and frame_carry's
            # proved hops (geometry byte-equal at each end, re-proved in CI) carry it from there
            # to the version that ships; it never moves without that chain.
            land_version = package_metadata(ROOT / "lib" / row["package"] / "cohdl.toml")[1]
            self.assertEqual(frame_chain_end(row["package"], adopted["footprint"], adopted["package_version"]),
                             land_version, row["id"])
            self.assertNotEqual(adopted["package_version"], row["package_version"], row["id"])
            for field in ("package", "footprint", "mapping", "measured", "exception", "evidence_ref"):
                self.assertEqual(adopted[field], row[field], (row["id"], field))
            for field in ("method", "date", "record"):
                self.assertEqual(adopted["evidence"][field], row["evidence"][field], (row["id"], field))
            self.assertEqual(adopted["evidence"]["record"], str((archive / "README.md").relative_to(ROOT)))
            note = adopted["evidence"]["note"]
            self.assertIn(f"archived row {row['id']}", note)
            self.assertNotIn("binds nothing", note)
            pairs.append((row, adopted))
        return pairs

    def test_archived_reverify_diode_rows_are_adopted_by_diode_parts(self):
        # The 2026-11-08 diode rows were archived while no library source listed their
        # part numbers. diode 0.1.2 lists them, so each row is adopted: bound with
        # rotate 180 on the land it was read on, with a copy in jlc_frames.json keyed
        # to the land package's current version. The archive keeps the rows as read.
        pairs = self.adopted_rows("2026-11-08-reverify", "lib/diode/src/hongjiacheng.cohdl", " rotate 180 }")
        self.assertEqual(
            sorted((row["package"], row["footprint"], row["pn"]) for row, _ in pairs),
            [
                ("do214", "DIOM5026X241N", "C7420365"),
                ("sod", "SOD1608X70N", "C7420320"),
                ("sod", "SOD2613X110N", "C7420331"),
            ],
        )
        for row, adopted in pairs:
            self.assertEqual(adopted["mapping"]["rotate_deg"], 180, row["id"])
            self.assertTrue(adopted["exception"], row["id"])
            note = adopted["evidence"]["note"]
            # What the evidence is, and what it is not.
            self.assertIn("polarity read by eye with rotate 180 applied", note, row["id"])
            self.assertIn("not: a measured angle", note, row["id"])
        ss34 = next(adopted for row, adopted in pairs if row["pn"] == "C7420365")
        self.assertIn("SMAJ12A", ss34["evidence"]["note"])

    def test_archived_probe_tvs_rows_are_adopted_by_esd_parts(self):
        # The 2026-11-08 probe's bidirectional TVS rows were archived for the same
        # reason. esd 0.1.3 lists their part numbers, so each is adopted with no
        # rotation and no offset. They were read by the body only, on a board built
        # with zero correction; that is evidence only because the parts are symmetric.
        pairs = self.adopted_rows("2026-11-08-probe", "lib/esd/src/hongjiacheng_tvs.cohdl", " }")
        self.assertEqual(
            sorted((row["package"], row["footprint"], row["pn"]) for row, _ in pairs),
            [
                ("do214", "DIOM5336X265N", "C19077561"),
                ("do214", "DIOM7959X261N", "C19077609"),
                ("sod", "SODFL3818X120N", "C19077510"),
            ],
        )
        zero = {"dx_mm": 0, "dy_mm": 0, "rotate_deg": 0}
        for row, adopted in pairs:
            self.assertEqual(adopted["mapping"], zero, row["id"])
            self.assertEqual(adopted["measured"], zero, row["id"])
            self.assertIsNone(adopted["exception"], row["id"])
            note = adopted["evidence"]["note"]
            self.assertIn("body only", note, row["id"])
            self.assertIn("built with zero correction", note, row["id"])
            self.assertIn("alignment and centring only", note, row["id"])
            self.assertIn("only because the part is symmetric", note, row["id"])
        smc = next(adopted for row, adopted in pairs if row["pn"] == "C19077609")
        # The SMC row keeps its wide-window caveat.
        self.assertIn("Caveat", smc["evidence"]["note"])
        self.assertIn("body-wide.json", smc["evidence"]["note"])
        self.assertIn("0.8 mm wider", smc["evidence"]["note"])

    def test_archived_preview_rows_stay_out_of_the_bound_table(self):
        frames = json.loads((self.DATA / "jlc_frames.json").read_text(encoding="utf-8"))["rows"]
        bound_ids = {row["id"] for row in frames}
        archives = sorted((self.DATA / "jlc_previews").glob("*/frames.json"))
        # Not vacuous: exactly the known archives exist, each with its expected rows.
        self.assertEqual([archive.parent.name for archive in archives], sorted(self.ARCHIVED))
        self.assertLessEqual(set(self.ADOPTED), set(self.ARCHIVED))
        for archive in archives:
            with self.subTest(archive=str(archive.relative_to(ROOT))):
                document = json.loads(archive.read_text(encoding="utf-8"))
                self.assertEqual(set(document), {"schema_version", "status", "note", "rows"})
                self.assertEqual(document["status"], "archived")
                rows = document["rows"]
                ids = [row["id"] for row in rows]
                expected = self.ARCHIVED[archive.parent.name]
                if expected is None:
                    self.assertEqual(len(rows), 88)
                    self.assertTrue(all(row_id.startswith("w3p-") for row_id in ids))
                else:
                    self.assertEqual(ids, expected)
                self.assertEqual(len(set(ids)), len(ids))
                record = str((archive.parent / "README.md").relative_to(ROOT))
                for row in rows:
                    self.assertEqual(set(row), FRAME_FIELDS, row["id"])
                    self.assertEqual(row["evidence"]["record"], record, row["id"])
                # A row leaves the archive in one of two ways. As a W3 group record's
                # sample it keeps its id, and is unchanged apart from the package version
                # it is bound at and one addition to its note: the archive's text quotes the
                # run's method 1 reading, and the bound row appends the method 2 reading its
                # group record judges the sample by. Adopted by a library part (ADOPTED), the
                # archived row itself stays out, and a copy under its own id cites the
                # archive's record.
                kept = bound_ids & set(ids)
                samples = {s["row"]: (s, str(path.relative_to(ROOT)), g["package_version"])
                           for path in (self.DATA / "w3_records").glob("*.json")
                           for g in json.loads(path.read_text(encoding="utf-8"))["groups"] for s in g["samples"]}
                self.assertLessEqual(kept, set(samples))
                by_id = {row["id"]: row for row in frames}
                for row in rows:
                    if row["id"] in kept:
                        bound = by_id[row["id"]]
                        sample, record_path, group_version = samples[row["id"]]
                        note = bound["evidence"]["note"]
                        added = (". [Added by tools/w3_record.py: the angle and offset above are the preview run's own "
                                 "reading, by measure_preview.py method 1, which read the reference text together with "
                                 f"the model. The group record {record_path} judges this sample by method 2, which "
                                 f"reads {sample['angle_deg']:+.1f} deg mod 180 and {sample['raw_offset_mm']:.3f} mm.]")
                        self.assertEqual(note, row["evidence"]["note"] + added, row["id"])
                        self.assertEqual(dict(bound, package_version=row["package_version"],
                                              evidence=dict(bound["evidence"], note=row["evidence"]["note"])),
                                         row, row["id"])
                        # Bound at the version its W3 group record was measured on (passive
                        # 0.2.12 for every record); a later release does not re-bind it.
                        self.assertEqual(bound["package_version"], group_version, row["id"])
                if archive.parent.name == "2026-11-07-w3-pilot-0402":
                    # 44 adopted by the Yageo RC record; six more by the Yageo CC 0402 record (passive 0.2.11).
                    self.assertEqual(len(kept), 50)
                    # Tony's example on #107: the archive says +4.2 deg and 0.114 mm, the record -0.1 and 0.014.
                    note = by_id["w3p-chip0402-c105637"]["evidence"]["note"]
                    self.assertIn("(+4.2 deg mod 180) and is centred on them (0.114 mm)", note)
                    self.assertTrue(note.endswith("by method 2, which reads -0.1 deg mod 180 and 0.014 mm.]"), note)
                adopted = self.ADOPTED.get(archive.parent.name, {})
                self.assertLessEqual(set(adopted), set(ids) - kept)
                # Nothing else in the bound table may cite the archive's record.
                citing = sorted(
                    row["id"] for row in frames
                    if row["evidence"] is not None and row["evidence"]["record"] == record
                    and row["id"] not in kept
                )
                self.assertEqual(citing, sorted(adopted.values()))

    def test_an_adopted_note_names_both_readings_only_when_their_methods_differ(self):
        sys.path.insert(0, str(TOOLS))
        import w3_record
        sample = {"body_method": 2, "angle_deg": -0.1, "raw_offset_mm": 0.014}
        self.assertEqual(w3_record.adopted_note("as archived", 2, sample, "r.json"), "as archived")
        self.assertEqual(w3_record.adopted_note("as archived", 1, dict(sample, body_method=1), "r.json"), "as archived")
        note = w3_record.adopted_note("as archived", 1, sample, "r.json")
        self.assertTrue(note.startswith("as archived. [Added by tools/w3_record.py:"))
        self.assertIn("method 1, which read the reference text together with the model. The group record r.json "
                      "judges this sample by method 2, which reads -0.1 deg mod 180 and 0.014 mm.]", note)
        # The pilot's run read its bodies by method 1 (its measurements name no method).
        pilot = "tools/sourcing_data/jlc_previews/2026-11-07-w3-pilot-0402/README.md"
        self.assertEqual(w3_record.run_method(pilot, "R1"), 1)

    def test_committed_w3_records_are_what_the_tool_builds(self):
        records = sorted((self.DATA / "w3_records").glob("*.json"))
        self.assertTrue(records)  # not vacuous: 0402 Yageo RC
        for path in records:
            g = json.loads(path.read_text(encoding="utf-8"))["groups"][0]
            with self.subTest(record=path.name):
                result = subprocess.run(
                    [sys.executable, "-I", str(TOOLS / "w3_record.py"), str(path.relative_to(ROOT)),
                     "--group", ",".join([g["footprint"], g["type"], g["mfr"], g["series"]]), "--check"],
                    capture_output=True, text=True, cwd=ROOT,
                    # The record was built on passive 0.2.12's chip lands: rebuild it there.
                    env=pinned_passive_env())
                self.assertEqual(result.returncode, 0, result.stderr)


    def test_the_0402_yageo_rc_record_holds_the_combined_rule_at_every_copy(self):
        from sourcing import w3_rule
        record = json.loads((self.DATA / "w3_records/2026-11-10-chip0402-yageo-rc.json").read_text(encoding="utf-8"))
        self.assertEqual(record["rule"], w3_rule.RULE)
        self.assertEqual((record["rule"]["version"], record["rule"]["body_method"]), ("w3-2026-11-12", 2))
        (group,) = record["groups"]
        samples = group["samples"]
        self.assertEqual((len(group["members"]), len(samples), len(group["zero_stock"]), group["not_drawn"],
                          group["judged"], group["not_drawn_share"]), (969, 49, 122, [], 49, 0.0))
        # Every sample's own reading is by method 2 on a view other groups fill ...
        self.assertTrue(all(s["body_method"] == 2 and w3_rule.sample_ok(s) and w3_rule.bias_supported(s)
                            for s in samples))
        self.assertTrue(w3_rule.views_consistent(samples))
        self.assertEqual({(s["bias_view"].split("/")[-2], s["bias_bodies"], s["bias_other_bodies"]) for s in samples},
                         {("2026-11-07-w3-pilot-0402", 89, 45), ("2026-11-05-c2-board-3", 39, 34)})
        # ... and so is every further copy: board 4 placed three of them ten more times each.
        further = {s["pn"]: s["other_copies"] for s in samples if "other_copies" in s}
        self.assertEqual({pn: len(copies) for pn, copies in further.items()},
                         {"C138033": 10, "C185445": 10, "C60491": 10})
        self.assertEqual(sum(s["copies"] for s in samples), 79)
        copies = [c for group_copies in further.values() for c in group_copies]
        self.assertTrue(all("2026-11-11-board-4" in c["bias_view"] and c["body_method"] == 2
                            and w3_rule.sample_ok(c) and w3_rule.bias_supported(c) for c in copies))
        every = samples + copies
        self.assertEqual((max(c["raw_offset_mm"] for c in every), max(c["residual_offset_mm"] for c in every),
                          max(abs(c["angle_deg"]) for c in every)), (0.053, 0.041, 5.5))
        # A method 1 reading of the same sample (0.121 mm raw as first recorded) is not one under this rule.
        self.assertFalse(w3_rule.sample_ok({k: v for k, v in samples[0].items() if k != "body_method"}))


class SampledEvidenceTests(unittest.TestCase):
    """The generator accepts a W3 inferred row only when every check of its group
    record holds: the same counterexamples ``tests/library/supplier.rs`` rejects."""

    FIXTURE = ROOT / "tests" / "fixtures" / "library-ci" / "s-sampled"
    CASES = ("rule", "paused", "scope", "key", "land", "member", "zero-stock", "sample", "few",
             "own-evidence", "reading", "offset", "raw", "arithmetic", "method", "not-drawn", "mapping",
             "two-kinds", "field", "bias-bodies", "bias-share", "bias-view", "bias-own",
             "not-drawn-share")

    def inferred(self, frames: str) -> bool:
        rows = json.loads((self.FIXTURE / frames).read_text(encoding="utf-8"))["rows"]
        by_id = {row["id"]: row for row in rows}
        return _evidence(by_id["inferred"], by_id, self.FIXTURE)

    def test_the_fixture_record_carries_the_rule_both_checkers_hold(self):
        # supplier.rs accepts this record only if its rule equals its own copy,
        # so the Rust and Python rules cannot drift apart unnoticed.
        record = json.loads((self.FIXTURE / "w3_record.json").read_text(encoding="utf-8"))
        self.assertEqual(record["rule"], W3_RULE)

    def test_a_valid_inferred_row_is_accepted(self):
        self.assertTrue(self.inferred("jlc_frames.json"))

    def test_every_counterexample_is_rejected(self):
        for case in self.CASES:
            with self.subTest(case=case):
                self.assertFalse(self.inferred(f"jlc_frames.{case}.json"))

    def test_the_rust_audit_names_the_same_counterexamples(self):
        source = (ROOT / "tests" / "library" / "supplier.rs").read_text(encoding="utf-8")
        files = {path.name for path in self.FIXTURE.glob("jlc_frames.*.json")}
        self.assertEqual(files, {f"jlc_frames.{case}.json" for case in self.CASES})
        cases = source.split("fn every_w3_sampled_rule_has_an_independent_counterexample")[1]
        cases = cases.split("];")[0]
        self.assertEqual(re.findall(r'\(\s*"([a-z-]+)",', cases), list(self.CASES))

    def test_a_sample_row_cannot_be_inferred_itself(self):
        rows = json.loads((self.FIXTURE / "jlc_frames.json").read_text(encoding="utf-8"))["rows"]
        by_id = {row["id"]: row for row in rows}
        self.assertTrue(_evidence(by_id["s1"], by_id, self.FIXTURE))
        row = dict(by_id["s1"], evidence=None, sampled=by_id["inferred"]["sampled"])
        self.assertFalse(_evidence(row, dict(by_id, s1=row), self.FIXTURE))


if __name__ == "__main__":
    unittest.main()
