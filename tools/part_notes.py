#!/usr/bin/env python3
"""Check part notes and datasheet digests against the library and their source PDFs.

``python3 -I tools/part_notes.py check [FILE.md ...]`` checks the given files, or every
``docs/part-notes/<package>/*.md`` (schema ``part-note/1``, being retired) and every
``lib/<package>/docs/*.digest.md`` (schema ``pdf-digest/1``, docs/pdf-digest.md section 4).
``python3 -I tools/part_notes.py index FILE.digest.md`` writes a digest's value index
(section 5) from its other sections. Nothing is fetched. Page counts are read with
``pdfinfo`` (poppler); without it a file that names a local PDF fails.

Both schemas:

- **Identity.** The JSON block parses. Its device is declared in its package. Each listed
  part instantiates that device. Each identity is an AVL entry of one of those parts:
  exact ``mfr``/``mpn``, or for a series ``mfr`` with an ``mpn_pattern`` over the
  parts that ``parts_pattern`` names. A given ``lcsc`` must be the part number
  ``lcsc_map.json`` maps it to.
- **Pins.** The pin table maps every pad of the device (or of each listed variant) to
  the library pin name the device declares, each pad once.
- **Pages.** Every page cited anywhere in the file (``p. N``, ``pp. N-M``) is a page of
  the PDF: within 1 and its real page count (docs/pdf-digest.md section 11.3). That a
  cited page exists does not show it holds the cited value; only a reader does.

``part-note/1``:

- **Sources.** Each source has an https URL and a SHA-256. A ``local`` file must exist
  and hash to that SHA-256.
- **Citations.** Every row of the parameter, rating, condition and pin tables cites a
  page of a listed source, as ``<id> p. N``.
- **Finished.** No template comment or ``<placeholder>`` is left.

``pdf-digest/1`` (section 7 step 5 of the design document):

- **Header.** The fields of section 4.2, a ``class`` of section 4.3.1, one ``source``.
- **Validity.** ``source.sha256`` is the hash of the shipped PDF ``source.evidence``
  names, or is recorded in the ``.evidence.md`` record it names; the package's
  ``docs/README.md`` row for that file, where there is one, gives the same hash.
- **Page count.** ``source.pages`` is the shipped PDF's real page count. For a document
  that is not shipped it is the page count its evidence record states.
- **Sections.** The 23 headings, ``## N. Heading``, present and in order. The core
  sections and those the class requires are filled. ``Not applicable`` carries a reason
  and a page. ``Not yet extracted`` appears only in a draft. Gaps is not empty.
- **Citations.** Every table row cites a page. The page map covers every page once.
- **Value index.** Section 5 is what ``index`` generates from the other sections.

Exit 0 when every file passes, 1 otherwise.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

# `python3 -I` does not put the script's directory on sys.path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lcsc_backfill import _balanced_block, _string_fields, _strip_comments
from sourcing.bindings import package_metadata

ROOT = Path(__file__).resolve().parents[1]
NOTES = ROOT / "docs/part-notes"
LIB = ROOT / "lib"
CITED = ("Key parameters", "Absolute maximum ratings", "Recommended operating conditions", "Pins")
# A page citation: `p. 6`, `pp. 45-46`, `pp. 2, 5`, `pp. 2, 5 and 7`. A comma, `and` or `or`
# continues the list only before a page number, so `p. 6, 0.5 V` and `p. 5, 25 °C` cite one page each: a number with a decimal
# part or a unit after it is a value. A full stop or a word after the number ends the list and
# leaves the number in it (`See pp. 2, 19.`, `pp. 2, 19 for the limits`).
_PAGE = r"\d+(?:\s?[–-]\s?\d+)?"
_UNIT = (r"(?:[fpnuµmkMG]?(?:V|A|W|Hz|F|H|s|m|g|N|Pa|Ω|ohms?|bps|bits?|B)(?:pp|rms|/\w+)?"
         r"|°C?|%|dB\w*|ppm|mils?|K|LSB|x|×)(?![A-Za-z])")
_NOT_A_PAGE = rf"(?!\d|\.\d|\s?{_UNIT})"
_MORE = rf"(?:(?:,\s?|,?\s(?:and|or)\s){_PAGE}{_NOT_A_PAGE})*"  # `pp. 1, 2 and 4`
_LIST = rf"{_PAGE}{_NOT_A_PAGE}{_MORE}"
PAGES = re.compile(rf"\bpp?\.\s?({_PAGE}{_MORE})")
# A citation of another document of the package: `` `air780e-hw.pdf` page 17 ``,
# `` `x.pdf` pages 3–5 ``, `` `x.pdf` pages 3, 7 `` (also with `p.` and `pp.`).
OTHER_DOCUMENT = re.compile(rf"`([\w.+-]+\.pdf)`,?\s(?:pages?|pp?\.)\s?({_LIST})")
# The field of an `.evidence.md` record that holds the document's own SHA-256.
DOCUMENT_SHA = re.compile(
    r"^- (?:Original PDF |Datasheet |Drawing |Document |PDF )?SHA-256:\s+`?([0-9a-f]{64})(?![0-9a-f])", re.M)
# Section 4.3.1's two conditions, and the header field that records each.
CONDITIONAL = {"mcu": ("radio", 15, "the part has a radio"), "usb": ("crystal", 16, "the part needs a crystal")}

# docs/pdf-digest.md section 4.3: the 23 headings, in order.
HEADINGS = (
    "Page map", "Pin and signal names", "PCB layout and keepout", "Supply current, run/active mode",
    "Land pattern and package dimensions", "Value index", "Supply or power consumption, mode not stated by the source",
    "Absolute maximum ratings", "Pinout and pin description", "Diode/TVS reverse ratings",
    "Ordering codes and variant comparison", "Output current and inrush", "Strapping and boot mode",
    "Supply current, low-power modes", "Regulator output-voltage setting", "RF transmit",
    "Crystal and load capacitance", "Regulator external components", "Supply voltage",
    "Recommended operating conditions", "Thermal", "Gaps", "Usage notes",
)
PAGE_MAP, VALUE_INDEX, PINOUT, GAPS, USAGE = 0, 5, 8, 21, 22
# Section 4.3.1. `other` is a part of none of its ten classes: the core sections only.
CORE = {0, 1, 4, 5, 7, 8, 10, 21, 22}
CLASS_REQUIRED = {
    "mcu": {2, 3, 6, 12, 13, 16, 18, 19, 20},
    "ldo": {2, 3, 6, 11, 14, 17, 18, 19, 20},
    "dcdc": {2, 3, 6, 11, 14, 17, 18, 19, 20},
    "diode/tvs": {9, 19, 20},
    "connector": {19},
    "crystal/osc": {2, 3, 6, 16, 18, 19},
    "esd": {2, 9, 19},
    "load-switch": {2, 3, 6, 11, 17, 18, 19, 20},
    "usb": {2, 3, 6, 11, 12, 13, 18, 19},
    "sensor": {3, 6, 13, 18, 19},
    "other": set(),
}
NOT_APPLICABLE = re.compile(r"Not applicable: \S.*\(p\. \d+\)\.?", re.S)
NOT_EXTRACTED = "Not yet extracted"
VALUE_COLUMNS = ("Min", "Typ", "Nom", "Max", "Limit", "Value")
INDEX_HEADER = "| Value | Unit | Parameter | Which | Section | Page |\n|---|---|---|---|---|---|"
NO_VALUES = "No values transcribed."
# Pads are numbers (1, 14), contact names (A1, B12, SH1), an exposed pad (EP)
# or a connector's mechanical pads (MP).
PIN = re.compile(r"^\s*(?:required|optional)\s+(\w+)\s*:\s*([A-Za-z0-9_,\s]+?)\s*\[", re.M)
PAD = re.compile(r"\b(?:[A-Z]{0,3}\d+|EP|MP)\b")


def package_dirs() -> dict[str, Path]:
    dirs = {}
    for manifest in sorted([*LIB.glob("*/cohdl.toml"), *LIB.glob("@*/*/cohdl.toml")]):
        metadata = package_metadata(manifest)
        if metadata:
            dirs[metadata[0]] = manifest.parent
    return dirs


def declarations(root: Path) -> tuple[dict[str, str], dict[str, tuple[str, str]]]:
    """{device: block} and {part: (device, block)} for one package."""
    devices, parts = {}, {}
    for path in sorted((root / "src").rglob("*.cohdl")):
        text = _strip_comments(path.read_text(encoding="utf-8"))
        for match in re.finditer(r"\bpub\s+device\s+(\w+)[^{]*\{", text):
            devices[match.group(1)] = _balanced_block(text, match.end() - 1)[0]
        # A part may name its device by path (`espressif_esp32::modules::wroom_s3::ESP32_S3_WROOM_1`).
        for match in re.finditer(r"\bpub\s+part\s+(\w+)\s*:\s*((?:\w+::)*\w+)[^{]*\{", text):
            device = match.group(2).rpartition("::")[2]
            parts[match.group(1)] = (device, _balanced_block(text, match.end() - 1)[0])
    return devices, parts


def device_pins(block: str) -> dict[str | None, dict[str, str]]:
    """{variant or None: {pad: pin}} from a device's pins blocks."""
    found = {}
    for match in re.finditer(r"\bpins(?:\[(\w+)\])?\s*\{", block):
        body = _balanced_block(block, match.end() - 1)[0]
        pads = {}
        for pin in PIN.finditer(body):
            for pad in pin.group(2).replace(",", " ").split():
                pads[pad] = pin.group(1)
        found[match.group(1)] = pads
    return found


