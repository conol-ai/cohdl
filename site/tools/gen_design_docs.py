#!/usr/bin/env python3
"""Generate the cohdl.org design-record pages from docs/design/.

Converts the language specification and every RFC (plus the GC-002 amendment)
from their Markdown sources into page bodies with front matter, VERBATIM — no
paraphrase. The shell around them (head, masthead, sidebar, pager, footer) is
the site's layouts', in site/_includes. Output is checked in; re-run after a
design-repo re-extract, from the repository root:

    python3 -I site/tools/gen_design_docs.py --pinned design/tools/phase4-generator-sources.txt
    python3 -I site/tools/gen_design_docs.py --pinned design/tools/phase4-generator-sources.txt --check

--pinned names pages whose words are held at an older revision of their
source (six, today: the site converts and does not re-publish, phase-four.md
section 1); each is written from `git show REV:docs/design/FILE`, every other
page from the checkout. A revision that cannot be read stops the run; the
checkout's newer text is never used in its place. That needs full history.

--check writes nothing: it generates into a scratch directory, compares the
two sets of names both ways and every byte, names each page that differs, is
missing or is not the generator's, and exits 1 if there is one.

--out DIR writes the fragments under DIR (as DIR/docs/...) instead of
site/content. Only there may --pinned be left out: every page is then today's
docs/design/, which would re-publish the six if it reached the site.

Emits, under site/content:
    docs/spec/index.html
    docs/rfcs/index.html
    docs/rfcs/<doc-stem>/index.html   (one per RFC + gc-002)

The converter handles exactly the Markdown subset the design documents use —
headings, paragraphs, bullet/ordered lists, tables, fenced code, inline
code/bold/italic (italic is rendered as the plain words: no italic face is
loaded) — and fails loudly on anything else, so a re-extract that
introduces a new construct cannot silently mis-render. Mentions of RFC-NNN /
GC-002 in prose (not code) are auto-linked to their pages; that is the one
deliberate addition to the verbatim text.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DESIGN = REPO / "docs" / "design"
CONTENT = REPO / "site" / "content"

SPEC_FILE = "10-language-specification.md"

# The language a fence names, as the site's build (site/highlight.mjs) knows it.
# The four `javascript` fences hold directory trees and a diagram, not JavaScript.
FENCES = {"cohdl": "cohdl", "toml": "toml", "json": "json", "bash": "sh", "sh": "sh", "rust": "rust",
          "typescript": "typescript", "markdown": "text", "text": "text", "javascript": "text"}

# Order defines the index and the prev/next pager chain.
RFC_FILES = [
    "rfc-001-units-as-types.md",
    "rfc-002-pin-connection-obligation.md",
    "rfc-003-trait-satisfaction.md",
    "rfc-004-drc-reclassification.md",
    "rfc-005-designator-allocation.md",
    "rfc-006-nested-fn-calls.md",
    "rfc-007-generics-over-specs.md",
    "rfc-008-pattern-matching.md",
    "rfc-009-fmt.md",
    "rfc-010-check-json.md",
    "rfc-011-error-registry.md",
    "rfc-012-intent-annotations.md",
    "rfc-013-layout-constraint.md",
    "rfc-014-lsp.md",
    "rfc-015-ipc2581.md",
    "rfc-016-modules.md",
    "rfc-017-library-registry.md",
    "rfc-018-footprint-format.md",
    "rfc-019-vscode-extension.md",
    "rfc-020-board-outline-dxf.md",
    "rfc-021-ipc7351-footprint-naming.md",
    "rfc-022-mount-hole.md",
    "rfc-023-non-circular-mount-hole.md",
    "rfc-024-instance-arrays.md",
    "rfc-025-rotated-pad-placements.md",
    "rfc-026-back-side-placement.md",
    "rfc-027-quilter-physics-constraints.md",
    "rfc-028-phys-attrs-on-fn-pin-params.md",
    "rfc-029-package-dependency-versioning.md",
    "rfc-030-registry-service.md",
    "rfc-031-silkscreen-graphics.md",
    "gc-002-amended-layout-door.md",
]

# One-line summaries: the index blurb and each page's meta description.
SUMMARIES = {
    SPEC_FILE: "The compiled statement of what the language is — every Accepted RFC folded into one document.",
    "rfc-001-units-as-types.md": "Engineering values are typed by unit: a closed set of primitive unit types, zero coercion, bare numbers rejected.",
    "rfc-002-pin-connection-obligation.md": "Every pin carries a connection obligation; required pins must be wired or explicitly declared nc by final assembly.",
    "rfc-003-trait-satisfaction.md": "Devices satisfy traits through explicit impl blocks with pin and spec mapping, checked at impl time — never structurally.",
    "rfc-004-drc-reclassification.md": "Structural mistakes move into the type system; residual DRC shrinks to four genuinely emergent whole-graph rules.",
    "rfc-005-designator-allocation.md": "Collision-free designator allocation as a pure function with checked injectivity, held stable across edits by design.lock.",
    "rfc-006-nested-fn-calls.md": "Sub-circuit fns compose by nesting; expansion is deterministic, with cycle detection.",
    "rfc-007-generics-over-specs.md": "Generic devices and fns parameterized over spec values, bounded by traits.",
    "rfc-008-pattern-matching.md": "Exhaustive pattern matching over a device family's structural variants.",
    "rfc-009-fmt.md": "One canonical rendering of every source file; cohdl fmt rewrites, and --check gates.",
    "rfc-010-check-json.md": "Structured, machine-readable diagnostics: one JSON document per check.",
    "rfc-011-error-registry.md": "A formal registry of stable diagnostic codes; a code is issued once and never reused.",
    "rfc-012-intent-annotations.md": "#[intent(\"...\")] attaches one opaque rationale string per declaration, with guaranteed zero effect on compilation.",
    "rfc-013-layout-constraint.md": "The door to physical design: layout {} constraints and #[placement_hint], emitted as layout.json.",
    "rfc-014-lsp.md": "cohdl lsp — the language server: live diagnostics, hover, definitions, references over stdio.",
    "rfc-015-ipc2581.md": "The IPC-2581 handoff document emitted by build --emit ipc2581 for layout partners.",
    "rfc-016-modules.md": "File-tree module paths, use imports, and cross-package pub enforcement.",
    "rfc-017-library-registry.md": "#[doc] reference documents, and footprint as a resolvable declaration kind rather than a string.",
    "rfc-018-footprint-format.md": "The pad/footprint split: a closed pad vocabulary, footprint bodies, and geometry projected into .kicad_mod and IPC-2581.",
    "rfc-019-vscode-extension.md": "A real installable VS Code extension: TextMate grammar plus a language client over cohdl lsp.",
    "rfc-020-board-outline-dxf.md": "Board outlines extracted from a scoped DXF profile, and place gains orientation.",
    "rfc-021-ipc7351-footprint-naming.md": "Footprints in a closed six-family set carry IPC-7351-derived names, cross-checked against their own pad geometry.",
    "rfc-022-mount-hole.md": "Mechanical locating holes in footprints, numbered disjointly from pads.",
    "rfc-023-non-circular-mount-hole.md": "mount_hole grows shape and size — rectangular and oval holes reusing the pad shape vocabulary.",
    "rfc-024-instance-arrays.md": "One array-typed instance declares N fully real elements, addressed NAME[i] everywhere a reference is valid.",
    "rfc-025-rotated-pad-placements.md": "Pad placements gain rotate ANGLE; KiCad's three-argument (at x y angle), size never swapped.",
    "rfc-026-back-side-placement.md": "place gains side top|bottom, with mirror semantics matching pcbnew's flip-then-orient exactly.",
    "rfc-027-quilter-physics-constraints.md": "Seven structured physics attributes plus diff_pair brackets, exported as the Quilter CSV set.",
    "rfc-028-phys-attrs-on-fn-pin-params.md": "Physics attributes on fn Pin and Instance parameters, resolved per call site.",
    "rfc-029-package-dependency-versioning.md": "Exact-version [dependencies], a sha256 content-hash lock file — and std becomes an ordinary package.",
    "rfc-030-registry-service.md": "The external contract of registry.cohdl.org: trust-tiered packages, server-authoritative hashes, and stable package-and-part search.",
    "rfc-031-silkscreen-graphics.md": "Silkscreen primitives plus semantic pin-1 and polarity markers that expand to checked geometry.",
    "gc-002-amended-layout-door.md": "The governance amendment that admitted layout constraints into the conceptual model.",
}

STATUS = {f: "Accepted · implemented in the compiler" for f in RFC_FILES}
STATUS["gc-002-amended-layout-door.md"] = "Governance change · amended"

# Curated per-page notes rendered as an extra callout after the banner.
ROTATE_DEVIATION = (
    "Live deviation: the shipped compiler accepts <code>rotate</code> at any "
    "whole degree in 0–359 — on <code>place</code> and on <code>pad</code> alike — "
    "superseding the closed {0, 90, 180, 270} set this text states, pending a "
    'follow-up RFC. See <a href="/docs/layout/">Layout &amp; fabrication</a>.'
)

NOTES = {
    "rfc-020-board-outline-dxf.md": ROTATE_DEVIATION,
    "rfc-025-rotated-pad-placements.md": ROTATE_DEVIATION,
    "rfc-026-back-side-placement.md": ROTATE_DEVIATION,
    "10-language-specification.md": ROTATE_DEVIATION,
}

RFC_BANNER = (
    "This is the accepted text of the proposal, mirrored verbatim from the CoHDL "
    "design repository — a historical, normative record. Later RFCs can amend "
    "earlier ones; the compiled current statement of the language is the "
    '<a href="/docs/spec/">language specification</a>. Deliberate implementation '
    "deviations are recorded in "
    '<a href="https://github.com/conol-ai/cohdl/blob/main/docs/compliance-report.md">'
    "the compliance ledger</a>."
)

SPEC_BANNER = (
    "Mirrored verbatim from the CoHDL design repository: the compiled statement "
    "of what the language is — Accepted RFCs only. The proposals behind "
    'it, with their rationale and rejected alternatives, are in the <a href="/docs/rfcs/">'
    "RFC index</a>."
)

# ----------------------------------------------------- markdown subset

SLUG_BY_REF: dict[str, str] = {}
for f in RFC_FILES:
    stem = f[:-3]
    if stem.startswith("rfc-"):
        SLUG_BY_REF[f"RFC-{stem[4:7]}"] = stem
    elif stem.startswith("gc-"):
        SLUG_BY_REF[f"GC-{stem[3:6]}"] = stem

REF_RE = re.compile(r"\b(RFC-\d{3}|GC-\d{3})\b")


def autolink(html_text: str, self_stem: str) -> str:
    """Link RFC-NNN / GC-NNN mentions in already-escaped prose HTML."""

    def repl(m: re.Match[str]) -> str:
        ref = m.group(1)
        stem = SLUG_BY_REF.get(ref)
        if stem is None or stem == self_stem:
            return ref
        return f'<a href="/docs/rfcs/{stem}/">{ref}</a>'

    return REF_RE.sub(repl, html_text)


# Italic must respect flanking, or literal asterisks pair up: the corpus
# contains `/* ... */` and footnote markers like `E004*` in prose, which
# CommonMark renders literally. An opener may not follow a word char or `*`
# and may not precede whitespace; a closer may not follow whitespace.
ITALIC_RE = re.compile(r"(?<![\w*])\*(?!\s)([^*\n]+?)(?<!\s)\*")


def stash_code(text: str, codes: list[str]) -> str:
    """Replace `code spans` with placeholders so later passes never touch them."""

    def stash(m: re.Match[str]) -> str:
        codes.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00{len(codes) - 1}\x00"

    return re.sub(r"`([^`]+)`", stash, text)


def finish_inline(text: str, codes: list[str], self_stem: str, link_refs: bool) -> str:
    """Render bold/italic/ref links on code-stashed text, then restore spans."""
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    # No italic face is loaded (DESIGN.md 3.2 rule 4): emphasis is the words, unmarked.
    text = ITALIC_RE.sub(r"\1", text)
    # The one glyph substitution (3.2 rule 5), in running text only: code spans
    # are stashed and come back unchanged, and fences never pass through here.
    text = text.replace("→", "›")
    if link_refs:
        text = autolink(text, self_stem)
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], text)


def inline(text: str, self_stem: str, link_refs: bool = True) -> str:
    """Escape and render inline markup: code spans, bold, italic, ref links."""
    codes: list[str] = []
    return finish_inline(stash_code(text, codes), codes, self_stem, link_refs)


LABELLED_FROM = 4


def plain(fragment: str, quote: bool = True) -> str:
    """An HTML fragment's text, escaped again for an attribute or a link."""
    words = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", fragment))).strip()
    return html.escape(words, quote=quote)


