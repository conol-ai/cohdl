import hashlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import part_notes as pn

SHA = "ef8d376f2ec356e29172eb9e053819a0ebdcc576dba7fc9ab0505c568427920f"
IDENTITY = {
    "schema": "part-note/1", "device": "ldo::AP2112K_3V3", "parts": ["ldo::LDO_AP2112K_3V3"],
    "identities": [{"mfr": "Diodes Incorporated", "mpn": "AP2112K-3.3TRG1", "lcsc": "C51118"}],
    "sources": [{"id": "ds", "title": "AP2112", "revision": "DS39724 Rev. 2-2",
                 "url": "https://www.diodes.com/datasheet/download/AP2112.pdf", "sha256": SHA,
                 "local": "lib/ldo/docs/diodes-ap2112.pdf"}],
    "status": "draft",
}
PINS = [("1", "VIN"), ("2", "GND"), ("3", "EN"), ("4", "NC"), ("5", "VOUT")]


def note(identity=None, pins=None, cite="ds p. 1"):
    identity = IDENTITY if identity is None else identity
    pins = PINS if pins is None else pins
    rows = "\n".join(f"| {pad} | {name} | {name} | in | f | {cite} |" for pad, name in pins)
    return (f"# AP2112K-3.3 — LDO\n\n## Identity\n\n```json\n{json.dumps(identity)}\n```\n\n"
            "## Summary\n\nx\n\n"
            f"## Key parameters\n\n| Parameter | Min | Typ | Max | Unit | Conditions | Source |\n|---|---|---|---|---|---|---|\n"
            f"| VOUT | | 3.3 | | V | | {cite} |\n\n"
            f"## Absolute maximum ratings\n\n| Parameter | Limit | Unit | Source |\n|---|---|---|---|\n| VIN | 6.5 | V | {cite} |\n\n"
            f"## Recommended operating conditions\n\n| Parameter | Min | Max | Unit | Source |\n|---|---|---|---|---|\n"
            f"| VIN | 2.5 | 6 | V | {cite} |\n\n"
            f"## Pins\n\n| Pad | Library pin | Datasheet name | Direction | Function | Source |\n|---|---|---|---|---|---|\n{rows}\n")


def poppler(test):
    """These tests read a PDF's page count. CI installs poppler; elsewhere its absence skips them."""
    required = os.environ.get("COHDL_REQUIRE_BINARY") == "1"
    return test if required else unittest.skipUnless(shutil.which("pdfinfo"), "poppler is not installed")(test)


