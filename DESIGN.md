# DESIGN.md

The design contract for **cohdl.org** (`site/`) and **registry.cohdl.org**
(`registry/src/ui`). It says what every value is and where it may be used. If
a page needs something this file does not give it, the page is wrong or this
file is; change this file first, in the same pull request.

- Values live in one place: [`site/public/css/tokens.css`](site/public/css/tokens.css).
- The reference implementation is [`design/benchmark/`](design/benchmark/README.md)
  (the marketing home). Where this file and the benchmark disagree, this file wins
  and the benchmark has a bug.
- The checklist an implementation is tested against is
  [`DESIGN-CHECKLIST.md`](DESIGN-CHECKLIST.md).
- Who the product is for and what it must say is [`PRODUCT.md`](PRODUCT.md).

The settled direction: graphite ground, cohdl-ai's Bench tokens, IBM Plex, the red
correction, the dimensioned land drawing, a 7 px quarter-line grid.

---

## 1. Where the values come from

Three products share one palette and one type family: the studio (`cohdl-ai`),
cohdl.org and the registry. The studio owns the palette.

| Layer | Owner | In `tokens.css` |
| --- | --- | --- |
| Colour, elevation, `--sans`, `--mono`, `--ease` | cohdl-ai `apps/studio/app/globals.css:52-111` (develop `3ddc7149`) | section 1, copied by value, same names, same order |
| `--pcb-dim` | cohdl-ai, added by conol-ai/cohdl-ai#55 | section 1 |
| `--rule-head`, `--scrollbar` | this repository | section 2 |
| Rhythm, grid, type scale, motion | this repository | sections 3–6 |

**Never add a colour here.** A new colour is proposed in cohdl-ai first and copied
down. A new *role* for an existing colour is an alias in section 2 with a comment
saying why, as `--rule-head` is.

**How each surface loads it**

- cohdl.org: `<link rel="stylesheet" href="/css/tokens.css">` before the page's own
  stylesheet. No build step; the site's CSP is `style-src 'self'`, so no inline
  `style=""` and no inline `<script>` anywhere.
- Registry: `import "../../../site/public/css/tokens.css";` as the first stylesheet
  import in `registry/src/ui/main.tsx` (already there). Vite bundles the three font
  files. Nothing else may declare a colour, a font face or a font stack.

The file declares only `@font-face` rules and custom properties. Loading it changes
no page that does not read its variables.

---

## 2. Colour

Dark only. There is no light theme and no `prefers-color-scheme` branch; every page
sets `color-scheme: dark`.

### 2.1 Tokens

Contrast is the WCAG ratio against `--bg` / against `--s1`.

| Token | Value | Role | Contrast |
| --- | --- | --- | --- |
| `--bg` | `#0e0f11` | The page ground. | |
| `--bar` | `#121315` | Footer and registry top bar. | |
| `--s1` | `#16171a` | A block lying on the page: code, terminal output, the viewer frame, hovered table row. | |
| `--s2` | `#1c1d21` | Raised on `--s1`, and the ground of inline code; selected item in a list. | |
| `--s3` | `#24252a` | Pressed segment in a segmented control. Nothing larger. | |
| `--line` | `rgba(255,255,255,0.075)` | Edge of a block (`inset 0 0 0 1px`). | |
| `--line-2` | `rgba(255,255,255,0.13)` | Hairline between table rows; input border. | |
| `--line-3` | `rgba(255,255,255,0.22)` | Secondary-button border; hovered input border. | |
| `--tx` | `#ecebe7` | Body text, headings, code. | 16.08 / 15.03 |
| `--tx-2` | `#a8a7a1` | Muted text: captions, table descriptions, code comments. | 7.95 / 7.43 |
| `--tx-3` | `#77766f` | **Not text you must read.** Line numbers, shell prompt, separators, courtyard outline, header rules. | 4.21 / 3.93 |
| `--cu` | `#d68a55` | Action copper: the primary button's fill, the focus ring, selection, the active tab's underline. | 6.96 / 6.51 |
| `--cu-hi` | `#e6a072` | Hovered copper; hovered link; keyword in code. | 8.80 / 8.22 |
| `--cu-ink` | `#1b120b` | Text on a copper fill. | 6.70 on `--cu` |
| `--cu-soft` | `rgba(214,138,85,0.13)` | Ground of a selected row where `--s2` is already in use. | |
| `--cu-line` | `rgba(214,138,85,0.45)` | Border of a copper-soft selection. | |
| `--ok` | `#67bb8f` | Status: passed, published, has a body. String in code. | 8.29 / 7.75 |
| `--warn` | `#e4c25e` | Status: needs attention. Unit and number in code. | 11.12 / 10.39 |
| `--bad` | `#ef6872` | Status: failed. **The correction** (§2.3). | 6.29 / 5.88 |
| `--lock`, `--major`, `--note`, `--steel` | `#5f6066` `#e8935a` `#8a8b90` `#6d8db5` | Studio statuses. Not used on these two surfaces; `--steel` only through `--pcb-dim`. | |
| `--pcb-cu-top` | `#c98b55` | Pad copper on a drawing and in a rendered body. | 6.67 on `--bg` |
| `--pcb-cu-bot` | `#5a7aa3` | Bottom-layer copper on a drawing. | 4.34 |
| `--pcb-silk` | `#a9a59a` | Silkscreen on a drawing (pin 1 dot, outlines). | 7.79 |
| `--pcb-edge` | `#8a8676` | Board outline; mask and paste windows on a drawing. | |
| `--pcb-ink` | `#0b0c0d` | Pad numerals on pad copper. | 6.81 on `--pcb-cu-top` |
| `--pcb-board` | `#131c18` | Board substrate, only inside a board render. | |
| `--pcb-dim` | `var(--steel)` | Dimension ink: dimension lines, arrowheads and their figures. | 5.60 / 5.23 |
| `--rule-head` | `var(--tx-3)` | The rule above and below a table header. | |
| `--scrollbar` | `#34353a` | Scrollbar thumb. | |

### 2.2 Rules

1. **One filled copper primary per screen.** A screen is one viewport height at
   1440. If two things want the fill, one of them is a secondary button.
2. **Copper is action and selection, nothing else.** No copper headings, rules,
   icons, backgrounds or decorative marks.
3. **Status colours are never accents.** `--ok`, `--warn`, `--bad` appear only where
   something has that status, and in code syntax (§5.8).
