# Redesign directions

Three rendered directions for cohdl.org and registry.cohdl.org. Nothing in this directory is
deployed: the site Worker serves `site/public` and the registry serves its Vite build.

Open them from the repository root:

```sh
python3 -m http.server 5310 --bind 127.0.0.1
```

| | Marketing home | Registry package page |
| --- | --- | --- |
| A · Data Book | <http://127.0.0.1:5310/design/directions/a-databook/> | <http://127.0.0.1:5310/design/directions/registry.html?d=a> |
| B · Mask | <http://127.0.0.1:5310/design/directions/b-mask/> | <http://127.0.0.1:5310/design/directions/registry.html?d=b> |
| C · Blueline | <http://127.0.0.1:5310/design/directions/c-blueline/> | <http://127.0.0.1:5310/design/directions/registry.html?d=c> |

The registry page is one HTML structure in all three; a direction changes only type, palette,
density and one signature move, which is how a working screen should differ. The A/B/C switch
in its corner is prototype chrome.

## What is real on these pages

- The Blinky source and the E113 diagnostic are from `site/public/docs/getting-started/`.
- `transistor 0.3.3`, its 47 parts, its hash, its land's pad placements and its body's size are
  what registry.cohdl.org returned on 2026-12-06.
- The dashed body outline in the land drawings (1.3 × 2.9 mm) is drawn from the datasheet range
  in the package's evidence record, not from the package's own courtyard.
- The compiler stage captions in direction B and the error-code ranges in direction A's block
  diagram are written from `CLAUDE.md` and need a check against `docs/error-codes.md` before
  they ship.

## A · Data Book — recommended

An engineer at a desk in daylight, a datasheet PDF open beside the layout tool: light.
Committed colour: one saturated copper carries the cover, the registry shell and every table
band, and it is the colour of the pads in every land drawing. Archivo (one variable family,
wide for titles, narrow for table heads) with JetBrains Mono for code.

## B · Mask

Late evening, the board just back from the fab, held under a desk lamp to read the silkscreen:
dark. Drenched: the page is solder mask, panels are copper pours under it, type is silkscreen
white, actions are gold pads. Barlow Condensed and Barlow with Azeret Mono.

## C · Blueline

A design review mid-morning, the drawing on the wall display and a red pen on the table: light.
Restrained: one blue ink on blue-white paper, red reserved for the compiler's markup. Routed
Gothic (drawing-template lettering) with B612 and JetBrains Mono.

## Fonts added for the prototypes (`fonts/`)

| File | Bytes | Licence |
| --- | --- | --- |
| archivo-var.woff2 | 90,096 | SIL OFL 1.1 |
| jetbrains-mono-var.woff2 | 40,480 | SIL OFL 1.1 |
| barlowcond-normal-600.woff2 | 14,844 | SIL OFL 1.1 |
| barlow-normal-400.woff2, barlow-normal-600.woff2 | 15,656 + 15,832 | SIL OFL 1.1 |
| azeret-mono-var.woff2 | 26,216 | SIL OFL 1.1 |
| b612-normal-400.woff2, b612-normal-700.woff2 | 12,448 + 12,628 | SIL OFL 1.1 |
| routed-gothic.ttf | 57,516 | SIL OFL 1.1 (github.com/dse/routed-gothic) |

Only the chosen direction's fonts move into `site/public/fonts`; the rest are deleted with this
directory when the redesign lands.