def entries(block: str) -> list[tuple[str, str]]:
    found = []
    for match in re.finditer(r"\b(primary|alt)\s*\{", block):
        fields = dict(_string_fields(_balanced_block(block, match.end() - 1)[0]))
        found.append((fields.get("mfr"), fields.get("mpn")))
    return found


def sections(text: str) -> dict[str, str]:
    parts = re.split(r"^## (.+)$", text, flags=re.M)
    return {parts[i].strip(): parts[i + 1] for i in range(1, len(parts) - 1, 2)}


def table(body: str) -> list[dict[str, str]]:
    lines = [l.strip() for l in body.splitlines() if l.strip().startswith("|")]
    if len(lines) < 2:
        return []
    header = [c.strip() for c in lines[0].strip("|").split("|")]
    rows = []
    for line in lines[2:]:
        cells = [c.strip() for c in line.strip("|").split("|")]
        rows.append(dict(zip(header, cells)))
    return rows


def tables(body: str) -> list[list[dict[str, str]]]:
    """Every table of a section, each as its rows."""
    found, block = [], []
    for line in [*body.splitlines(), ""]:
        if line.strip().startswith("|"):
            block.append(line)
        elif block:
            found.append(table("\n".join(block)))
            block = []
    return found


def cited_pages(text: str) -> list[int]:
    """Every page number a text cites; a range gives both of its ends."""
    return [int(n) for match in PAGES.finditer(text) for n in re.findall(r"\d+", match.group(1))]