4. **`--pcb-*` are drawing inks.** They appear only inside a land drawing, a board
   render or a body still. `--pcb-dim` is the only blue on either surface.
5. **`--tx-3` never carries meaning by itself.** If removing the element would
   lose information, it is `--tx-2`.
6. **Body and muted text are at least 4.5 : 1 on the ground they sit on.** The
   table above is the proof for the token grounds; a new ground needs a new number.
7. **No gradients and no glow.** The one permitted `radial-gradient` is the bench
   dot grid (§4.5).

### 2.3 The two pairings that matter

**Pad copper vs action copper.** `--pcb-cu-top` (`#c98b55`) is a material: it is
what a pad is made of, in a drawing and in a rendered body. `--cu` (`#d68a55`) is an
instruction: press this, this is selected. They are close on purpose and must never
be swapped. A pad is never `--cu`; a button is never `--pcb-cu-top`. A dimension
line never crosses a pad (`--pcb-dim` on `--pcb-cu-top` is 1.19 : 1): witness lines
start 0.12 mm clear of the copper.

**Correction red vs status red.** Both are `--bad`. They differ in form, not colour.

| | Status red | Correction red |
| --- | --- | --- |
| What it says | "this failed" | "the compiler disagrees with this token, here is what it said" |
| Form | A status chip (§5.5) or an error state (§5.15) | A ring round the token, a leader, and a note in the margin (§5.9) |
| Where | Anywhere a status is shown | Only beside source code |

The ring-leader-margin form is reserved for the correction. Do not ring anything
else, and do not put a margin note in any other colour.

---

## 3. Type

Two families, three files, 75,308 bytes: **IBM Plex Sans** (variable, weights
100–700) and **IBM Plex Mono** (400 and 500). No third family, no display cut, no
fallback to another face for headlines.

### 3.1 Scale

Leading is always a whole number of quarter lines. Sizes are rem at a 16 px root.

| Step | Tokens | Size | Leading | Weight | Tracking | Used for |
| --- | --- | --- | --- | --- | --- | --- |
| Display | `--display-*` | 96 px (78 px ≤ 79rem, 44 px ≤ 47rem) | 84 / 70 / 42 px | 600 | −0.04em | The one `h1` on a marketing page. Never in the registry. |
| Section | `--title-*` | `clamp(29.6px, 3.5vw, 44px)` | 49 px (35 px ≤ 47rem) | 600 | −0.028em | `h2`; the registry's package name. |
| Sub | `--sub-*` | 18 px | 28 px | 600 | −0.012em | Row heading in a reading table; `h3`; list-item title. |
| Lead | `--lead-*` | 21 px | 28 px | 400 | −0.011em | The paragraph under a display heading. One per page. |
| Body | `--body-*` | 17 px | 28 px | 400 | 0 | Paragraphs, reading-table cells, definitions. |
| Small | `--small-*` | 14.5 px | 21 px | 400 | +0.003em | Captions, data-table cells, metadata, footer. |
| Label | `--label-*` | 13 px | 21 px | 600 | +0.014em | Table column heads, form labels, chips, tabs. Sentence case. |
| Code | `--code-*` | 13.5 px | 21 px | 400 (keywords 500) | 0 | Code blocks, terminal output, mono table cells. |
| Inline code | | 0.86em | `1` | 400 | 0 | `code` inside text, on `--s2`, padding `0.08em 0.3em`. |

Weights in use are 400, 500 and 600 only. 700 exists in the file and is not used:
the studio stops at 600 and the three products share a voice.

### 3.2 Rules

1. **Plex Sans for language, Plex Mono for identifiers.** Mono is for code, paths,
   package names, versions, part numbers, error codes and hashes. Not for labels,
   headings or numbers in prose.
2. **Figures are tabular by default** in these files (every digit is 600 units).
   Do not set `font-variant-numeric`; do not expect proportional figures.
3. **No small caps.** The files have no `smcp`; `font-variant-caps` would synthesise
   them. No `text-transform: uppercase` with tracking either (§8, ban 1).
4. **No italics.** No italic file is loaded; `font-style: italic` would be
   synthesised. Emphasis is weight 600 or nothing.
5. **Glyphs outside the subset are not used.** There is no `→`; use `›` (U+203A).
   Available: `— – · … × ’ “ ”`. Check a new glyph with fontTools before using it.
6. **The headline's force** comes from scale, tracking at the floor, leading under
   the cap-to-cap distance, and an explicit `<br>`; never from a heavier weight or
   another face.
7. **Tracking floor is −0.04em.** Nothing tighter, at any size.
8. **`text-wrap: balance` on headings, `pretty` on paragraphs.**
   `hanging-punctuation: first allow-end` on `body` (Safari only; harmless
   elsewhere).
9. **Preload only** `ibm-plex-sans.woff2` and `ibm-plex-mono-400.woff2`, and the
   second only on a page whose first screen shows code.

---

## 4. Grid and rhythm

### 4.1 The vertical grid

- A **text line** is `--lh` = 28 px. A **quarter line** is `--q` = 7 px.
- The height of every block element is a whole number of quarter lines, at every
  width. Text inside a block sits on 28 px (Body, Lead, Sub) or 21 px (Small, Label,
  Code) leading.
- **Rules take no space.** Draw hairlines with `box-shadow: inset 0 1px 0 …`, never
  `border-top`/`border-bottom`, so a rule cannot push text off the grid.
- **Pictures are rounded to whole lines**:
  `height: round(nearest, calc(100cqw * var(--ratio)), var(--lh))` inside a
  `container-type: inline-size` figure, with `object-fit: cover` (photographs) or
  `contain` (drawings, stills).
- **Two faces on one line must not stretch it.** Inline `code` has `line-height: 1`.
  Table cells are `vertical-align: top`, and a mono cell beside a sans cell is
  nudged `top: 1px` instead of being baseline-aligned.
