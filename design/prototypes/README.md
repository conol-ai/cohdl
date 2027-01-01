# Prototypes

Twelve rendered pages, two surfaces, one design. They exist so the design can be
judged before anyone writes the real thing, and so an implementer has something
exact to build against rather than a description.

Nothing here ships. The live site is `site/public/`, the live registry is
`registry/`, and neither is touched by this directory.

- The contract: [`DESIGN.md`](../../DESIGN.md)
- What it is checked against: [`DESIGN-CHECKLIST.md`](../../DESIGN-CHECKLIST.md)
- What an implementer changes: [`SPEC.md`](SPEC.md)
- The finished reference page the direction was settled on:
  [`../benchmark/`](../benchmark/README.md)

## Looking at them

```sh
python3 -m http.server 5310 --bind 127.0.0.1        # from the repository root
open http://127.0.0.1:5310/design/prototypes/site/home.html
```

They must be served, not opened as files: every path is root-absolute so the
prototypes and the real `site/public/` assets (tokens, fonts, photographs) are
the same bytes.

Append `?grid` to any page for the 7 px baseline overlay.

| | |
| --- | --- |
| cohdl.org | `site/home.html` · `docs.html` · `doc-errors.html` · `start.html` · `blog.html` · `post.html` |
| registry.cohdl.org | `registry/home.html` (the index) · `home-recent.html` (the same index, published order) · `search.html` · `search-empty.html` · `search-loading.html` · `search-error.html` · `package.html` · `package-passive.html` (the density case) · `package-loading.html` · `package-error.html` · `footprint.html` · `footprint-pending.html` · `footprint-nobody.html` · `footprint-viewer-error.html` |

`shots/` holds every page at 1440, 1024 and 390, full height.

## The index is generated, and the endpoint is one parameter short

`registry/home.html` and `home-recent.html` list every package the registry
holds. `tools/pkgindex.py` writes the rows from `data/tier-*.json`, which are
three real responses from the Worker's own listing endpoint:

```
curl -s 'https://registry.cohdl.org/api/search?q=&tier=official&sort=name' \
     -o design/prototypes/data/tier-official.json      # and brand, and contrib
python3 -I tools/pkgindex.py
```

The three tiers are the closed namespace, each response is `truncated: false`
with `len(results) == total`, and 34 + 10 + 25 = 69 is the unfiltered call's own
`total` — so the set is complete by the endpoint's arithmetic, not by sweeping
it with guessed query strings.

**`GET /api/search` is hard-capped at `LIMIT 50` and takes no `limit`/`offset`.**
Three tiers each under 50 is luck: `official` is at 34 already. The index cannot
be kept correct in the real app until that endpoint grows paging or a
`GET /api/packages` lands. See SPEC.md, "The index needs one API change".

## The content is real

Every package name, version, part number, dimension, hash, diagnostic and date
came out of this repository or the live read-only registry API on 6 December
2026. Where the live site is out of date — the getting-started guide still pins
`passive 0.2.1` — the prototype uses the current version and `SPEC.md` says so.
A prototype full of `Lorem ipsum` or `Acme Corp` cannot be used to judge whether
a table of exact values is readable, which is the whole question here.

