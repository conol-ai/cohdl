# Build spec

What an implementer changes, page by page, to turn these prototypes into the two
live surfaces. The contract is [`DESIGN.md`](../../DESIGN.md); the components are
its §5. This file adds only what the prototypes cannot say for themselves: which
real file owns each page, and where a static prototype and a running app must
differ.

Read first: [`README.md`](README.md) for what is in the prototype set,
[`../../DESIGN-CHECKLIST.md`](../../DESIGN-CHECKLIST.md) for what it is checked
against.

## Shared, both surfaces

| Prototype file | Real file | Note |
| --- | --- | --- |
| `css/system.css` | `site/public/css/system.css` (new) and `registry/src/ui/styles.css` (replaces most of it) | The component layer. The site links it; the registry imports it from `main.tsx` after `tokens.css`. It declares no colour and no font — every value comes from `tokens.css`. |
| `css/site.css` | `site/public/css/site.css` (new) | Replaces the per-page stylesheets the site has today. |
| `css/registry.css` | `registry/src/ui/registry.css` (new) | On top of `system.css`. `styles.css` shrinks to what is genuinely registry-only and not covered here. |
| `js/proto.js` | `site/public/js/site.js` (new) | Site only. The registry gets the same behaviours from React: the draw-in observer, the tab state, the column set, the current-landmark marking, the place a page gives back — and the one rule here that is about data rather than behaviour, the alternates summary (first two names and `+N`), which belongs in the row component. |
| `tools/land.mjs` | `registry/src/ui/lands.tsx` (extend) | The prototype generates SVG as a build step; the app must do the same computation at render time from the API-docs document. Same four dimensions, same rule for choosing them, same `<title>`/`<desc>`. |
| `tools/wbr.py` | `registry/src/ui/lands.tsx` and the footprint page's title (render time) | Where a footprint identifier may break, in a plate cell and in the `h1` a footprint page is named by: a `<wbr>` after every `_` that is not standing between two digits (there it is a decimal point) and before every letter that follows a digit (the start of an IPC token), and nowhere else. Twelve lines of rule; the prototype writes them into the markup, the app computes them from the name. |

Both surfaces already load `site/public/css/tokens.css`; nothing about that
changes. **Do not touch** `site/src/worker.ts` or `registry/src/worker`: no CSP
change is needed, and none is allowed (checklist P2).

## cohdl.org

The site has no build step and must keep none (P5). Every page is hand-written
HTML that links `tokens.css`, then `system.css`, then `site.css`.

| Page | Prototype | Real file | Components |
| --- | --- | --- | --- |
| Home | `site/home.html` | `site/public/index.html` | 5.8 code block, 5.9 correction, 5.1 reading table, 5.10 land drawing, 5.18 figure, 5.6 buttons |
| Docs index | `site/docs.html` | `site/public/docs/index.html` | 5.1 reading table |
| A doc page | `site/doc-errors.html` | `site/public/docs/errors/index.html` | 5.3 data table, 5.8 code block, aside nav |
| Getting started | `site/start.html` | `site/public/docs/getting-started/index.html` | 5.8 code block, 5.3 data table, 5.6 buttons |
| Blog index | `site/blog.html` | `site/public/blog/index.html` | 5.1 reading table |
| A post | `site/post.html` | `site/public/blog/<slug>/index.html` | 5.8 code block, 5.18 figure, `.postmeta` |

Where the prototype and the live site differ:

- **The home's figure 1 is the only correction on the site.** It is a component
  (5.9) but it is not a pattern to reuse: a second one on another page makes
  both of them decoration. If a page needs to show an error, show the code block
  with `.e` spans and no ring.
- **Dependency versions in getting started are live data.** The prototype uses
  `connectors 0.5.5`, `led 0.2.3`, `passive 1.3.4`, `std 0.3.0` — current on
  5 December 2026. The page on the site today still shows `0.1.1 / 0.1.1 /
  0.2.1`. Whoever ships this page re-runs the commands and pastes what they
  print; a guide whose output is stale is the thing the whole site argues
  against.
