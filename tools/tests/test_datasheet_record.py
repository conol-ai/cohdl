"""A generated evidence record says of its PDFs what is true of the package (tools/datasheet_record.py)."""

import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

TOOLS = Path(__file__).resolve().parents[1]
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))

import datasheet_record as record  # noqa: E402
import datasheet_ship  # noqa: E402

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
        a = {"file": "a.pdf", "pages": 3, "pdf_created": "2025-01-02", "revisions": ["Rev:2.0"], "bytes": 5, "sha256": "s1"}
        b = {"file": "b.pdf", "pages": 2, "pdf_created": "2011-11-29", "revisions": [], "bytes": 6, "sha256": "s2"}
        lines = record.files_section([("X1", a), ("X2", a), ("Y", b), ("Z", {"sha256": "s3"})])
        self.assertEqual(lines[-2], "| `a.pdf` | X1, X2 | 3 | 2025-01-02 | Rev:2.0 | 5 | `s1` |")
        self.assertEqual(lines[-1], "| `b.pdf` | Y | 2 | 2011-11-29 | none found | 6 | `s2` |")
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


if __name__ == "__main__":
    unittest.main()