_COUNTED: dict[Path, int | None] = {}


def pdf_page_count(path: Path) -> int | None:
    """The PDF's page count as `pdfinfo` reads it, or None when it cannot be read."""
    if path not in _COUNTED:
        _COUNTED[path] = None
        if shutil.which("pdfinfo"):
            run = subprocess.run(["pdfinfo", str(path)], capture_output=True, text=True)
            found = re.search(r"^Pages:\s+(\d+)\s*$", run.stdout, re.M)
            if run.returncode == 0 and found:
                _COUNTED[path] = int(found.group(1))
    return _COUNTED[path]


def outside(pages: list[int], count: int) -> list[int]:
    return sorted({n for n in pages if not 1 <= n <= count})


def library(identity: dict, dirs: dict[str, Path], lcsc: dict[tuple[str, str], str],
            problems: list[str]) -> tuple[str, dict[str | None, dict[str, str]]] | None:
    """Check device, parts and identities against the library. (device, its pins blocks), or None."""
    package, _, device = identity.get("device", "").partition("::")
    if package not in dirs:
        problems.append(f"no library package {package!r}")
        return None
    devices, parts = declarations(dirs[package])
    if device not in devices:
        problems.append(f"{package} declares no device {device}")
        return None
    if "parts_pattern" in identity:
        names = [p for p in parts if re.fullmatch(identity["parts_pattern"], p)]
    else:
        names = []
        for name in identity.get("parts", []):
            pkg, _, part = name.partition("::")
            if pkg != package or part not in parts:
                problems.append(f"no part {name}")
            else:
                names.append(part)
    if not names:
        problems.append("the note covers no part")
    for name in names:
        if parts[name][0] != device:
            problems.append(f"{name} instantiates {parts[name][0]}, not {device}")
    avl = {e for name in names for e in entries(parts[name][1])}
    identities = identity.get("identities")
    if not isinstance(identities, list) or not identities:
        problems.append(f"{package}::{device}: `identities` names no manufacturer part")
        identities = []
    for ident in identities:
        if not isinstance(ident, dict) or not ident.get("mfr") or not (ident.get("mpn") or ident.get("mpn_pattern")):
            problems.append(f"{package}::{device}: an identity needs `mfr` and `mpn` or `mpn_pattern`")
            continue
        if "mpn_pattern" in ident:
            hits = [e for e in avl if e[0] == ident.get("mfr") and re.fullmatch(ident["mpn_pattern"], e[1] or "")]
            if not hits:
                problems.append(f"no {ident.get('mfr')} entry matches {ident['mpn_pattern']}")
            continue
        key = (ident.get("mfr"), ident.get("mpn"))
        if key not in avl:
            problems.append(f"{key[0]} {key[1]} is not an entry of the listed parts")
        if ident.get("lcsc") and lcsc.get(key) != ident["lcsc"]:
            problems.append(f"{key[1]}: lcsc {ident['lcsc']}, but lcsc_map.json maps {lcsc.get(key)}")
    return device, device_pins(devices[device])


