"""A generated evidence record says of its PDFs what is true of the package (tools/datasheet_record.py)."""

import contextlib
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

TOOLS = Path(__file__).resolve().parents[1]
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))

import datasheet_record as record  # noqa: E402
import datasheet_ship  # noqa: E402
from requires import requires_tools  # noqa: E402

PACKAGE = {"npn": "transistor", "pnp": "transistor", "nmos": "mosfet", "pmos": "mosfet"}


def sheets() -> dict[str, list[dict]]:
    """Every sheet the generators' data records, by package."""
    out = {"diode": [], "transistor": [], "mosfet": [], "esd": []}
    for name, package in (("sot23_bjt_mos", None), ("sot23_diodes", "diode"), ("sot23_tvs", "esd")):
        for row in json.loads((TOOLS / "discrete_data" / f"{name}.json").read_text())["parts"]:
            out[package or PACKAGE[row["kind"]]].append(row["datasheet"])
    for name in ("hongjiacheng_zener", "hongjiacheng_zener_sod323"):
        out["diode"] += json.loads((TOOLS / "diode_data" / f"{name}.json").read_text())["series"]
    return out


class RecordTests(unittest.TestCase):
    def sheet(self, d, name, content=b"%PDF-x"):
        if name:
            (Path(d) / name).write_bytes(content)
        return {"sha256": hashlib.sha256(content).hexdigest(), "bytes": len(content), **({"file": name} if name else {})}

    def test_the_sentence_follows_the_files(self):
        self.assertEqual(record.sentence([{"sha256": "a"}]), record.NOT_COMMITTED)
        self.assertEqual(record.sentence([{"file": "a.pdf"}, {"file": "b.pdf"}]), record.COMMITTED)
        self.assertEqual(record.sentence([{"file": "a.pdf"}, {}]), record.SOME)
        self.assertNotIn("not committed", record.COMMITTED)
        self.assertEqual(record.attach({"file": "a.pdf"}), ['#[doc("docs/a.pdf")]'])
        self.assertEqual(record.attach({}), [])

    def test_a_named_file_must_be_the_recorded_document(self):
        with tempfile.TemporaryDirectory() as d:
            docs = Path(d)
            good = self.sheet(d, "a.pdf")
            record.verify("t", docs, [good, good, self.sheet(d, None, b"%PDF-unshipped")])
            for bad in ([{**good, "file": "missing.pdf"}],                      # not there
                        [{**good, "bytes": good["bytes"] + 1}],                 # another size
                        [{**good, "sha256": "0" * 64}],                         # another content
                        [good, {**self.sheet(d, "b.pdf"), "sha256": good["sha256"]}],   # two names, one document
                        [good, {**self.sheet(d, None, b"%PDF-other"), "file": "a.pdf"}],  # one name, two documents
                        [{**good, "file": "../a.pdf"}], [{**good, "file": "A.PDF"}]):
                with self.assertRaises(SystemExit, msg=bad):
                    record.verify("t", docs, bad)

    def test_the_files_section_has_one_row_per_document(self):
        a = {"file": "a.pdf", "pages": 3, "pdf_created": "2025-01-02T10:00:00+08", "revision": "Rev:2.0", "released": None,
             "revision_page": 1, "text_marks": ["Rev:1.0", "Rev:2.0"], "bytes": 5, "sha256": "s1"}
        b = {"file": "b.pdf", "pages": 9, "pdf_created": "2022-06-29T16:54:56+02", "revision": "X v.6", "released": "20220701",
             "revision_page": 7, "text_marks": [], "bytes": 6, "sha256": "s2"}
        lines = record.files_section([("X1", a), ("X2", a), ("Y", b), ("Z", {"sha256": "s3"})])
        self.assertEqual(lines[-2], "| `a.pdf` | X1, X2 | 3 | 2025-01-02T10:00:00+08 | Rev:2.0 | not printed | "
                                    "Rev:1.0, Rev:2.0 | 5 | `s1` |")
        self.assertEqual(lines[-1], "| `b.pdf` | Y | 9 | 2022-06-29T16:54:56+02 | X v.6 (p. 7) | 20220701 | none found | 6 | `s2` |")

    def missing_fields(self, answer: str, stderr: str = "", only_fake: bool = False) -> str:
        """The SystemExit message pdf_facts gives when a fabricated pdfinfo prints `answer` (not a real PDF).

        `stderr` is what the fake reports on stderr; `only_fake` leaves nothing but the fake on PATH."""
        with tempfile.TemporaryDirectory() as d:
            fake = Path(d) / "pdfinfo"
            fake.write_text("#!/bin/sh\n"
                            "if [ \"$1\" = -v ]; then echo 'pdfinfo version 99.1.0' >&2; exit 0; fi\n"
                            f"printf '%s' '{stderr}' >&2\n"
                            f"printf '%s' '{answer}'\n")
            fake.chmod(0o755)
            path = os.environ["PATH"]
            os.environ["PATH"] = d if only_fake else f"{d}{os.pathsep}{path}"
            try:
                with self.assertRaises(SystemExit) as stop:
                    record.pdf_facts(Path("lib/x/docs/sheet.pdf"))
            finally:
                os.environ["PATH"] = path
        message = str(stop.exception.code)
        self.assertNotIn("NoneType", message)
        return message

    def test_a_damaged_xref_without_qpdf_names_both(self):
        # What poppler 26.01 prints for vishay-si2301cds-t1-ge3.pdf, with no qpdf to repair a copy.
        self.assertEqual(
            self.missing_fields("Pages:          9\n",
                                stderr="Internal Error: xref num 107 not found but needed, try to reconstruct\n",
                                only_fake=True),
            "lib/x/docs/sheet.pdf: `pdfinfo -isodates` (pdfinfo version 99.1.0) printed no CreationDate: its xref "
            "is damaged (Internal Error: xref num 107 not found but needed, try to reconstruct), and qpdf, which "
            "repairs a copy to read them from, is not installed")

    @requires_tools("pdfinfo", "qpdf", why="the shipped SI2301CDS sheet's xref is damaged at its source")
    def test_a_damaged_xref_is_read_through_a_repaired_copy_and_says_so(self):
        # The committed file is LCSC's, byte for byte, xref damage included; its bytes hold
        # /CreationDate(D:20180619234507-04'00'). The record's date must come back, the file
        # must be unchanged, and one line must say the facts came through a repair.
        pdf = ROOT / "lib" / "mosfet" / "docs" / "vishay-si2301cds-t1-ge3.pdf"
        before = hashlib.sha256(pdf.read_bytes()).hexdigest()
        said = io.StringIO()
        # Poppler 26.06 recovers the date itself. Reproduce 26.01's first
        # response only. Keep the parser, qpdf and the repaired read real.
        # ShippedTests reads the unmodified original with the installed tools.
        run = subprocess.run

        def old_pdfinfo(cmd, **kwargs):
            if cmd == ["pdfinfo", "-isodates", str(pdf)]:
                return subprocess.CompletedProcess(cmd, 0, "Pages: 9\n", "Internal Error: xref num 107 not found\n")
            return run(cmd, **kwargs)

        with mock.patch.object(subprocess, "run", side_effect=old_pdfinfo), contextlib.redirect_stderr(said):
            facts = record.pdf_facts(pdf)
        self.assertEqual(facts, ("2018-06-19T23:45:07-04", 9))
        self.assertEqual(hashlib.sha256(pdf.read_bytes()).hexdigest(), before)
        self.assertEqual(before, "54dbab870c4de746422a9ddefdd19d3d78acde5ace00d0f7239d665f3bb83387")
        self.assertRegex(said.getvalue(),
                         rf"^{re.escape(str(pdf))}: xref damaged \(.*xref.*\); CreationDate and Pages read from a "
                         r"temporary copy repaired by qpdf version \S+\n$")

    def test_recovered_fields_with_an_xref_warning_do_not_trigger_a_repair(self):
        cmd = ["pdfinfo", "-isodates", "sheet.pdf"]
        recovered = subprocess.CompletedProcess(cmd, 0, "CreationDate: 2018-06-19T23:45:07-04\nPages: 9\n",
                                                "Internal Error: xref num 107 not found but needed, try to reconstruct\n")
        said = io.StringIO()
        with mock.patch.object(subprocess, "run", return_value=recovered) as run, contextlib.redirect_stderr(said):
            self.assertEqual(record.pdf_facts(Path("sheet.pdf")), ("2018-06-19T23:45:07-04", 9))
        run.assert_called_once_with(cmd, capture_output=True, text=True, check=True)
        self.assertEqual(said.getvalue(), "")

    def test_a_field_pdfinfo_does_not_print_is_named_with_the_file_and_the_tools_version(self):
        # What poppler 26.01 prints for a PDF whose document information dictionary it cannot recover.
        self.assertEqual(self.missing_fields("Pages:          9\nEncrypted:      no\n"),
                         "lib/x/docs/sheet.pdf: `pdfinfo -isodates` (pdfinfo version 99.1.0) printed no "
                         "CreationDate for this file")

    def test_every_missing_field_is_named(self):
        self.assertEqual(self.missing_fields("CreationDate:   2018-06-19T23:45:07-04\n"),
                         "lib/x/docs/sheet.pdf: `pdfinfo -isodates` (pdfinfo version 99.1.0) printed no "
                         "Pages for this file")
        self.assertIn("printed no CreationDate and no Pages for this file", self.missing_fields(""))

    def test_a_complete_answer_is_read_unchanged(self):
        with tempfile.TemporaryDirectory() as d:
            fake = Path(d) / "pdfinfo"
            fake.write_text("#!/bin/sh\nprintf 'CreationDate:   2018-06-19T23:45:07-04\\nPages:          9\\n'\n")
            fake.chmod(0o755)
            path = os.environ["PATH"]
            os.environ["PATH"] = f"{d}{os.pathsep}{path}"
            try:
                self.assertEqual(record.pdf_facts(Path("sheet.pdf")), ("2018-06-19T23:45:07-04", 9))
            finally:
                os.environ["PATH"] = path

    def test_a_mark_search_finds_the_forms_the_sheets_print(self):
        pages = ["Reverse Voltage 70 V\nwww.x.com 1 Rev. - 2.1", "05094.R8 10/12 Page 2\nS10-2430-Rev. C, 25-Oct-10\nRev:2.0 Co 2 of 4",
                 "D,Oct,2014\nBAT54C v.6 20220701\n1 July 2022 Revision: 08-Feb-17\nRev:2.0"]
        self.assertEqual(record.text_marks(pages), ["Rev. - 2.1", "05094.R8 10/12", "Rev. C", "25-Oct-10", "Rev:2.0", "D,Oct,2014",
                                                    "v.6", "1 July 2022", "Revision: 08-Feb-17"])
        self.assertEqual(record.files_section([("Z", {"sha256": "s3"})]), [])