class Doc:
    def __init__(self, filename: str):
        self.filename = filename
        self.stem = filename[:-3]
        self.lines = source(filename).splitlines()
        first = self.lines[0]
        if not first.startswith("# "):
            sys.exit(f"{filename}: first line is not an h1 title")
        self.title = first[2:].strip()
        self.heads: list[tuple[str, str]] = []
        self.taken: set[str] = {"main"}

    def slug(self, inner: str) -> str:
        """An h2's id: its words, lowercased and hyphenated, unique on the page."""
        base = re.sub(r"[^a-z0-9]+", "-", plain(inner, quote=False).lower()).strip("-") or "section"
        slug, n = base, 1
        while slug in self.taken:
            n += 1
            slug = f"{base}-{n}"
        self.taken.add(slug)
        return slug

    def body_html(self) -> str:
        lines = self.lines[1:]
        # Normalize heading depth: shallowest remaining level renders as h2.
        # Scan fence-aware — a `# comment` inside a code block is not a heading.
        seen_levels: set[int] = set()
        in_fence = False
        for ln in lines:
            if ln.startswith("```"):
                in_fence = not in_fence
            elif not in_fence and (m := re.match(r"^(#{1,4}) ", ln)):
                seen_levels.add(len(m.group(1)))
        level_map = {lv: min(i + 2, 4) for i, lv in enumerate(sorted(seen_levels))}

        out: list[str] = []
        i = 0
        n = len(lines)
        while i < n:
            line = lines[i]

            if not line.strip():
                i += 1
                continue

            if line.startswith("```"):
                lang = FENCES.get(line[3:].strip())
                if lang is None:
                    sys.exit(f"{self.filename}: a fence in a language FENCES does not name: {line}")
                fence: list[str] = []
                i += 1
                while i < n and not lines[i].startswith("```"):
                    fence.append(lines[i])
                    i += 1
                if i >= n:
                    sys.exit(f"{self.filename}: unclosed code fence")
                i += 1  # closing fence
                out.append('<figure class="code">'
                           f'<pre data-lang="{lang}" tabindex="0" aria-label="Code sample"><code>'
                           + html.escape("\n".join(fence)) + "</code></pre></figure>")
                continue

            m = re.match(r"^(#{1,4}) (.+)$", line)
            if m:
                h = level_map[len(m.group(1))]
                inner = inline(m.group(2), self.stem, link_refs=False)
                if h == 2:
                    slug = self.slug(inner)
                    self.heads.append((slug, plain(inner, quote=False)))
                    out.append(f'<h2 id="{slug}">{inner}</h2>')
                else:
                    out.append(f"<h{h}>{inner}</h{h}>")
                i += 1
                continue

            if line.startswith("|"):
                # Stash code spans BEFORE splitting on `|`, so a cell holding a
                # backtick-wrapped pipe (`top|bottom`) can never mis-split; a
                # GFM-escaped \| survives as a literal pipe in the cell.
                codes: list[str] = []
                rows: list[list[str]] = []
                while i < n and lines[i].startswith("|"):
                    stashed = stash_code(lines[i].strip().strip("|"), codes)
                    stashed = stashed.replace("\\|", "\x01")
                    rows.append([c.strip().replace("\x01", "|") for c in stashed.split("|")])
                    i += 1
                if len(rows) < 2 or not all(re.fullmatch(r":?-+:?", c) for c in rows[1]):
                    sys.exit(f"{self.filename}: malformed table near line {i}")
                width = len(rows[0])
                for row in rows[1:]:
                    if len(row) != width:
                        sys.exit(
                            f"{self.filename}: table row width {len(row)} != header {width} near line {i}"
                        )
                cell = lambda c: finish_inline(c, codes, self.stem, True)
                names = [cell(c) for c in rows[0]]
                head_cells = "".join(f'<th scope="col">{c}</th>' for c in names)
                if width >= LABELLED_FROM:
                    # A row of four or more values cannot be read at 390 px
                    # without its column names: each value carries its name,
                    # and is one span so its words and code stay one line of text.
                    labels = [plain(c) for c in names]
                    body_rows = "".join(
                        "<tr>" + "".join(f'<td data-label="{labels[k]}"><span class="tbl__val">{cell(c)}</span></td>'
                                         for k, c in enumerate(row)) + "</tr>"
                        for row in rows[2:]
                    )
                    kind = "tbl tbl--data tbl--labelled"
                else:
                    body_rows = "".join(
                        "<tr>" + "".join(f"<td>{cell(c)}</td>" for c in row) + "</tr>"
                        for row in rows[2:]
                    )
                    kind = "tbl tbl--data"
                out.append(
                    f'<table class="{kind}">'
                    f"<thead><tr>{head_cells}</tr></thead>"
                    f"<tbody>{body_rows}</tbody></table>"
                )
                continue

            m = re.match(r"^([-*]|\d+\.) ", line)
            if m:
                ordered = m.group(1) not in ("-", "*")
                items: list[str] = []
                while i < n:
                    im = re.match(r"^([-*]|\d+\.) (.*)$", lines[i])
                    if im and (im.group(1) not in ("-", "*")) == ordered:
                        items.append(im.group(2))
                        i += 1
                        # Indented continuation lines belong to this item.
                        while i < n and re.match(r"^\s+\S", lines[i]) and not re.match(
                            r"^\s+([-*]|\d+\.) ", lines[i]
                        ):
                            items[-1] += " " + lines[i].strip()
                            i += 1
                    elif re.match(r"^\s+([-*]|\d+\.) ", lines[i]):
                        sys.exit(f"{self.filename}: nested list near line {i} — unsupported")
                    else:
                        break
                tag = "ol" if ordered else "ul"
                out.append(
                    f"<{tag}>" + "".join(f"<li>{inline(it, self.stem)}</li>" for it in items) + f"</{tag}>"
                )
                continue

            if line.startswith(("> ", "![", "<")):
                sys.exit(f"{self.filename}: unsupported construct near line {i}: {line[:60]!r}")

            # Paragraph: gather until a blank line or block construct.
            para = [line]
            i += 1
            while i < n and lines[i].strip() and not re.match(
                r"^(#{1,4} |```|\||([-*]|\d+\.) )", lines[i]
            ):
                para.append(lines[i])
                i += 1
            out.append(f"<p>{inline(' '.join(para), self.stem)}</p>")

        return "\n".join(out)


