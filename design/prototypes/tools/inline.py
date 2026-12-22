#!/usr/bin/env python3
"""Inlines a generated land drawing into a prototype page.

A drawing has to be inline SVG: an <img> cannot inherit the stylesheet's inks,
and giving the file its own <style> would duplicate the tokens. So the page
carries a marker, and this script fills it from img/land/. It is idempotent --
run it again after regenerating a drawing and the page updates in place.

    <!--#land NAME--><!--#/land-->

Usage: python3 -I tools/inline.py <page.html>...
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAT = re.compile(r"<!--#land ([A-Za-z0-9_.]+)-->(?:.*?)<!--#/land-->", re.S)


def fill(m: "re.Match[str]") -> str:
    svg = (ROOT / "img" / "land" / f"{m.group(1)}.svg").read_text().rstrip("\n")
    return f"<!--#land {m.group(1)}-->{svg}<!--#/land-->"


for arg in sys.argv[1:]:
    page = pathlib.Path(arg)
    src = page.read_text()
    out = PAT.sub(fill, src)
    if out != src:
        page.write_text(out)
    print(f"{page}: {len(PAT.findall(out))} drawing(s)")
