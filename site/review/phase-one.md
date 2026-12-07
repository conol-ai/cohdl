# Phase 1 implementation evidence

Frozen appearance reference: `f4430728`, `redesign/site-registry`.
Implementation branch: `implement/site-phase-one`. This is the six-page static
site only. No registry, compiler, library, package-manifest, lockfile, sidecar,
Worker, header or token-file change. No merge and no deployment.

The interrupted work was preserved before implementation with
`git stash push -u -m "sonnet-first-draft"`. It was not popped or used as the
implementation baseline.

## Pages and comparison

All six routes are ordinary files served from `site/public/`, with no frontend
build step. Every stylesheet, image and font request resolves outside `design/`.
The preview used the unchanged CSP extracted from `site/src/worker.ts`.

| Page | Real route | Comparison sheet |
| --- | --- | --- |
| Home | `/` | [1440 / 1024 / 390](screenshots/home-comparison.jpg) |
| Docs index | `/docs/` | [1440 / 1024 / 390](screenshots/docs-comparison.jpg) |
| Error reference | `/docs/errors/` | [1440 / 1024 / 390](screenshots/doc-errors-comparison.jpg) |
| Getting started | `/docs/getting-started/` | [1440 / 1024 / 390](screenshots/start-comparison.jpg) |
| Blog index | `/blog/` | [1440 / 1024 / 390](screenshots/blog-comparison.jpg) |
| Release post | `/blog/cohdl-0-11-0/` | [1440 / 1024 / 390](screenshots/post-comparison.jpg) |

There are **36 full-page PNGs and 36 viewport PNGs** in
`/tmp/cohdl-site-review/`; their archive is
`/tmp/cohdl-site-review/screenshots.zip`. Filenames are
`PAGE-WIDTH-site.png` and `PAGE-WIDTH-prototype.png`, with `-top` for the viewport.
The committed sheets show both versions at every width. The original PNGs,
not the compressed review sheets, were compared. All six sheets and the full
home/post captures were visually inspected.

[measurements.json](measurements.json) records the measured boxes and findings.
The viewport sizes were exactly **1440 × 900, 1024 × 768, 390 × 844**, at device
scale 1. The h1 x/y/width/height matches the prototype exactly in all 18 cases.
“Top changed” below is the percentage of viewport pixels for which any RGB
channel differs by more than 10; it is not a claim of full-page parity.

| Page | Width | Site height | Prototype height | Height delta | Top changed |
| --- | ---: | ---: | ---: | ---: | ---: |
| home | 1440 | 5215 px | 5194 px | +21 px | 0.0% |
| docs | 1440 | 1694 px | 1694 px | +0 px | 0.61% |
| doc-errors | 1440 | 15421 px | 2905 px | +12516 px | 2.883% |
| start | 1440 | 7336 px | 4865 px | +2471 px | 3.617% |
| blog | 1440 | 2002 px | 2002 px | +0 px | 0.0% |
| post | 1440 | 4732 px | 2401 px | +2331 px | 0.92% |
| home | 1024 | 5250 px | 5250 px | +0 px | 0.0% |
| docs | 1024 | 1694 px | 1694 px | +0 px | 0.577% |
| doc-errors | 1024 | 15274 px | 2856 px | +12418 px | 3.521% |
| start | 1024 | 7378 px | 4907 px | +2471 px | 4.172% |
| blog | 1024 | 2422 px | 2422 px | +0 px | 0.0% |
| post | 1024 | 4963 px | 2744 px | +2219 px | 5.014% |
| home | 390 | 6755 px | 6629 px | +126 px | 0.0% |
| docs | 390 | 2219 px | 2282 px | -63 px | 9.473% |
| doc-errors | 390 | 18690 px | 3269 px | +15421 px | 4.923% |
| start | 390 | 8659 px | 5320 px | +3339 px | 7.779% |
| blog | 390 | 3563 px | 3633 px | -70 px | 4.273% |
| post | 390 | 5467 px | 2744 px | +2723 px | 1.633% |

The differences are intentional and reviewable:

- **Home:** the entire first viewport is pixel-identical at all three widths.
  The build transcript now includes the real package-qualified footprint paths
  and the 3D manifest line (+21 px). Its BOM follows the actual emitted order
  and uses Mono identifiers. At 1024 that table saves one wrapped line,
  offsetting the transcript's added line (net height delta 0).
  At 390 the prototype's four-column BOM overflowed the viewport by 131 px;
  the implementation uses the design's fixed reference column and labelled
  stacked values, a full-width caption and joint-aware footprint breaks. Mobile section gaps are 4, 5, 6, 4, 5 lines rather than the
  prototype's repeated four-line gaps. Reading reference lines use 21 px Code
  leading, removing a measured 7 px excess per row.
- **Docs index:** identical desktop geometry. The lead's category arithmetic
  is corrected to two starting documents, five references and two records,
  matching the nine actual rows. At 390 the reference-line repair removes
  7 px per row (63 px total). All placeholder links resolve to real routes.
- **Error reference:** the prototype was a short selection. The existing site's
  full reference, block tables, severity policy, example and navigation are
  retained in the approved prose/table/code components. This accounts for the
  much greater height. Three unsupported omega glyphs are written as “Greek
  capital omega (U+03A9)” rather than falling back to an unapproved font.
- **Getting started:** the existing installation instructions, complete guide,
  build explanations and canonical-format section are retained rather than
  deleted to fit the prototype excerpt. Published dependency versions and
  transcripts were rerun with a clean temporary cache; the source's blank line
  is retained so the E113 and E701 source locations are correct. The actual
  build includes three model files. The source examples and raw BOM remain
  complete. These content differences explain the additional height.
- **Blog index:** pixel-identical first viewport at desktop/tablet; all ten rows
  have real destinations. At 390 the Code-leading repair removes 7 px per row
  (70 px total).
- **Release post:** the entire existing published article is retained, including
  build output, model manifest, provenance, review status and update instructions.
  Its historical release-time statements remain historical text. The prototype's
  body figure is included with a fresh render. At 1024 the prototype's article
  spans into the metadata columns and sends metadata below the whole article;
  the implementation reserves columns 10–12 for the facts and puts the article
  in 4–9 (454.4 px rather than 512 px), keeping the metadata in its margin.

The fresh body still is **not a copy of the prohibited prototype asset**. It is
rendered from `design/benchmark/tools/SOP8P65X490X110N.glb` with the checked-in
renderer, then flattened onto the token ground before WebP encoding. Transparent
WebP readback caused visible artifacts and was rejected during visual QA.
The final image is opaque, 1400 × 829, and the mesh reports
`4.900 x 3.000 x 1.100` mm. Its SHA-256 is
`8f0bb01d8a383bd70e6d869e31f16fc8b6b9a9a8cf73910bc405940d3956be19`.

Development-only regeneration (uses existing Chrome/playwright-core and Pillow,
adds no site dependency and is not part of serving/building the site):

```sh
PLAYWRIGHT_MODULE=/path/to/existing/playwright-core node site/tools/render_body.mjs /tmp/cohdl-body.png
python3 site/tools/prepare_body.py /tmp/cohdl-body.png
```

The preparation step was rerun against its source capture and reproduced the
final WebP byte for byte.

## Tests and actual output

```text
python3 site/tools/test_static.py
Ran 11 tests in 0.451s
OK

PLAYWRIGHT_MODULE=/path/to/existing/playwright-core node site/tools/verify.mjs
233 assertions, 0 failures; 36 full-page screenshots plus 36 viewport screenshots

cargo test --locked
exit 0; 75 result summaries; 1141 passed, 0 failed, 1 ignored

/opt/homebrew/bin/npm run typecheck --prefix site
> cohdl-site@0.1.0 typecheck
> tsc --noEmit
exit 0

node site/node_modules/wrangler/bin/wrangler.js deploy --cwd site --dry-run --outdir /tmp/cohdl-site-build
wrangler 4.121.0
Read 153 files from the assets directory
Total Upload: 6.03 KiB / gzip: 2.55 KiB
--dry-run: exiting now.
exit 0

git diff --check
(no output), exit 0
```