# ------------------------------------------------------------- pages

# A source read at an older revision instead of the checkout's: page -> (file, rev).
# Set by --pinned; see the module docstring.
PINNED: dict[str, tuple[str, str]] = {}
READ_AT: dict[str, str] = {}


def source(filename: str) -> str:
    rev = READ_AT.get(filename)
    if rev is None:
        return (DESIGN / filename).read_text(encoding="utf-8")
    shown = subprocess.run(["git", "-C", str(REPO), "show", f"{rev}:docs/design/{filename}"],
                           capture_output=True, encoding="utf-8")
    if shown.returncode != 0:
        sys.exit(f"{rev[:8]}:docs/design/{filename} cannot be read: {shown.stderr.strip()}")
    return shown.stdout


def fragment(fields: dict, body: str) -> str:
    """Front matter and a body. The values are JSON, which YAML reads as itself."""
    lines = [f"{key}: {json.dumps(value, ensure_ascii=False)}" for key, value in fields.items()]
    return "\n".join(["---", "# GENERATED by site/tools/gen_design_docs.py: do not hand-edit; edit docs/design/ and re-run.",
                      *lines, "---", body]) + "\n"


def rfc_display_no(stem: str) -> str:
    return stem.split("-")[0].upper() + "-" + stem.split("-")[1]