@poppler
class PartNotesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dirs = pn.package_dirs()
        rows = json.loads((pn.ROOT / "tools/sourcing_data/lcsc_map.json").read_text(encoding="utf-8"))["rows"]
        cls.lcsc = {(r["mfr"], r["mpn"]): r["pn"] for r in rows}

    def check(self, text):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "note.md"
            path.write_text(text, encoding="utf-8")
            return pn.check(path, self.dirs, self.lcsc)

    def test_a_complete_note_passes(self):
        self.assertEqual(self.check(note()), [])

    def test_the_pin_table_must_match_the_device(self):
        swapped = [("1", "VOUT"), ("2", "GND"), ("3", "EN"), ("4", "NC"), ("5", "VIN")]
        self.assertEqual(self.check(note(pins=swapped)),
                         ["pad 1 is VIN in the library, VOUT in the note", "pad 5 is VOUT in the library, VIN in the note"])
        self.assertIn("pad 4 (NC) is missing from the pin table", self.check(note(pins=PINS[:3] + PINS[4:])))
        self.assertIn("pad 6 is not a pad of AP2112K_3V3", self.check(note(pins=PINS + [("6", "X")])))

    def test_every_table_row_cites_a_page_of_a_listed_source(self):
        problems = self.check(note(cite="datasheet"))
        self.assertEqual(len(problems), 3 + 5)
        self.assertTrue(all("cites no page" in p for p in problems))
        self.assertIn("Pins: cites an unknown source in 'other p. 3'", self.check(note(cite="other p. 3")))

    def test_identity_and_sources_are_checked(self):
        wrong = dict(IDENTITY, identities=[{"mfr": "Diodes Incorporated", "mpn": "AP2112K-3.3TRG1", "lcsc": "C1"}])
        self.assertEqual(self.check(note(wrong)), ["AP2112K-3.3TRG1: lcsc C1, but lcsc_map.json maps C51118"])
        bad_sha = dict(IDENTITY, sources=[dict(IDENTITY["sources"][0], sha256="0" * 64)])
        self.assertIn(f"source ds: lib/ldo/docs/diodes-ap2112.pdf does not hash to {'0' * 64}", self.check(note(bad_sha)))
        other = dict(IDENTITY, parts=["ldo::NO_SUCH_PART"])
        self.assertIn("no part ldo::NO_SUCH_PART", self.check(note(other)))
        placeholder = dict(IDENTITY, status="<draft>")
        self.assertIn("a <placeholder> is left in Identity", self.check(note(placeholder)))
        self.assertIn("a template comment is left", self.check(note() + "\n<!-- todo -->\n"))

    def test_a_series_note_matches_its_pattern_over_each_variant(self):
        series = {"schema": "part-note/1", "device": "passive::ChipResistor", "parts_pattern": "R_.*_0402",
                  "variants": ["R0402", "R0603"],
                  "identities": [{"mfr": "Yageo", "mpn_pattern": r"RC0402[FJ]R-07.+L"}],
                  "sources": IDENTITY["sources"], "status": "draft"}
        self.assertEqual(self.check(note(series, pins=[("1", "A"), ("2", "B")])), [])
        series["identities"] = [{"mfr": "Yageo", "mpn_pattern": "XX.*"}]
        self.assertEqual(self.check(note(series, pins=[("1", "A"), ("2", "B")])), ["no Yageo entry matches XX.*"])

    def test_contact_named_pads_are_compared(self):
        usb = {"schema": "part-note/1", "device": "usb::USB_C_Receptacle_2_0",
               "parts": ["usb::USB_C_HRO_TYPE_C_31_M_12"],
               "identities": [{"mfr": "HRO", "mpn": "TYPE-C-31-M-12", "lcsc": "C165948"}],
               "sources": IDENTITY["sources"], "status": "draft"}
        pins = [(p, "GND") for p in ("A1", "A12", "B1", "B12")] + [(p, "VBUS") for p in ("A4", "A9", "B4", "B9")] + [
            ("A5", "CC1"), ("B5", "CC2"), ("A6", "DP"), ("B6", "DP"), ("A7", "DN"), ("B7", "DN"),
            ("A8", "SBU1"), ("B8", "SBU2")] + [(f"SH{i}", "SHIELD") for i in range(1, 5)]
        self.assertEqual(self.check(note(usb, pins=pins)), [])
        swapped = [(p, {"CC1": "CC2", "CC2": "CC1"}.get(n, n)) for p, n in pins]
        self.assertEqual(self.check(note(usb, pins=swapped)),
                         ["pad A5 is CC1 in the library, CC2 in the note", "pad B5 is CC2 in the library, CC1 in the note"])

    def test_mechanical_pads_are_read(self):
        self.assertEqual(pn.PAD.findall("1, 2, MP, EP, SH4"), ["1", "2", "MP", "EP", "SH4"])

    def test_a_part_may_name_its_device_by_path(self):
        _, parts = pn.declarations(self.dirs["@espressif/esp32"])
        self.assertEqual(parts["ESP32_S3_WROOM_1U_N4"][0], "ESP32_S3_WROOM_1")
        self.assertEqual(parts["ESP32_S3_WROOM_1_N8"][0], "ESP32_S3_WROOM_1")

    def test_the_committed_notes_pass(self):
        with mock.patch.object(sys, "stderr", io.StringIO()) as stderr, mock.patch.object(sys, "stdout", io.StringIO()):
            self.assertEqual(pn.main(["check"]), 0, stderr.getvalue())


HEADER = {
    "schema": "pdf-digest/1", "class": "ldo", "device": "ldo::AP2112K_3V3", "parts": ["ldo::LDO_AP2112K_3V3"],
    "identities": [{"mfr": "Diodes Incorporated", "mpn": "AP2112K-3.3TRG1", "lcsc": "C51118"}],
    "source": {"title": "AP2112", "revision": "DS39724 Rev. 2-2, June 2017",
               "url": "https://www.diodes.com/datasheet/download/AP2112.pdf", "retrieved_from": None,
               "sha256": SHA, "pages": 18, "evidence": "docs/diodes-ap2112.pdf"},
    "extracted": {"date": "2026-12-04", "extractor": "test"},
    "reviewed": {"date": "2026-12-04", "reviewer": "A Person"}, "status": "reviewed",
}
NOT_LDO = (9, 12, 13, 15, 16)  # the sections class `ldo` does not require