- **The blog index is ten rows and will grow.** At about thirty rows it needs a
  year grouping (5.3's group row), not pagination.
- **Photographs.** `site/public/img/openmicrokbd/*.webp` already exist and are
  used as-is. The home's two photographs are `loading="lazy"`; the body render
  above the fold is not.

## registry.cohdl.org

React 19 + Vite + TanStack Router. Routes live in `registry/src/ui/routes.tsx`
(2,500 lines today); the pages below are functions in it.

| Page | Prototype | Real route | Components |
| --- | --- | --- | --- |
| Home (the index) | `registry/home.html`, `home-recent.html` | `Home()` in `routes.tsx` | 5.19 index, 5.6 field, 5.4 segmented order |
| Search | `search.html` | `Home()` with a query | 5.12 item list, 5.6 field |
| Empty / loading / error | `search-empty.html`, `search-loading.html`, `search-error.html` | same route's three states | 5.13, 5.14, 5.15 |
| Package | `registry/package.html`, `package-passive.html` | `PackagePage()` in `routes.tsx` | 5.4 tabs, 5.5 chip, 5.20 plate, 5.3 data table, 5.8 code block, 5.10 land drawing, 5.12 item list |
| Package, fetching / failed | `package-loading.html`, `package-error.html` | same route, API tab's two states | 5.14, 5.15, 5.20 plate |
| Footprint | `registry/footprint.html` | `Catalogue()` / `lands.tsx` | 5.10 land drawing, 5.11 viewer frame, 5.3 data table, 5.5 chip |
| Footprint, body states | `footprint-pending.html`, `footprint-nobody.html`, `footprint-viewer-error.html` | same route | 5.11 viewer frame, 5.15 |

### The index needs one API change

`registry/home.html` is the whole catalogue: every package the registry holds,
grouped by namespace tier, in one of three orders. The rows in the prototype are
real, and they were NOT scraped: `GET /api/search?q=&tier=T&sort=name` is the
Worker's own listing endpoint (`registry/src/worker/index.ts`), the closed
three-tier namespace puts every package in exactly one tier, each of the three
calls comes back `truncated: false` with `len(results) == total`, and the three
totals sum to the unfiltered call's `total` — 34 + 10 + 25 = 69. `tools/pkgindex.py`
does that and asserts it.

**That endpoint is hard-capped at `LIMIT 50` and takes no `limit` or `offset`.**
Three tiers each under 50 is luck, not design: `official` is already at 34. So
the index as designed is *not* buildable today, and the missing piece is an API,
not a layout:

- add `limit` (1..200) and `offset` (0..) to `GET /api/search`, bounded the way
  the public `GET /search` already bounds them (RFC-030/DR-036), or
- add a `GET /api/packages` that returns the full set in one response with its
  own `total`.

Either is a few lines beside the existing query. Until one lands, an
implementer cannot keep this page correct — a package whose name matches no
query simply would not appear, and nothing on the page would say so. Name this
before Loop B.

`/api/recent` is not that endpoint: it is `LIMIT 10` by design and feeds the
"published this week" fact, not the index.

Where the prototype and the app cannot match:

1. **Data volume.** The prototype's package page has 11 items; `passive 1.3.4`
   has 8,977 parts. The explorer list (5.12) and the parts table (5.3) both need
   virtualisation above about 200 rows. Virtualise the rows only — never the
   header, never the sticky identifier column, and never the group rows, or the
   landmarks that make a long table navigable disappear exactly when they start
   to matter. Row height is fixed at 35 px (5 q) precisely so a virtualiser can
   assume it.
2. **The column set is a URL parameter.** `?cols=identity|sourcing|fab|all`.
   The prototype toggles a `data-cols` attribute; the app must put it in the
   route's search params so a column set is a link someone can send. The CSS is
   the same either way: columns carry `c-id` / `c-src` / `c-fab`, and the set
   hides the others. Nothing re-renders.
3. **The lands plate is a second request.** `/api/models?pkg&version` is what
   tells the package page which lands have a body. It is already how the app
   learns this; what changes is that the answer is now visible above the fold
   instead of behind a tab. Render the strip from the footprint list first and
   fill in the body chips when the models response lands — the strip must not
   wait, and a card without its chip yet shows no chip rather than a wrong one.
   (Open question, carried from the 3D work: that endpoint walks the whole tar.
   Its cost on `passive` is still unmeasured.)

   The plate's geometry is identical in all three states, so nothing moves when
   the answer arrives: every cell always carries exactly one chip. Before the
   answer it reads `checking`; if the request fails it reads `unknown` and the
   plate's own head says so once, in words, rather than three times in chips
   (`package-loading.html`, `package-error.html`). The drawings never wait —
   they come from the footprint list, which is already in hand.

   **The plate fits by wrapping its identifiers, and the cell does not own the
   rows that make that work.** The drawing row, the identifier row and the
   state row belong to the plate (`grid-template-rows: subgrid` on the cell),
   so the identifier row is as tall as the longest name *in that plate* needs
   and the chips still land on one line. Do not reserve a line count: the one
   in the prototype before gate 3 came from a 28-character premise, and of the
   332 footprints in `lib/` 76 are longer than that and the longest is 66.
   Breaks come from `tools/wbr.py`'s rule above and nothing else — and that
   rule leaves a `_` between two digits alone, because in a KiCad-derived name
   it is a decimal point: `WLCSP_80_3_` / `5X3_27MM_` reads as 80.3 and
   5 × 3.27 where the land is 3.5 × 3.27 mm (146 of 332 names in `lib/` carry
   one). The cell and the name also need `min-width: 0`, or the net below
   never catches: a grid item will not go below its min-content size unless it
   is told to, and an unmarked 17-character token ran 26 px into the next
   cell's name. Keep `overflow-wrap: break-word` rather than `anywhere`: with the marks in the
   markup the two render alike — swapping them changes no break at any width —
   but `anywhere` is what, with no marks to go on, split `SOP8P65X490X1 / 10N`
   and left `ic` alone at the end of `…1005Metric`. A number broken across two
   lines is a different number, so the marks carry the rule and the keyword is
   the narrower of the two promises. The plate is not the only place this
   applies: the footprint page's own title is one identifier set in mono at
   the title step, and it had `anywhere` with no marks — lib/'s 66-character
   name broke `T10X16 / _P0_35` and `ER_OFF / CENTER` there. Anywhere a name
   is rendered, it is rendered through the rule.
4. **The 3D viewer stays lazy.** `React.lazy(() => import("./viewer3d"))` is
   unchanged. In the prototype the body panel is a still image; in the app it is
   the viewer, mounted only when the Body control is chosen. A page whose
   footprint has no body must request neither the chunk nor a mesh (P3). The
   still in `img/sop8-body.webp` is a prototype asset, not a site asset — do not
   ship it.
5. **The three body states are server data, not design states.** `model`,
   `pending` and `no-body` come straight from `/api/models`; the `no-body`
   reason is the package's own sentence and is shown verbatim. Never write a
   reason in the UI.
6. **Search has two result families and no totals.** `/search` returns
   `packages` and `parts`, each with its own `has_more` and no count. The
   prototype's "8 shown, more to come" is the only honest phrasing available;
   do not invent a total, and do not paginate with page numbers.
7. **The error state names E1204.** The CLI and the browser hit the same
   endpoint, so the page can say which diagnostic the same failure produces on
   the command line. Keep that: it is the one place the two interfaces visibly
   agree.

## The density answer, in one place

Forty columns never appear at once. The parts table ships four named sets:

| Set | Columns |
| --- | --- |
| Identity | part, device, variant, package, version |
| Sourcing | part, manufacturer, MPN, supplier, supplier PN, stock |
| Fabrication | part, footprint, pads, courtyard, body |
| All | every column, at `width: max-content`, with horizontal scroll |

**The sticky head and the scroll frame cannot both be the frame's job.** A
horizontal scroll container is also a containing block, so a `top`-sticky head
inside one sticks to the frame, not the viewport — which puts the head below the
row it heads the moment the page scrolls (CHECKLIST D1). Each set takes the
resolution that fits it, and **no set is headless**:

- **Identity, Sourcing, Fabrication** fit their frame at 1024 and above. They
  take no scroll container at all and keep a real viewport-sticky head under the
  bar. The table takes the full content width (1,200 px at 1440), not a nine-
  column slice.
- **All** cannot fit — fourteen columns want 1,332 px — so it takes
  `overflow: auto` and `width: max-content`, and its head sticks at the frame's
  top. In CSS the switch is on the frame, not the table:
  `.dense[data-cols="all"]`. The selector matters — `.dense table[data-cols=…]`
  matches nothing, and a table without `max-content` wraps every cell and puts
  every row at 42 px instead of 35 (G2).

**A capped frame is only half of All's answer, and the other half is that All is
a mode.** The frame's head sticks to the frame, so it is over the rows only
while the frame is in the viewport — and inside a scrolling document the page
always wins. Measured on `package-passive` before the fix: at maximum page
scroll the frame's top sat at −164 px and fifteen rows stood with no head above
them. So selecting All pins the parts section under the bar
(`.detail--full[data-cols="all"]`: `position: fixed; inset: 10q 0 0`), where no
page scroll position can take the head off the rows and the frame's own scroll —
the one the head answers to — is the only one left. The pane keeps the page's
measure rather than going full-bleed, so a column does not change width when the
reader switches sets. The route owes the same thing: All is a full-height pane,
not a tall block in a document. The toolbar states the trade in words
(`.dense__note`, shown for All only) — "All takes the window; it scrolls
sideways and down inside its own frame."

**A mode owes the reader six things, and they are the route's work, not the
stylesheet's** (DESIGN.md §5.3's gate-3 amendment, CHECKLIST D1 a–e). This file
used to say "leaving All returns them to the page where they were"; it did not.
A `position: fixed` section is out of flow, so the document collapsed from
2,268 px to 994, the browser clamped the reader's scroll to 94, and the row
they had been reading moved from y 446 to 1,474. What the app must do:

1. **Hold the section's height while it is pinned** — the prototype measures
   the grid cell and holds that height (`--pin-h`), and a React route can do
   the same from a ref, or save and restore `scrollY` itself. Also take over
   history's scroll restoration (`manual`): the browser consults it *after*
   `popstate` and will otherwise restore the entry's recorded scroll over the
   row you just computed. TanStack Router's own scroll restoration is the
   thing to reach for here; what matters is that one owner decides — and that
   the owner answers for every trip, which is 6.
2. **Carry the reader's row across both transitions.** Into the pane with the
   frame's `scrollTop`, out of it with the page's — and "the reader's row" is
   the first row clear of *everything* that sticks above it, the head and the
   group row stuck under the head. Leave the landmark out of that sum and the
   row arrives half behind it.
3. **Two exits, one mechanism, and neither leaves the page.** Escape leaves
   the mode; entering pushes a history entry so Back leaves it and stays on
   the page. Make Escape *be* that Back (`router.history.back()`) where an
   entry **this page pushed** exists, and a plain replacement everywhere else
   — then the two exits cannot disagree. The test for "an entry of ours" has
   to be a stamp the push writes, not "this entry carries the mode": the
   arrival path stamps that too, so on a shared `?cols=all` link Escape went
   back to the page the link was followed from (gate 4).