# Where the record sits in sitemap.xml, after every hand-written page.
def sitemap(order: int) -> dict:
    return {"order": order, "changefreq": "monthly", "priority": "0.5"}


def common(layout: str, order: int) -> dict:
    return {"layout": f"layouts/{layout}.njk", "generated": True, "headStyle": "record", "ogType": "article",
            "endGap": False, "sitemap": sitemap(order)}


def article(banner: str, doc: Doc) -> str:
    note = NOTES.get(doc.filename)
    return "\n".join([f"<p>{banner}</p>", *([f"<p>{note}</p>"] if note else []), doc.body_html()])


def gen_rfc_page(filename: str) -> str:
    doc, at = Doc(filename), RFC_FILES.index(filename)
    step = lambda i, end: ({"href": f"/docs/rfcs/{RFC_FILES[i][:-3]}/", "label": rfc_display_no(RFC_FILES[i][:-3])}
                           if 0 <= i < len(RFC_FILES) else end)
    index = {"href": "/docs/rfcs/", "label": "All RFCs"}
    body = article(RFC_BANNER, doc)
    return fragment({
        **common("record", 1010 + at),
        "record": True,
        "heading": doc.title,
        "title": f"{doc.title} — CoHDL docs",
        "description": SUMMARIES[filename],
        "crumb": [{"label": "Docs", "href": "/docs/"}, {"label": "RFCs", "href": "/docs/rfcs/"},
                  {"label": rfc_display_no(doc.stem), "mono": True}],
        "status": STATUS[filename],
        "pager": {"prev": step(at - 1, index), "next": step(at + 1, index)},
    }, body)