def digest(header=None, cite="p. 5", pins=None, page_map="1–18", sections=None, index=None):
    """A complete AP2112 digest; `sections` replaces bodies by number, `index` the generated section 5."""
    header = HEADER if header is None else header
    rows = "\n".join(f"| {pad} | {name} | {name} | in | f | {cite} |" for pad, name in (PINS if pins is None else pins))
    body = {n: f"Words about it ({cite})." for n in range(23)}
    body[0] = f"| Page | Holds |\n|---|---|\n| {page_map} | everything |"
    body[7] = f"| Parameter | Limit | Unit | Page |\n|---|---|---|---|\n| VIN | 6.5 | V | {cite} |"
    body[8] = f"| Pad | Library pin | Datasheet name | Type | Function | Page |\n|---|---|---|---|---|---|\n{rows}"
    body[19] = (f"| Parameter | Min | Max | Unit | Page |\n|---|---|---|---|---|\n| VIN | 2.5 | 6 | V | {cite} |\n"
                f"| TA | -40 | 85 | °C | {cite} |")
    body[21] = "None found."
    for n in NOT_LDO:
        body[n] = "Not applicable: a fixed-output LDO (p. 1)."
    body.update(sections or {})
    body[5] = pn.value_index(body) if index is None else index
    text = f"# AP2112K-3.3\n\n```json\n{json.dumps(header)}\n```\n\n"
    return text + "".join(f"## {n}. {pn.HEADINGS[n]}\n\n{body[n]}\n\n" for n in sorted(body))