The existing ignored test is `robot_dog_mainboard_builds_cleanly`: its checked-in
ignore reason says the example is not in the repository yet. No new test is
ignored. The browser suite initially detected the BOM overflow and subsequently
the mobile reading-row error; both were fixed before the clean final run.
Static contracts are wired into the existing site's CI job without adding a
package script or dependency. Browser tests use an already-installed tool and
are deliberately not a new CI dependency.

Full Rust output: `/tmp/cohdl-site-cargo-test.log`. Static output:
`/tmp/cohdl-site-static-tests.log`. Browser output:
`/tmp/cohdl-site-browser-tests.log`.

The executable used for content verification reported:
`cohdl 0.11.0 (aarch64-apple-darwin)`. A copy of it was run in `/tmp` so automatic
local-library discovery could not substitute unpublished package content.
`COHDL_HOME` was an empty temporary cache. Check/build stayed offline after
install. Observed output, with only the cache prefix normalized to `~/.cohdl`:

```text
fetched connectors 0.5.5 -> ~/.cohdl/registry/connectors/0.5.5
  fetched led 0.2.3 -> ~/.cohdl/registry/led/0.2.3
  fetched passive 1.3.4 -> ~/.cohdl/registry/passive/1.3.4
  fetched std 0.3.0 -> ~/.cohdl/registry/std/0.3.0
  installed 4 dependencies (4 fetched from the registry)
No errors found.
Built design `Blinky`: 3 instances, 3 nets
  wrote ./out/blinky.net
  wrote ./out/blinky-bom.csv
  wrote ./out/footprints/connectors-headers-smd_254-FP_Socket_2x3_254_SMD.kicad_mod
  wrote ./out/footprints/led-FP_LED_0603_1608Metric_WURTH.kicad_mod
  wrote ./out/footprints/passive-RESC_0402.kicad_mod
  wrote ./out/blinky-models.json (3 3D model files in ./out/3d)
  wrote ./design.lock
```

E113 and E701 were both rerun by mutating only the temporary example, returned
exit 1 and matched the published source locations `src/main.cohdl:6:39` and
`src/main.cohdl:4:5`. Their actual output is retained in
`/tmp/cohdl-site-e113.log` and `/tmp/cohdl-site-e701.log`.

## Checklist evidence

“Static” means `python3 site/tools/test_static.py` (11/11 passed); named methods
below are directly callable with unittest's test selector. “Browser” means
`site/tools/verify.mjs` (233/233 passed), whose `measure()` is the console
snippet used on the real pages. `measurements.json` contains every page/width
result, including empty finding arrays. Grep evidence is reproduced verbatim in
[grep-evidence.txt](grep-evidence.txt); it scans only the six changed HTML pages
and their two stylesheets, as the checklist's `PAGES` definition requires.
Additional colour-role/hover/transition source locations are in
[role-evidence.txt](role-evidence.txt).
Legacy pages/styles outside Phase 1 are not represented as redesigned.