def gen_spec_page() -> str:
    return fragment({
        **common("record", 1000),
        "heading": "The language specification",
        "title": "The language specification — CoHDL docs",
        "ogTitle": "The CoHDL language specification",
        "description": SUMMARIES[SPEC_FILE],
        "ledeLine": SUMMARIES[SPEC_FILE],
        "pager": {"prev": {"href": "/docs/", "label": "Docs"}, "next": {"href": "/docs/rfcs/", "label": "The RFCs"}},
    }, article(SPEC_BANNER, Doc(SPEC_FILE)))


def gen_rfc_index() -> str:
    rows = []
    for f in RFC_FILES:
        doc = Doc(f)
        no = rfc_display_no(doc.stem)
        # Strip the leading "RFC-NNN: " / "GC-002 (amended): " from the display title.
        short_title = re.sub(r"^(RFC-\d{3}|GC-\d{3}( \(amended\))?): ", "", doc.title)
        rows.append(
            "              <tr>"
            f'<td class="ref">{html.escape(no)}</td>'
            f'<th scope="row"><a href="/docs/rfcs/{doc.stem}/">{html.escape(short_title, quote=False)}</a></th>'
            f"<td>{html.escape(SUMMARIES[f], quote=False)}</td>"
            "</tr>"
        )
    return fragment({
        **common("index", 1001),
        "heading": "The RFCs",
        "title": "RFCs — CoHDL docs",
        "ogTitle": "The CoHDL RFCs",
        "description": "The accepted proposals behind every CoHDL feature, published verbatim: 31 RFCs and the GC-002 governance amendment.",
        "crumb": [{"label": "Docs", "href": "/docs/"}, {"label": "RFCs"}],
        "lede": """Every feature of CoHDL exists because a written proposal was accepted for
it. These are the accepted texts, verbatim — the problem each one solves,
the design, the rejected alternatives, and the decision. Together with the
<a href="/docs/spec/">language specification</a> they are the language's
complete normative record.""",
    }, f"""        <div class="index">
          <table class="tbl tbl--read tbl--records">
            <thead>
              <tr>
                <th scope="col" class="ref">Record</th>
                <th scope="col">Title</th>
                <th scope="col">What it decided</th>
              </tr>
            </thead>
            <tbody>
{chr(10).join(rows)}
            </tbody>
          </table>
        </div>""")