The three footprint pages are the three real body states the registry reports:
`model` (`@contrib/rtc` SOP8P65X490X110N), `pending` (`@contrib/imu`
LGA14P50_300X250X86N) and `no-body` (`misc` FP_TEST_POINT_ROUND_1MM, with the
package's own one-sentence reason shown verbatim).

## How the land drawings are made

`tools/land.mjs` reads a package's published API-docs document and emits an SVG
in which every numeral is computed — pitch, row span, pad sides, courtyard — and
none is typed. It picks at most four dimensions by rule, never by hand, and a
witness line always starts clear of every piece of geometry on its side.

```sh
node tools/land.mjs /tmp/ad/rtc.json SOP8P65X490X110N --id sop8 > img/land/SOP8P65X490X110N.svg
node tools/land.mjs /tmp/ad/rtc.json SOP8P65X490X110N --plain --id p-sop8 > img/land/SOP8P65X490X110N.plain.svg
python3 -I tools/inline.py registry/*.html
```

`--plain` drops the dimensions and the pin numbers: the card-sized drawing on a
package page is a silhouette, not a drawing to read. `tools/inline.py` puts the
SVG into the page between its markers, idempotently — a drawing has to be inline
to inherit the stylesheet's inks, and giving each file its own `<style>` would
duplicate the tokens.

`tools/wbr.py` marks where the identifier under a drawing may break — after a
`_`, before the letter that starts an IPC token, nowhere else — and is
idempotent in the same way:

```sh
python3 -I tools/wbr.py registry/package*.html
```

The real app must do the same computation at render time. See `SPEC.md`.

## Checking them

```sh
node tools/check.mjs     # G1: every block height is a multiple of 7px
                         # G4: no page scrolls sideways
                         #     -- over every page at the three widths, and
                         #     then in the pinned "All" pane, narrowed out of
                         #     it, and on a ?cols=all load at 390
node tools/measure.mjs   # G5: characters counted on the longest rendered line
                         # K9: every shown land's body state above the fold,
                         #     and the plate reached without a scroll
                         # D1: a sticky head never covers the row it heads
                         # G2: a row's cells set their text on one line
                         # K10: one current item in a tab strip, every state
node tools/verify.mjs    # G2 + D1 in all four column sets, including a page
                         #     scroll sweep to the bottom of each
                         # D1 (a)-(e): the reader's place across both
                         #     transitions, Escape and Back, inert behind the
                         #     pane, the pane's own name, and no mode at 390
                         #     -- Escape on a shared ?cols=all link included
                         # D1 (f): a reload and a return from another
                         #     document come back to where the reader was --
                         #     from scrollY 0, 300, 700 and 1000, and from
                         #     inside the pane, sideways position included
                         # D4: the 147px cap in every set offered at 390,
                         #     with a five-name alternates list injected,
                         #     and the 308px row All is refused for
                         # D6: the current landmark, swept over 21 scroll
                         #     positions a set, sideways too, its position
                         #     predicted from the rows' own geometry
                         # K9: no identifier clipped and no break inside a
                         #     number, at all three widths, with lib/'s
                         #     longest (66-character) name injected -- in the
                         #     plate AND in the title a footprint page is
                         #     named by, plus the marks themselves against
                         #     the rule, on all eight pages that carry one,
                         #     and a 17-character token that has to break
                         #     inside its own cell
                         # D4, B4 (incl. hover), Y8
                         # ... and it ends by saying how many of the
                         #     assertions it declares actually ran
node tools/verify.mjs "D1 (f)"   # one block, by name -- what makes a
                                 # negative control affordable
node tools/shots-cols.mjs # the four column sets, 1440 and 1024
node tools/shots.mjs     # re-render shots/
```

All three at 1440, 1024 and 390, over all twenty pages. They are the mechanical
half of the checklist. The rest — what the eye lands on, whether a gap means
something, whether a section is a frame round nothing — is read, not run.

Every assertion these blocks added was then run against a build with its own
fix patched out, one fix at a time — twenty-five controls across gates 3, 4
and 5. Seven of them earned their keep, and each cost an assertion a rewrite:

- a sweep that inspects whatever happens to sit at the head's bottom inspects
  nothing at all when the offset is wrong, so the landmark's position is
  **predicted** from the rows' own geometry and compared;
- thirty rows in two groups put the second landmark among the last of them, so
  no sweep over the page as it ships ever reaches a handover — the D6 block
  gives the last group 24 more rows of its own before it sweeps, and asks to
  have held two different landmarks;
- a Back that lands on the same URL cannot tell a traversal from a reload, so
  the page carries a sentinel across it — and the pushed entry has to be
  counted at the tip of the history, because pushing after a traversal
  truncates what is ahead and the count stops growing;
- swapping `break-word` for `anywhere` changes nothing once the break marks are
  in the markup, so the control that means anything strips the marks **and**
  swaps the keyword; that build breaks `X490X1 / 10N` and `05Metr / ic`, which
  is where the gate found it;
- and no geometry test can hold the rule up on a *title*, because a name only
  breaks when it has to: `SOP8P65X490X110N` breaks at a legal joint whatever
  the stylesheet asks for, and a test that injects a longer name supplies its
  own marks and ends up measuring itself. The checkable statement is the
  markup — every joint marked, nothing else — written out again in the test so
  that `tools/wbr.py` and `verify.mjs` are two expressions of one rule;
- and a control that **crashes** is not a control. With the history push
  patched out, Back went past this page's own entry to `about:blank`, the next
  `querySelector` threw, and the run died at 61 of 197 assertions — D6 and all
  of K9 among them, reported as nothing at all. The Back check now reports
  "Back left the page" through `say()` and walks back to the page, so the same
  patched build fails 6 and still runs 197;
- and that repair held for the patch it was written against and not for its
  neighbour. Turn the push into a `replaceState` that keeps the `pushed`
  stamp and Escape takes the `history.back()` branch instead: the page went
  blank mid-block, a later page function threw, and the run stopped at 58 of
  197 — reporting three failures for a build that fails eight. So the suite
  is a list of **blocks that declare how many assertions they hold**: a page
  function answers `there: false` rather than throwing, every condition
  starts with it, a throw inside a block is one failure and the blocks after
  it still run, and the last line says how many assertions ran against how
  many exist and fails if they differ. The same patched build now reports 8
  failures and runs 221 of 221.

Three of those rows are measured rather than declared for a reason worth
keeping: `--measure: 68ch` **looked** right and rendered 91 characters a line;
a `max-width` on a table cell is simply ignored by automatic table layout; and
two type steps on one line make a line box a pixel taller than either, which
puts a whole table off the grid. None of the three is visible in a screenshot.

## The density case

`registry/package-passive.html` is `passive 1.3.4`: 8,977 parts, and a part row
that carries fourteen fields — fifteen until the alternates count and the
alternates list became one `Alternates` column, which is what brought the
Sourcing set under D4's 147 px cap at 390 (it was 182). That column is also
the one field whose length is the data's rather than the design's, so it is
rendered as the first two names and `+N` on one line, with the whole list
kept in `data-alts`: five names written out in full is 161 px against the
147 cap, and 139 px of extra width in `All`. The list stays beside the
summary because sorting by how many alternates a part has is the one thing
the separate count column offered. It is the page the column sets exist for. Thirty
real rows are in the prototype; `SPEC.md` says what the live table does with the
other 8,947.

## Known imperfections

- Selecting the `All` column set pins the parts section under the bar as a
  full-height pane (`DESIGN.md` §5.3). That is the only way a frame-sticky head
  can hold over its rows at every page scroll position, and it is what the
  route must do too — but it means the densest set is a mode you enter and
  leave, not a block you scroll past. What a mode then owes the reader is
  CHECKLIST D1 (a)–(e), and all five are now `verify.mjs`'s business: the
  document keeps its length while the pane is up, the row under the head is
  carried both ways, Escape and Back are the same exit, everything the pane
  covers is `inert`, the pane names its package, and at 390 the mode does not
  exist.
- **Only the current group row sticks, and that takes a line of script.** A
  sticky table cell is bounded by the table, not by its row group — tested in
  Chrome on the cell and on the row — so with CSS alone every landmark the
  reader has passed stays pinned at the head's bottom and the labels stack up.
  `proto.js` marks the current one and gives it the offset; the others keep
  their place in the flow, which is also what a reader with no script gets.
  The real app's virtualiser already knows which group the visible rows belong
  to, so there it is not a scroll handler but a value it already has.
- **`package-passive.html` takes history's scroll restoration off the
  browser** (`history.scrollRestoration = "manual"`). It has to: the browser
  consults that flag *after* `popstate`, so on the traversal that leaves the
  All pane it would restore the scroll recorded for the entry and overwrite
  the row the script had just worked out — handing the flag back during the
  traversal is not enough, because that is still before the restoration runs.
  What it may not do is pocket the difference, which is what it did until gate
  4: a reload at scrollY 1,000 landed at 0, and so did leaving for
  `footprint.html` and pressing Back. So the page gives back what it took —
  the set and the reader's row ride in the history entry (a `replaceState`
  250 ms after the last scroll, and one on `pagehide`), and `load`, a bfcache
  `pageshow` and the `?cols=all` arrival path all put them back. **A row is
  the reader's place only while the head is stuck over it** (gate 5): giving
  back "the first row" threw a reader who had never reached the table 784 px
  down the page, so the page asks the head's own geometry — a sticky head is
  displaced from its table's top for exactly as long as the table spans the
  line it sticks to — and restores the scroll itself everywhere else. In
  `All`, the frame's `scrollLeft` rides along too. In the app the router owns
  scroll restoration already; what matters is that one owner decides, and
  that it answers for every trip rather than one. The scan behind one
  `replaceState` costs 0.34 ms on the thirty rows here and 10.7 ms on the
  same table cloned to 9,000 — once, 250 ms after the reader stops scrolling,
  and a virtualised list knows its first visible index without scanning at
  all.