- **Two type steps on one line go in a flex row, centred.** Two inline boxes of
  different `font-size` share a baseline, and because half-leading differs with
  the size, their union is a pixel taller than either — 22 px where the row is
  21, 29 where it is 28. `display: flex; align-items: center` has no shared
  inline baseline to overflow. `align-items: baseline` does **not** fix it: the
  shared baseline is the thing that overflows. This bit three separate
  components (the stacked data cell's label, a package's facts line, a results
  heading's query), so it is a rule, not a patch.
- `?grid` on the benchmark shows the lines. Keep that switch in every page's script.

### 4.2 Spacing steps

| Token | Size | Use |
| --- | --- | --- |
| `--space-hair` | 7 px | Caption to its figure; label to its value. |
| `--space-para` | 14 px | Paragraph to paragraph; top and bottom padding of a reading-table row. |
| `--space-line` | 28 px | Heading to the text under it; block to block inside a section. |
| `--space-block` | 56 px | Text to the table or figure it introduces. |
| `--space-section-min` … `-max` | 112 – 224 px | Between sections, in whole lines. |

**Rhythm, not evenness.** Things that belong together are tight (hair, para);
sections are far apart (4–8 lines). Two consecutive section gaps on a page are
never equal, and nothing sits in the middle of a uniform stack. The benchmark's
gaps are 7, 5, 8, 6, 7 lines.

### 4.3 Columns

Twelve columns, `--gap` between them, inside `--wrap` with `--gutter` each side.

| Width | Gutter | Content | Gap | Column | Notes |
| --- | --- | --- | --- | --- | --- |
| 1440 | 56 px | 1200 px | 24 px | 78 px | Full grid. |
| 1024 | 45 px | 934 px | 24 px | 55.8 px | Same grid; a two-part row may shift one column (5 + 7 becomes 5 + 7 from column 6). |
| 390 | 20 px | 350 px | 16 px | one column | Every child spans `1 / -1`; rows stack in source order. |

Breakpoints, and only these: **79rem** (display steps down), **68rem** (two-part
rows rebalance), **47rem** (single column). They are written as literals in media
queries because custom properties cannot be used there.

Standard spans at 1440:

| Content | Span |
| --- | --- |
| Display heading | 1–9 |
| Lead paragraph | 1–6, `max-width: 34rem` |
| Body text column | 5 or 6 columns |
| Primary figure (code, drawing, photograph) | 8 columns |
| Margin note, aside, facts | 4 columns (9–12) |
| Reading table, data table | 1–12 |
| Registry: item list / detail | 3 / 9 |

A figure may bleed into the gutter (the benchmark's photograph bleeds left by one
gutter); text never does.

### 4.4 Measure

Body text runs **55–68 characters** a line; `--measure` (32rem) is the ceiling. It is set in rem because `68ch` is 68 zeros wide, which is 91 characters of Plex Sans; the test is characters counted on a rendered line (checklist G5), never the declared width.
Small text may run to 80, and it gets **its own measure**: `--measure-small`
(26rem). A measure is a character count, not a width, so a smaller step needs a
narrower column to hold the same count — 14.5/17 of 32rem is 27.3rem, set to 26
because a line of narrow glyphs fits 81 characters in 27. Running text at the
Small step takes `--measure-small` **over whatever Body measure its container
set**: a measure belongs to a type step, not to a column. A paragraph wider than
its cap gets a narrower column, not a smaller size.

A table cell is running text too, and automatic table layout ignores `max-width`
on a cell — it hands the long column whatever is left. A table whose text column
must be measured is therefore `table-layout: fixed` with the table itself capped
(`.tbl--meas`): the stated columns take their widths and the one column left
`auto` is the text, which then cannot exceed the cap minus the others.

### 4.5 The bench surface

The masthead-and-hero band of a marketing page may carry the studio's dot grid:
`radial-gradient(circle at 1px 1px, rgba(255,255,255,0.06) 1px, transparent 1.2px)`
at `background-size: var(--lh) var(--lh)` (one dot per line, not the studio's
22 px). Once per page, never behind body text, never in the registry.

---

## 5. Components

Corners are square everywhere (`border-radius: 0`; the focus ring's 1 px is the one
exception). This is deliberate: the studio's panels float and are rounded; these
two surfaces are pages. No drop shadow except `--shadow` on a block that overlaps
another surface.

Each component lists its states. "Hover" never moves or resizes anything.

### 5.1 Reading table

For rules, comparisons, definitions: a few rows a person reads.

- `border-collapse: collapse`; no cell borders, no zebra, no outer frame.
- Header: Label step, `--tx-2`, padding `calc(var(--q) * 0.5)` top and bottom (the
  header row is exactly one line, 28 px).
- Row: padding `--space-para` top and bottom; row heading (`th scope="row"`) in Sub;
  cells in Body, `--tx-2`; `vertical-align: top`.
- Row rule: `inset 0 -1px 0 var(--line-2)` on the `tr`.
- A reference column is Mono, Code size, `--tx`, right-aligned, `white-space: nowrap`.
- Hover: `tr` ground `--s1`, `--dur-ui`.
- **≤ 47rem:** the header is visually hidden (still in the accessibility tree); each
  row becomes a block: heading, text, reference, left-aligned.

### 5.2 Table header rule

`inset 0 2px 0 var(--rule-head)` on the table (above the header) and
`inset 0 -1px 0 var(--rule-head)` on each header cell (below it). Solid, not a line
token. Columns are left-aligned to their header text; a right-aligned column has a
right-aligned header. Nothing else separates columns: no vertical rules.

### 5.3 Data table

> **Provisional (gate, 2026-12-07).** This component is designed against 30 rows. It is proven only when checklist D1–D6 are measured in the built registry on `passive 1.3.4` (8,977 parts) — D6, the landmark row, was added by gate 3. Until then an implementer who cannot meet a D row comes back; they do not shrink type, drop the frozen column or paginate.

For the registry: versions, parts, pads, files; many rows a person scans.

- As 5.1 and 5.2, with: cells in Small (14.5 / 21), row padding `--space-hair` top
  and bottom (a one-line row is 35 px = 5 q), identifiers in Mono at Code size.
- Numeric columns right-aligned; units in the header, not in every cell.
- Sortable header: a `button` in the Label step; the sorted column's label is
  `--tx` with `aria-sort`; no arrow glyph that is not in the font (use `›` rotated
  by class, or the words "ascending"/"descending" for assistive text).
- Selected row: ground `--s2`. **≤ 47rem:** one identifier column stays as a fixed
  first column (3rem) and the rest stack beside it, as the benchmark's BOM does.
  Every stacked cell carries `data-label`, and the cell is a flex row with a
  7 rem label column (§4.1's mixed-step rule).
- **The sticky head and the sideways scroll cannot both live on the frame.** A
  horizontal scroll container is also a containing block, so a `top`-sticky head
  inside one sticks to the frame rather than the viewport, and ends up below the
  row it heads (checklist D1). The narrower sets fit their frame — at the full
  content width, not a nine-column slice — take no scroll container at all, and
  keep a real viewport-sticky head. `All` cannot fit, so it keeps its frame. The
  switch is on the frame (`.dense[data-cols="all"]`), never on the table — `All`
  also needs `width: max-content` there, or every cell wraps and a one-line row
  is 42 px.

  **Gate 2:** `All` does not go headless, and **no set is headless.** Its frame
  is capped to the viewport below the bar and scrolls both ways, with the head
  sticky at the frame's top (D1's first resolution, applied to the one set that
  has a frame). Fifteen unlabelled columns at row 4,500 is not a trade, it is
  the densest view made the least usable. The toolbar says, in words, that
  `All` scrolls in its frame. Nothing here has been relaxed since: the
  amendment stands as written, and "no set is headless" is stronger than the
  resolution it replaced, which let one set give up its head.
- **The densest set is a mode, not a block in a document.** A capped frame holds
  its head over its rows only while the frame is in the viewport, and in a
  scrolling document the page always wins: measured at maximum page scroll, the
  frame's top sat at −164 px with fifteen rows above no head at all. So
  selecting `All` pins the section under the bar
  (`.detail--full[data-cols="all"]`: `position: fixed; inset: 10q 0 0`, a flex
  column whose frame takes the remaining height). No page scroll position can
  then take the head off the rows, and the frame's own scroll — the one the head
  answers to — is the only one left. The pane keeps the page's measure instead of
  going full-bleed, so a column does not change width between sets. The toolbar
  states the trade in words, for that set only (`.dense__note`).

  **Gate 3:** this section used to end "and leaving `All` returns the reader to
  the page where they were", which was not true and was not tested. Pinning
  took the section out of flow, the document collapsed from 2,268 px to 994,
  the browser clamped the reader's scroll to 94, and the row they had been
  reading moved from y 446 to 1,474. A pane is a mode, and a mode owes five
  things:

  - **(a) The reader keeps their place.** The grid cell holds the section's
    measured height while it is pinned, so the document never changes length;
    the row under the head is carried into the pane by the frame's own scroll
    and back out by the page's. A row reached inside the pane is the row the
    page shows on the way out. The reader's place on this page belongs to the
    page's own script, so history's scroll restoration is `manual` — the
    browser consults it after `popstate` and would otherwise restore the
    scroll recorded for the entry, over the row just worked out. Taking that
    flag is taking an obligation, which is (f).
  - **(b) Two exits, one mechanism.** Escape leaves the mode, and entering
    pushes a history entry so Back leaves it and stays on the page. Escape *is*
    that Back, so the two cannot disagree.
  - **(c) Nothing behind it is focusable.** Everything the pane covers is
    `inert` — nine stops were reachable behind it: Copy, "All 21", three land
    links and four package tabs — and Tab from the bar's last link lands on the
    column-set control. The bar is not covered and stays live, and the skip
    link stays first in the tab order (K3).
  - **(d) It says what it is a pane of.** The pane covers the `h1`, the version
    and the package tabs, so its own head carries the package name and version
    in words.
  - **(e) It exists only where `All` is offered.** At or below 47 rem the
    section is never `position: fixed`, whatever `data-cols` says, and the set
    is coerced both on arrival and on a resize. A mode entered at 1024 and
    carried to 390 by a narrowing window was still pinned, its rows 350 px
    against D4's 147 cap and its current item a control nobody could see.

  **Gate 4:** (b) was written for two cases and reached one. Escape asked
  whether the entry it was standing on carried the mode, and the arrival path
  stamps exactly that on a `?cols=all` load — so on a shared link Escape took
  the `history.back()` branch and left the page for the one the link was
  followed from. An exit may not navigate: only an entry **this page pushed**
  may be left with Back, and every other case replaces the entry with the
  previous set and stays. And (f), new: a page that takes
  `scrollRestoration` owes the restore it took. With the flag set and nothing
  stored, a reload at scrollY 1,000 landed at 0, and so did leaving for
  another document and pressing Back — a page with no table script kept its
  400. On 8,977 rows, following a link and coming back is the commonest trip
  there is, so the set and the reader's row ride in the history entry and
  `load`, a bfcache `pageshow` and the arrival path put them back. The row,
  not the offset: it is the same thing (a) carries across the pane, and it
  survives a reflow an offset would not.

  **Gate 5:** a row is where the reader is only while the head is **stuck
  over it**. Above the table, "the first row" is nobody's place, and giving it
  back threw a reader who had never reached the table onto it: a reload at
  scrollY 300 or 700 landed at 784, and so did opening the page, following a
  link from the top and pressing Back (826 at 390). So the two answers are
  told apart by the head's own geometry — a sticky head is displaced from its
  table's top for exactly as long as the table spans the line it sticks to —
  and where the head is not stuck the place is the scroll, restored exactly.
  Where it is stuck the tolerance stays one row: the row comes back by name
  and snaps under the head, 6 to 30 px from the scroll it was saved at. And
  in `All` the frame's **sideways** position is half of where the reader was,
  in the one set that scrolls sideways: it came back 120 → 0 on every trip
  until the entry carried it.

  And a pane is a block, so G1 holds inside the mode too. Anchored to the bar
  and to the viewport's bottom edge its height is whatever is left over — 830 px
  at a 900 px viewport — so the height is rounded up to the 7 px grid and the
  last three pixels fall past the bottom edge. The frame inside it is a scroll
  container, so nothing is lost down there, and the frame's own height lands on
  the grid with the pane's. A 3 px strip of the page showing above or below the
  pane would be worse than the rule.
- **A landmark is current, or it is gone.** A group row sticks at the head's
  **bottom** — not at the head's top plus a label's line-height, which left it
  7 px under a 28 px head — and only the current one sticks: a sticky table
  cell is bounded by the table rather than by its row group (in Chrome, on the
  cell and on the row alike), so every landmark the reader has passed would
  otherwise stay pinned and the labels would stack. It is painted above the
  frozen identifier column, because a tie in `z-index` is decided by document
  order and that hid the label behind the Part cells. Its label — not its box,
  which spans the whole table — sticks at the frame's left edge when the frame
  scrolls sideways. And the next landmark pushes it up behind the head instead
  of painting over it. (Gate 3, D6.)
- A cell's padding belongs to the cell. A rule written for inline `code` or a
  `.mono` span must not match `td.mono`: it strips the padding, the value rises
  6 px off its row and neighbouring columns touch (checklist G2).
- `All` is not offered at or below 47 rem: fourteen stacked fields is a 308 px
  row — 44 quarter lines, measured; 312 would not even be on the grid. The
  route coerces `?cols=all` to the previous set at that width, and coerces it
  again if the window narrows while the set is current.
- **A set that is offered at 390 fits the 147 px cap, and every set is
  measured.** Sourcing was 182 px — six fields plus the identifier, with "Alt
  manufacturers" taking two lines of its 7 rem label column — while Identity
  (140) and Fabrication (98) passed and were the only ones measured. A count
  beside the list it counts is not a field: "Alts" and "Alt manufacturers" are
  now one column, `Alternates`, and the set is five fields at every width.
  Seven fields is seven lines however short the lines are, so a cap in lines
  is a cap on fields.
- **And the cap holds for the data, not for the package that is open.**
  `passive 1.3.4`'s longest alternates list is two names; five names written
  out in full is a second line, which is 161 px against the 147 cap — and at
  1440 it widens `All` from 1,332 px to 1,471 px in a 1,200 px frame. A list
  is therefore rendered as its **first two names and `+N`**, on one line,
  with the whole list kept beside it: a summary that threw the rest away
  would throw away sorting by how many alternates a part has, which is the
  one thing the separate count column offered. A field whose length is the
  data's is not capped by a stylesheet; it is capped by the rule that renders
  it.

### 5.4 Tabs

- A `nav` (links that change the URL) or `role="tablist"`. Label step, `--tx-2`,
  gap `1.75rem`, height 6 q (42 px).
- The tab row sits on `inset 0 -1px 0 var(--line-2)`.
- Active: text `--tx`, and `inset 0 -2px 0 var(--cu)` on the tab itself (selection
  is copper). `aria-current="page"` or `aria-selected="true"`.
- Hover: text `--tx`. Focus: §5.16.
- **≤ 47rem:** the row scrolls horizontally (`overflow-x: auto`,
  `scrollbar-width: none`); it never wraps to two rows.

### 5.5 Status chip

- Inline, Label step, 3 q high (21 px), padding `0 0.5rem`, square.
- Text in the status colour; border `1px` of
  `color-mix(in srgb, <status> 35%, transparent)`; no fill.
- Neutral chip (a class name, a kind): text `--tx-2`, border `--line-2`.
- Always a word ("published", "no body", "failed"); colour is never the only signal.
  No dot, no icon, no emoji.

### 5.6 Buttons

| | Primary | Secondary |
| --- | --- | --- |
| Ground | `--cu` | transparent |
| Text | `--cu-ink`, Sans 15 px / 600 | `--tx`, Sans 15 px / 600 |
| Edge | none | `inset 0 0 0 1px var(--line-3)` |
| Height | 8 q (56 px) on marketing, 6 q (42 px) in the registry | same |
| Hover | ground `--cu-hi` | ground `--s2` |
| Active | ground `--cu`, `opacity: 0.85` (never `--pcb-cu-top`: that is pad copper) | ground `--s3` |
| Disabled | `opacity: 0.45`, `cursor: not-allowed` | same |
| Focus | `2px solid var(--cu-ink)`, `outline-offset: -5px` | §5.16 |

- One primary per screen (§2.2 rule 1). Toggles and segmented controls are
  secondary buttons with `aria-pressed`; pressed ground is `--s3`.
- A button that copies shows its result in its own label for 1.8 s ("Copied", or
  "Selected" if the clipboard is refused), in an `aria-live="polite"` span.
- Minimum touch target 42 px.

### 5.7 Link

- Colour inherits. Underline always present: thickness `0.06em`, offset `0.2em`,
  colour `color-mix(in oklch, currentColor 55%, transparent)`.
- Hover: text `--cu-hi`, underline `currentColor`, thickness `0.11em`, offset
  `0.26em`; transition `--dur-ui var(--ease)` on colour and offset only.
- Navigation links (masthead, footer, tabs) have a transparent underline that
  appears on hover.
- A standalone link that is the action of its block is weight 600.

### 5.8 Code block

- Ground `--s1`, edge `inset 0 0 0 1px var(--line)`; padding `2q 1.5rem 4q`; Code
  step; `tab-size: 4`; ligatures off.
- A file bar above (optional): file name in Mono 600 `--tx` left, version or state
  in Small `--tx-2` right; 6 q high. **No window chrome**: no dots, no title bar
  buttons (§8, ban 5).
- Line numbers: `--tx-3`, right-aligned in `2ch`, `user-select: none`.
- Terminal output: same block without line numbers; the prompt `$ ` is `--tx-3`
  and `user-select: none`. Output is the tool's real output.
- Syntax, the studio's roles (cohdl-ai `globals.css:315-320`):

  | Role | Colour |
  | --- | --- |
  | keyword (`design`, `inst`, `net`, `nc`, `use`, `fn`) | `--cu-hi`, weight 500 |
  | type and device name | `--tx` |
  | unit, number with unit, net annotation | `--warn` |
  | string | `--ok` |
  | comment, attribute | `--tx-2` (no italic) |
  | everything else | `--tx` |

- Overflow: `overflow-x: auto` with `tabindex="0"` and an `aria-label`. A block
  that carries a correction is `overflow: clip` at ≥ 47rem so the leader can leave it.
- A block overlapping another surface takes `--shadow`.

### 5.9 Margin note (the correction)

The compiler's verdict on a token in the source, drawn as a reviewer's mark.

- **Ring**: `1.5px solid var(--bad)` round the token, as an irregular ellipse
  (`border-radius: 52% 48% 50% 50% / 60% 55% 45% 40%`, `rotate: -4deg`); the token
  itself turns `--bad`, weight 600.
- **Leader**: 1.5 px `--bad`, drops from the ring into the next blank line of the
  source, runs right, and leaves the block; it meets the note's first line.
- **Note**: in the margin columns (9–12), `--bad`. First line is the error code in
  21 px / 600; then the message, the `file:line:col`, and the help line, each a
  paragraph in 15.5 px / 21 px. **The words are the compiler's, verbatim.**
- The note's first line is on the same text line as the leader (align with
  `margin-top` in quarter lines, never by eye).
