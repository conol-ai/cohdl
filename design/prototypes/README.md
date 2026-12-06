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
| registry.cohdl.org | `registry/home.html` · `search.html` · `search-empty.html` · `search-loading.html` · `search-error.html` · `package.html` · `package-passive.html` (the density case) · `footprint.html` · `footprint-pending.html` · `footprint-nobody.html` |

`shots/` holds every page at 1440, 1024 and 390, full height.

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
                         # at 1440, 1024 and 390, on all sixteen pages
node tools/shots.mjs     # re-render shots/
```

`tools/check.mjs` is the mechanical half of the checklist. The rest — what the
eye lands on, whether a gap means something, whether a section is a frame round
nothing — is read, not run.

## The density case

`registry/package-passive.html` is `passive 1.3.4`: 8,977 parts, and a part row
that carries fifteen fields. It is the page the column sets exist for. Thirty
real rows are in the prototype; `SPEC.md` says what the live table does with the
other 8,947.

## Known imperfections

- The diameter callout on a one-pad land (`footprint-nobody.html`) is set in
  user units, so on a drawing 2 mm across it comes out larger than it would on a
  10 mm one. It reads, but it is not yet proportional to the drawing.
- `tools/land.mjs` has only been exercised on the five footprints used here:
  two-column leaded parts, a DFN with an exposed pad, a 14-pad LGA and a single
  round pad. A part with pads on four sides will need its span rule revisited.
- The home page is the benchmark page moved onto the shared layer. Its figure 2
  is the older generator's output, so its pitch dimension sits on pads 3 and 4
  rather than 1 and 2. Same geometry, different pair.