@poppler
class PageTests(unittest.TestCase):
    """docs/pdf-digest.md section 11.3: a cited page is a page of the document."""

    @classmethod
    def setUpClass(cls):
        cls.dirs = pn.package_dirs()
        rows = json.loads((pn.ROOT / "tools/sourcing_data/lcsc_map.json").read_text(encoding="utf-8"))["rows"]
        cls.lcsc = {(r["mfr"], r["mpn"]): r["pn"] for r in rows}

    def digest(self, text, root=None):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "x.digest.md"
            path.write_text(text, encoding="utf-8")
            return pn.check_digest(path, self.dirs, self.lcsc, root or pn.LIB / "ldo")

    def note(self, text):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "note.md"
            path.write_text(text, encoding="utf-8")
            return pn.check(path, self.dirs, self.lcsc)

    def test_the_fixture_pdf_has_eighteen_pages(self):
        self.assertEqual(pn.pdf_page_count(pn.LIB / "ldo/docs/diodes-ap2112.pdf"), 18)

    def test_a_complete_digest_passes(self):
        self.assertEqual(self.digest(digest()), [])
        self.assertEqual(self.digest(digest(cite="p. 18")), [])
        self.assertEqual(self.digest(digest(cite="pp. 1–18")), [])

    def test_page_zero_is_not_a_page(self):
        self.assertEqual(self.digest(digest(cite="p. 0")), ["the document has 18 pages, and the digest cites p. 0"])

    def test_a_page_after_the_last_is_not_a_page(self):
        self.assertEqual(self.digest(digest(cite="p. 19")), ["the document has 18 pages, and the digest cites p. 19"])
        self.assertEqual(self.digest(digest(cite="pp. 17–20")), ["the document has 18 pages, and the digest cites p. 20"])
        prose = digest(sections={22: "Use it (p. 3). Never do that (pp. 2, 44)."})
        self.assertEqual(self.digest(prose), ["the document has 18 pages, and the digest cites p. 44"])

    def test_a_list_of_pages_ends_at_a_full_stop_or_a_word_and_not_before(self):
        for text in ("See pp. 2, 19.", "See pp. 2, 19 for the limits.", "Both (pp. 2, 19) apply.",
                     "Pages pp. 1, 2 and 19 print it.", "See pp. 2, 19; the rest is on p. 3."):
            self.assertEqual(self.digest(digest(sections={22: text})),
                             ["the document has 18 pages, and the digest cites p. 19"], text)
        # A number after a comma that is a value is not a page.
        for text in ("p. 6, 0.5 V", "p. 5, 25 °C", "p. 5, 25°C", "p. 5, 40 mA", "p. 5, 100 kHz", "p. 5, 50 %",
                     "p. 5, 22 µF", "p. 5, 19.5 mm", "p. 5, 47 Ω",
                     "p. 5 and 25 °C", "p. 5 or 3.3 V"):
            self.assertEqual(pn.cited_pages(text), [int(text[3])], text)
            self.assertEqual(self.digest(digest(sections={22: f"The limit ({text})."})), [], text)

    def test_a_citation_of_another_document_is_held_to_that_document(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "docs").mkdir()
            shutil.copy(pn.LIB / "ldo/docs/diodes-ap2112.pdf", root / "docs")
            shutil.copy(pn.LIB / "ldo/docs/diodes-ap2112.pdf", root / "docs/other.pdf")
            short = dict(HEADER, source=dict(HEADER["source"], pages=3))
            (root / "docs/unshipped.digest.md").write_text(digest(short), encoding="utf-8")
            for text, problems in (
                    ("`other.pdf` page 18, p. 1", []),
                    ("`other.pdf` pages 17–18 and `other.pdf` pages 3, 18.", []),
                    ("`other.pdf` page 19, p. 1", ["other.pdf has 18 pages, and the digest cites page 19 of it"]),
                    ("`other.pdf` pages 3, 999.", ["other.pdf has 18 pages, and the digest cites page 999 of it"]),
                    ("`other.pdf` pp. 17–20", ["other.pdf has 18 pages, and the digest cites page 20 of it"]),
                    # The other document's page is not one of this document's, and this one's is.
                    ("`other.pdf` page 2, p. 19", ["the document has 18 pages, and the digest cites p. 19"]),
                    # The document's own name: a citation of this document, in either form.
                    ("`diodes-ap2112.pdf` page 19", ["the document has 18 pages, and the digest cites p. 19"]),
                    ("`diodes-ap2112.pdf` pages 3, 18 and `diodes-ap2112.pdf` p. 18", []),
                    ("`unshipped.pdf` page 3", []),
                    ("`unshipped.pdf` page 4", ["unshipped.pdf has 3 pages, and the digest cites page 4 of it"]),
                    ("`nowhere.pdf` page 4", ["the digest cites pages of nowhere.pdf, whose page count cannot be read "
                                              "(no such PDF or digest in docs/, or pdfinfo is missing)"]),
                    ("`nowhere.pdf` is the older drawing (p. 2).", [])):
                self.assertEqual(self.digest(digest(sections={22: f"Words ({text}) (p. 1)."}), root), problems, text)

    def test_the_declared_page_count_is_the_pdfs(self):
        short = dict(HEADER, source=dict(HEADER["source"], pages=17))
        self.assertEqual(self.digest(digest(short, page_map="1–17")),
                         ["source: `pages` is 17, but docs/diodes-ap2112.pdf has 18 pages",
                          "page map: it does not hold each of pages 1..18 once (missing 18)"])
        # A larger declared count does not let a citation past the real last page.
        long = dict(HEADER, source=dict(HEADER["source"], pages=30))
        self.assertEqual(self.digest(digest(long, cite="p. 25")),
                         ["source: `pages` is 30, but docs/diodes-ap2112.pdf has 18 pages",
                          "the document has 18 pages, and the digest cites p. 25"])
        for pages in (0, "18", None, True):
            bad = dict(HEADER, source=dict(HEADER["source"], pages=pages))
            self.assertIn("source: `pages` is not a page count", self.digest(digest(bad)))

    def test_without_pdfinfo_the_page_count_is_not_assumed(self):
        with mock.patch.object(pn.shutil, "which", return_value=None), mock.patch.dict(pn._COUNTED, clear=True):
            self.assertEqual(self.digest(digest()), ["source: cannot count the pages of docs/diodes-ap2112.pdf (pdfinfo)"])
            self.assertEqual(self.note(note()), ["source ds: cannot count the pages of lib/ldo/docs/diodes-ap2112.pdf (pdfinfo)"])

    def test_a_part_note_cites_pages_of_its_local_pdf(self):
        self.assertEqual(self.note(note(cite="ds p. 18")), [])
        self.assertEqual(self.note(note(cite="ds p. 0")), ["source ds has 18 pages, and the note cites p. 0"])
        self.assertEqual(self.note(note(cite="ds p. 19")), ["source ds has 18 pages, and the note cites p. 19"])
        self.assertEqual(self.note(note() + "\nSee the curve (ds p. 5, p. 40).\n"),
                         ["source ds has 18 pages, and the note cites p. 40"])

    def test_a_citation_is_held_to_the_source_it_names(self):
        two = dict(IDENTITY, sources=[IDENTITY["sources"][0], {
            "id": "an", "title": "Note", "revision": "1", "url": "https://example.com/an.pdf", "sha256": "1" * 64}])
        # `an` is not local, so its pages cannot be checked; a bare citation after prose names no source.
        self.assertEqual(self.note(note(two) + "\nLayout (an p. 90, p. 91). The p. 99 rule. Also ds p. 3, p. 77.\n"),
                         ["source ds has 18 pages, and the note cites p. 77"])

    def test_the_page_map_holds_each_page_once(self):
        self.assertEqual(self.digest(digest(page_map="1–17")),
                         ["page map: it does not hold each of pages 1..18 once (missing 18)"])
        twice = digest(sections={0: "| Page | Holds |\n|---|---|\n| 1–10 | a |\n| 10–18 | b |\n| 19 | c |"})
        self.assertEqual(self.digest(twice),
                         ["page map: it does not hold each of pages 1..18 once (not a page, or mapped twice: 10, 19)"])
        self.assertIn("page map: 'cover' is not a page or a page range",
                      self.digest(digest(sections={0: "| Page | Holds |\n|---|---|\n| cover | a |\n| 1–18 | b |"})))

    def test_validity_against_the_shipped_pdf_and_the_readme(self):
        other = dict(HEADER, source=dict(HEADER["source"], sha256="0" * 64))
        self.assertEqual(self.digest(digest(other)), [f"source: docs/diodes-ap2112.pdf does not hash to {'0' * 64}",
                                                      "docs/README.md gives another SHA-256 for diodes-ap2112.pdf"])
        gone = dict(HEADER, source=dict(HEADER["source"], evidence="docs/none.pdf"))
        self.assertIn("source: docs/none.pdf does not exist in the package", self.digest(digest(gone)))
        outside = dict(HEADER, source=dict(HEADER["source"], evidence="docs/../../diode/docs/x.pdf"))
        self.assertIn("source: `evidence` is not a docs/ path of the package", self.digest(digest(outside)))
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "docs").mkdir()
            shutil.copy(pn.LIB / "ldo/docs/diodes-ap2112.pdf", root / "docs")
            (root / "docs/README.md").write_text(f"| `diodes-ap2112.pdf` | AP2112 | `{'2' * 64}` |\n", encoding="utf-8")
            self.assertEqual(self.digest(digest(), root), ["docs/README.md gives another SHA-256 for diodes-ap2112.pdf"])
            (root / "docs/README.md").write_text(
                f"| `diodes-ap2112.pdf` | `{SHA}` |\n| `old-diodes-ap2112.pdf` | `{'2' * 64}` |\n", encoding="utf-8")
            self.assertEqual(self.digest(digest(), root), [])

    def test_a_document_that_is_not_shipped_takes_its_page_count_from_its_record(self):
        header = dict(HEADER, source=dict(HEADER["source"], evidence="docs/ap2112.evidence.md"))
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "docs").mkdir()
            record = root / "docs/ap2112.evidence.md"
            record.write_text(f"# AP2112\n\n- Original PDF SHA-256: `{SHA}`.\n", encoding="utf-8")
            self.assertEqual(self.digest(digest(header), root),
                             ["source: docs/ap2112.evidence.md does not record the document's page count"])
            record.write_text(f"# AP2112\n\n- Document identity: AP2112, 18 pages.\n- Original PDF SHA-256: `{SHA}`.\n",
                              encoding="utf-8")
            self.assertEqual(self.digest(digest(header), root), [])
            self.assertEqual(self.digest(digest(header, cite="p. 19"), root),
                             ["the document has 18 pages, and the digest cites p. 19"])
            record.write_text(f"# Sheets\n\n| File | Pages | SHA-256 |\n|---|---|---|\n| a | 4 | `{'3' * 64}` |\n"
                              f"| b | 12 | `{SHA}` |\n", encoding="utf-8")
            self.assertEqual(self.digest(digest(header), root),
                             ["source: `pages` is 18, but docs/ap2112.evidence.md records 12 pages",
                              "page map: it does not hold each of pages 1..12 once (not a page, or mapped twice: "
                              "13, 14, 15, 16, 17, 18)"])
            unmarked = [f"source: docs/ap2112.evidence.md does not record SHA-256 {SHA} as a document's own "
                        "(a `SHA-256:` field, or a table row with `Pages`)"]
            record.write_text("# AP2112\n\n- 18 pages.\n", encoding="utf-8")
            self.assertEqual(self.digest(digest(header), root), unmarked)
            # The record of lib/connectors/docs/jae-sf72s006.evidence.md: the drawing's hash in its
            # field, and the hash of the footprint it was compared with in a sentence.
            record.write_text(f"# AP2112\n\n- Document: AP2112, 18 pages.\n- Document SHA-256:\n  `{'4' * 64}`.\n"
                              f"- Geometry cross-check: KiCad's `SOT-23-5.kicad_mod`, sha256\n  `{SHA}`.\n",
                              encoding="utf-8")
            self.assertEqual(self.digest(digest(header), root), unmarked)
            record.write_text(f"# AP2112\n\n- Document: AP2112, 18 pages.\n- Document SHA-256:\n  `{SHA}`.\n"
                              f"- Geometry cross-check: KiCad's `SOT-23-5.kicad_mod`, sha256\n  `{'4' * 64}`.\n",
                              encoding="utf-8")
            self.assertEqual(self.digest(digest(header), root), [])
            # A table row counts by its SHA-256 cell, not by a hash in another cell.
            record.write_text(f"# Sheets\n\n| File | Pages | Footprint | SHA-256 |\n|---|---|---|---|\n"
                              f"| a | 18 | `{SHA}` | `{'4' * 64}` |\n", encoding="utf-8")
            self.assertEqual(self.digest(digest(header), root), unmarked)
            # Two documents marked by fields: the one page count cannot be given to either.
            record.write_text(f"# AP2112\n\n- 18 pages.\n- Datasheet SHA-256: `{SHA}`.\n- Drawing SHA-256: `{'4' * 64}`.\n",
                              encoding="utf-8")
            self.assertEqual(self.digest(digest(header), root),
                             ["source: docs/ap2112.evidence.md does not record the document's page count"])

    def test_the_header(self):
        for change, problem in (
                ({"class": "regulator"}, "class is not one of " + ", ".join(pn.CLASS_REQUIRED)),
                ({"schema": "part-note/1"}, "schema is not pdf-digest/1"),
                ({"status": "final"}, "status is neither draft nor reviewed"),
                ({"sources": []}, "a digest has one `source`, not `sources` (one file per document)"),
                ({"reviewed": {"date": "2026-12-04"}}, "a reviewed digest names its reviewer and the date"),
                ({"extracted": {"date": "today", "extractor": "x"}}, "`extracted` needs a date (YYYY-MM-DD) and an extractor"),
                ({"parts": ["ldo::NO_SUCH_PART"]}, "no part ldo::NO_SUCH_PART"),
                ({"identities": [dict(HEADER["identities"][0], lcsc="C1")]},
                 "AP2112K-3.3TRG1: lcsc C1, but lcsc_map.json maps C51118")):
            self.assertIn(problem, self.digest(digest(dict(HEADER, **change))), change)
        self.assertEqual(self.digest(digest(dict(HEADER, status="draft"))), ["a draft has no `reviewed` entry"])
        for identities in ([], None, [{"mfr": "Diodes Incorporated"}], [{"mpn": "AP2112K-3.3TRG1"}]):
            problems = self.digest(digest(dict(HEADER, identities=identities)))
            self.assertEqual(len(problems), 1, identities)
            self.assertRegex(problems[0], r"^ldo::AP2112K_3V3: (`identities` names no manufacturer part|an identity needs)")
        self.assertEqual(self.digest(digest(dict(HEADER, identities=[
            {"mfr": "Diodes Incorporated", "mpn_pattern": r"AP2112K-3\.3TR\w+"}]))), [])

    def test_a_conditional_section_follows_the_headers_answer(self):
        filled = {n: "Words about it (p. 5)." for n in NOT_LDO}
        absent = "Not applicable: no radio (p. 1)."
        for cls, field, number, name in (("mcu", "radio", 15, "RF transmit"),
                                         ("usb", "crystal", 16, "Crystal and load capacitance")):
            header = dict(HEADER, **{"class": cls})
            self.assertEqual(self.digest(digest(header, sections=filled)),
                             [f"class {cls} needs `{field}`: true or false "
                              f"(the part {'has a radio' if cls == 'mcu' else 'needs a crystal'})"])
            self.assertTrue(self.digest(digest(dict(header, **{field: "no"}), sections=filled))[0].startswith(
                f"class {cls} needs `{field}`: true or false"))
            for answer in (True, False):
                self.assertEqual(self.digest(digest(dict(header, **{field: answer}), sections=filled)), [])
            self.assertEqual(self.digest(digest(dict(header, **{field: False}), sections=filled | {number: absent})), [])
            self.assertEqual(self.digest(digest(dict(header, **{field: True}), sections=filled | {number: absent})),
                             [f"section {number} ({name}) is required for class {cls} and cannot be `Not applicable`"])
            self.assertEqual(self.digest(digest(dict(HEADER, **{field: False}))), [f"`{field}` is a field of class {cls} only"])
        self.assertIn("a digest holds no image (section 4.1 rule 5)", self.digest(digest() + "\n![fig](a.png)\n"))

    def test_the_sections(self):
        text = digest()
        self.assertEqual(self.digest(text.replace("## 20. Thermal\n\nWords about it (p. 5).\n\n", "")),
                         ["no section `## 20. Thermal`"])
        self.assertEqual(self.digest(text + "## Summary\n\nx\n"), ["`## Summary` is not a section of pdf-digest/1"])
        first, rest = text.split("## 21. Gaps", 1)
        gaps, usage = rest.split("## 22. Usage notes", 1)
        self.assertEqual(self.digest(first + "## 22. Usage notes" + usage + "## 21. Gaps" + gaps),
                         ["the sections are out of order or repeated"])
        self.assertEqual(self.digest(digest(sections={15: "Not applicable"})),
                         ["section 15 (RF transmit): `Not applicable` needs `: <reason> (p. N)`"])
        self.assertEqual(self.digest(digest(sections={15: "Not applicable: no radio."})),
                         ["section 15 (RF transmit): `Not applicable` needs `: <reason> (p. N)`"])
        self.assertEqual(self.digest(digest(sections={14: "Not applicable: fixed output (p. 1)."})),
                         ["section 14 (Regulator output-voltage setting) is required for class ldo and cannot be "
                          "`Not applicable`"])
        self.assertEqual(self.digest(digest(sections={21: ""})), ["section 21 (Gaps) is empty"])
        self.assertEqual(self.digest(digest(sections={20: "| Parameter | Typ | Unit |\n|---|---|---|\n| θJA | 250 | °C/W |"})),
                         ["section 20 (Thermal): a row cites no page: θJA | 250 | °C/W"])

    def test_not_yet_extracted_is_only_for_a_draft(self):
        blank = {2: pn.NOT_EXTRACTED, 0: pn.NOT_EXTRACTED}
        self.assertEqual(self.digest(digest(sections=blank)),
                         ["section 0 (Page map): `Not yet extracted` is only for a draft",
                          "section 2 (PCB layout and keepout): `Not yet extracted` is only for a draft"])
        draft = {k: v for k, v in HEADER.items() if k != "reviewed"} | {"status": "draft"}
        self.assertEqual(self.digest(digest(draft, sections=blank)), [])

    def test_the_value_index_is_generated(self):
        self.assertEqual(pn.value_index({7: "| Parameter | Limit | Unit | Page |\n|---|---|---|---|\n| VIN | 6.5 | V | p. 5 |",
                                         19: "| Parameter | Min | Max | Unit | Page |\n|---|---|---|---|---|\n"
                                             "| TA | -40 | 85 | °C | p. 6 |\n| IOUT | — | 0.6 | A | pp. 6–7 |",
                                         21: "| Parameter | Max | Page |\n|---|---|---|\n| not a value | 9 | p. 1 |"}),
                         pn.INDEX_HEADER + "\n| -40 | °C | TA | Min | 19 | p. 6 |\n| 0.6 | A | IOUT | Max | 19 | pp. 6–7 |\n"
                         "| 6.5 | V | VIN | Limit | 7 | p. 5 |\n| 85 | °C | TA | Max | 19 | p. 6 |")
        self.assertEqual(pn.value_index({1: "Words (p. 1)."}), pn.NO_VALUES)
        stale = "section 5 (Value index) is not what the other sections give: run `part_notes.py index`"
        self.assertEqual(self.digest(digest(index=pn.NO_VALUES)), [stale])
        written = digest().replace("| 6.5 | V | VIN | Limit | 7 | p. 5 |", "| 6.0 | V | VIN | Limit | 7 | p. 5 |")
        self.assertEqual(self.digest(written), [stale])

    def test_index_writes_the_section(self):
        package = pn.LIB / "ldo"
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "x.digest.md"
            path.write_text(digest(index="stale"), encoding="utf-8")
            self.assertNotEqual(pn.check_digest(path, self.dirs, self.lcsc, package), [])
            self.assertEqual(pn.main(["index", str(path)]), 0)
            self.assertEqual(path.read_text(encoding="utf-8"), digest())
            self.assertEqual(pn.check_digest(path, self.dirs, self.lcsc, package), [])

    def test_the_pin_table_is_compared_with_the_device(self):
        swapped = [("1", "VOUT"), ("2", "GND"), ("3", "EN"), ("4", "NC"), ("5", "VIN")]
        self.assertEqual(self.digest(digest(pins=swapped)),
                         ["pad 1 is VIN in the library, VOUT in the note", "pad 5 is VOUT in the library, VIN in the note"])
        self.assertEqual(self.digest(digest(sections={8: "The pins are on p. 3."})),
                         ["section 8 has no pin table for ldo::AP2112K_3V3"])

    def test_each_variant_may_have_its_own_pin_table(self):
        sha = hashlib.sha256((pn.LIB / "@contrib/ldo/docs/rt9080.pdf").read_bytes()).hexdigest()
        header = dict(HEADER, device="@contrib/ldo::RT9080", variants=["TSOT235", "ZQFN4L"],
                      parts=["@contrib/ldo::LDO_RT9080_33", "@contrib/ldo::LDO_RT9080_33_ZQFN"],
                      identities=[{"mfr": "Richtek", "mpn": "RT9080-33GJ5", "lcsc": "C841192"},
                                  {"mfr": "Richtek", "mpn": "RT9080-33GQZ", "lcsc": "C22378860"}],
                      source=dict(HEADER["source"], sha256=sha, pages=28, evidence="docs/rt9080.pdf"))
        head = "| Pad | Library pin | Page |\n|---|---|---|\n"
        tsot = "".join(f"| {pad} | {pin} | p. 4 |\n" for pad, pin in
                       (("1", "VIN"), ("2", "GND"), ("3", "EN"), ("4", "NC4"), ("5", "VOUT")))
        zqfn = "".join(f"| {pad} | {pin} | p. 4 |\n" for pad, pin in
                       (("1", "VOUT"), ("2", "GND"), ("3", "EN"), ("4", "VIN"), ("5", "SGND")))
        root = pn.LIB / "@contrib/ldo"
        both = digest(header, page_map="1–28", sections={8: f"### TSOT235\n\n{head}{tsot}\n### ZQFN4L\n\n{head}{zqfn}"})
        self.assertEqual(self.digest(both, root), [])
        one = digest(header, page_map="1–28", sections={8: f"### TSOT235\n\n{head}{tsot}"})
        self.assertEqual(self.digest(one, root), ["section 8 has no pin table for @contrib/ldo::RT9080 ZQFN4L"])
        crossed = digest(header, page_map="1–28", sections={8: f"### ZQFN4L\n\n{head}{tsot}\n### TSOT235\n\n{head}{zqfn}"})
        self.assertIn("pad 1 is VOUT in the library, VIN in the note", self.digest(crossed, root))
        shared = digest(header, page_map="1–28", sections={8: f"### TSOT235, ZQFN4L\n\n{head}{tsot}"})
        self.assertIn("pad 1 is VOUT in the library, VIN in the note", self.digest(shared, root))
        # One table for both variants, as part-note/1 had it, fits neither where they differ.
        self.assertIn("pad 1 is VOUT in the library, VIN in the note", self.digest(
            digest(header, page_map="1–28", sections={8: head + tsot}), root))

    def test_a_digest_in_a_package_is_found_and_checked(self):
        with tempfile.TemporaryDirectory() as td:
            lib = Path(td) / "lib"
            shutil.copytree(pn.LIB / "ldo", lib / "ldo")
            (lib / "ldo/docs/diodes-ap2112.digest.md").write_text(digest(cite="p. 19"), encoding="utf-8")
            with mock.patch.object(pn, "LIB", lib), mock.patch.object(pn, "NOTES", Path(td) / "none"), \
                    mock.patch.object(sys, "stderr", io.StringIO()) as stderr, \
                    mock.patch.object(sys, "stdout", io.StringIO()) as stdout:
                self.assertEqual(pn.main(["check"]), 1)
                self.assertIn("the document has 18 pages, and the digest cites p. 19", stderr.getvalue())
                self.assertEqual(stdout.getvalue(), "0 of 1 notes pass\n")
                (lib / "ldo/docs/diodes-ap2112.digest.md").write_text(digest(), encoding="utf-8")
                self.assertEqual(pn.main(["check"]), 0, stderr.getvalue())

    def test_the_class_table_is_the_design_documents(self):
        text = (pn.ROOT / "docs/pdf-digest.md").read_text(encoding="utf-8")
        table = text[text.index("| Section | mcu |"):text.index("**How this table was made")]
        classes = [c.strip() for c in table.splitlines()[0].strip("|").split("|")][1:]
        self.assertEqual(classes, [c for c in pn.CLASS_REQUIRED if c != "other"])
        required = {c: set() for c in classes}
        conditional = {}
        for line in table.splitlines()[2:]:
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) == len(classes) + 1:
                for name, cell in zip(classes, cells[1:]):
                    if cell == "R":
                        required[name].add(int(cells[0].split()[0]))
                    elif cell:
                        conditional[name] = (int(cells[0].split()[0]), cell)
        self.assertEqual(required, {c: pn.CLASS_REQUIRED[c] for c in classes})
        # Every other cell is a condition, and the checker reads its answer from the header.
        self.assertEqual(conditional, {c: (number, f"R if `{field}` is true ({meaning})")
                                       for c, (field, number, meaning) in pn.CONDITIONAL.items()})
        listed = text[text.index("### 4.3 Sections, normative"):text.index("#### 4.3.1")]
        headings = re.findall(r"^\| (\d+) \| ([^|]+) \|", listed, re.M)
        self.assertEqual([h.strip() for _, h in headings], list(pn.HEADINGS))


if __name__ == "__main__":
    unittest.main()