- **≤ 47rem:** the leader is hidden; the note stacks under the code beneath
  `inset 0 1.5px 0 var(--bad)`.
- One correction per code block, and at most one per screen.
- Markup: the note is real text in the document, after the code in source order,
  inside the same `figure`.

### 5.10 Land drawing

An exact, dimensioned drawing of a footprint, generated from the footprint's data.

- Inline `<svg>` in user units of millimetres, y down (the authoring frame);
  `role="img"` with `<title>` and `<desc>` that state the numbers.
- **Every numeral is computed** from the pad and footprint records
  (`design/benchmark/tools/gen-land.mjs` is the reference). None is typed.
- Layers and inks:

  | Layer | Ink |
  | --- | --- |
  | Pad | fill `--pcb-cu-top`, no stroke |
  | Pad number | `--pcb-ink`, Sans 600, 0.24 mm (0.34 mm ≤ 47rem) |
  | Silkscreen, pin 1 mark | `--pcb-silk` |
  | Courtyard | `--tx-3`, 1 px, dashed `5 4`, `vector-effect: non-scaling-stroke` |
  | Mask or paste window, board edge | `--pcb-edge`, 1 px |
  | Dimension line, witness line, arrowhead | `--pcb-dim`, stroke 0.018 mm (0.034 mm ≤ 47rem) |
  | Dimension figure | `--pcb-dim`, Mono 500, 0.27 mm (0.44 mm ≤ 47rem); the callout is 0.36 mm / 600 (0.54 mm) |