4. **`inert` on everything the pane covers**, so Tab from the bar's last link
   lands on the column-set control. Nine stops were reachable behind the pane.
   The bar is not covered and must stay live; the skip link stays first (K3).
   In React this is one `inert` prop on the siblings of the pane's ancestors
   inside `main`, not a focus-trap library.
5. **Name the package and version in the pane's own head.** It covers the
   `h1`, the version and the package tabs.
6. **Give back the restore you took.** With `manual` set and nothing stored,
   a reload at scrollY 1,000 landed at 0 and so did leaving for another
   document and pressing Back — and on 8,977 rows that return trip is the
   commonest there is. Store the **set and the row** in the history entry
   (the prototype replaces the entry 250 ms after the last scroll and once on
   `pagehide`) and put them back on `load`, on a bfcache `pageshow` and on the
   `?cols=all` arrival path. Read the entry *before* stamping anything over
   it: stamping the arrival state first is how the prototype's own first
   attempt lost the row it had just saved. A router that owns scroll
   restoration owns this; what it must not do is take the flag and answer for
   one trip out of three.

   And store the right thing for where the reader is (gate 5). **A row is
   their place only while the head is stuck over it**: above the table "the
   first row" is nobody's place, and restoring it threw a reader who had
   never reached the table 784 px down the page (826 at 390). A sticky head
   is displaced from its own table's top for exactly as long as the table
   spans the line it sticks to, which is how the two cases are told apart —
   not stuck, restore the scroll exactly; stuck, restore the row, which lands
   within its own height of where it was saved. In a frame that scrolls
   sideways the **`scrollLeft`** is part of the place too: in `All` it came
   back 120 → 0 on every trip until the entry carried it. A virtualised list
   knows the index of its first visible row, which is the same answer
   cheaper: on the prototype's 30 rows the scan behind one `replaceState`
   costs 0.34 ms, and on the same table cloned to 9,000 rows it costs
   10.7 ms, once, 250 ms after the reader stops scrolling — outside the 100 ms
   D3 measures, which is the filter's budget, not scrolling's.

