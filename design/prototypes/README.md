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

The real app must do the same computation at render time. See `SPEC.md`.

## Checking them

```sh
node tools/check.mjs     # G1: every block height is a multiple of 7px
                         # G4: no page scrolls sideways
node tools/measure.mjs   # G5: characters counted on the longest rendered line
                         # K9: every shown land's body state above the fold,
                         #     and the plate reached without a scroll
                         # D1: a sticky head never covers the row it heads
                         # G2: a row's cells set their text on one line
                         # K10: one current item in a tab strip, every state
node tools/verify.mjs    # G2 + D1 in all four column sets, including a page
                         #     scroll sweep to the bottom of each
                         # D4, B4 (incl. hover), Y8
node tools/shots-cols.mjs # the four column sets, 1440 and 1024
node tools/shots.mjs     # re-render shots/
```

All three at 1440, 1024 and 390, over all twenty pages. They are the mechanical
half of the checklist. The rest — what the eye lands on, whether a gap means
something, whether a section is a frame round nothing — is read, not run.

Three of those rows are measured rather than declared for a reason worth
keeping: `--measure: 68ch` **looked** right and rendered 91 characters a line;
a `max-width` on a table cell is simply ignored by automatic table layout; and
two type steps on one line make a line box a pixel taller than either, which
puts a whole table off the grid. None of the three is visible in a screenshot.

## The density case

`registry/package-passive.html` is `passive 1.3.4`: 8,977 parts, and a part row
that carries fifteen fields. It is the page the column sets exist for. Thirty
real rows are in the prototype; `SPEC.md` says what the live table does with the
other 8,947.

## Known imperfections

- Selecting the `All` column set pins the parts section under the bar as a
  full-height pane (`DESIGN.md` §5.3). That is the only way a frame-sticky head
  can hold over its rows at every page scroll position, and it is what the
  route must do too — but it means the densest set is a mode you enter and
  leave, not a block you scroll past.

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
  direction — and the width is paid for out of the identifiers: a land name runs
  to 28 characters and gets 112 px, so it sets on three lines. The alternative
  was the sanctioned sideways scroll, where the third land is reached by a drag.
  A plate exists so that a state costs nothing; a drag is not nothing.