SPEC_PAGE, INDEX_PAGE = "docs/spec/index.html", "docs/rfcs/index.html"


def generate_all() -> dict[str, str]:
    """Every page's fragment, by its path under site/content.

    A pinned page alone is read from its pinned source: the index and every
    other page keep the checkout's (an index row's title is the checkout's).
    """
    makers = {SPEC_PAGE: (SPEC_FILE, gen_spec_page), INDEX_PAGE: (None, gen_rfc_index)}
    for f in RFC_FILES:
        makers[f"docs/rfcs/{f[:-3]}/index.html"] = (f, lambda f=f: gen_rfc_page(f))
    stray = set(PINNED) - set(makers)
    if stray:
        sys.exit(f"--pinned names pages the generator does not write: {sorted(stray)}")
    pages = {}
    for out, (reads, make) in makers.items():
        READ_AT.clear()
        if out in PINNED:
            name, rev = PINNED[out]
            if name != reads:
                sys.exit(f"--pinned gives {out} the source {name}; it is written from {reads}")
            READ_AT[name] = rev
        pages[out] = make()
    READ_AT.clear()
    return pages


def pin(path: str) -> None:
    """--pinned FILE: lines of `source<TAB>revision<TAB>page`, as design/tools/
    phase4-generator-sources.txt. Each named page is written from its source at
    that revision (read with `git show`); every other page from the checkout."""
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            name, rev, out = line.split("\t")
            PINNED[out] = (name, rev)


