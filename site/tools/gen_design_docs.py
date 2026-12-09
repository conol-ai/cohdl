#!/usr/bin/env python3
"""Generate the cohdl.org design-record pages from docs/design/.

Converts the language specification and every RFC (plus the GC-002 amendment)
from their Markdown sources into site chrome, VERBATIM — no paraphrase, no
build step at deploy time. Output is checked in; re-run after a design-repo
re-extract:

    python3 site/tools/gen_design_docs.py --pinned design/tools/phase4-generator-sources.txt

--pinned names pages whose words are held at an older revision of their
source (six, today: the site converts and does not re-publish, phase-four.md
section 1); each is written from `git show REV:docs/design/FILE`, every other
page from the checkout. Without it every page is written from the checkout,
which re-publishes the six.

Emits:
    site/public/docs/spec/index.html
    site/public/docs/rfcs/index.html
    site/public/docs/rfcs/<doc-stem>/index.html   (one per RFC + gc-002)

and prints the sitemap <url> entries for the generated pages.

The converter handles exactly the Markdown subset the design documents use —
headings, paragraphs, bullet/ordered lists, tables, fenced code, inline
code/bold/italic (italic is rendered as the plain words: no italic face is
loaded) — and fails loudly on anything else, so a re-extract that
introduces a new construct cannot silently mis-render. Mentions of RFC-NNN /
GC-002 in prose (not code) are auto-linked to their pages; that is the one
deliberate addition to the verbatim text.
"""

from __future__ import annotations

import html
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DESIGN = REPO / "docs" / "design"
PUB = REPO / "site" / "public"

SPEC_FILE = "10-language-specification.md"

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

GENERATED_MARK = "<!-- GENERATED by site/tools/gen_design_docs.py — do not hand-edit; edit docs/design/ and re-run. -->"


# --------------------------------------------------------------- chrome
#
# One template for all 34 pages: the shell every converted page has (the docs
# index's skip link, masthead, main and footer), the three sheets, and nothing
# that chooses a head by kind or path.

HEAD = """<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>@@TITLE@@</title>
    <meta name="description" content="@@DESCRIPTION@@" />
    <link rel="canonical" href="@@CANONICAL@@" />
    <meta property="og:type" content="article" />
    <meta property="og:site_name" content="CoHDL" />
    <meta property="og:title" content="@@OGTITLE@@" />
    <meta property="og:description" content="@@DESCRIPTION@@" />
    <meta property="og:url" content="@@CANONICAL@@" />
    <meta name="twitter:card" content="summary" />
    <meta name="theme-color" content="#0e0f11" />
    <link rel="icon" href="/favicon.svg" type="image/svg+xml" />
    <link rel="preload" href="/fonts/ibm-plex-sans.woff2" as="font" type="font/woff2" crossorigin />
    <link rel="stylesheet" href="/css/tokens.css" />
    <link rel="stylesheet" href="/css/system.css" />
    <link rel="stylesheet" href="/css/site.css" />

    <!-- Google tag (gtag.js) — bootstrap lives in /js/analytics.js so the CSP
         needs no inline-script allowance. -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-R73M37GXP7"></script>
    <script src="/js/analytics.js"></script>
  </head>
  <body>
    <a class="skip" href="#main">Skip to content</a>

      <header class="wrap mast">
        <a class="brand" href="/"><span class="brand__mark" aria-hidden="true"></span>CoHDL</a>
        <nav aria-label="Site">
          <a href="/docs/" aria-current="page">Docs</a>
          <a href="https://registry.cohdl.org">Registry</a>
          <a href="/blog/">Blog</a>
          <a href="/hiring">Hiring</a>
          <a href="https://github.com/conol-ai/cohdl">GitHub</a>
        </nav>
      </header>

    <main id="main">
"""

FOOT = """    </main>

    <footer class="foot">
      <div class="wrap foot__in">
        <a class="brand" href="/"><span class="brand__mark" aria-hidden="true"></span>CoHDL</a>
        <nav aria-label="Footer">
          <a href="/docs/" aria-current="page">Docs</a>
          <a href="https://registry.cohdl.org">Registry</a>
          <a href="/blog/">Blog</a>
          <a href="/hiring">Hiring</a>
          <a href="https://github.com/conol-ai/cohdl">GitHub</a>
        </nav>
      </div>
      <div class="wrap">
        <small class="t-small">Set in IBM Plex Sans and IBM Plex Mono, served from this site. The compiler is open source.</small>
      </div>
    </footer>
  </body>
</html>
"""

# The documentation sidebar: the nine documents in the three groups the docs
# index and every guide share.
DOCS_GROUPS = [
    ("Start here", [("/docs/getting-started/", "Getting started"), ("/docs/language/", "The language")]),
    ("Reference", [("/docs/cli/", "CLI"), ("/docs/packages/", "Packages &amp; registry"),
                   ("/docs/layout/", "Layout &amp; fabrication"), ("/docs/errors/", "Error codes"),
                   ("/docs/editors/", "Editor support")]),
    ("The record", [("/docs/spec/", "Language specification"), ("/docs/rfcs/", "RFCs")]),
]