- Dimension strokes are in **user units, not `non-scaling-stroke`**: with it,
  browsers measure the dash array in screen pixels and the draw-in arrives dotted.
- Witness lines start 0.12 mm clear of copper. Arrowheads sit outside the witness
  lines when the gap is under 1 mm. Figures have two decimals, no unit; the caption
  says "Dimensions in millimetres".
- At most four dimensions: pitch (the callout), row spacing, pad length, pad width.
- No frame, no background, no grid behind the drawing.
- Caption (Small): figure number in 600, the fully-qualified footprint name in
  inline code, the part, the package and version.

### 5.11 3D viewer frame

- A block on `--s1` with edge `--line`, height rounded to whole lines, no radius.
- Above it, a two-segment control **Land | 3D body** (§5.6 secondary,
  `aria-pressed`). The frame shows the land drawing until "3D body" is pressed.
- **three.js is loaded only when a body exists and the user asks for it**:
  `React.lazy(() => import("./viewer3d"))`, never a static import. A page with no
  body requests no viewer chunk and no mesh.
- Under the frame, a Small caption with the body's facts (size in mm, source file,
  state). Controls are text buttons, not floating glass.
- While the chunk or mesh loads: §5.14 inside the frame. If it fails or WebGL is
  missing: §5.15 inside the frame, and the land drawing stays reachable.