def noted_pins(rows: list[dict[str, str]], problems: list[str]) -> dict[str, str]:
    noted = {}
    for row in rows:
        for pad in PAD.findall(row.get("Pad", "")):
            if pad in noted:
                problems.append(f"pad {pad} is listed twice")
            noted[pad] = row.get("Library pin", "").strip("` ")
    return noted


def compare_pins(noted: dict[str, str], pins: dict[str | None, dict[str, str]], variants: list,
                 device: str, problems: list[str]) -> None:
    for variant in variants:
        expected = pins.get(variant)
        if expected is None:
            problems.append(f"{device} has no pins block for variant {variant}")
            continue
        if noted != expected:
            order = lambda p: (len(p), p)
            for pad in sorted(set(expected) - set(noted), key=order):
                problems.append(f"pad {pad} ({expected[pad]}) is missing from the pin table")
            for pad in sorted((p for p in noted if p in expected and noted[p] != expected[p]), key=order):
                problems.append(f"pad {pad} is {expected[pad]} in the library, {noted[pad]} in the note")
            for pad in sorted(set(noted) - set(expected), key=order):
                problems.append(f"pad {pad} is not a pad of {device}")


def check(path: Path, dirs: dict[str, Path], lcsc: dict[tuple[str, str], str]) -> list[str]:
    """The problems of one `part-note/1` note."""
    text = path.read_text(encoding="utf-8")
    problems = []
    if "<!--" in text:
        problems.append("a template comment is left")
    body = sections(text)
    found = re.search(r"```json\n(.*?)\n```", body.get("Identity", ""), re.S)
    if not found:
        return problems + ["no JSON block under Identity"]
    try:
        identity = json.loads(found.group(1))
    except ValueError as error:
        return problems + [f"Identity JSON: {error}"]
    if identity.get("schema") != "part-note/1":
        problems.append("schema is not part-note/1")
    if re.search(r'"<[^"]*>"', found.group(1)):
        problems.append("a <placeholder> is left in Identity")

    lib = library(identity, dirs, lcsc, problems)
    if lib is None:
        return problems
    device, pins = lib

    counts: dict[str, int] = {}
    for source in identity.get("sources", []):
        if not str(source.get("url", "")).startswith("https://"):
            problems.append(f"source {source.get('id')}: no https URL")
        sha = source.get("sha256") or ""
        if not re.fullmatch(r"[0-9a-f]{64}", sha):
            problems.append(f"source {source.get('id')}: no SHA-256")
        if source.get("local"):
            local = ROOT / source["local"]
            if not local.is_file():
                problems.append(f"source {source.get('id')}: {source['local']} does not exist")
            elif hashlib.sha256(local.read_bytes()).hexdigest() != sha:
                problems.append(f"source {source.get('id')}: {source['local']} does not hash to {sha}")
            elif local.suffix.lower() == ".pdf":
                count = pdf_page_count(local)
                if count is None:
                    problems.append(f"source {source.get('id')}: cannot count the pages of {source['local']} (pdfinfo)")
                else:
                    counts[source.get("id")] = count
    source_ids = {source.get("id") for source in identity.get("sources", [])}

    compare_pins(noted_pins(table(body.get("Pins", "")), problems), pins, identity.get("variants") or [None],
                 device, problems)

    cite = re.compile(r"\b(\w+) pp?\. ?\d")
    for name in CITED:
        if name not in body:
            problems.append(f"no section {name}")
            continue
        for row in table(body[name]):
            source = row.get("Source", "")
            ids = cite.findall(source)
            if not ids:
                problems.append(f"{name}: a row cites no page: {' | '.join(row.values())[:80]}")
            elif not set(ids) <= source_ids:
                problems.append(f"{name}: cites an unknown source in {source!r}")

    # Pages, anywhere in the note. A citation belongs to the source named just before it. One with
    # no name continues the citation before it (`ds p. 5, p. 14`), or belongs to the note's only
    # source; otherwise it is left alone, since which document it means is not known.
    only = next(iter(source_ids)) if len(source_ids) == 1 else None
    named = re.compile(r"(?:\b(\w+) )?" + PAGES.pattern)
    bad: dict[str, set[int]] = {}
    for line in text.splitlines():
        current, end = only, 0
        for match in named.finditer(line):
            if match.group(1) in source_ids:
                current = match.group(1)
            elif not re.fullmatch(r"\s*(?:[,;]|and)\s*", line[end:match.start()]):
                current = only
            end = match.end()
            if current in counts:
                bad.setdefault(current, set()).update(outside(cited_pages(match.group(0)), counts[current]))
    for source, pages in sorted(bad.items()):
        if pages:
            listed = ", ".join(f"p. {n}" for n in sorted(pages))
            problems.append(f"source {source} has {counts[source]} pages, and the note cites {listed}")
    return problems