- **The pane's last few pixels hang below the fold.** G1 asks every block
  height to be a multiple of 7 px, and a pane anchored to the bar and to the
  viewport's bottom edge cannot be: at 900 px it measures 900 − 70 = 830. So
  the height is `round(up, …, var(--q))` and the pane runs 3 px past the
  bottom. Nothing is lost there — the frame inside it is a scroll container,
  and its own height lands on the grid with the pane's. The alternative was a
  3 px strip of the page showing under or over the pane, which is worse than a
  rule that holds.
- **A pane carried from 1440 to a narrower width above 47 rem keeps the height
  measured at the old width.** The held height is taken once, before pinning,
  because a fixed section has no in-flow height to measure. Leaving is still
  exact, because the restore is computed from the reader's row in the restored
  layout — only the saved `scrollY` fallback can be stale, and by less than
  the toolbar's own wrap (42 px, under D1's one-row tolerance).

- The diameter callout on a one-pad land (`footprint-nobody.html`) is set in
  user units, so on a drawing 2 mm across it comes out larger than it would on a
  10 mm one. It reads, but it is not yet proportional to the drawing.
- `tools/land.mjs` has only been exercised on the five footprints used here:
  two-column leaded parts, a DFN with an exposed pad, a 14-pad LGA and a single
  round pad. A part with pads on four sides will need its span rule revisited.