- On marketing pages a body is shown as a **still** rendered from the same mesh
  (`design/benchmark/tools/render-body.html`), never a live canvas.

### 5.12 Item list

The registry's explorer column and search results.

- A `ul` of links; each item is one or two lines: name in Mono (Code size, `--tx`),
  optional second line in Small `--tx-2`. Padding `--space-hair` top and bottom;
  rule `inset 0 -1px 0 var(--line)` between items.
- A trailing mark (kind, "3D") is a neutral chip (§5.5), right-aligned.
- Hover: ground `--s1`. Selected: ground `--s2`, text `--tx`, `aria-current="true"`.
  **No coloured stripe on one side** (§8, ban 4).
- Group heading: Label step, `--tx-2`, sentence case, 1 line above, hair below.

### 5.13 Empty state

One sentence in Body `--tx-2` saying what is absent and why, and at most one link
or secondary button that fixes it. Left-aligned, where the content would start. No
illustration, no icon, no centred card.

### 5.14 Loading state

- Reserve the content's final height (whole lines) so nothing shifts.
- Nothing is shown for the first 300 ms. After that, one line in Small `--tx-2`:
  "Loading <the thing>…", in an `aria-live="polite"` region.
- No skeleton shimmer, no spinner, no progress bar without real progress.

### 5.15 Error state

- A block where the content would be: `inset 0 2px 0 var(--bad)` across the top
  (a full-width rule, not a side stripe), then the error code or a short name in
  Sub `--bad`, the message verbatim in Body `--tx`, and a secondary "Try again"
  button where retrying can help. `role="alert"`.
- Never the ring-and-margin form: that is the correction (§2.3).

### 5.16 Focus ring

`outline: 2px solid var(--cu); outline-offset: 3px; border-radius: 1px` on
`:focus-visible`, for every interactive element. On a copper fill the ring is
`--cu-ink`, offset `-5px` (inside the button). Never `outline: none` without a
replacement. A "Skip to content" link is the first focusable element on every page.

### 5.17 Selection, caret, scrollbar

- `::selection { background: var(--cu); color: var(--cu-ink); }`
- `caret-color: var(--cu)`
- `scrollbar-color: var(--scrollbar) transparent` on `html`; `scrollbar-width: thin`
  on scrolling blocks.
- `<meta name="theme-color" content="#0e0f11">`

### 5.18 Figure and caption

A `figure` with a Small `figcaption` one hair below it. Figures are numbered
("Figure 1.") only when the text refers to them. A photograph's caption says what
it is, in one sentence, with no adjective.

### 5.19 Index

The whole of a finite set, in one of a few orders. The registry's front page is
every package it holds; a brochure that shows ten of sixty-nine and explains in
a column beside them what a package is, is not an index.