def digest_parts(text: str) -> tuple[str, dict[int, str], list[str]]:
    """(the text before the first section, {section number: body}, problems of the heading sequence)."""
    parts = re.split(r"^## (.+)$", text, flags=re.M)
    body, problems, seen = {}, [], []
    for i in range(1, len(parts) - 1, 2):
        seen.append(parts[i].strip())
        found = re.fullmatch(r"(\d+)\. (.+)", parts[i].strip())
        if found and int(found.group(1)) < len(HEADINGS) and HEADINGS[int(found.group(1))] == found.group(2):
            body.setdefault(int(found.group(1)), parts[i + 1])
    expected = [f"{n}. {heading}" for n, heading in enumerate(HEADINGS)]
    if seen != expected:
        missing = [h for h in expected if h not in seen]
        extra = [h for h in seen if h not in expected]
        for heading in missing:
            problems.append(f"no section `## {heading}`")
        for heading in extra:
            problems.append(f"`## {heading}` is not a section of pdf-digest/1")
        if not missing and not extra:
            problems.append("the sections are out of order or repeated")
    return parts[0], body, problems


def value_index(body: dict[int, str]) -> str:
    """Section 5: every value in a value column of the other sections' tables, sorted by value."""
    rows = []
    for number in sorted(body):
        if number in (PAGE_MAP, VALUE_INDEX, GAPS):
            continue
        for rows_of in tables(body[number]):
            for row in rows_of:
                cells = list(row.values())
                pages = ", ".join(match.group(0) for match in PAGES.finditer(" | ".join(cells)))
                for column in VALUE_COLUMNS:
                    value = row.get(column, "").strip()
                    if not value or set(value) <= set("—–-"):
                        continue
                    first = re.search(r"[-+]?\d+(?:\.\d+)?", value.replace("−", "-"))
                    key = (float(first.group(0)) if first else float("inf"), value, number, cells[0], column)
                    rows.append((key, f"| {value} | {row.get('Unit', '')} | {cells[0]} | {column} | {number} | {pages} |"))
    if not rows:
        return NO_VALUES
    return "\n".join([INDEX_HEADER, *(line for _, line in sorted(rows))])


def evidence_document(record: str, sha: str) -> tuple[bool, int | None]:
    """Whether an `.evidence.md` record gives this SHA-256 as a document's own, and the page count
    it gives for that document.

    A record also holds hashes of other things (a footprint the drawing was compared with, an
    archive the PDF came in), so the hash counts only where the record marks a document:

    - a table row with a `Pages` cell, the hash in its `SHA-256` cell; the row's count is the
      document's;
    - a `- SHA-256:` field (also `Original PDF`, `PDF`, `Datasheet`, `Drawing` or `Document
      SHA-256`). The count is then the one page count before the first `##`, and only when the
      record marks no other document that way."""
    for rows in tables(record):
        for row in rows:
            if "Pages" in row and sha in row.get("SHA-256", ""):
                pages = row["Pages"].strip()
                return True, int(pages) if pages.isdigit() else None
    fields = set(DOCUMENT_SHA.findall(record))
    if sha not in fields:
        return False, None
    stated = set(re.findall(r"\b(?:Pages: |pages: )(\d+)\b|\b(\d+) pages?\b", record.split("\n## ")[0]))
    numbers = {int(a or b) for a, b in stated}
    return True, numbers.pop() if len(fields) == 1 and len(numbers) == 1 else None