| Row | Result and evidence / snippet |
| --- | --- |
| T1 | Pass. Colour grep: six `theme-color` tags, one bench radial gradient, two debug-overlay gradient lines; no other literal. See grep evidence. |
| T2 | Pass. Font-face/font-stack grep: no matches; static `test_design_bans`. |
| T3 | Pass. `test_tokens_resolve`: `var(--…)` uses minus declarations is empty; figure ratios are supplied in the linked site stylesheet. |
| T4 | Pass. 37 section-1 properties compared against cohdl-ai `a33e088c` (the documented `--pcb-dim` addition after `3ddc7149`): `{}` mismatches. Tokens also byte-identical to `f4430728`. |
| T5 | Pass. `test_token_order_and_preloads` asserts the exact sequence tokens/system/site on all six pages. |
| C1 | Pass. Browser `maxCopper <= 1`, scanning 7 px scroll increments at 1440; maximum is 1 on home and 0 on the other pages. |
| C2 | Pass. CSS usage audit: copper fill on primary/skip focus, copper outline/selection, active tab underline in shared components, hover links; keyword ink is the specified `--cu-hi` syntax role. No copper heading or drawing pad. |
| C3 | Pass. `--ok/--warn/--bad` source audit: syntax `.s/.u/.e`, correction `.hit/.note`, status/state components only. No status-coloured marketing accent. |
| C4 | Pass. `--pcb-*` declarations in new CSS occur under `.land`; material colours in the still. No `--steel` use in either new stylesheet. |
| C5 | Pass. Console/source: `.land .pads rect` fill is `--pcb-cu-top`; `.btn--primary` background is `--cu`. |
| C6 | Pass. Text grounds remain the approved tokens: body 16.08:1 and muted 7.95:1 on bg, 15.03/7.43 on code surface. `--tx-3` is limited to prompts, line numbers, separators, courtyard and rules. |
| C7 | Pass. Exactly one `.hit` in home; `.note` reproduces the observed E113 message/help. Temporary compiler run returned the exact line/column above. No ring on docs or post. |
| C8 | Pass. Status is written as `error[E113]`, `No errors found.`, or a shared word-bearing status chip; no colour-only site state. |
| Y1 | Pass. Weight grep: no matches. Explicit 400/500/600 tokens; `.prose strong` is 600 so retained strong text does not synthesize 700. |
| Y2 | Pass. Italic/small-caps/uppercase grep: no matches. Brand mark is a masked span rather than an `i`. |
| Y3 | Pass. Tracking source scan: minimum is Display's inherited `-0.04em`; no tighter value. |
| Y4 | Pass. Mono source audit: commands, source, package/path/version/part identifiers, diagnostic codes and references only. Prose headings/navigation remain Sans. |
| Y5 | Pass. Forbidden-glyph grep: no matches. fontTools cmap check of rendered text against both shipped faces found only omega; it was replaced with its Unicode name/code point. |
| Y6 | Pass. Browser asserts one h1 on all 18 page/width combinations; static semantics repeats this. One lead per page; only home's h1 uses Display. |
| Y7 | Pass. `test_token_order_and_preloads`: only Sans and optional Mono 400 preloaded. No Mono 500 preload, CDN or new font. |
| Y8 | Pass. Browser `small` array is `[]` everywhere; inline code floor is `max(0.86em, var(--code-size))`. SVG numerals exempt as specified. |
| G1 | Pass. Checklist block-height console snippet in `measure()` returns `off: []` on all 18 cases. |
| G2 | Pass. Browser `tableFindings: []`: reading rows on 28 px increments, data rows `21n+14`, first-line centers within 2 px and adjacent text at least 8 px apart; mobile BOM is the labelled stacked exception. |
| G3 | Pass. Border grep finds only `system.css` 714/728: absolutely positioned correction leaders. Rules use inset shadows. |
| G4 | Pass. Console `document.documentElement.scrollWidth - innerWidth` is 0 in all 18 cases. |
| G5 | Pass. Browser glyph-range line clustering returns `lines: []` at 1440 and 1024: Body <=72, Small <=80. No declared-width-only proof. |
| G6 | Pass. Browser checks home's actual section padding: 7/5/8/6/7 lines at desktop/tablet; 4/5/6/4/5 on phone. Other pages are one continuous article or index, with paragraph/subheading spacing inside it. |
| G7 | Pass. Media-query grep: only 68rem/47rem in new CSS; 79rem Display step remains in unchanged tokens. Motion preference queries are not width breakpoints. |
| G8 | Pass. At 390 `wide=0`; reading rows stack and BOM labels are visible with a fixed reference column. No table scroll container hides columns. |
| K1 | Pass. Radius grep: focus `1px` and the correction ellipse; correction leader corner is the explicitly permitted `border-bottom-left-radius`. |
| K2 | Pass. Browser keyboard Tab tests the skip ring at every size. Universal `:focus-visible` supplies 2 px copper/3 px offset to all controls; primary has the specified inset ink ring. |
| K3 | Pass. Browser first Tab is `.skip` in all 18 cases; static first-focusable check also passes. |
| K4 | Pass. All six theme tags are `#0e0f11`; root `color-scheme: dark`; shared `::selection` is copper/ink. |
| K5 | Pass. Real clean-cache install, check, build and both broken checks were executed. No window dots or fake status chrome. Logs and exact output above. |
| K6 | Pass. `test_land_geometry_is_generated` byte-compares inline SVG with `node design/benchmark/tools/gen-land.mjs`; title/desc/pads/dimensions all generated from the checked-in footprint record, including the 0.12 mm witness clearance. |
| K7 | N/A. None of these six views fetches product data; there is no loading/empty/error request state. Images are static assets, not a client viewer. |
| K8 | Pass. Hover source audit: colour/background/underline changes only, no transform, padding, width, height or position change. |
| K9 | N/A. Registry body-state plate is Phase 2. |
| K10 | N/A. No tabs or segmented controls on these six pages; nav current sections are set in static HTML. |
| D1 | N/A. Registry dense-table/pinned-pane behavior is Phase 2. Site reference tables are ordinary non-sticky tables. |
| D2 | N/A. 8,977-row registry virtualization is Phase 2; no substitute static result is claimed. |
| D3 | N/A. Registry column-set/filter performance is Phase 2. |
| D4 | N/A. Registry active column sets are Phase 2. The site's mobile BOM is separately tested by G1/G2/G4. |
| D5 | N/A. Registry URL filter/column state is Phase 2. |
| D6 | N/A. Registry sticky landmarks are Phase 2. |
| M1 | Pass. Browser under reduced motion finds `moving: []` at every size; both static figures are complete. |
| M2 | Pass. Separate JavaScript-disabled browser context checks all six routes: visible h1, no visible nonfunctional copy control, dimension dash offset 0. Text, images and links are HTML. |
| M3 | N/A: no draw-in runtime. Figures intentionally remain in their complete state, following the absolute instruction against unnecessary page JavaScript. Only clipboard enhancement ships. |
| M4 | Pass. Motion grep finds only `animation: none !important` in the reduced-motion reset. |
| M5 | Pass. Transition source scan: colour/background/underline; shared opt-in figure stroke/opacity/clip transitions only. No page opts into `.js` motion. |
| B1 | Pass. Eyebrow/kicker grep: no matches. |
| B2 | Pass. Gradient/glass grep: only the two debug-overlay lines and one bench dot-grid declaration. |
| B3 | Pass. Markup/CSS audit: no section numbers, HUD, marquee, tilt or reveal class. CSS section-symbol occurrences are design citations in comments. |
| B4 | Pass. Pages use tables/prose/figures. Home's final three items are unboxed definition rows, not sibling filled cards. No plate exception is needed. |
| B5 | Pass. No side stripe. Correction's mobile rule is full-width across its top; code/table edges are neutral inset rules. |
| B6 | Pass. Home has source, output/BOM, generated land/body, two actual photographs and linked definition prose; no empty decorative frame. |
| B7 | Pass. Headings read from the approved prototype or retained document headings; no X-not-Y/three-word triad added. |
| P1 | Pass. Inline-style/script grep: no matches. `test_content_security` rejects inline style, handlers and scripts without src. |
| P2 | Pass. `git diff 32b3c619 --stat -- registry/src/worker site/src/worker.ts`: no output. Browser console/CSP errors empty. |
| P3 | Pass for site. Static script list is only clipboard on two routes; zero canvas, viewer script or model/mesh request. Registry lazy loading remains untouched and unclaimed. |
| P4 | Pass. `git diff 32b3c619 --stat -- lib/`: no output. The one-time protected-file diff is empty. |
| P5 | Pass. No frontend build; `site/package.json` and lockfile unchanged. HTML/CSS are served directly. Development-only screenshot tools are not in any build hook. |
| P6 | N/A. Registry test/build commands were not run or represented as site validation; registry changes are excluded from this phase. |

## Limits and handoff

Exact full-page pixel parity is **not** claimed: it would require deleting
published content or preserving the measured prototype defects. Every retained
content difference and layout repair is listed above with measured dimensions.
The no-JavaScript rule takes precedence over the optional draw-in/debug-query
behavior: drawings are static, and no script is added to the four complete
reading pages just to toggle `?grid`. The shared overlay CSS remains available
for development by setting `show-grid` in the inspector.

The registry's API, body states, 3D viewer, parts density and performance gates
remain completely outside this PR. No production or live-editor human checkpoint
was attempted. There is no blocked implementation work for the six static pages.
The one repository test already marked ignored remains ignored for its existing
missing-example reason.
