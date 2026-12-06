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
| `js/proto.js` | `site/public/js/site.js` (new) | Site only. The registry gets the same three behaviours from React: the draw-in observer, the tab state, the column set. |
| `tools/land.mjs` | `registry/src/ui/lands.tsx` (extend) | The prototype generates SVG as a build step; the app must do the same computation at render time from the API-docs document. Same four dimensions, same rule for choosing them, same `<title>`/`<desc>`. |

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
| Home / search | `registry/home.html`, `search.html` | `Home()` in `routes.tsx` | 5.12 item list, 5.6 field, 5.13 empty |
| Empty / loading / error | `search-empty.html`, `search-loading.html`, `search-error.html` | same route's three states | 5.13, 5.14, 5.15 |
| Package | `registry/package.html` | `PackagePage()` in `routes.tsx` | 5.4 tabs, 5.5 chip, 5.3 data table, 5.8 code block, 5.10 land drawing, 5.12 item list |
| Footprint | `registry/footprint.html` | `Catalogue()` / `lands.tsx` | 5.10 land drawing, 5.11 viewer frame, 5.3 data table, 5.5 chip |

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
3. **The lands strip is a second request.** `/api/models?pkg&version` is what
   tells the package page which lands have a body. It is already how the app
   learns this; what changes is that the answer is now visible above the fold
   instead of behind a tab. Render the strip from the footprint list first and
   fill in the body chips when the models response lands — the strip must not
   wait, and a card without its chip yet shows no chip rather than a wrong one.
   (Open question, carried from the 3D work: that endpoint walks the whole tar.
   Its cost on `passive` is still unmeasured.)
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
`data-label`.