def other_documents(text: str, docs: Path, own: str, problems: list[str]) -> str:
    """Check each citation of another document of the package against that document's pages.
    Returns the text without those citations, so their numbers are not held to this document's."""
    bad: dict[str, set[int]] = {}
    for match in OTHER_DOCUMENT.finditer(text):
        name = match.group(1)
        if name == own:
            continue
        pages = [int(n) for n in re.findall(r"\d+", match.group(2))]
        count = None
        if (docs / name).is_file():
            count = pdf_page_count(docs / name)
        elif (docs / (name[:-4] + ".digest.md")).is_file():
            try:  # a document that is not shipped: its own digest declares the count
                sibling = (docs / (name[:-4] + ".digest.md")).read_text(encoding="utf-8")
                count = json.loads(re.search(r"```json\n(.*?)\n```", sibling, re.S).group(1))["source"]["pages"]
            except (AttributeError, KeyError, TypeError, ValueError):
                count = None
        if not isinstance(count, int):
            bad.setdefault(name, set())
        else:
            wrong = outside(pages, count)
            if wrong:
                problems.append(f"{name} has {count} pages, and the digest cites "
                                + ", ".join(f"page {n}" for n in wrong) + " of it")
    for name in sorted(bad):
        problems.append(f"the digest cites pages of {name}, whose page count cannot be read "
                        f"(no such PDF or digest in docs/, or pdfinfo is missing)")
    # The document's own name with `page N` is a citation of this document: read it as `pp. N`.
    return OTHER_DOCUMENT.sub(lambda m: f"`{own}` pp. {m.group(2)}" if m.group(1) == own else f"`{m.group(1)}`", text)


