#!/usr/bin/env python3
"""Marks where a footprint identifier may break.

A land name is one word to a line breaker, so a 112px cell either clips it or
breaks it anywhere -- which is how SOP8P65X490X110N came out as
"SOP8P65X490X1 / 10N" and FP_Murata_BLM15PD_1005Metric left "ic" alone on a
line (CHECKLIST K9, gate 3). A number split across two lines is a different
number, so the break points are the name's own joints, and only those:

    * after every "_"
    * before a letter that follows a digit -- the start of an IPC token
      (SOP8 | P65 | X490 | X110 | N)

and nowhere else. `<wbr>` is the markup for "you may break here"; the
stylesheet asks for no other opportunity. Idempotent: it strips the <wbr>s it
finds before it inserts them, so re-running it after an edit is safe.

Two places carry such a name: a plate cell (`.landcell__name`) and the title a
footprint page is named by (`.fphead h1`). The second one holds at the names
these pages ship -- SOP8P65X490X110N sets on one line at 1440 and at 390 --
but lib/'s longest is 66 characters, and that one broke "T10X16 / _P0_35" and
"ER_OFF / CENTER" there before this ran over it.

The real app computes this at render time from the same rule (SPEC.md).

Usage: python3 -I tools/wbr.py <page.html>...
"""
import pathlib
import re
import sys

CELL = re.compile(r'(class="landcell__name"[^>]*>)(.*?)(</span>)', re.S)
TITLE = re.compile(r'(class="[^"]*fphead[^"]*">\s*<h1[^>]*>)(.*?)(</h1>)', re.S)
WBR = re.compile(r"<wbr\s*/?>")


def breaks(name: str) -> str:
    out = []
    for i, ch in enumerate(name):
        out.append(ch)
        nxt = name[i + 1] if i + 1 < len(name) else ""
        if ch == "_" and nxt:
            out.append("<wbr>")
        elif ch.isdigit() and nxt.isalpha():
            out.append("<wbr>")
    return "".join(out)


def mark(m: "re.Match[str]") -> str:
    return m.group(1) + breaks(WBR.sub("", m.group(2))) + m.group(3)


for arg in sys.argv[1:]:
    page = pathlib.Path(arg)
    src = page.read_text()
    out = TITLE.sub(mark, CELL.sub(mark, src))
    if out != src:
        page.write_text(out)
    n = len(CELL.findall(out)) + len(TITLE.findall(out))
    print(f"{page}: {n} identifier(s)")
