"""What a generated evidence record says about its datasheet PDFs, shipped or not.

A generator's data gives each sheet a SHA-256 and a byte count. When the sheet's PDF ships in
the package (`docs/pdf-digest.md` Rule B, `LIBRARY.md` section 2), the data also names the file
under the package's `docs/`. The generators use this module so that a record never says "not
committed" of a file that is there, and never names a file that is absent or different.
"""

from __future__ import annotations

import hashlib
import re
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
           "Each file is the document as fetched, unmodified. Pages and the creation date are the PDF's own "
           "(`pdfinfo`); the revision marks and dates are every one a search of its text layer found (`pdftotext`), "
           "not a reading of which is current.", "",
           "| File | MPNs | Pages | PDF created | Revision marks and dates in the text | Bytes | SHA-256 |",
           "|---|---|---:|---|---|---:|---|"]
    for name, (d, mpns) in rows.items():
        marks = ", ".join(d["revisions"]) or "none found"
        out.append(f"| `{name}` | {', '.join(mpns)} | {d['pages']} | {d['pdf_created']} | {marks} | "
                   f"{d['bytes']} | `{d['sha256']}` |")
    return out