def check_digest(path: Path, dirs: dict[str, Path], lcsc: dict[tuple[str, str], str],
                 package_root: Path | None = None) -> list[str]:
    """The problems of one `pdf-digest/1` digest. `package_root` is the package its evidence is in:
    by default the package whose `docs/` holds the file."""
    text = path.read_text(encoding="utf-8")
    problems = []
    if "<!--" in text:
        problems.append("a template comment is left")
    if "![" in text:
        problems.append("a digest holds no image (section 4.1 rule 5)")
    top, body, order = digest_parts(text)
    found = re.search(r"```json\n(.*?)\n```", top, re.S)
    if not found:
        return problems + ["no JSON header before the first section"]
    try:
        header = json.loads(found.group(1))
    except ValueError as error:
        return problems + [f"header JSON: {error}"]
    if re.search(r'"<[^"]*>"', found.group(1)):
        problems.append("a <placeholder> is left in the header")
    if header.get("schema") != "pdf-digest/1":
        problems.append("schema is not pdf-digest/1")
    status = header.get("status")
    if status not in ("draft", "reviewed"):
        problems.append("status is neither draft nor reviewed")
    if header.get("class") not in CLASS_REQUIRED:
        problems.append(f"class is not one of {', '.join(CLASS_REQUIRED)}")
    conditional = set()
    for cls, (field, number, meaning) in CONDITIONAL.items():
        if header.get("class") == cls:
            if not isinstance(header.get(field), bool):
                problems.append(f"class {cls} needs `{field}`: true or false ({meaning})")
            elif header[field]:
                conditional.add(number)
        elif field in header:
            problems.append(f"`{field}` is a field of class {cls} only")
    if "sources" in header:
        problems.append("a digest has one `source`, not `sources` (one file per document)")
    extracted = header.get("extracted") or {}
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(extracted.get("date", ""))) or not extracted.get("extractor"):
        problems.append("`extracted` needs a date (YYYY-MM-DD) and an extractor")
    reviewed = header.get("reviewed") or {}
    if status == "reviewed" and (
            not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(reviewed.get("date", ""))) or not reviewed.get("reviewer")):
        problems.append("a reviewed digest names its reviewer and the date")
    if status == "draft" and reviewed:
        problems.append("a draft has no `reviewed` entry")

    # Identity: one device, or one identity block per device.
    blocks = header.get("devices") if "devices" in header else [header]
    if not isinstance(blocks, list) or not blocks:
        problems.append("`devices` lists no device")
        blocks = []
    libraries = {}
    for block in blocks:
        lib = library(block, dirs, lcsc, problems)
        if lib is not None:
            libraries[block["device"]] = (lib[0], lib[1], block.get("variants") or [None])

    # Validity (section 5.1) and the page count (section 11.3).
    source = header.get("source") if isinstance(header.get("source"), dict) else {}
    for field in ("title", "revision"):
        if not source.get(field):
            problems.append(f"source: no {field}")
    if not str(source.get("url", "")).startswith("https://"):
        problems.append("source: no https URL")
    sha = source.get("sha256") or ""
    if not re.fullmatch(r"[0-9a-f]{64}", sha):
        problems.append("source: no SHA-256")
    declared = source.get("pages")
    if not isinstance(declared, int) or isinstance(declared, bool) or declared < 1:
        problems.append("source: `pages` is not a page count")
        declared = None
    if package_root is None:
        package_root = path.resolve().parent.parent
        if not (package_root / "cohdl.toml").is_file():
            problems.append("a digest lives in its package's docs/ directory")
    evidence = str(source.get("evidence") or "")
    count = None  # the page count every citation is held to
    if not evidence.startswith("docs/") or ".." in Path(evidence).parts:
        problems.append("source: `evidence` is not a docs/ path of the package")
    elif not (package_root / evidence).is_file():
        problems.append(f"source: {evidence} does not exist in the package")
    else:
        file = package_root / evidence
        if evidence.lower().endswith(".pdf"):
            if hashlib.sha256(file.read_bytes()).hexdigest() != sha:
                problems.append(f"source: {evidence} does not hash to {sha}")
            else:
                count = pdf_page_count(file)
                if count is None:
                    problems.append(f"source: cannot count the pages of {evidence} (pdfinfo)")
                elif declared is not None and declared != count:
                    problems.append(f"source: `pages` is {declared}, but {evidence} has {count} pages")
        elif evidence.endswith(".evidence.md"):
            record = file.read_text(encoding="utf-8")
            marked, count = evidence_document(record, sha) if sha else (False, None)
            if not marked:
                problems.append(f"source: {evidence} does not record SHA-256 {sha} as a document's own "
                                "(a `SHA-256:` field, or a table row with `Pages`)")
            else:
                if count is None:
                    problems.append(f"source: {evidence} does not record the document's page count")
                elif declared is not None and declared != count:
                    problems.append(f"source: `pages` is {declared}, but {evidence} records {count} pages")
        else:
            problems.append("source: `evidence` is neither a PDF nor an .evidence.md record")
        readme = package_root / "docs/README.md"
        if readme.is_file() and sha:
            rows = [line for line in readme.read_text(encoding="utf-8").splitlines()
                    if re.search(rf"(?<![\w.-]){re.escape(Path(evidence).name)}(?![\w-])", line) and re.search(r"(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])", line)]
            if any(sha not in line for line in rows):
                problems.append(f"docs/README.md gives another SHA-256 for {Path(evidence).name}")

    # Sections.
    problems.extend(order)
    required = CORE | CLASS_REQUIRED.get(header.get("class"), set()) | conditional
    for number, content in sorted(body.items()):
        name = f"section {number} ({HEADINGS[number]})"
        stripped = content.strip()
        if NOT_EXTRACTED in content and status != "draft":
            problems.append(f"{name}: `{NOT_EXTRACTED}` is only for a draft")
        if stripped.startswith("Not applicable"):
            if not NOT_APPLICABLE.fullmatch(stripped):
                problems.append(f"{name}: `Not applicable` needs `: <reason> (p. N)`")
            if number in required:
                problems.append(f"{name} is required for class {header.get('class')} and cannot be `Not applicable`")
        elif not stripped:
            problems.append(f"{name} is empty")
        if number not in (PAGE_MAP, VALUE_INDEX):
            for rows in tables(content):
                for row in rows:
                    if not cited_pages(" | ".join(row.values())):
                        problems.append(f"{name}: a row cites no page: {' | '.join(row.values())[:80]}")

    # Pages: every citation, wherever it is, and the page map.
    limit = count if count is not None else declared
    own_text = other_documents(text[found.end():], path.resolve().parent if package_root is None
                               else package_root / "docs", Path(evidence).name, problems)
    if limit is not None:
        bad = outside(cited_pages(own_text), limit)
        if bad:
            problems.append(f"the document has {limit} pages, and the digest cites {', '.join(f'p. {n}' for n in bad)}")
        page_map = body.get(PAGE_MAP, "")
        if NOT_EXTRACTED not in page_map:
            mapped: list[int] = []
            for rows in tables(page_map):
                for row in rows:
                    cell = next(iter(row.values()), "")
                    span = re.fullmatch(r"(\d+)(?:\s?[–-]\s?(\d+))?", cell.strip())
                    if not span:
                        problems.append(f"page map: {cell!r} is not a page or a page range")
                        continue
                    mapped.extend(range(int(span.group(1)), int(span.group(2) or span.group(1)) + 1))
            if sorted(mapped) != list(range(1, limit + 1)):
                missing = sorted(set(range(1, limit + 1)) - set(mapped))
                extra = sorted({n for n in mapped if not 1 <= n <= limit or mapped.count(n) > 1})
                detail = "; ".join(filter(None, [
                    "missing " + ", ".join(map(str, missing)) if missing else "",
                    "not a page, or mapped twice: " + ", ".join(map(str, extra)) if extra else ""]))
                problems.append(f"page map: it does not hold each of pages 1..{limit} once ({detail})")

    # Section 5 is generated, never written.
    if VALUE_INDEX in body and body[VALUE_INDEX].strip() != value_index(body):
        problems.append("section 5 (Value index) is not what the other sections give: run `part_notes.py index`")

    # Section 8: the pin tables. Without sub-headings, one table for every listed variant. With
    # them, `### [<package>::<DEVICE>] [<VARIANT>, ...]` names what each table is.
    pinout = body.get(PINOUT, "")
    checked: set[tuple[str, str | None]] = set()
    pieces = re.split(r"^### (.+)$", pinout, flags=re.M)
    labelled = [(pieces[i].strip(), pieces[i + 1]) for i in range(1, len(pieces) - 1, 2)]
    for label, content in [("", pieces[0]), *labelled]:
        rows = [row for rows in tables(content) for row in rows if "Pad" in row and "Library pin" in row]
        if not rows:
            continue
        words = label.replace("`", "").replace(",", " ").split()
        names = [w for w in words if "::" in w]
        named = [w for w in words if "::" not in w]
        name = names[0] if names else next(iter(libraries)) if len(libraries) == 1 else None
        if name not in libraries:
            if len(libraries) == len(blocks):
                problems.append(f"pin table {label!r}: which device it is for is not stated")
            continue
        device, pins, variants = libraries[name]
        targets = variants if not label else named or [None]
        compare_pins(noted_pins(rows, problems), pins, targets, device, problems)
        checked.update((name, v) for v in targets)
    for name, (device, pins, variants) in libraries.items():
        for variant in variants:
            if (name, variant) not in checked and (status == "reviewed" or NOT_EXTRACTED not in pinout):
                problems.append(f"section 8 has no pin table for {name}" + (f" {variant}" if variant else ""))
    return problems