**And the pane is still a block, so it is still on the grid.** Anchored to the
bar and to the viewport's bottom edge its height is whatever the viewport
leaves — 830 px at 900 — and G1 allows multiples of 7. Round the height up to
the grid and let the last few pixels fall past the bottom edge: the frame
inside is a scroll container, so there is nothing down there to lose, and the
frame's own height (the pane less furniture that is already on the grid) lands
on the grid with it. The alternative is a 3 px strip of the page showing above
or below the pane, which is worse than a rule that holds.

`All` is not offered at or below 47 rem (D4): fourteen stacked fields is a 308 px
row — 44 quarter lines, measured, where the 312 this document carried until
gate 5 was not even on the grid. Every set that *is* offered there is measured
against the 147 px cap, not Identity alone: Sourcing was 182 px until its
alternates count and alternates list became one `Alternates` column, because
seven fields is seven lines however short the lines are. **And the cap is
measured against the data, not against the package that happens to be open:**
five alternates written out in full is a second line — 161 px — and 139 px of
extra table width at 1440, so a list is rendered as its first two names and
`+N` on one line, with the whole list kept beside it (`data-alts` in the
prototype, the row's own props in the app) because sorting by how many
alternates a part has is the one thing the separate count column offered. The button is hidden in CSS, and the route must coerce `?cols=all` to the
previous set at that width — a link is still a link, and a link carrying
`cols=all` opened on a phone has to land somewhere sensible. **Coercing on
arrival is not enough:** coerce again when the window narrows while All is
current, or a mode entered at 1024 survives into 390 — still pinned, rows at
350 px against D4's 147 cap, and `aria-current` on a control CSS has hidden.
The stylesheet's pin is scoped to widths above 47 rem as a second line of
defence, written as the negation of the 47 rem query because G7 allows only
three breakpoint widths.

**The group rows are landmarks, and only the current one sticks.** A sticky
table cell is bounded by the table, not by its row group — Chrome, on the cell
and on the row alike — so every landmark the reader has scrolled past stays
pinned at the head's bottom and the labels stack up, the stale one painting
over the live one (D6). The virtualiser already knows which group the visible
rows belong to; that is the one to mark, and the one the next landmark pushes
up behind the head as it arrives. Three more things the prototype learned the
hard way: the landmark's offset is the head's **bottom** (the head is 4 q, and
a label's 3 q is not the same number); it needs a higher `z-index` than the
frozen identifier column, because a tie goes to document order and the Part
cells won it; and what sticks at the frame's left edge is the **label**, in a
box of its own, not the full-width cell that carries it — a cell that spans the
table has nowhere to slide, so `left` on the cell is dead weight that reads
like the mechanism.

What holds a worked table together, none of which is type size:

- the identifier column is frozen (`position: sticky; left: 0`), so a row never
  loses its name;
- the header is sticky under the bar on a long table only (`.dense--long`);
- group rows are sticky landmarks;
- the table scrolls inside its own frame, so the page never scrolls sideways;
- type never drops below Small (14.5/21) or Code (13.5/21) — the floor in §3.1
  is a floor, and the answer to density is fewer columns, not smaller type.

At 390 the same table becomes one block per row (`.dense--stack`): the
identifier stays a heading and every other cell prints its label from
`data-label`. Every cell needs the attribute — a column head the reader cannot
see is not a label — and the cell is a flex row with a 7 rem label column, not
two inline boxes: a 13 px label and a 14.5 px value sharing a baseline make a
22 px line box where the row needs 21, and one pixel puts all 8,977 rows off
the grid.