- The home page is the benchmark page moved onto the shared layer. Its figure 2
  is the older generator's output, so its pitch dimension sits on pads 3 and 4
  rather than 1 and 2. Same geometry, different pair.
- The index's sort control shows three orders; two of them are real pages
  (`home.html`, `home-recent.html`) and the third, Name, is a dead `?sort=name`
  link. Sorting a rendered table is one line in the app and nothing in a static
  prototype would be learned by hand-writing a third copy of 69 rows.
- `registry/package-loading.html` and `package-error.html` show the API tab's
  two states and the plate's two non-answers on the same page, because those
  are the two requests a package page makes. A real page can be mid-flight on
  one and settled on the other; no prototype page shows that crossing.
- The plate fits at 390 — three cells inside 350 px, no scroll in either
  direction — and the width is paid for out of the identifiers, which wrap. The
  alternative was the sanctioned sideways scroll, where the third land is
  reached by a drag; a plate exists so that a state costs nothing, and a drag is
  not nothing. The rows are the plate's rather than the cell's (subgrid), so the
  identifier row is as tall as the longest name in *this* plate needs and the
  state chips still sit on one line — no reserved count to be wrong about. The
  28-character premise the first version reserved three lines for was wrong by a
  wide margin: of 332 footprints in `lib/`, 76 are longer and the longest is 66.
  Breaks are authored (`tools/wbr.py`), never arbitrary.
