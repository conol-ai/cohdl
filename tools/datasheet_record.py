"""What a generated evidence record says about its datasheet PDFs, shipped or not.

A generator's data gives each sheet a SHA-256 and a byte count. When the sheet's PDF ships in
the package (`docs/pdf-digest.md` Rule B, `LIBRARY.md` section 2), the data also names the file
under the package's `docs/`. The generators use this module so that a record never says "not
committed" of a file that is there, and never names a file that is absent or different.
"""

from __future__ import annotations

import hashlib
import re
import subprocess
from pathlib import Path

NAME = re.compile(r"[a-z0-9][a-z0-9.-]*\.pdf")
NOT_COMMITTED = "The PDFs are not committed; the SHA-256 below identifies each one."
COMMITTED = ('The PDFs are in this directory as fetched, the copies LCSC serves; "PDF files" below names each '
             "one, and its SHA-256 identifies it.")
SOME = ('Some of the PDFs are in this directory as fetched, the copies LCSC serves; "PDF files" below names '
        "them. The others are not committed. The SHA-256 identifies each one.")


def sentence(sheets: list[dict]) -> str:
    """The record's statement about the PDFs of `sheets` (each a datasheet entry of the data)."""
    shipped = sum(1 for d in sheets if d.get("file"))
    return COMMITTED if shipped == len(sheets) else SOME if shipped else NOT_COMMITTED


def attach(sheet: dict) -> list[str]:
    """The `#[doc]` line a part gets for its sheet's PDF, if the PDF ships."""
    return [f'#[doc("docs/{sheet["file"]}")]'] if sheet.get("file") else []


def verify(tool: str, docs: Path, sheets: list[dict]) -> None:
    """Fail closed unless every named file is under `docs` with the recorded bytes and SHA-256,
    one name per document and one document per name."""
    names: dict[str, str] = {}
    files: dict[str, str] = {}
    for d in sheets:
        name = d.get("file")
        if name is None:
            continue
        if not NAME.fullmatch(name):
            raise SystemExit(f"{tool}: {name!r} is not a PDF file name")
        if names.setdefault(name, d["sha256"]) != d["sha256"] or files.setdefault(d["sha256"], name) != name:
            raise SystemExit(f"{tool}: {name} and SHA-256 {d['sha256']} do not name each other alone")
        path = docs / name
        if not path.is_file():
            raise SystemExit(f"{tool}: {path} is named by the data and is not there")
        content = path.read_bytes()
        if len(content) != d["bytes"] or hashlib.sha256(content).hexdigest() != d["sha256"]:
            raise SystemExit(f"{tool}: {path} is not the document the data records "
                             f"({d['bytes']} B, SHA-256 {d['sha256']})")


def files_section(sheets: list[tuple[str, dict]]) -> list[str]:
    """The "PDF files" section: one row per shipped document, with the MPNs it covers.

    `sheets` is (MPN, datasheet entry) in the record's order. Empty when no PDF ships.
    """
    rows: dict[str, tuple[dict, list[str]]] = {}
    for mpn, d in sheets:
        if d.get("file"):
            rows.setdefault(d["file"], (d, []))[1].append(mpn)
    if not rows:
        return []
    out = ["", "## PDF files", "",
           "Each file is the document as fetched, unmodified.", "",
           "- **Pages, PDF created**: the PDF's own (`pdfinfo -isodates`), the creation time with the UTC offset "
           "the file records. It is when the file was made, not when the document was released.",
           "- **Revision, Released**: the document's own mark, read on the page named (the footer of page 1 "
           "unless the cell names another) and checked against a render of that part of the page. A footer of the form `J,Sep,2016` is recorded as revision J, released "
           "Sep,2016. \"not printed\" means the document prints no release date.",
           "- **All marks in the text layer**: every revision mark and date a search of the whole text found "
           "(`pdftotext`). It includes marks of attached documents and marks that are in the text layer and "
           "not visible on the page; it is not a reading of which is current.", "",
           "| File | MPNs | Pages | PDF created | Revision | Released | All marks in the text layer | Bytes | SHA-256 |",
           "|---|---|---:|---|---|---|---|---:|---|"]
    for name, (d, mpns) in rows.items():
        page = "" if d["revision_page"] == 1 else f" (p. {d['revision_page']})"
        out.append(f"| `{name}` | {', '.join(mpns)} | {d['pages']} | {d['pdf_created']} | {d['revision']}{page} | "
                   f"{d['released'] or 'not printed'} | {', '.join(d['text_marks']) or 'none found'} | "
                   f"{d['bytes']} | `{d['sha256']}` |")
    return out


# What poppler reports of a PDF. The generators do not call these; the data records their results,
# and tools/tests/test_datasheet_record.py compares the two.

_MONTH = "Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec"
MARK = re.compile(
    rf"\b(?:Rev|REV)(?:ision|ISION)?(?![A-Za-z])\.?\s*[:.]?\s*(?:- )?(?:\d[\w.-]*|[A-Z]\b)"   # Rev:2.0, Rev. C, Rev. - 2.1
    rf"|\b\d{{5}}\.R\d+ \d{{1,2}}/\d{{2}}\b"                                              # 05094.R8 10/12
    rf"|\bv\.\d+\b"                                                                      # v.6
    rf"|\b(?:[A-Z],)?(?:\d{{1,2}}[- ])?(?:{_MONTH})[a-z]*\.?[ ,-]+(?:\d{{1,2}},? ?)?(?:(?:19|20)\d\d|\d\d)\b")


def pdf_facts(path: Path) -> tuple[str, int]:
    """(creation time with the file's own UTC offset, page count), as `pdfinfo -isodates` prints them."""
    info = subprocess.run(["pdfinfo", "-isodates", str(path)], capture_output=True, text=True, check=True).stdout
    created = re.search(r"^CreationDate:\s*(\S+)", info, re.M)
    return created[1] if created else raw_creation_date(path), int(re.search(r"^Pages:\s*(\d+)", info, re.M)[1])


def raw_creation_date(path: Path) -> str:
    """The file's `/CreationDate`, written as `pdfinfo -isodates` writes one.

    A poppler that cannot follow a damaged cross-reference table prints no creation date
    (24.02 on `vishay-si2301cds-t1-ge3.pdf`, which 26.06 reads), so the date must not depend on it.
    """
    found = re.search(rb"/CreationDate\s*\(D:(\d{4})(\d\d)(\d\d)(\d\d)(\d\d)(\d\d)(?:([Zz])|([+-]\d\d)'?(\d\d)?)?",
                      path.read_bytes())
    if not found:
        raise ValueError(f"{path.name}: no creation date")
    y, mo, d, h, mi, s, zulu, hours, minutes = (g.decode() if g else "" for g in found.groups())
    zone = "Z" if zulu else hours + (f":{minutes}" if minutes not in ("", "00") else "")
    return f"{y}-{mo}-{d}T{h}:{mi}:{s}{zone}"


def pdf_pages(path: Path) -> list[str]:
    """The text layer of each page (`pdftotext -layout`)."""
    text = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, check=True).stdout
    return text.split("\f")[:-1] if text.endswith("\f") else text.split("\f")


def text_marks(pages: list[str]) -> list[str]:
    """Every distinct revision mark and date in the text, in order of first appearance."""
    out: list[str] = []
    for hit in MARK.finditer("\n".join(pages)):
        mark = " ".join(hit.group(0).split()).rstrip(".,-")
        if mark not in out:
            out.append(mark)
    return out