def write_index(path: Path) -> bool:
    """Replace a digest's section 5 with the generated index. False when it has no section 5."""
    text = path.read_text(encoding="utf-8")
    _, body, _ = digest_parts(text)
    heading = f"## {VALUE_INDEX}. {HEADINGS[VALUE_INDEX]}"
    start = text.find(heading + "\n")
    if VALUE_INDEX not in body or start < 0:
        return False
    start += len(heading)  # the section's body starts at the end of the heading's line
    path.write_text(text[:start] + "\n\n" + value_index(body) + "\n\n" + text[start + len(body[VALUE_INDEX]):],
                    encoding="utf-8")
    return True


def schema_of(path: Path) -> str | None:
    found = re.search(r'"schema"\s*:\s*"([^"]*)"', path.read_text(encoding="utf-8"))
    return found.group(1) if found else None


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    c = sub.add_parser("check")
    c.add_argument("notes", nargs="*", type=Path)
    i = sub.add_parser("index")
    i.add_argument("digests", nargs="+", type=Path)
    args = parser.parse_args(argv)
    if args.command == "index":
        failed = [str(d) for d in args.digests if not write_index(d)]
        for name in failed:
            print(f"{name}: no section 5 to write", file=sys.stderr)
        return 1 if failed else 0
    notes = args.notes or sorted([*NOTES.glob("*/*.md"), *NOTES.glob("@*/*/*.md"),
                                  *LIB.glob("*/docs/*.digest.md"), *LIB.glob("@*/*/docs/*.digest.md")])
    dirs = package_dirs()
    rows = json.loads((ROOT / "tools/sourcing_data/lcsc_map.json").read_text(encoding="utf-8"))["rows"]
    lcsc = {(row["mfr"], row["mpn"]): row["pn"] for row in rows}
    failed = 0
    for note in notes:
        digest = note.name.endswith(".digest.md") or schema_of(note) == "pdf-digest/1"
        problems = (check_digest if digest else check)(note, dirs, lcsc)
        failed += bool(problems)
        for problem in problems:
            print(f"{note}: {problem}", file=sys.stderr)
    print(f"{len(notes) - failed} of {len(notes)} notes pass")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