- A reading table (§5.1), measured (§4.4's `.tbl--meas`): identifier in Mono at
  Code size, the facts in Mono at Code size, the one prose column on the
  measure. Rows are `28n + 28`.
- **Group rows are the only grouping.** In the namespace order they are the
  three tiers and each says its shape (`a bare name`, `@brand/name`,
  `@contrib/name`); in the published order they are dates, and the newest says
  "this week". A group row carries its own count.
- The order control is a segmented control (§5.6) and the order is in the URL.
- One line under the table says where the rows came from and what they are a
  count of. An index that cannot say it is complete is not an index.

### 5.20 Plate

One row of drawings, each computed from data, with nothing under each but its
identifier and one state. Ban 7's single exception, and it is a form as much as
a reading:

- **No box.** No fill, no ring, no hover fill, no shadow: the drawings sit on
  the page ground. Hover changes the identifier's colour and underlines it —
  nothing else, and nothing moves (§K8).
- **One row at every width, and it fits.** It never wraps, and it does not
  scroll: when the cells no longer fit, the width comes out of the
  identifiers, which wrap — not out of the reader, who would have to drag.
  The three rows (drawing, identifier, state) belong to the **plate**, not to
  the cell — a cell subgrids them — so the identifier row is as tall as the
  longest name in the plate needs and every state chip still sits on one line.
  Nothing is clipped at any width.

  **Gate 3:** this read "at ≤ 47 rem the cells take a fixed width and the
  identifier gets two lines", and the build reserved three lines of 112 px on
  a premise of 28 characters. Of 332 footprints in `lib/`, 76 are longer than
  28 and 48 are longer than the 39 that three such lines hold; the longest is
  66. A reserved line count is a guess about data, so the count is derived
  from the data instead — at 1440 the 66-character name takes two lines, at
  390 it takes seven, and the plate still fits both.

  Breaks fall only at a name's own joints: after `_`, or before the letter
  that starts an IPC token. Never inside a number — `SOP8P65X490X1 / 10N` is
  a different number, and `…1005Metr / ic` is not a word. The old build
  produced both at 390 because it had `overflow-wrap: anywhere` and nothing in
  the markup to say where a name's joints are. The marks are the fix, not the
  keyword: with them in place `anywhere` and `break-word` render alike, and
  `break-word` is the narrower promise of the two.

  And the rule belongs to the identifier, not to the plate. The footprint
  page's title is one identifier set in mono at the title step, and it carried
  `anywhere` with no marks: lib/'s longest name broke `T10X16 / _P0_35` and
  `ER_OFF / CENTER` there. Wherever a name is rendered, it is rendered through
  the rule.

  **Gate 4:** (i) a `_` standing between two digits is a **decimal point**,
  and breaking there changes the number the name was written to carry.
  `KICAD_ST_WLCSP_80_3_5X3_27MM…` set as `WLCSP_80_3_` / `5X3_27MM_` reads as
  80.3 and 5 × 3.27 where the land is 3.5 × 3.27 mm; 146 of the 332 names in
  `lib/` carry one, and dropping that break costs nothing — no token in `lib/`
  needs it, the longest being 13 characters. (ii) The net under a token no
  line can hold has to be real: a grid item's automatic minimum is its
  min-content size, so an unmarked 17-character token made its cell wider than
  its track and the name ran 26 px into its neighbour's. `overflow-wrap`
  breaks text inside a box; it cannot shrink one. `min-width: 0` on the cell
  and on the name is what makes that break reachable — `lib/` fits today, and
  the registry takes names `lib/` has never seen.

  A plate with more cells than any width can hold may still scroll inside its
  own frame, with a cell cut at the frame's edge — a quarter to nine-tenths of
  it showing, never a cell that ends flush — to say there is more (K9). That
  is the fallback, not the form: a plate exists so that a state costs nothing,
  and a drag is not nothing.
- **It shows every member or says how many it leaves out**, in words, beside
  the ones it shows — and the ones that are *not* finished come first, because
  a plate exists to make a gap visible, not to hide it.
- **Its geometry is identical in every state.** Each cell always carries exactly
  one state chip: the real state, or `checking` while the request is out, or
  `unknown` if it failed. A failure is explained once in the plate's head, in
  words, not three times in chips.

---

## 6. Motion

There is **one authored motion**: a drawing draws itself, once, when it arrives.
Everything else is a colour change.

### 6.1 The draw-in (land drawing)

- Trigger: `IntersectionObserver`, `threshold: 0.45`; add `.is-drawn` once and stop
  observing. It never replays, never reverses, and is not tied to scroll position.
- Each dimension group, in order, with a start delay `--d`:

  | Dimension | `--d` |
  | --- | --- |
  | Pitch (the callout) | 0.15 s |
  | Row spacing | 1.0 s |
  | Pad length | 1.5 s |
  | Pad width | 1.9 s |

- Within a group: witness lines draw for `--dur-stroke` (0.7 s) with `--ease-draw`
  from `--d`; the dimension line the same from `--d + 0.35 s`; arrowheads and the
  figure fade in over `--dur-fade` (0.35 s, linear) from `--d + 0.85 s`.
- Technique: `pathLength="1"` on each path, `stroke-dasharray: 1`,
  `stroke-dashoffset: 1 → 0`.
- The whole sequence ends 3.1 s after arrival. Pads, silkscreen and courtyard do
  not animate.

### 6.2 The draw-in (correction)

Same trigger. Ring: `clip-path` wipe, 0.45 s from 0.25 s. Leader: `clip-path` wipe,
0.6 s from 0.65 s. Note: opacity, 0.3 s linear from 1.15 s. All with `--ease-draw`
except the fade.

### 6.3 The finished state

- **`prefers-reduced-motion: reduce`**: both figures are complete on first paint,
  and every transition is disabled.
- **No JavaScript**: both figures are complete on first paint. The hidden initial
  state exists only under `html.js` (a class the script adds) inside
  `@media (prefers-reduced-motion: no-preference)`.
- **No `IntersectionObserver`**: the script marks every figure drawn immediately.

A page is complete, correct and readable without its script.

### 6.4 Everything else

- `transition` only on `color`, `background-color`, `text-decoration-color`,
  `text-underline-offset`; duration `--dur-ui`; easing `--ease`.
- Nothing moves on hover. No scroll-driven animation, no entrance reveals, no
  parallax, no looping animation, no cursor-following effect.

---

## 7. Accessibility floor

- Body and muted text ≥ 4.5 : 1 on its own ground; drawing inks and rules ≥ 3 : 1
  where they carry meaning (the courtyard at 4.21, dimensions at 5.60).
- One `h1` per page; headings in order; tables have `th scope`; figures have text
  alternatives that state the numbers.
- Everything reachable and operable by keyboard, with the §5.16 ring.
- No horizontal scroll at 390, 1024 or 1440 (only inside a code block or tab row).
- Status is always a word as well as a colour.

---

## 8. Bans

Each of these made the old site read as machine-made. The file named is where it
used to live, so a reviewer knows the pattern when it comes back.

| # | Rule | Was in |
| --- | --- | --- |
| 1 | **No uppercase, tracked label above a heading** (eyebrow, kicker), and no `◆`-style mark before one. | `site/public/index.html:133,191,252` (six in the file); `registry/src/ui/routes.tsx` (26 `eyebrow`s); 24 `text-transform: uppercase` rules across `site/public/css/` and `registry/src/ui/styles.css` |
| 2 | **No gradient text.** No `background-clip: text`. | `registry/src/ui/styles.css:985-988` |
| 3 | **No glow and no ambient gradients**: no `radial-gradient` washes, no coloured `box-shadow` halos, no pointer-following light. | `site/public/css/style.css:39-40,280`; `site/public/css/home.css:508,788,889` |
| 4 | **No glass.** No `backdrop-filter`, no translucent floating panels. No one-sided coloured stripe on a box. | `site/public/css/home.css:264-265`; `registry/src/ui/styles.css:223,3597` |
| 5 | **No fake window chrome**: no traffic-light dots, title bars or "checked" lamps round a code sample. | `site/public/index.html:152-155` (`window__bar`, `window__dots`) |
| 6 | **No section numbers or HUD**: no `§01`, no `01` on a card, no scroll-position readout. | `site/public/index.html:53-56,120,186-197` (`edge-hud`, `data-section-label`) |
| 7 | **No grid of identical cards.** Three or more sibling boxes whose content is words (a number, a title, two lines) are a table or a paragraph. **A plate is not a card grid and is allowed:** a single row of figures in which each cell is a different drawing or render computed from data, with nothing under it but its identifier and one state. A plate has no box of its own: no fill, no ring, no hover fill; the drawings sit on the page ground. It is one row at every width (it shrinks or scrolls inside its own frame; it never wraps), and it shows every member or says how many it leaves out. A cell with a fill or a ring, a wrapped second row, or a sentence of description under a drawing makes it a card grid again, and the ban applies. The component is §5.20. | `site/public/index.html:196-213` (`principle-card`) |
| 8 | **No decorative motion**: no marquee, tilt, orbit, blink, scroll cue or reveal-on-scroll. | `site/public/css/home.css:484,528,722,757,881,1775,1812` (`@keyframes signal`, `orbit`, `blink`, `scroll-cue`, `marquee`, `reveal-in`, `line-in`); `data-tilt` at `site/public/index.html:428` |
| 9 | **No hero metric**: no large number with a small label as a section's content. | Not in the old pages; here as a guard, because it is the first thing a template reaches for. |
| 10 | **No second palette.** No navy, no `#62b5ff` blue, cyan or violet accent, no colour literal outside `tokens.css`. | `registry/src/ui/styles.css:5-35`; `site/public/css/style.css`; (upstream, still stale) cohdl-ai `apps/studio/lib/highlight/cohdl-theme.ts:20-28` |
| 11 | **No third typeface, no synthesised style**: no system-font headings, no faux italic, faux bold or faux small caps. | `registry/src/ui/styles.css:36-38` (system stack) |
| 12 | **No mono as costume**: mono is for identifiers, not for labels, headings or "technical" flavour. | `site/public/index.html:189,197` (`class="mono"` on section numbers) |
| 13 | **No icon made of a character**: no emoji, `◆`, `✓`, `→` as a bullet or status. | `site/public/index.html:54,134` |
| 14 | **No slogan cadence**: no three-word triads, no "X, not Y" headings, no sentence that could sit on any product's site. A heading states a fact about this product. | `site/public/index.html:192,253,452` ("Correct by construction.", "From source to handoff.", "It’s open. Install it.") |
| 15 | **No frame without material.** A section with nothing real to show (source, output, a drawing, a render, a photograph) is a sentence, not a box. | `site/public/index.html:196-224` (four principle cards), `:281-358` (three numbered pipeline panels) |
| 16 | **No invented content**: no fabricated output, numbers, part names or quotes. Code and output are real and current (`v0.11.0` today). | `site/public/index.html:135,454,500` on `main` (`v0.4.0` when the release was `v0.11.0`) |

---

## 9. Migrating the registry's existing variables

`registry/src/ui/styles.css:5-45` declares its own palette. Replace each use, then
delete the declarations.

| Old | New |
| --- | --- |
| `--canvas` | `--bg` |
| `--canvas-subtle` | `--bar` |
| `--surface-1` / `-2` / `-3` | `--s1` / `--s2` / `--s3` |
| `--surface-glass` | `--s1` (and remove the `backdrop-filter`) |
| `--border-subtle` | `--line` |
| `--border` | `--line-2` |
| `--border-strong`, `--control-border` | `--line-3` |
| `--text` (and the undefined `--text-primary` at `styles.css:1356`) | `--tx` |
| `--text-secondary` | `--tx-2` |
| `--text-tertiary` | `--tx-3` only if decorative, else `--tx-2` |
| `--accent` / `-hover` / `-ink` | `--cu` / `--cu-hi` / `--cu-ink`, subject to §2.2 rules 1–2: most old accent uses become `--tx` |
| `--cyan`, `--violet` | none; the element takes `--tx-2` or a neutral chip |
| `--positive` / `--warning` / `--negative` | `--ok` / `--warn` / `--bad` |
| `--fp-copper` | `--pcb-cu-top` |
| `--fp-silk` | `--pcb-silk` |
| `--fp-courtyard` | `--tx-3`, dashed |
| `--fp-window`, `--fp-hole-edge` | `--pcb-edge` |
| `--fp-hole` | `--bg` |
| `--fp-num` | `--pcb-ink` |
| `--font-sans` / `--font-mono` | `--sans` / `--mono` |
| `--radius-sm` / `-md` / `-lg` | `0` |
| `--shadow-panel` | `--shadow`, only on an overlapping block |
| `--ease` | `--ease` (same name; the token file's value wins once the local one is deleted) |
| `--content-width` | `--wrap` |
| `--reading-width` | `--measure` |

`registry/src/ui/lands.css` reads six of the old names and migrates with them.

---

## 10. What must not change

These are constraints on any implementation, not design choices.

- The Worker's security policy and both CSPs. The site allows no inline style or
  script; the registry allows inline style but the design does not need it.
- The lazy three.js load (§5.11).
- Nothing under `lib/`.
- The site is served as static HTML. Its build (Eleventy, `site/README.md`) runs before
  a deploy; no page is rendered in the browser or needs a script to be read.