def sidebar(heads: list[tuple[str, str]], current: str | None) -> str:
    """nav.aside: the documentation groups when the page is one of the nine, then On this page."""
    out = [f'        <nav class="aside" aria-label="{"Documentation" if current else "On this page"}">']
    if current:
        for title, links in DOCS_GROUPS:
            out.append(f"          <h2>{title}</h2>\n          <ul>")
            for href, label in links:
                mark = ' aria-current="true"' if href == current else ""
                out.append(f'            <li><a href="{href}"{mark}>{label}</a></li>')
            out.append("          </ul>")
    out.append("          <h2>On this page</h2>\n          <ul>")
    for slug, label in heads:
        out.append(f'            <li><a href="#{slug}">{label}</a></li>')
    out.append("          </ul>\n        </nav>")
    return "\n".join(out)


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
                fence: list[str] = []
                i += 1
                while i < n and not lines[i].startswith("```"):
                    fence.append(lines[i])
                    i += 1
                if i >= n:
                    sys.exit(f"{self.filename}: unclosed code fence")
                i += 1  # closing fence
                out.append('<figure class="code"><pre tabindex="0" aria-label="Code sample"><code>'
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
        return (DESIGN / filename).read_text()
    shown = subprocess.run(["git", "-C", str(REPO), "show", f"{rev}:docs/design/{filename}"],
                           capture_output=True, text=True)
    if shown.returncode != 0:
        sys.exit(f"{rev[:8]}:docs/design/{filename} cannot be read: {shown.stderr.strip()}")
    return shown.stdout


def page(canonical: str, title: str, og_title: str, description: str, main_html: str) -> str:
    head = (
        HEAD.replace("@@TITLE@@", html.escape(title, quote=False))
        .replace("@@OGTITLE@@", html.escape(og_title))
        .replace("@@DESCRIPTION@@", html.escape(description))
        .replace("@@CANONICAL@@", canonical)
    )
    return head.replace("<!doctype html>", f"<!doctype html>\n{GENERATED_MARK}") + main_html + FOOT


def crumb(items: list[tuple[str, str | None]]) -> str:
    """The way up, as a line above the title, as the posts have it: links
    separated by a faint ' / ', the page itself last (an identifier in mono)."""
    def part(label: str, href: str | None) -> str:
        if href:
            return f'<a href="{href}">{html.escape(label, quote=False)}</a>'
        mono = ' class="mono"' if re.fullmatch(r"(RFC|GC)-\d{3}", label) else ""
        return f"<span{mono}>{html.escape(label, quote=False)}</span>"
    return '<p class="head__meta">' + ' <span class="faint">/</span> '.join(part(*i) for i in items) + "</p>"


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    print(f"wrote {path.relative_to(REPO)}")


def rfc_display_no(stem: str) -> str:
    return stem.split("-")[0].upper() + "-" + stem.split("-")[1]


def reading(head: str, aside: str, article: str) -> str:
    """main: the head, then the page grid with the sidebar and the article."""
    return f"""      <div class="wrap grid head">
{head}
      </div>

      <div class="wrap grid page">
{aside}
        <article class="prose">
{article}
        </article>
      </div>
"""


def gen_rfc_pages() -> None:
    docs = [Doc(f) for f in RFC_FILES]
    for idx, doc in enumerate(docs):
        prev_doc = docs[idx - 1] if idx > 0 else None
        next_doc = docs[idx + 1] if idx + 1 < len(docs) else None

        pager = ['<nav class="pager" aria-label="More">']
        if prev_doc:
            pager.append(
                f'<a href="/docs/rfcs/{prev_doc.stem}/">‹ {html.escape(rfc_display_no(prev_doc.stem))}</a>'
            )
        else:
            pager.append('<a href="/docs/rfcs/">‹ All RFCs</a>')
        if next_doc:
            pager.append(
                f'<a href="/docs/rfcs/{next_doc.stem}/">{html.escape(rfc_display_no(next_doc.stem))} ›</a>'
            )
        else:
            pager.append('<a href="/docs/rfcs/">All RFCs ›</a>')
        pager.append("</nav>")

        note = NOTES.get(doc.filename)
        note_html = f"\n<p>{note}</p>" if note else ""
        body = doc.body_html()
        head = (f'        {crumb([("Docs", "/docs/"), ("RFCs", "/docs/rfcs/"), (rfc_display_no(doc.stem), None)])}\n'
                f'        <h1 class="t-title">{html.escape(doc.title, quote=False)}</h1>\n'
                f'        <p class="head__meta">{STATUS[doc.filename]}</p>')
        main = reading(head, sidebar(doc.heads, None), f"<p>{RFC_BANNER}</p>{note_html}\n{body}\n{''.join(pager)}")
        write(
            PUB / "docs" / "rfcs" / doc.stem / "index.html",
            page(
                f"https://cohdl.org/docs/rfcs/{doc.stem}/",
                f"{doc.title} — CoHDL docs",
                doc.title,
                SUMMARIES[doc.filename],
                main,
            ),
        )


def gen_spec_page() -> None:
    doc = Doc(SPEC_FILE)
    note = NOTES.get(SPEC_FILE)
    note_html = f"\n<p>{note}</p>" if note else ""
    body = doc.body_html()
    head = ('        <h1 class="t-title">The language specification</h1>\n'
            f'        <p class="head__lede t-lead">{SUMMARIES[SPEC_FILE]}</p>')
    pager = '<nav class="pager" aria-label="More"><a href="/docs/">‹ Docs</a><a href="/docs/rfcs/">The RFCs ›</a></nav>'
    main = reading(head, sidebar(doc.heads, "/docs/spec/"), f"<p>{SPEC_BANNER}</p>{note_html}\n{body}\n{pager}")
    write(
        PUB / "docs" / "spec" / "index.html",
        page(
            "https://cohdl.org/docs/spec/",
            "The language specification — CoHDL docs",
            "The CoHDL language specification",
            SUMMARIES[SPEC_FILE],
            main,
        ),
    )


def gen_rfc_index() -> None:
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
    main = f"""      <div class="wrap grid head">
        {crumb([("Docs", "/docs/"), ("RFCs", None)])}
        <h1 class="t-title">The RFCs</h1>
        <p class="head__lede t-lead">
          Every feature of CoHDL exists because a written proposal was accepted for
          it. These are the accepted texts, verbatim — the problem each one solves,
          the design, the rejected alternatives, and the decision. Together with the
          <a href="/docs/spec/">language specification</a> they are the language's
          complete normative record.
        </p>
      </div>

      <div class="wrap grid page">
        <div class="index">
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
        </div>
      </div>
"""
    write(
        PUB / "docs" / "rfcs" / "index.html",
        page(
            "https://cohdl.org/docs/rfcs/",
            "RFCs — CoHDL docs",
            "The CoHDL RFCs",
            "The accepted proposals behind every CoHDL feature, published verbatim: 31 RFCs and the GC-002 governance amendment.",
            main,
        ),
    )


def print_sitemap_entries() -> None:
    urls = ["https://cohdl.org/docs/spec/", "https://cohdl.org/docs/rfcs/"] + [
        f"https://cohdl.org/docs/rfcs/{f[:-3]}/" for f in RFC_FILES
    ]
    print("\nsitemap entries:")
    for u in urls:
        print(f"  <url>\n    <loc>{u}</loc>\n    <changefreq>monthly</changefreq>\n    <priority>0.5</priority>\n  </url>")


def pin(path: str) -> None:
    """--pinned FILE: lines of `source<TAB>revision<TAB>page`, as design/tools/
    phase4-generator-sources.txt. Each named page is written from its source at
    that revision (read with `git show`); every other page from the checkout."""
    for line in Path(path).read_text().splitlines():
        if line.strip():
            name, rev, out = line.split("\t")
            PINNED[out] = (name, rev)


def generate_all() -> None:
    gen_spec_page()
    gen_rfc_pages()
    gen_rfc_index()


if __name__ == "__main__":
    missing = [f for f in [SPEC_FILE, *RFC_FILES] if not (DESIGN / f).exists()]
    if missing:
        sys.exit(f"missing sources: {missing}")
    unknown = set(SUMMARIES) - {SPEC_FILE, *RFC_FILES}
    if unknown:
        sys.exit(f"summaries for unknown files: {unknown}")
    if "--pinned" in sys.argv:
        pin(sys.argv[sys.argv.index("--pinned") + 1])
    generate_all()
    # A pinned page is written again from its pinned source. Only the page
    # itself is taken from that run: the index and every other page keep the
    # checkout's sources (an index row's title is the checkout's).
    for out, (name, rev) in sorted(PINNED.items()):
        READ_AT.clear()
        READ_AT[name] = rev
        target = PUB / out
        if out == "docs/spec/index.html":
            gen_spec_page()
        else:
            stem = Path(out).parent.name
            keep = {f: (PUB / "docs" / "rfcs" / f[:-3] / "index.html").read_bytes() for f in RFC_FILES
                    if f[:-3] != stem}
            index = (PUB / "docs" / "rfcs" / "index.html").read_bytes()
            gen_rfc_pages()
            for f, data in keep.items():
                (PUB / "docs" / "rfcs" / f[:-3] / "index.html").write_bytes(data)
            (PUB / "docs" / "rfcs" / "index.html").write_bytes(index)
        print(f"  ({out} from {name} at {rev[:8]})")
    READ_AT.clear()
    print_sitemap_entries()