def write(pages: dict[str, str], into: Path) -> None:
    for out, content in pages.items():
        path = into / out
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content.encode("utf-8"))


def committed(content: Path) -> set[str]:
    """What the checkout holds where the generator writes: all of docs/spec and docs/rfcs."""
    held = [p for made in ("docs/spec", "docs/rfcs") for p in (content / made).rglob("*")]
    return {p.relative_to(content).as_posix() for p in held if p.is_file()}


def check(pages: dict[str, str]) -> int:
    """The committed fragments against freshly generated ones: names both ways, then bytes."""
    with tempfile.TemporaryDirectory(prefix="gen-design-docs-") as scratch:
        fresh = Path(scratch)
        write(pages, fresh)
        have, want = committed(CONTENT), committed(fresh)
        faults = [f"{p}: missing from site/content" for p in sorted(want - have)]
        faults += [f"{p}: in site/content and not written by the generator" for p in sorted(have - want)]
        faults += [f"{p}: not what the generator writes" for p in sorted(have & want)
                   if (CONTENT / p).read_bytes() != (fresh / p).read_bytes()]
    for fault in faults:
        print(f"FAIL {fault}")
    print(f"check: {len(pages)} fragments generated, {len(PINNED)} of them from a pinned older source; {len(faults)} faults")
    return 1 if faults else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Write the design record's pages from docs/design/.")
    parser.add_argument("--pinned", metavar="FILE", help="pages held at an older revision of their source")
    parser.add_argument("--check", action="store_true", help="compare with site/content; write nothing")
    parser.add_argument("--out", metavar="DIR", type=Path, help="write under DIR instead of site/content")
    args = parser.parse_args()
    if not args.pinned and not args.out:
        parser.error("name the pinned sources (--pinned design/tools/phase4-generator-sources.txt), or a scratch "
                     "directory (--out DIR): without the pins, six published pages would be re-published")
    if args.check and args.out:
        parser.error("--check compares site/content; it takes no --out")
    missing = [f for f in [SPEC_FILE, *RFC_FILES] if not (DESIGN / f).exists()]
    if missing:
        sys.exit(f"missing sources: {missing}")
    unknown = set(SUMMARIES) - {SPEC_FILE, *RFC_FILES}
    if unknown:
        sys.exit(f"summaries for unknown files: {unknown}")
    if args.pinned:
        pin(args.pinned)
    pages = generate_all()
    if args.check:
        return check(pages)
    into = args.out or CONTENT
    write(pages, into)
    print(f"wrote {len(pages)} fragments under {into}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