class ShippedTests(unittest.TestCase):
    """The four packages whose generated parts ship their sheets (diode 0.1.7, transistor 0.2.4, mosfet 0.1.2, esd 0.1.6)."""

    COUNT = {"diode": 27, "transistor": 40, "mosfet": 29, "esd": 13}

    def test_every_recorded_sheet_is_in_its_package(self):
        for package, entries in sheets().items():
            docs = ROOT / "lib" / package / "docs"
            record.verify("test", docs, entries)
            names = {d["file"] for d in entries}
            self.assertEqual(len(names), self.COUNT[package], package)
            self.assertEqual(len({d["sha256"] for d in entries}), self.COUNT[package], package)
            readme = (docs / "README.md").read_text()
            for d in entries:
                # LIBRARY.md section 2: the README names each file with its checksum.
                self.assertIn(f"| `{d['file']}` |", readme, package)
                self.assertIn(d["sha256"], readme, package)

    def test_no_pdf_is_unlisted_and_no_content_is_kept_twice(self):
        for package in self.COUNT:
            docs = ROOT / "lib" / package / "docs"
            readme = (docs / "README.md").read_text()
            pdfs = sorted(docs.glob("*.pdf"))
            self.assertEqual([p.name for p in pdfs if f"`{p.name}`" not in readme], [], package)
            hashes = [hashlib.sha256(p.read_bytes()).hexdigest() for p in pdfs]
            self.assertEqual(len(hashes), len(set(hashes)), package)

    def test_the_records_and_sources_say_the_pdfs_ship(self):
        for package, entries in sheets().items():
            docs = ROOT / "lib" / package / "docs"
            for name in ("sot23.evidence.md",) + (("hongjiacheng-zener.evidence.md",
                                                   "hongjiacheng-zener-sod323-sod523.evidence.md") if package == "diode" else ()):
                text = (docs / name).read_text()
                self.assertNotIn("not committed", text, name)
                self.assertNotIn("not redistributed", text.replace("\n ", ""), name)
            sources = "".join(p.read_text() for p in (ROOT / "lib" / package / "src").glob("*.cohdl"))
            for d in entries:
                self.assertIn(f'#[doc("docs/{d["file"]}")]', sources, package)

    def test_rule_b_has_nothing_left_to_decide(self):
        for package, entries in sheets().items():
            docs = ROOT / "lib" / package / "docs"
            result = datasheet_ship.judge(ROOT / "lib" / package, sorted({docs / d["file"] for d in entries}))
            self.assertEqual((result["verdicts"], len(result["held"])), ({}, self.COUNT[package]), package)
            self.assertLessEqual(result["base"], datasheet_ship.MAX_PACKAGE, package)
            self.assertTrue(all(d["bytes"] <= datasheet_ship.MAX_PDF for d in entries), package)

    # The byte sum of each package's files before its PDFs were added (tools/skill-ship-datasheets at 803d7bcc).
    BEFORE = {"diode": 1_046_612, "transistor": 472_136, "mosfet": 557_341, "esd": 623_623}

    def test_rule_b_ships_every_pdf_as_a_new_candidate(self):
        # With the PDFs already in docs/ `judge` has nothing to decide. Judge them as they were judged
        # when added: against the package without them.
        for package, entries in sheets().items():
            docs = ROOT / "lib" / package / "docs"
            pdfs = sorted({docs / d["file"] for d in entries})
            with tempfile.TemporaryDirectory() as d:
                bare = Path(d) / package
                shutil.copytree(ROOT / "lib" / package, bare, ignore=lambda _, names: [n for n in names if (docs / n) in pdfs])
                self.assertEqual([p.name for p in (bare / "docs").glob("*.pdf") if (docs / p.name) in pdfs], [], package)
                result = datasheet_ship.judge(bare, pdfs)
            self.assertEqual(result["held"], set(), package)
            self.assertEqual(sorted(result["verdicts"].values()), [0] * self.COUNT[package], package)
            self.assertEqual(result["added"], sum(p.stat().st_size for p in pdfs), package)
            # The package without its PDFs is not the package as it was (README rows and `#[doc]` lines were
            # added; later versions may add or remove more). Also hold the batch to the package as it was.
            before = self.BEFORE[package]
            self.assertLessEqual(before + result["added"],
                                 min(datasheet_ship.MAX_PACKAGE, datasheet_ship.MAX_GROWTH * before), package)

    def test_a_candidate_set_over_the_limit_is_refused_until_it_is_in_the_package(self):
        # The difference the test above exists for: the same PDF, outside a small package and inside it.
        pdf = ROOT / "lib" / "esd" / "docs" / "protek-psm712-lf-t7.pdf"
        with tempfile.TemporaryDirectory() as d:
            package = Path(d)
            (package / "cohdl.toml").write_text("x" * 1000)
            self.assertEqual(list(datasheet_ship.judge(package, [pdf])["verdicts"].values()), [4])
            (package / "docs").mkdir()
            shutil.copyfile(pdf, package / "docs" / pdf.name)
            self.assertEqual(datasheet_ship.judge(package, [pdf])["verdicts"], {})

    @requires_tools("pdfinfo", "pdftotext", "qpdf", why="poppler reads the shipped datasheets; qpdf repairs a copy of one whose xref is damaged")
    def test_the_recorded_facts_are_the_pdfs_own(self):
        for package, entries in sheets().items():
            docs = ROOT / "lib" / package / "docs"
            for d in {d["file"]: d for d in entries}.values():
                created, count = record.pdf_facts(docs / d["file"])
                pages = record.pdf_pages(docs / d["file"])
                # The creation time keeps the file's own UTC offset (a date alone moves with the reader's zone).
                self.assertEqual((d["pdf_created"], d["pages"], len(pages)), (created, count, count), d["file"])
                self.assertRegex(d["pdf_created"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(Z|[+-]\d\d(:\d\d)?)$", d["file"])
                page = " ".join(pages[d["revision_page"] - 1].split())
                for printed in self.printed(d) + ([d["released"]] if d["released"] else []):
                    self.assertIn(printed, page, d["file"])
                if d["file"].startswith("hongjiacheng-"):   # the revision is the footer's own, not another mark
                    self.assertIn(f"{self.printed(d)[0]} Zhuhai Hongjiacheng Technology co., Ltd 1 of {count}", page, d["file"])
                self.assertEqual(d["text_marks"], record.text_marks(pages), d["file"])
                self.assertNotIn("revisions", d, d["file"])

    @staticmethod
    def printed(d) -> list[str]:
        """The strings of `revision` that the page prints."""
        if "series" not in d and "parts" not in d:      # a SOT-23 sheet: recorded as printed
            return d["revision"].removeprefix("document ").split(", ")
        return [d["revision"][:7].replace(" ", ":")]    # a Zener series: "Rev 2.1" for the footer's "Rev:2.1"

    FIELDS = ("file", "pages", "pdf_created", "revision", "released", "revision_page", "text_marks", "bytes", "sha256")

    def test_no_shipped_sheet_is_without_its_own_revision(self):
        self.assertEqual(sum(len({d["file"] for d in entries}) for entries in sheets().values()), 109)
        for package, entries in sheets().items():
            for d in entries:
                self.assertEqual([k for k in self.FIELDS if k not in d], [], d.get("file"))
                self.assertTrue(d["revision"], d["file"])
                self.assertTrue(d["released"] is None or d["released"], d["file"])
                self.assertIsInstance(d["text_marks"], list, d["file"])
                self.assertLessEqual(1, d["revision_page"]); self.assertLessEqual(d["revision_page"], d["pages"])
            readme = (ROOT / "lib" / package / "docs" / "README.md").read_text()
            self.assertNotIn("no revision mark found", readme, package)


if __name__ == "__main__":
    unittest.main()
