# Design checklist

What an implementation of [`DESIGN.md`](DESIGN.md) is checked against. Every item
is a yes or a no. Section numbers refer to DESIGN.md. Where a command is given, run
it from the repository root; it must print nothing.

`PAGES` below means the files you changed: for the site, the page's `.html` and its
`.css`; for the registry, `registry/src/ui/*.css` and `*.tsx`.

Rows marked **[site]** or **[registry]** apply to that surface only. `BASE` is
`32b3c619`, the commit the redesign started from: the branch carries earlier,
unrelated work, and a platform row tests what the redesign changed, not what
was already there.

Rows measured by script, on rendered pages, at 1440 × 900, 1024 × 768 and
390 × 844. All three must exit clean:

| Script | Rows |
| --- | --- |
| `node design/prototypes/tools/check.mjs` | G1, G4 |
| `node design/prototypes/tools/measure.mjs` | G5, K9 (fold and sideways), D1, G2 (a row's cells share one text line and do not touch), K10 |
| `node design/prototypes/tools/verify.mjs` | G2 and D1 in all four column sets, D4, B4 (the plate exception, including hover), Y8 |

Since gate 4 `verify.mjs` also covers D1 (a)–(e), D6 and K9's clipping and
break-point tests, each with a negative control: an assertion counts only if
it has been seen to fail on a build broken for it (gate 4 broke the landmark
offset by 7 px and six D6 assertions went red). A control fails; it does not
crash: with the history push removed, the Back assertion threw at
`verify.mjs:188` and the 120-odd assertions after it never ran.
**Gate 5:** that holds for every broken build, not for the one patch it
was repaired against. With the push turned into a `replaceState` that keeps
the `pushed` stamp, Escape leaves the page and the run dies at
`verify.mjs:275` after 58 ok and 3 failed. No assertion may read a page it
has not checked is there; a throw inside a block is one failure of that
block; and the last line states how many assertions ran against how many
exist, failing if they differ. Since gate 5 the suite covers D1 (b) on
arrival by link, D4 in all three sets and K9 (i) and (ii). Still not
scripted (gate 5): D1 (f) above and below the table and sideways in All,
and D4's long-list case.

`verify.mjs` was added by the implementer after the first gate, because B4's
plate test and D4 are each four separate conditions and reading them off a
screenshot is how a form passes a reading it does not meet.

## Tokens

- [ ] **T1** No colour literal outside `site/public/css/tokens.css`.
      `grep -nE '#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(|oklch\(' PAGES` prints only the
      `theme-color` meta tag, the bench dot grid (§4.5) and the `?grid` overlay.
- [ ] **T2** No `@font-face` and no font stack outside `tokens.css`.
      `grep -nE '@font-face|font-family:\s*[^v[:space:]]' PAGES`
- [ ] **T3** Every `var(--x)` a page reads is declared in `tokens.css` or is a
      page-local variable set in the same file.
- [ ] **T4** `tokens.css` section 1 still matches cohdl-ai `globals.css:52-111`
      name for name, value for value.
- [ ] **T5** The site page links `/css/tokens.css` before its own stylesheet; the
      registry's first stylesheet import in `main.tsx` is `tokens.css`.

## Colour

- [ ] **C1** At 1440 × 900, at every scroll position, at most one element has a
      `--cu` fill (§2.2 rule 1).
- [ ] **C2** Copper appears only on a primary button, a focus ring, a selection, an
      active tab's underline and a hovered link (§2.2 rule 2).
- [ ] **C3** `--ok`, `--warn`, `--bad` appear only on a status, an error, the
      correction, or code syntax (§2.2 rule 3).
- [ ] **C4** `--pcb-*` appear only inside a drawing, a board render or a still.
      `--steel` is never written; the blue is always `--pcb-dim`.
- [ ] **C5** No pad is `--cu`; no control is `--pcb-cu-top` (§2.3).
- [ ] **C6** Body and muted text are ≥ 4.5 : 1 on their own ground. `--tx-3` is on
      nothing a reader needs.
- [ ] **C7** Nothing is ringed in red except a token the compiler rejected, and
      the note beside it is the compiler's words verbatim (§5.9).
- [ ] **C8** Every status is a word as well as a colour.

## Type

- [ ] **Y1** Only weights 400, 500 and 600. `grep -nE 'font-weight:\s*(700|800|900|bold)' PAGES`
- [ ] **Y2** No italic, no small caps, no uppercase transform.
      `grep -nE 'font-style:\s*italic|font-variant(-caps)?:\s*[a-z-]*small-caps|text-transform:\s*uppercase|<(i|em)>' PAGES`
- [ ] **Y3** No tracking tighter than −0.04em.
- [ ] **Y4** Mono only on identifiers: code, paths, names, versions, part numbers,
      error codes, hashes (§3.2 rule 1).
- [ ] **Y5** No glyph outside the subset. `grep -n '→\|←\|✓\|◆\|•\|Ω\|Ω\|μ' PAGES`
      **Gate D:** `Ω` is in none of the three files (fontTools: 232, 229 and
      229 codepoints; neither U+03A9 nor U+2126, and of the two mu only
      U+00B5), and no page built on this system shows one: 0 in the six site
      pages and the fourteen registry states. It is not true that no page
      shows one. Four pages still on the old sheet do, 15 glyphs in all
      (`docs/language`, `docs/spec`, RFC-001, RFC-011: the pages that tell a
      reader `Ω` is never accepted), and seven text files under `lib/` (six
      package documents, one source comment) carry it into the registry's
      document view. Under this stack it is drawn by
      the system: `.SF NS` beside Plex Sans, Menlo beside Plex Mono (macOS,
      measured). **Owner's decision, 8 December 2026: accept the system
      face.** `Ω` stays in `.SF NS` / Menlo and the three subsets stay as
      they are, with no glyph added upstream: the four pages that show it
      are unconverted and will be revisited when they move to the new
      sheet, so adding a glyph to a byte-frozen studio subset for them now
      is premature. The grep's one line
      today is `preview.tsx:339`, a `→` in a doc comment from August; a
      glyph in a comment is not a glyph on a page.
- [ ] **Y6** Exactly one `h1` on every page and in every state of it (a results,
      empty, loading or error view still has its `h1`; it may be visually the
      search field's label). Display is used once on a marketing page and never
      in the registry; at most one Lead paragraph per page.
- [ ] **Y8** No rendered text below 13 px outside a drawing. Inline code inside
      Small text is the usual offender: 0.86em of 14.5 px is 12.5 px. In Small
      and Label contexts inline code is set at the Code step's size, not 0.86em.
- [ ] **Y7** Only `ibm-plex-sans.woff2` (and `ibm-plex-mono-400.woff2` if the first
      screen shows code) is preloaded.

## Grid and rhythm

- [ ] **G1** Every block element's height is a multiple of 7 px at 1440, 1024 and
      390. Run this in the page's console; it must return `[]`:

      ```js
      [...document.querySelectorAll('body *')].filter(e => {
        const r = e.getBoundingClientRect(), d = getComputedStyle(e).display;
        if (!r.height || d.startsWith('inline') || (e.closest('svg') && e.tagName !== 'svg')) return false;
        return r.height > 2 && Math.abs(r.height / 7 - Math.round(r.height / 7)) > 0.01;
      }).map(e => `${e.tagName}.${e.className} ${e.getBoundingClientRect().height}`)
      ```

- [ ] **G2** Every table row is on the quarter grid: a reading row is a multiple of
      28 px plus 28 px of padding; a one-line data row is 35 px **in every
      column set, including All** (a set that wraps a cell has the wrong columns
      or the wrong widths). Inside a row every cell sets its text on the same
      line (centres within 2 px) and neighbouring cells' text is at least 8 px
      apart: a 35 px row whose values sit 6 px above its name is not a row
      (gate 2; `measure.mjs`).
- [ ] **G3** No `border-top` / `border-bottom` used as a rule; rules are inset
      shadows (§4.1). `grep -nE 'border-(top|bottom):' PAGES` prints only the
      correction's leader, which is an absolutely positioned pseudo-element and
      takes no space.
- [ ] **G4** `document.documentElement.scrollWidth === innerWidth` at 1440, 1024
      and 390.
- [ ] **G5** Running text is measured, not declared: on the longest rendered line
      of any paragraph, table cell, caption or list item, Body has at most 72
      characters (the 68 target plus tolerance for a line of narrow glyphs) and
      Small at most 80, at 1440 and 1024. `measure.mjs` counts them. A declared
      `max-width` proves nothing: `68ch` measured 91.
- [ ] **G6** **[site]** No two consecutive section gaps on a page are equal, and
      each is a whole number of lines between 4 and 8 (§4.2).
      **[registry]** A working view is not paced like an essay: gaps between
      blocks are whole lines, 1 or 2 inside a view and at most 4 between the
      page head and the view. No gap of 5 lines or more anywhere in the registry.
- [ ] **G7** Only the three breakpoints 79rem, 68rem, 47rem.
      `grep -n '@media' PAGES` shows no other width.
- [ ] **G8** At 390 every table still reads without horizontal scrolling (§5.1, §5.3).

## Components

- [ ] **K1** No `border-radius` other than the focus ring's `1px` and the
      correction's hand-drawn ring and leader corner (§5.9).
- [ ] **K2** Every interactive element shows the §5.16 ring on keyboard focus;
      no `outline: none` without a replacement.
- [ ] **K3** A skip link is the first focusable element.
- [ ] **K4** Selection is copper; `theme-color` is `#0e0f11`; `color-scheme: dark`.
- [ ] **K5** Code and terminal output on a page are real and current; no window
      chrome round them (§5.8).
      **Gate D:** and at 1440 an article shows it whole. `.prose` is capped
      at the measure, so a figure inside it was 512 px on any screen: seven
      of the ten blocks on `docs/errors` and `docs/getting-started` hid 54 to
      362 px of real output beside 382 px of empty grid, and the frozen
      prototype has the same boxes, so the fault was the design's. Text
      keeps the measure; a figure that does not fit it grows to its longest
      line and stops at the grid's edge (`site.css`, last rule; 36 of 4,833
      boxes moved, all inside those figures, none at 390). On a post since
      1 January 2027, when its article moved to column 1: there nine columns
      end clear of its facts (A5). `site/tools/verify.mjs` asserts it
      with a control. Still open, and filed here rather than fixed: at 1024
      the grid has 694 px, so four blocks scroll (26 to 180 px), and at 390
      eight do; they are focusable, and none carries the `aria-label` §5.8
      asks of a block that scrolls.
- [ ] **K6** Every numeral on a land drawing is computed from footprint data; the
      drawing has a `<title>` and `<desc>` that state them; no dimension line
      touches a pad (§5.10).
- [ ] **K7** Empty, loading and error states exist for every view that fetches,
      in the §5.13–5.15 forms.
- [ ] **K8** Hover changes colour only; nothing moves or resizes.
- [ ] **K9** **[registry]** On a package page, the body state of every land the
      page shows is above the fold at 1440 × 900, 1024 × 768 and 390 × 844,
      with no tab opened and no scroll **in either direction**. A plate that
      scrolls sideways (§5.20) passes only if a cell is visibly cut at the
      frame's edge (25–90 % of it showing) and the plate's head gives, in
      words, the states of the cells out of view. Lands the page does not show
      are counted by state beside the ones it does ("21 footprints: 18 with a
      body, 3 pending"). Lands without a body are shown first, **all of them
      before any land with one**, up to the number of cells. `measure.mjs`
      checks the chips' positions and the cut.
      **Gate 3:** a plate that fits by wrapping its identifiers passes only
      if no identifier is clipped (`scrollHeight <= clientHeight` on every
      name, at all three widths) and every line break falls after `_` or
      before an IPC token letter, never inside a number (`X1` / `10N` is not
      `X110N`). The reserved line count is derived from the longest footprint
      name in `lib/`, which is 66 characters, not 28: 76 of 332 names exceed
      28 and 48 exceed the 39 that three 112 px lines hold. Test with the
      66-character name in a cell, not only with the names the page ships.
      **Gate 4:** (i) no break after a `_` that stands between two digits:
      in a KiCad-derived name it is a decimal point, and `WLCSP_80_3_` /
      `5X3_27MM_` reads as 80.3 and 5 × 3.27 where the land is 3.5 × 3.27.
      146 of 332 names in `lib/` carry one. (ii) A token no line can hold
      breaks inside its own cell; it never overprints its neighbour. Test
      with an unmarked 17-character token in a 112 px cell (measured: it ran
      26 px into the next cell, because the name has no `min-width: 0` and
      `overflow-wrap: break-word` does not shrink a grid item). `lib/`'s
      longest token is 13 characters today and the registry takes names
      `lib/` has never seen. A seven-line identifier at 390 is accepted: the
      drawings and the state line are the plate, and they hold.
- [ ] **K10** A tab strip or segmented control has exactly one current item
      (`aria-current`), in every state page. `measure.mjs` counts them.

## Density (§5.3) — provisional until proven

The worked table is designed against 30 rows. It is not proven, and DESIGN.md
§5.3 stays provisional, until the implementer returns with all of **D1–D5**
measured in the built registry on the real `passive 1.3.4` document (8,977
parts), with screenshots at rows 1, about 4,500 and 8,977. If any one cannot be
met, stop and come back to the designer; do not shrink type, drop the frozen
column or paginate to get there.

- [ ] **D1** A sticky head never covers the row it heads: at scroll 0 its bottom
      edge is at or above the first row's top, and scrolled, it sits directly
      under the bar. (A head that is `sticky` inside an `overflow-x: auto` frame
      sticks to the frame, not the viewport. Choose one: the frame scrolls
      vertically and the head sticks at its top, or only All scrolls sideways
      and All gives up the viewport-sticky head.) `measure.mjs` checks scroll 0.
      **Gate 2:** giving up the viewport-sticky head is not giving up the
      head. In All the frame takes the first resolution: it is capped to the
      viewport below the bar, scrolls in both directions, and the head sticks
      at the frame's top. No set, at any scroll position, shows data rows with
      no column heads in view.
      **Gate 3:** All may be a pinned pane (a mode) only if all of these
      hold, each measured: (a) leaving it restores the page's `scrollY` and
      the frame's `scrollTop` row to within one row of where the reader was
      (the pinned section must not collapse the document: measured 1122 → 94);
      (b) Escape leaves it, and entering it pushes a history entry so Back
      leaves it and stays on the page; (c) while it is up, nothing it covers
      is focusable (the page behind is `inert`): Tab from the bar's last
      link lands on the column-set control; (d) the pane names its package
      and version in words; (e) the mode exists only where All is offered:
      at or below 47rem the section is never `position: fixed`, whatever
      `data-cols` says, and the current item is never a hidden one.
      **Gate 4:** (a) is read as row continuity, and that reading is the
      rule: the row under the head on the way out is the row the reader last
      had under the head in the pane; the saved `scrollY` is used only when
      they did not move. (b) Escape never navigates off the page: on arrival
      by a `?cols=all` link, or with no earlier entry, Escape replaces the
      entry with the previous set and stays (measured: it went back to the
      referring page). (c) "The page behind" is what the pane covers; the
      bar is not covered and stays live. (f) A page that sets
      `history.scrollRestoration = "manual"` owes the restore it took: after
      a reload, and after leaving for another document and coming Back, the
      reader is on the same row in the same set (measured: both land at
      `scrollY` 0 from 1000; a page without the table keeps 400).
      **Gate 5:** (f) restores the reader's place, and the row is their
      place only while the head is stuck over it. When the head is not
      stuck (the table not yet reached, or passed) the place is `scrollY`,
      restored exactly. Measured at 1440: a reload at `scrollY` 300 or 700
      landed at 784, and opening the page, following a link from the top and
      pressing Back landed at 784 too (826 at 390): a reader who never
      touched the table is thrown onto it. With the head stuck, the
      tolerance is one row and it is not a hole: the restored row is the
      same row by name and it snaps under the head (measured 6 to 30 px).
      In All the frame's `scrollLeft` is part of the place (measured 120 →
      0). Test at `scrollY` 0, 300, 700 and 1000, not at 1000 alone.
- [ ] **D6** The current group row is readable wherever it sticks, in all four
      sets and at any frame scroll in either direction: its top is the
      head's bottom (no overlap), its label is painted above the frozen
      column and the rows passing under it, and in All its label stays at
      the frame's left edge when the frame is scrolled sideways. Test:
      `elementFromPoint` on the stuck group label returns the label.
      (Gate 3: in every set the stuck row sat 7 px under the head and under
      the frozen cells, showing "arts" or nothing.)
      **Gate 4:** "current" is the rule: exactly one group row sticks, the
      one whose rows are under the head, and no two landmarks ever share a
      band; the incoming one pushes the current one up behind the head.
      **Gate 6:** the landmark sticks at 390 too. This row says "wherever it
      sticks" and D2 wants the current group row correct at row 4,500 of
      8,977; a static landmark leaves no group label in view there, so
      sticking under the 112 px mobile bar is what these two rows already
      ask for. The frozen prototype is static at 390 because it holds a
      dozen rows, not 8,977 — that is the prototype's limit, not a design
      decision, and an implementation that sticks there is complying with
      D2 and D6 rather than departing from them.
- [ ] **D2** With 8,977 rows loaded: at most 150 row elements in the DOM; a
      top-to-bottom scroll shows no blank band longer than 100 ms; the frozen
      identifier column, the head and the current group row are all correct at
      each of the three screenshot positions.
      **Gate 6:** the two 100 ms budgets here and in D3 are latencies, so the
      machine is half of the measurement and has to be recorded with it. One
      commit measured 13-73 ms per keystroke at load average 10 and
      119-324 ms at load 27 on the same ten cores; read without the load, the
      second set looks like a defect in the table. `verify.mjs` prints a
      MACHINE line for this reason. The budgets themselves do not move: a
      reader on a loaded laptop is still a reader.
- [ ] **D3** Switching column set changes no row's height and does not move the
      scroll position; typing in the filter updates the rows within 100 ms.
      **Gate 6:** the height clause is a table clause and holds above 47rem.
      At or below 47rem D4 governs instead: the row is a stacked card, its
      fields are the active set's, and its height is whatever those fields
      need under D4's 147 px cap. Holding one height across sets there means
      padding every set to the tallest — Fabrication went from 98 px to
      140 px, which is 377,034 px of empty travel over 8,977 rows, 43 % more
      scrolling for the same parts. This row asked for that; this row was
      wrong, and the cost is mine, not the implementer's. A stacked card
      shorter in Fabrication than in Identity is compliant from here on. So
      is a uniform 140 px: the clause is relaxed, not reversed, so nothing
      built against the stricter reading has to change to satisfy it.
      The 100 ms filter clause is untouched; see D2's note on the machine.
      **Gate D:** allowing both was not a decision; this is one. At or below
      47rem the card is 140 px in every set, because there the reader's place
      is a scroll offset (no head sticks over a card, D1 (f)) and an offset
      names the same card in every set only if every set's card is one
      height: a set switch moves nothing, and a saved place survives it.
      The price, stated: Fabrication's fields need 98 px (measured, 144 of 144
      sampled rows), so that set shows 5 cards a screen where it could show 7
      and travels 377,034 px further over 8,977 rows. A per-set height is
      admissible only once the place at 390 is a row, not an offset, and
      then D4's cap is re-measured in every set.
- [ ] **D4** At 390 the stacked form shows the active set only, every value
      prints its label, and one row is at most 6 lines (147 px). All is not
      offered at or below 47rem: fourteen stacked fields is 308 px a row
      (gate 5; it read "fifteen stacked fields is 329 px" until the count of
      alternates and their list became one column).
      **Gate 4:** measured in every set offered at 390, not in Identity
      alone. Sourcing is 182 px: six fields plus the identifier, and the
      label "Alt manufacturers" takes two lines of its 7 rem column.
      **Gate 5:** merging the count into the list is accepted: a count
      beside the complete list it counts is not a field, and `—` says none.
      The cap must then hold for any data, not for a package whose longest
      list is two names: a list is set as its first two names and `+N`, on
      one line at 390 (measured: five names made the row 161 px, and widened
      All from 1311 to 1512 px at 1440). Test with a five-name list.
      **Gate D:** the 1440 half of that test could not fail. Its baseline
      was the page as shipped, which carries a five-name list of its own, so
      the baseline went through the rule under test: with the rule deleted
      the table was 1471 px, the number the message names as the failure,
      and the line printed `ok` (1513 -> 1471). The baseline is now a table
      of two-name lists, which no rule can shorten, the allowance is the
      count's measured width (21 px), and the block carries a control. And
      the built registry is measured, not read: `passive 1.3.4`'s longest
      list is two names, so `registry/tools/verify.mjs` writes five into the
      published document in flight (390 Sourcing: one line, 140 px; 1440
      All: 1766.8 -> 1787.7 px, the count and nothing else).
- [ ] **D5** The column set and the filter are in the URL, and a link carrying
      them reproduces the same view.

## Motion

- [ ] **M1** With `prefers-reduced-motion: reduce`, the page's first paint is its
      final state and nothing transitions.
- [ ] **M2** **[site]** With JavaScript disabled, the page is complete: both
      figures drawn, all text present, all links working.
      **[registry]** The registry is a client-rendered application and has no
      no-script state to test; a static prototype of it may use `hidden` panels.
      What is tested instead: a drawing is complete on first paint for a reader
      who prefers reduced motion (M1).
- [ ] **M3** The draw-in runs once per figure and never replays on scroll.
- [ ] **M4** No `@keyframes`, no `animation:` in page CSS.
      `grep -nE '@keyframes|animation(-name)?:' PAGES` prints only
      `animation: none` in the reduced-motion reset.
- [ ] **M5** `transition` only on colour, background colour, underline colour and
      underline offset (plus the two draw-ins).

## Bans (§8)

- [ ] **B1** No uppercase tracked label above a heading; no element named or
      styled as an eyebrow or kicker. `grep -niE 'eyebrow|kicker' PAGES`
- [ ] **B2** `grep -nE 'background-clip:\s*text|backdrop-filter|linear-gradient|conic-gradient' PAGES`
      prints only the `?grid` overlay; `radial-gradient` appears once, as the bench
      dot grid.
- [ ] **B3** No section numbers, HUD, marquee, tilt or reveal-on-scroll in what a
      reader sees. A `§` in a stylesheet comment citing DESIGN.md is not a
      section number. Markup: `grep -niE '§|data-tilt|marquee|edge-hud|class="[^"]*reveal' *.html *.tsx`.
      Stylesheets: `grep -vE '^\s*(/\*|\*)' *.css | grep -niE 'data-tilt|marquee|edge-hud|reveal'`.
- [ ] **B4** No group of three or more sibling boxes with the same structure whose
      content is words; it is a table or prose. A **plate** (§8 ban 7) is the
      one exception and is tested as one: every cell is a different drawing or
      render computed from data; under it only an identifier and one state; no
      cell has a fill, a ring or a hover fill; the row never wraps at any of
      the three widths. Any one of those failing, and it is a card grid.
- [ ] **B5** No box with a coloured stripe on one side.
- [ ] **B6** No section that is a frame round nothing: each has source, output, a
      drawing, a render or a photograph, or it is a sentence.
- [ ] **B7** No heading in the form "X, not Y", no three-word triad, no sentence
      that could describe another product.

## Platform constraints (§10)

- [ ] **P1** Site pages have no inline `style=""` and no inline `<script>`.
      `grep -noE 'style="|<script[^>]*(>|$)' PAGES | grep -vE '<script[^>]*[[:space:]]src="[^"]+"'`
      **Gate D:** the rule is an attribute, so the grep reads the tag. It read
      one character — "a space, then not `s`" — so `<script async src=…>`
      was six hits on six compliant pages and `<script src="">` was none.
      A tag split across lines is reported; that is the safe direction.
- [ ] **P2** No change to the Worker's security policy or either CSP.
      `git diff BASE -- registry/src/worker site/src/worker.ts | grep -iE 'content-security|script-src|style-src|font-src'`
- [ ] **P3** No page requests three.js unless a body is present and asked for: the
      registry's main chunk contains no `WebGLRenderer`, and a package page with no
      body requests no viewer chunk and no mesh (check the network panel).
      `grep -l WebGLRenderer registry/dist/client/assets/index-*.js`
- [ ] **P4** `git diff BASE --stat -- lib/` is empty.
- [ ] **P5** The site still has no build step.
- [ ] **P6** Registry: `npm run typecheck`, `npm run lint`, `npm test` and
      `npm run build` pass.

## Phase 3 — the old sheet, the remaining routes, the posts

Specified in [`design/phase-three.md`](design/phase-three.md). `BASE3` is
`2077ae128b7207bec88540760d5782f688c4f1b9`. `SPEC3` is the head of
`design/phase-three` that the spec gate passes. Every row above this section
applies to these pages as well: `PAGES` is the nine post files, `site.css`
and `test_static.py` where they change, and `registry/src/ui/*.tsx` with
`registry.css`. Two files are outside `PAGES` until L6:
`registry/src/ui/styles.css` and `lands.css` are not edited at all in this
phase, only deleted at its end.

Three terms, defined in phase-three.md section 3 and used below as written
there:

- a **case** is one line of `design/tools/phase3-cases.txt`: route pattern,
  state, viewport. There are 174 (58 states at 1440 × 900, 1024 × 768 and
  390 × 844);
- a case's **identity** is the "Known by" cell of its state's row;
- the **state body** is every child of `main` except `footer.rfoot`. The
  shell's header and footer are never counted by an R row.

Each row says what its command prints on `BASE3`. That is the row's control:
a row that printed nothing before the work began has proved nothing by
printing nothing after it. The oracles are in `design/tools/` and are run
with `python3 -I`; `oracles` below is short for
`python3 -I design/tools/phase3_oracles.py`.

### L — the old sheet, and the seam that kept it

- [ ] **L1** The shell does not choose a stylesheet.
      `grep -rnE 'legacy-page|\.css\?url|createElement\(.(link|style)' registry/src/ui`
      prints nothing. On `BASE3` it prints **six** lines in three files:
      `registry.css:1250`, `styles.css:2`, `registry-pages.tsx:1`, `:2`,
      `:44`, `:64`. After the seam is removed and before L6 it prints one,
      `styles.css:2`, and that is the only stage at which one line is right.
      `RegistryLayout` renders its outlet without reading the path:
      `grep -n 'pathname' registry/src/ui/registry-pages.tsx` prints nothing
      (`BASE3`: `:36`, `:37`).
- [ ] **L2** One file imports CSS. `grep -rnE '^import .*\.css' registry/src/ui`
      prints three lines, all in `main.tsx`, in the order `tokens.css`,
      `system.css`, `registry.css` (`BASE3`: five; two in
      `registry-pages.tsx`). This is T5 with the rest of the tree included.
- [ ] **L3** The build has one stylesheet.
      `ls registry/dist/client/assets/*.css | wc -l` prints `1` after
      `npm run build` (`BASE3`: `3` — `index-*.css`, `styles-*.css`,
      `lands-*.css`). The three canonical imports are already bundled into
      `index-*.css`; this row needs no change to the Vite configuration, and
      a change to it is a finding.
- [ ] **L4** **The gate criterion: no route in the registry loads the old
      sheet.** Three things are checked, and the row fails if any one does.
      **(i) The routes are the registered ones.** A unit test under
      `npm test` imports `routeTree`, walks it, adds the root's not-found
      component and the router's default error component, and compares the
      set of route identities, by name, with the first column of
      `design/tools/phase3-cases.txt`. Today that set is ten: `/`,
      `/packages`, `/package/$`, `/account`, `/docs`, `/request`, `/admin`,
      `/admin/requests`, `(not found)`, `(route error)`. A registered route
      with no case fails and is named; so does a case for a path that is not
      registered. The test reads the tree, never the text of `routes.tsx`.
      **(ii) The cases are the named ones.** The sweep in
      `registry/tools/verify.mjs` prints one line a case,
      `<pattern> <state> <viewport> ok|FAIL`. Sorted, and with the verdict
      removed, those lines are the 174 lines of `phase3-cases.txt` (sha256
      `001ef9dd99063ddb849c6e7bfcaac788f51b684e5a72cf71432a5c0cb346fb0a`),
      each once. A line missing, extra or repeated fails the run. No count
      is compared with another count anywhere in this row. `oracles cases`
      exits 0 and prints `58 states, 174 cases, 10 route identities`: the
      file agrees with the state tables of phase-three.md.
      **(iii) Each case asserts, in this order:**
      (id) its identity. A case whose identity does not hold is `FAIL`
      whatever else is true of the page;
      (a) **one stylesheet, counted by identity.** The distinct URLs over
      `document.styleSheets` and every `link[rel~="stylesheet"]` are exactly
      one, and it is the asset `dist/client/index.html` names; no sheet is
      without an `href`; `document.adoptedStyleSheets` is empty. The same
      asset referred to twice is one identity;
      (b1) no element matches `.legacy-page`;
      (b2) no rule in any sheet has `legacy-page` or `@scope` in its text;
      (c) every element in `main` that has text of its own computes a
      `font-family` beginning `"IBM Plex Sans"` or `"IBM Plex Mono"`;
      (d) no element in the document computes `text-transform: uppercase`;
      (e) no element computes a `background-image` other than `none`, a
      `backdrop-filter` other than `none`, or a `border-radius` above 1 px,
      and the only non-inset `box-shadow` is on an open `dialog`.
      On `BASE3` the predicates alone, on the nine default URLs at
      1440 × 900 (identities are not asserted in this run: the states do not
      exist yet), measure:

      | URL | (a) identities | (b1) | (b2) rules | (c) not Plex | (d) uppercase | (e) image / radius / shadow |
      | --- | --- | --- | --- | --- | --- | --- |
      | `/`, `/packages?q=0402`, `/package/passive` | 1 | 0 | 1 | 0 | 0 | 0 / 0 / 0 |
      | `/account` | 3 | 1 | 2 | 15 | 2 | 3 / 6 / 2 |
      | `/docs` | 3 | 1 | 2 | 63 | 14 | 8 / 39 / 1 |
      | `/request` | 3 | 1 | 2 | 17 | 2 | 3 / 7 / 2 |
      | `/admin`, `/admin/requests`, `/login` | 3 | 1 | 2 | 3 | 0 | 2 / 3 / 1 |

      The converted routes report one sheet object and one link, the same
      URL: one identity. The one (b2) rule on them is `registry.css:1250`.
- [ ] **L5** L4 has been seen to fail, each way it can. Each control is a
      failed assertion, not a crash, and its output is in the ledger.
      (a) **A route that still loads `styles.css` fails.** Run on `BASE3`,
      the predicates fail as the table above says and no other way: (a),
      (b1), (c) and (e) fail on the six legacy URLs and pass on the three
      converted ones; (b2) fails on **all nine**; (d) fails on `/account`,
      `/docs` and `/request` only.
      (b) On the finished build, a second stylesheet link to a *different*
      URL, added to one case inside the harness, fails (a) for that case and
      for no other. A second link to the *same* asset passes: it is one
      identity.
      (c) **A page with an uppercase eyebrow fails.** On the finished build,
      with one element above an `h1` given `text-transform: uppercase`, (d)
      fails; and with one element in a source copy given the class
      `eyebrow`, B1's grep prints it.
      (d) **A route the source search cannot see.** In a disposable copy,
      `const ninth = "/ninth"; createRoute({ path: ninth, … })` is added and
      registered. (i) fails and names `/ninth`. A second copy that declares
      the route and does not register it passes: it is not a route.
      (e) **A case on the wrong screen.** `account/brand` served the
      contributor's `Me` fails (id). So does `admin/selected` with the two
      accounts' claims exchanged, and `admin-requests/list` served two rows
      with other part numbers.
      (f) **A case list that does not match.** With one case's line dropped
      from the sweep's output, one added, and one printed twice, (ii) fails
      each time and names the line.
- [ ] **L6** The old sheet is deleted last, alone, and its deletion changes
      nothing a reader can see.
      `git diff BASE3 -- registry/src/ui/styles.css registry/src/ui/lands.css`
      is empty at every commit before the one that deletes them. That commit
      touches no other file and comes after L4 is green.
      **(0) What carries the claim: the built client is the same bytes.**
      With one `node_modules`, `npm run build` is run from an empty `dist`
      at the commit's parent and at the commit, and each time
      `(cd registry/dist/client && find . -type f | sort | xargs shasum -a 256)`
      prints the same list: the same files, each with the same digest. A
      reader's browser is sent those files and nothing else that the
      deleted two could reach. Where the two lists are one list there is
      nothing for any reader to see differently, at any height, at any
      width, in any state, with any setting; that is the only evidence in
      this row with no edge to it. Where they differ the row is red,
      whatever (1) to (3) say, and the files that differ are named: a file
      that nothing imports cannot change a build. (`a013471d` against its
      parent: 12 files, one list; the list's own sha256 is
      `9106f1ceec7b0acffc2844fa0a47d1aa069c66ca1745ce4cae4305a74741424d`.)
      Control: with the one rule `main footer { filter: invert(1) !important; }`
      appended to `registry.css` at the commit and nothing else changed, the
      lists differ in four files, by name: the stylesheet, both scripts and
      `index.html`.
      **What corroborates it: the rendered comparison**, before the commit
      and after it, over all 174 cases with motion off:
      (1) the set of element identities (case, then the element's path from
      `main`) is the same set, and no case has none;
      (2) for every element, its box and its computed `display`,
      `visibility`, `opacity`, `color`, `background-color`, `font-family`,
      `font-size`, `font-weight`, `line-height`, the four border widths and
      colours, `box-shadow`, `text-decoration-line` and `text-transform`;
      (3) a picture of each case, pixel for pixel: the whole page where the
      page is at most 16,384 px tall, and its first 16,384 px where it is
      taller.
      **What (1) to (3) see, and what they do not.** (1) and (2) see the
      elements of `main`, their boxes and those twenty properties. They do
      not see paint that none of the twenty carries — a `filter`, a
      `backdrop-filter`, a blend mode, a clip or a mask, an outline, a text
      shadow, a background image, a corner radius, anything a
      pseudo-element draws, a font file or a keyframe changed under the same
      name — and they do not see an element outside `main`. (3) sees all of
      that, wherever there is a picture. So on a page pictured in part,
      **below 16,384 px the rendered evidence is element identity, box and
      the twenty named properties, and paint outside those properties is
      not evidence there.** A green (1) to (3) is not a guarantee about what
      is painted below the cut, and nobody reads it as one. The case that
      showed it, from the review of `db954d7a`: the rule above inverts the
      footer of `package/parts` at y = 315,721, far below the cut, and the
      sweep and the comparison both report no difference; the same rule on
      `/docs`, which is pictured whole, is caught by its picture. The list
      of properties is deliberately not lengthened to chase that rule. A
      list of properties cannot be closed — after `filter` it is a
      pseudo-element, then a font — and a row that says "nothing a reader
      can see" on the strength of a list is wrong again at the next probe.
      (0) is closed by construction, and (0) is where that rule is caught.
      A page browsers cannot picture is the reason for the cut: at
      1,258,551 px Chrome refuses the capture at 390, and at 1024 two
      captures of one build differed in 47,241 pixels while every one of
      that case's 677 elements was identical. A picture that differs from
      itself proves nothing about a deletion. So a case may be pictured in
      part on four conditions, and a gate fails any one by name: its page is
      taller than 16,384 px (a shorter page pictured in part is a failure);
      the same height rule is applied before and after; the case is named,
      with its height; and **every one of its elements is compared under
      (1) and (2)** — a picture cut short excuses no element.
      A picture is taken with the pointer off the page and the page at its
      top, and retaken until two in a row are the same; a case whose picture
      never settles fails by name.
      Controls for (1) to (3), each of which must go red: one rule removed
      from a copy of `registry.css`, by (2) or (3); the footer rule above
      on a page pictured whole, by (3). And one that must be recorded as it
      is: the footer rule on `package/parts`, where (1) to (3) print no
      difference and (0) prints four files. That line is the edge of the
      rendered evidence, written down so that it is not found a second time.
      What is stated, in the commit message or the ledger: for (0), the
      number of files and the digest of the list on each side; for (1) to
      (3), cases compared, elements compared, elements differing in (2),
      pictures differing in (3), cases pictured whole and in part, and
      pictures that never settled. The numbers compared are not zero; the
      differing and never-settled numbers are. Boxes alone are not evidence:
      an element made `visibility: hidden` keeps its box. After the commit,
      `ls registry/src/ui/styles.css registry/src/ui/lands.css` finds
      neither.
      *As it stands.* (0), run by the design's author on `a013471d` and its
      parent: 12 files, identical; with the control rule, four differ. (1)
      to (3), from the implementer's ledger (`registry/phase-three.md`
      sections 10 and 14; not re-run by the design's author): 174 cases and
      9,885 elements compared, 0 differing; 171 cases pictured whole, 0
      differing; 3 pictured to 16,384 px, 0 differing — `package/parts`,
      315,826 px tall at 1440, 315,798 at 1024 and 1,258,551 at 390, with
      745, 677 and 456 elements, all 1,878 compared and none differing.
- [ ] **L7** The frozen sheets did not move:
      `git diff BASE3 --stat -- site/public/css/system.css site/public/css/tokens.css`
      is empty. New rules are in `registry.css` and `site.css`.
- [ ] **L8** The three harness blocks that assert the seam
      (`registry/tools/verify.mjs:547-566` on `BASE3`) are retired in the
      commit that removes it, and `DECLARED_TOTAL` changes in a commit whose
      message states the count before, the count removed and the count added.
- [ ] **L9** The implementation does not edit what judges it, and what
      judges it has been seen to judge. Three parts; a gate fails each by
      its own name. The script says which mode it is in on its first line,
      and a mode must be named: with none it prints its usage and exits 2.
      **L9 (frozen).** `git diff SPEC3 --stat -- design DESIGN.md DESIGN-CHECKLIST.md`
      is empty on the implementation branch, apart from boxes ticked in this
      file. The implementation branch contains `SPEC3`.
      **L9 (base): the oracles fail when they should.**
      `python3 -I design/tools/phase3_controls.py base` exits 0, begins
      `mode: base.` and ends `controls: 29 as wanted, 0 wrong`. Its 29 cases
      are built from the 58 pages `BASE3` holds, read out of git, never from
      the checkout's pages; so it prints the same in a clone at `SPEC3` and
      on the finished branch, and on the finished branch what it exercises
      is that branch's own copy of the oracles. (Before this row was split
      the script copied the checkout's `site/public`. That was right on the
      base and meaningless at the end: on a tree whose posts were converted
      it reported one control `WRONG` and stopped on an `assert`.) The same
      29 controls, unchanged. The control of the control:
      `phase3_controls.py base --root site/public` on a finished tree exits
      2 and prints `REFUSED: … is not the base. Of the 58 pages 2077ae12 holds, 11 differ, …`;
      it does not run a control on a converted page, and it does not stop on
      an assertion. On a tree at the base the same command runs the 29.
      **L9 (end): the finished tree says so.**
      `python3 -I design/tools/phase3_controls.py end` exits 0, begins
      `mode: end.` and ends `end state: 6 of 6 as required`. The six are the
      oracles' own lines on this checkout, each compared exactly:
      `words: 79 slots read, 79 pinned, 0 changed`;
      `skeleton: 10 posts read, 0 not the template`;
      `markup: 10 posts read, 0 with old markup`;
      `old-sheet: pinned 52 (sha256 36791e4d91b3b8fb), now 43, added 0, removed 9, of which converted 9`
      with `phase end: 9 posts due, 9 left the old sheet, 0 others left it`;
      `cases: 58 states, 174 cases, 10 route identities`;
      `old-classes: 342 names at 2077ae12`.
      (On `SPEC3` itself, whose pages are the base's: exit 1,
      `end state: 3 of 6 as required`, with `NOT YET` beside `skeleton`,
      `markup` and `old-sheet --phase-end`. That is the control: the mode is
      seen to fail on a tree that is not finished.)

### R — the seven registry surfaces

`/account`, `/docs`, `/request`, `/admin`, `/admin/requests`, not-found, and
the route-error panel: 52 states, 156 cases. The six regression states of
the converted routes are under L4 only.

- [ ] **R1** One `h1` in every state, in Plex Sans at the Section step, its
      left edge on the wrap's content edge (± 0.5 px) at all three widths.
      Nothing in the state body is centred: no computed
      `text-align: center`, and no block narrower than its column with equal
      auto margins.
- [ ] **R2** Nothing boxes the content. In the state body, the only elements
      with a ground other than the page's or an edge of their own are a
      field, a button, a chip, a code block, an install strip, a hovered or
      selected row, and an open dialog. A form, a state and a section have
      none.
- [ ] **R3** B1 over the whole tree:
      `grep -rniE 'eyebrow|kicker' registry/src/ui --include='*.tsx'` prints
      nothing (`BASE3`: 25 lines). And no label stands above a heading: the
      element before an `h1` or `h2` is a crumb made of links, or is not
      there.
- [ ] **R4** Every state shows what its row says, and is known to. Each of
      the 52 states asserts its identity (L4 (id)) and then its form:
      a loading state's live region is empty at 250 ms and holds its one
      line at 400 ms, in an `aria-live="polite"` region (§5.14);
      an error state is one `role="alert"` holding the fixture's `error`
      text verbatim (§5.15);
      a signed-out, a refused and a switched-off state have no
      `role="alert"`, nothing in `--bad`, and **exactly one link in the
      state body** (§5.13) — the footer's three links are the shell's and
      are not counted;
      a signed-out or refused admin page shows no tabs and no list, and has
      sent no request to `/api/admin/`.
      Controls: L5 (e); and with the footer's links counted, every
      "exactly one link" state fails, which is how the boundary is known to
      be applied.
- [ ] **R5** The one primary button, and what it does. In every state the
      visible `.btn--primary` elements in the state body are those
      phase-three.md's table "The one primary button" names: one with that
      label, or none. None is in a dialog or a table row. Pressing it sends
      the request the table names, with that method, path and body, and no
      other request; pressing "Revoke @ti/*" sends
      `DELETE /api/admin/accounts/11/brands` with `ti`, and "Resolve" on the
      `TPS63070RNMR` row sends `PUT /api/admin/component-requests/21` with
      `{ "status": "resolved" }`. Controls: a primary whose handler sends
      nothing fails; a row action that sends the other row's id (12, 22)
      fails; a second primary in any state fails.
- [ ] **R6** Fields. Every `input`, `textarea` and segmented control has a
      visible label in the Label step bound to it (`for`/`id`, or
      `aria-pressed` buttons inside a labelled group); no placeholder stands
      in for one. A field in error has `aria-invalid="true"` and an
      `aria-describedby` whose target holds the message. Enter submits each
      form. **Heights:** every single-line `input` and every `button` in the
      state body is 42 px high (± 0.5), the two admin search fields and the
      segmented controls' buttons included; no element has the class
      `field--sm` (35 px, `system.css:561-565`). Two exceptions and no
      third: a `textarea` is 154 px at rest and computes `resize: vertical`;
      the Copy button of a wrapped install strip (`.cmd--wrap .btn`,
      `system.css:608-611`) is as tall as its strip and not under 42 px.
      Controls: a search field given
      `field--sm` fails on the class and on 35 px; a `textarea` of 42 px
      fails.
- [ ] **R7** No pictogram in the state body on these surfaces: no `svg`, no
      `img`, no emoji or symbol character standing for a word (ban 13, §5.5,
      §5.13).
- [ ] **R8** The old components are gone, and nothing is left unstyled.
      (i) In the converted files a name is a finding wherever it stands,
      import or use:
      `grep -nE 'StatePanel|LoadingRows|TierBadge|CommandBox|BrandMark|PackageCard|PartCard|<Icon' registry/src/ui/routes.tsx registry/src/ui/component-requests.tsx registry/src/ui/registry-pages.tsx`
      prints nothing (`BASE3`: 96 lines).
      (ii) In `apidocs.tsx` and `lands.tsx` what is counted is a **rendered
      use**, an opening tag:
      `grep -nE '<(StatePanel|Icon|SupplierBindings)\b' registry/src/ui/apidocs.tsx registry/src/ui/lands.tsx`
      (`BASE3`: 18 — 11 `<StatePanel`, 6 `<Icon`, 1 `<SupplierBindings`. The
      same names without the `<` are on 31 lines: those 18, 11 closing tags
      and 2 imports.) Each of the 18 is either gone or listed in the ledger
      beside the `registry.css` rule that styles it. An import with no use
      left is removed.
      (iii) **Rendered.** In no case does an element carry a class that is
      in `design/tools/phase3-old-classes.txt` (the 342 names `styles.css`
      and `lands.css` select at `BASE3`; sha256
      `b945780a8dcf88ac564100197b5356f858da45624cde98f937cd0e904886084a`;
      `oracles old-classes` exits 0 and prints `342 names`) and that no rule
      of the one built sheet selects. On `BASE3` this fails on a converted
      route already: `package/parts` renders `sr-only`, which only
      `styles.css` defines and that page never loads. Control: a `StatePanel`
      left in one converted state fails (iii) by its class names.
- [ ] **R9** Titles. `grep -rn 'CoHDL Registry' registry/src/ui --include='*.tsx'`
      prints nothing (`BASE3`: 2). On the seven surfaces `document.title` is
      `<what the page is> — CoHDL registry`. The index's title is exactly
      `CoHDL registry`, with no dash before it (`registry-pages.tsx:99`),
      and is asserted as that by the `index` case; it is not an exception
      anyone has to remember.
- [ ] **R10** The words are facts. None of "Welcome back.", "Start publishing
      hardware libraries.", "Ship a trusted hardware library.", "Tell us
      what’s missing", "Access your account", "Create your identity"
      appears; no numeral is set beside a heading on `/docs`; there is no
      list of tokens. After a grant, a revocation or a status change the
      page shows the line phase-three.md's table "What the server says and
      what the page says" gives for that response, and no other sentence
      about what happened: `admin/updated` and `admin/unchanged` differ only
      because `changed` does. Neither "may now publish every package" nor
      "claim is preserved" appears.
- [ ] **R11** The three namespace tiers on `/docs`, the namespaces on
      `/account` and the requests on `/admin/requests` are tables (`table`
      with `th scope`), not sibling boxes (B4).
- [ ] **R12** The dialog: `dialog` opened with `showModal()`; focus starts on
      Cancel; Escape closes it and returns focus to the button that opened
      it; neither button is primary; a failure appears inside it.
- [ ] **R13** No fixture invents the server. Every response the sweep
      answers with is declared against the type the client already has
      (`satisfies Me`, `RegistryConfig`, `AdminAccount`,
      `ComponentRequestRow`, `ComponentRequestResponse` from
      `registry/src/ui/api.ts`; `MintedToken`, which is at `routes.tsx:194`
      on `BASE3` and may move to `api.ts` with its three keys unchanged),
      and the two mutation answers have exactly the Worker's keys:
      `account_id, brand, verified, changed` (`worker/admin.ts:230-236`) and
      `request, changed` (`worker/component-requests.ts:436-447`).
      `git diff BASE3 --stat -- registry/src/worker` is empty, and no
      interface in `api.ts` gains, loses or retypes a field: the API did not
      change for the design. Control: a fixture
      given a `message` field fails `npm run typecheck`.

### A — the posts and the blog index

- [ ] **A1** No post loads an old sheet.
      `grep -lE 'css/(style|prose|home|hiring)\.css' site/public/blog/*/index.html`
      prints nothing (`BASE3`: nine files). All ten link `tokens.css`,
      `system.css`, `site.css` in that order and no other stylesheet.
- [ ] **A2** One skeleton, and it is the written one. `oracles skeleton`
      exits 0 and prints `10 posts read, 0 not the template` (`BASE3`: exit
      1, `10 posts read, 9 not the template`). It checks each post against
      the projection in phase-three.md section 7, not the posts against one
      another: the outer skeleton node for node, what an article may hold,
      and the schema of the margin. Controls, in `phase3_controls.py`, each
      on a copy of the converted post: the lede moved beside the article;
      the lede removed; an `aside` inside the article; an `aside` outside
      it; a fact named "Reading time" in the margin. All five exit 1 and
      name the fault.
- [ ] **A3** For each of the ten, the post's `h1`, its row in the index, its
      entry in `feed.xml` and its `og:title` are the same string, and its
      `<title>` is that string followed by ` — CoHDL`. (`BASE3`: nine agree on
      the first four and lack the suffix; `cohdl-0-11-0` has the suffix and
      differs in two capitals.) Each has `canonical` and
      `article:published_time`, and that date is the `datetime` of its
      Published fact and of its index row.
      **`cohdl-0-11-0` is "CoHDL 0.11.0: 3D Models for Footprints"**, with
      the capitals: the feed published it so, the index and the index's own
      prototype (`design/prototypes/site/blog.html:53`) already had it, and
      every other post's title is set the same way. The post prototype was
      the one file that disagreed, and it has been changed to agree
      (`design/prototypes/site/post.html:6`, `:34`; nothing else in it).
      The site harness's pin over the six prototype files moved with it, in
      the same commit: `PROTOTYPE_SHA256` in `site/tools/verify.mjs` was
      `279a71cd43fa5ff905eb481a5cdb1d1eb46e7b1bf1abc6c83f83a083e10b2f0e`
      and is
      `be4661acf8b724bb1e693a0b2e5ce9862f4c77dfce3c38c37e4d004544e1c59e`
      (`post.html` alone: `7b61a2cf…a2c5c2` to `236630b9…7aef4`; the other
      five files are untouched). What the capitals cost, measured: at
      1024 × 768 the title is two lines, 98 px, where the lower case was
      one, 49 px; at 1440 × 900 it is one line (49 px) and at 390 × 844
      two (70 px) either way. Prototype and post have the same box at all
      three widths.
- [ ] **A4** The words did not change, in the article or outside it.
      `oracles words` exits 0 and prints `79 slots read, 79 pinned, 0 changed`
      (`BASE3`: the same, and it must be: the pin is `BASE3`'s words). The
      79 are eight slots a post — title, lede, prose, code, code bars,
      images, author, published — pinned in
      `design/tools/phase3-post-words.txt` (sha256
      `8ca0b8613cffb101f6313124dd23fd734231f509f1a2f708806a0f916135e68e`),
      which anyone can rebuild from `git archive BASE3 site/public/blog`.
      The allowed substitutions are the three phase-three.md enumerates and
      the oracle's canonical form is how they are allowed; code is compared
      exactly. Controls: the lede rewritten; a paragraph removed; a code
      sample re-indented; the author's name shortened — each exits 1 and
      names post and slot. A post given only the allowed substitutions exits
      0. `test_published_content_not_truncated` gains the nine as well.
- [ ] **A5** A post is laid out as a post. At 1440 the article starts at
      column 1, where the title does, its text is no wider than `--measure`,
      and nothing is to its left; no figure passes the end of column 9, and a
      code figure that is wider than the text is as wide as its longest line
      or as the nine columns; at 1024 every figure ends a gap or more before
      the facts; `dl.postmeta` is in columns
      11–12 and holds Published and Author, with Release on a release post;
      every fact in it is stated in the post. There is no `aside`, no
      `.prose--wide`, no button and no tab row. G5's measure holds on each.
- [ ] **A6** At each of the three widths, every `pre` in a post either fits
      (`scrollWidth - clientWidth <= 1`) or has `tabindex="0"` and an
      `aria-label` (§5.8), and a scrollbar that does not hide: its thumb has
      `--scrollbar`'s colour. This closes K5's open item for the ten posts.
      Since 2 January 2027 the docs pages' blocks show the same scrollbar (E4).
- [ ] **A7** The index: each Published cell is a `time` with a `datetime`;
      and the number written in its lede, the number of rows and the number
      of `<entry>` elements in `feed.xml` are equal (`BASE3`: ten, ten, ten,
      the first written by hand).
- [ ] **A8** Nothing of the old page is left in the markup. `oracles markup`
      exits 0 and prints `10 posts read, 0 with old markup` (`BASE3`: exit 1,
      `10 posts read, 9 with old markup`). It reads the document, not the
      file: an `em`, an `i`, a `style` attribute or an old class anywhere,
      and a `→` in the text of `body`. A `→` in a `meta` description is in
      `head`, is not set in Plex, and is not counted. Controls: an arrow in
      a `meta` description exits 0; an arrow in running prose exits 1; an
      `em` in running prose exits 1.
- [ ] **A9** The old sheet's pages can only become fewer, and only by
      conversion. `oracles old-sheet --phase-end` exits 0 and prints
      `pinned 52 (sha256 36791e4d91b3b8fb), now 43, added 0, removed 9, of which converted 9`
      and `phase end: 9 posts due, 9 left the old sheet, 0 others left it`.
      (`BASE3`: without the flag, exit 0, `now 52, added 0, removed 0`; with
      it, exit 1, nine `not done` lines.) The 52 are not a list the
      implementation keeps. They are what `BASE3` holds, written out in
      `design/tools/phase3-old-sheet-base3.txt`, whose sha256 is
      `36791e4d91b3b8fb12b1f9b1af351434b0a60059b08c823386d8dd5968846df6`;
      the oracle checks the file against that digest **and** re-derives the
      list from the commit with `git grep`. It then requires: every page
      that links an old sheet now is one of the 52; every one of the 52 that
      no longer does exists and links `tokens.css`, `system.css`, `site.css`
      in that order and nothing else; and the pages that left are exactly
      the nine posts. A page retired or added to the phase is a change to
      this row and to the oracle on the design branch, never an edit the
      check accepts. `style.css` and `prose.css` are not deleted while any
      page links them. Controls: a new page on the old sheet; the page and a
      list entry added together; those and the tool's own digest edited; one
      path exchanged for another with the count still 52; a page deleted; a
      page stripped of every sheet; eight of nine posts converted; the nine
      and one more — each exits 1. One page honestly converted, and the nine
      posts converted, exit 0.
- [ ] **A10** The site harness covers all ten posts, not one: the per-page
      blocks of `site/tools/verify.mjs` (`pages`, line 13 on `BASE3`) and
      `PAGES` in `test_static.py` gain the nine, and `DECLARED_TOTAL` moves in
      a commit whose message states the count before and after.

### X — known, explained, and not green

Neither of these is a defect of this phase and neither is a pass. Each is
accepted only on the conditions written here, so that it cannot grow.

- [ ] **X1** Three pictures of 174 are of the top of the page only. This is
      L6's own rule for a page taller than 16,384 px and is recorded in that
      row: `package/parts` at the three widths. Below the cut the pictures
      say nothing, and the row says so: what holds there is L6 (0), the
      built client's bytes, with element identity, box and the twenty
      properties beside it. A fourth partial picture, or one of a shorter
      page, is not covered by this line.
- [ ] **X2** One unit test of 372 does not pass in the full run, and is
      counted as a failure. P6 asks that `npm test` pass; on `384cbf28` it
      prints `Tests  1 failed | 371 passed (372)`. The one is
      `test/search.test.ts`, "bounds catalog lookups for a page of parts
      with many distinct PNs to one batch": the test's own 5 s timeout
      (5,424 ms in the full run at load 4.6, the ledger's figure), in a
      Worker test. It is a flake this phase inherited, and it is accepted
      for this phase while all four hold:
      (a) `git diff BASE3 --stat -- registry/test/search.test.ts registry/src/worker`
      is empty: the phase changed neither the test nor what it tests;
      (b) the failure is the timeout, not an assertion;
      (c) alone it passes: `npx vitest run test/search.test.ts` prints
      `Tests  37 passed (37)`;
      (d) no other test fails.
      The ledger gives the number as it is, 371 of 372; nobody writes it as
      green. The timeout is not raised in this phase to make the suite pass.
      The test needs its own repair, on its own branch.

## Phase 4 — the last pages on the old sheets

Specified in [`design/phase-four.md`](design/phase-four.md). `BASE4` is
`d4d1ee1e22c235c2335d1166465519c509c105f4`. `SPEC4` is the head of
`design/phase-four` that the spec gate passes. Every row above this section
applies to these pages as well: `PAGES` is the 43 files of
`design/tools/phase4-pages.txt`, the two guides converted in Phase 1,
`site/tools/gen_design_docs.py`, `site.css`, `test_static.py` and the harness
where they change. The four old sheets are not edited at all in this phase,
only deleted at its end. The registry's client is not touched.

Terms, as phase-four.md defines them:

- a **page** is one line of `phase4-pages.txt`; its **kind** and **wave** are
  on that line. There are 43: 34 the generator writes, 9 written by hand;
- a **case** is one line of `design/tools/phase4-cases.txt`: kind, address,
  viewport. There are 141 (47 addresses at 1440 × 900, 1024 × 768 and
  390 × 844);
- the **sweep** is `site/tools/verify.mjs` against `site/tools/preview.mjs`;
- the **deletion** is the commit that removes the four old sheets.

Each row says what its command prints on `BASE4`. That is the row's control.
`oracles` is short for `python3 -I design/tools/phase4_oracles.py`, and
`browser` for `node design/tools/phase4_browser.mjs` with `PLAYWRIGHT_MODULE`
naming an installed playwright-core.

**A green is evidence only of what its command can see.** The spec gate
returned this section with seven rows whose command passed while the
sentence beside it was false. Each of those rows now says, in the row, what
its command does not establish; and for each there is a command that failed
to fail then and fails now, named in phase-four.md section 11. **Nothing
is deployed, merged or tagged; `main` stays `a21f2be1`.**

### H — the sheets, the shell, the order, the preview

- [ ] **H1** The scope is a list, and the list is the commit's.
      `oracles inventory` exits 0 and prints
      `inventory: 43 pages at d4d1ee1e (sha256 4c922c0796a1b512); 34 generated, 9 hand-written; wave 1 7, wave 2 36; case 1, case-index 1, guide 5, hiring 1, not-found 1, record 32, record-index 1, spec 1`
      (`BASE4`: the same, and it must be). It rebuilds
      `phase4-pages.txt` from `BASE4` with `git grep` and compares, and checks
      the file's sha256,
      `4c922c0796a1b51234a9cfec9fd23be25582363ae718dbcb5dc873b9858b74b4`.
      Control: a page dropped from the pin and the tool's own digest edited to
      agree exits 1, `the pinned list is not what d4d1ee1e holds`.
- [ ] **H2** The old sheets' pages only become fewer, only by conversion, and
      every page is a named page. `oracles old-sheet` exits 0 at every commit
      of the branch and prints
      `old-sheet: pinned 43 (sha256 4c922c0796a1b512), now N, added 0, removed R, of which converted R`
      (`BASE4`: `now 43, added 0, removed 0, of which converted 0`). A page
      that left is one that exists and links `tokens.css`, `system.css`,
      `site.css` in that order and nothing else. Controls, each exits 1 and
      names the page: a new page on an old sheet; that page with a pin entry
      and the tool's digest edited to agree; a page deleted, not converted; a
      page stripped of every sheet; a new page on the three sheets that
      nobody named; a page converted in an earlier phase, deleted. One page
      honestly converted exits 0.
- [ ] **H3** The seven the docs index links come first. `oracles order`
      exits 0 at every commit (`BASE4`:
      `order: 0 commits read after d4d1ee1e; pages left the old sheets in 0 of them; 43 pages still on them; deletion: none; commits changing the served tree after it: 0, of which listed by the design: 0`;
      on `SPEC4` the commits read are the design branch's own, and no page
      moves in them).
      It walks the first-parent commits after `BASE4` and fails a commit in
      which a wave-2 page leaves the old sheets while a wave-1 page is still
      on them, and a commit in which any page joins them. Controls: a record
      converted before the seven; a converted page put back — each exits 1
      and names commit and page. The seven, then the rest, exits 0.
- [ ] **H4** One shell, and no sheet named where the source can be read.
      `grep -rnE '@import' site/public/css` prints nothing, and
      `grep -rnE "createElement\(.(link|style)|adoptedStyleSheets|insertRule|\.css" site/public/js`
      prints nothing (`BASE4`: nothing, both; the row keeps it so).
      `grep -c 'rel="stylesheet"' site/tools/gen_design_docs.py` prints `3`
      (`BASE4`: `2`, the old pair): the generator has one template and it
      links the three. The masthead and footer of every page are the docs
      index's links, in order; that is W2's. **What these greps do not
      establish:** that no script asks for a sheet. They find an address
      written out. `['/c','ss/st','yle.c','ss'].join('')` on
      `document['create'+'Element']('link')` passes both, and it is a
      request for `style.css`. What is requested is H5b's to see.
- [ ] **H5a** **The four sheets are deleted last, alone: the bytes.**
      `oracles order --end` exits 0 and prints
      `deletion <sha>: 4 paths touched, all deletions of the four sheets: True; pages on them at its parent: 0; files naming them afterwards: 0`
      (`BASE4`: exit 1, `no commit deletes the old sheets`). This is clause
      (0) of Phase 3's L6 in the form a site without a build allows, and it
      states two things and no more. *Bytes:* the deletion and its parent
      differ in four deleted files and in nothing else, so every other
      served byte is the same by construction. *Names:* at the parent no
      page links one of the four, and no file under `site/public` or
      `site/src`, nor the generator, writes one of their names. **It does
      not state that the four are unreachable**, and the first draft of this
      row was wrong to. The spec gate wrote a script that assembles the
      address at a double-click; this command printed `pages on them at its parent: 0; files naming them afterwards: 0`
      and exited 0, and in a browser that script requested `style.css`: 200
      before the deletion, 404 after. Then `oracles old-sheet --end` exits 0
      and prints
      `end: 0 pages on the old sheets; 58 of 58 pages on the three, in order; css holds 3 sheets: site.css, system.css, tokens.css`
      (`BASE4`: exit 1, `43 pages on the old sheets; 15 of 58 … css holds 7 sheets`).
      Controls, each exits 1 for the reason in the manifest: the deletion
      also edits a page; the deletion while one page is still on the sheets;
      three of the four deleted; the deletion while the generator still
      writes the old link; no deletion, asked for the end; every page
      converted and the sheets still there; three sheets and one nobody
      named; 42 of 43 converted; an older page given a fourth sheet.
- [ ] **H5b** **The census: no request in this set reaches them.**
      `browser requests`, run on the deletion's parent, exits 0 and prints
      `requests: 141 cases, each loaded, scrolled to its end a screen at a time and back; N requests to the site; to the four old sheets: 0 (style.css 0, prose.css 0, hiring.css 0, home.css 0)`
      (`BASE4`: exit 1, `requests: 141 cases, each loaded, scrolled to its end a screen at a time and back; 891 requests to the site; to the four old sheets: 258 (style.css 132, prose.css 123, hiring.css 3, home.css 0)`).
      **The number at `BASE4` is a measurement, not a prohibition.** The
      pages are on the old sheets there, so the census must find them, and
      what it finds is the inventory counted another way: 258 = 3 widths ×
      (44 addresses whose page links `style.css` — the 42 pages other than
      the 404, and the 404 at its two addresses — + 41 for `prose.css` + 1
      for `hiring.css` + 0 for `home.css`, which nothing links). A census
      that printed 0 at `BASE4` would be a broken census, and
      `requests base` in the browser manifest holds it to failing there.
      The claim is carried by the other two numbers: 0 at the deletion's
      parent and 0 at the head. It opens every case of `phase4-cases.txt`,
      answers each request from the tree by the Worker's rules, writes every
      request down by address, refuses any other origin and counts those by
      host. Run again on the head, after the deletion, it prints 0 as well;
      there a request for one of the four would be answered 404, and it
      would still be named. The sweep's own request log is held to the same
      rule (E2), so whatever the sweep clicks is in the set too.
      **The limit, written down.** The set is finite: the 141 cases, each
      loaded and scrolled, and the interactions the sweep performs. A
      finite set of interactions cannot see an interaction it never
      performs. This row says *no request in this set reaches the four
      sheets*. It does not say they are unreachable, and no row of this
      phase does. Controls (`phase4_controls.py browser`), on the deletion's
      parent as a fixture: a script that builds the address when the page
      loads exits 1, `requested /css/style.css (answered 200)`, naming the
      case; the same script run at the first scroll exits 1; the same after
      the deletion exits 1 with `answered 404`. **And one recorded as it
      is:** the gate's own script, run at a double-click, exits 0 with
      `to the four old sheets: 0`. That line is the edge of this row,
      written so that it is not found a third time.
- [ ] **H5c** **Nothing served changes after the deletion.** `oracles order --end`
      also prints
      `…; commits changing the served tree after it: 0, of which listed by the design: 0`,
      and fails any later commit that touches `site/public` or the
      generator: `changes the served tree after the deletion (N paths: …); the deletion is not last`.
      (The first draft printed a note and exited 0; the spec gate committed
      an edit to `site/public/index.html` after a valid deletion and it
      passed.) A fix found after the deletion is not forbidden; it is not
      silent. Its commit is listed in `design/tools/phase4-after-deletion.txt`
      on the design branch — empty at `SPEC4`, sha256
      `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`,
      pinned in the tool — with H5b and the W and E rows run again on that
      commit; the two numbers are then equal. Controls: a page edited after
      a clean deletion exits 1; the same edit with its commit listed and the
      tool's digest moved with it exits 0; the commit written into the list
      and nothing else exits 1,
      `the list of commits allowed after the deletion is not the one this tool was written with`.
- [ ] **H6** No script is served that no page loads. `oracles scripts`
      exits 0 and prints `scripts: 2 served, 2 loaded by a page, 0 by none`
      (`BASE4`: exit 1, `js/home.js: no page loads it`,
      `js/main.js: no page loads it`,
      `scripts: 4 served, 2 loaded by a page, 2 by none`). It reads `script`
      elements from the parsed document. (The first draft was a `grep` for
      the file's name, and a comment mentioning `/js/home.js` counted as
      loading it.) Controls: the two named in a comment, exit 1 still; the
      two loaded by `script` elements, exit 0; a page loading a script that
      is not there, exit 1. The two go in their own commit, before the
      deletion; the deletion is four files.
- [ ] **H7** What was frozen did not move.
      `git diff BASE4 --stat -- site/public/css/system.css site/public/css/tokens.css site/src lib registry ':!registry/tools' ':!registry/README.md' design/prototypes site/package.json site/package-lock.json Cargo.toml Cargo.lock`
      is empty: the frozen sheets (sha256 `f0138654…6fbc3`, `cdbbf2ec…4a267`),
      the Worker and its CSP, the library, the registry's client, Worker,
      tests and dependency lists, the prototypes, and every other dependency
      list. `registry/tools` and its README are outside the row for one
      reason, named: `454ec3e3`, the commit after `BASE4` on
      `implement/phase-three`, adds a dev preview of the registry's 58
      states there (`preview.mjs --states`). It changes four files, all
      under `registry/tools` or the README, and nothing a reader is served;
      `git diff d4d1ee1e 454ec3e3 --stat -- site docs/design design lib`
      is empty, so every pin of this phase is the same on both commits and
      the implementation may start from either.
      `grep -c "PROTOTYPE_SHA256='be4661acf8b724bb1e693a0b2e5ce9862f4c77dfce3c38c37e4d004544e1c59e'" site/tools/verify.mjs`
      prints `1`: the pin does not move in this phase. New rules are in
      `site.css`. The harness's prototype comparisons (the `h1`'s box and the
      masthead's, six pages) still pass, the two guides whose sidebars grow
      included.
- [ ] **H8** The implementation does not edit what judges it, and what judges
      it has been seen to judge. **(frozen)**
      `git diff SPEC4 --stat -- design DESIGN.md DESIGN-CHECKLIST.md` is empty
      on the implementation branch, apart from boxes ticked here and commits
      the design lists under H5c; the branch contains `SPEC4`.
      **(base)** `python3 -I design/tools/phase4_controls.py base` exits 0,
      begins `mode: base.` and ends
      `controls: 95 as wanted, 0 wrong; 70 shown failing for the reason written, 25 shown passing; manifest sha256 b37b23c8e4fc7176`.
      **(browser)** `python3 -I design/tools/phase4_controls.py browser`
      exits 0 and ends
      `controls: 16 as wanted, 0 wrong; 10 shown failing for the reason written, 6 shown passing; manifest sha256 6163b756644e0edd`.
      Pages, sheets, generator, sources and scripts are `BASE4`'s, read out
      of git, in both. **(end)** `python3 -I design/tools/phase4_controls.py end`
      exits 0 and ends `end state: 10 of 10 as required` (`BASE4`: exit 1,
      `end state: 3 of 10 as required`, `NOT YET` beside `old-sheet --end`,
      `skeleton`, `markup`, `anchors`, `gen`, `order --end` and `scripts`).
      With no mode named the script prints its usage and exits 2.
      **What these lines prove, and what they do not.** A count proves
      presence, not strength: the spec gate replaced one control with
      unconditional success and the line still read `77 as wanted`. So
      three things are now true, and a fourth is said plainly.
      (i) A control that wants a failure is as wanted only if the oracle
      exits non-zero **and** prints a line matching the reason written
      beside that control; one that fails for another reason is `WRONG`.
      (ii) What ran is compared, entry for entry, with the committed
      manifests `design/tools/phase4-controls.txt` (95 lines, sha256
      `b37b23c8e4fc71763fb53b8aede6c34d831f12c7070999a508b4c34be73a61f4`)
      and `phase4-controls-browser.txt` (16 lines,
      `6163b756644e0edd2745376b126d65edb60fbbbe58c909b3ab0c4f5959aa8e3a`):
      a control dropped, renamed, added, turned from fail to pass, or given
      a looser reason fails the run by name. The manifests are the list of
      what is demonstrated to fail and how: 80 lines say `fail` and carry
      the oracle's own words.
      (iii) One control passes by design and is not a demonstration of
      anything but a limit: `requests c4`, H5b's double-click.
      (iv) **None of this can catch a controls file edited to lie; a script
      cannot vouch for itself.** What vouches for it is (frozen): the three
      tool files are `SPEC4`'s, byte for byte. And **the controls the E rows
      name for the sweep, and the three H9 names for the preview, are
      named, not demonstrated**: neither sweep nor preview exists on the
      design branch. E5's and E7's predicates are the exception — they
      are the design's code and are in the browser manifest. For E1 to E4,
      E6, E8 to E11 and H9 nothing is counted until the implementation's
      controls show each red, with its reason matched and its own committed
      manifest, to the standard of (i) and (ii).
- [ ] **H9** **The branch runs on the owner's machine.**
      `node site/tools/preview.mjs` serves `site/public` on
      `127.0.0.1:15311` with Node's standard library and no dependency, and
      the sweep runs against it and nothing else. It answers as the site's
      Worker does; the sweep's first block asks thirteen addresses and prints
      `served: 13 of 13 as the Worker answers`. The thirteen, measured on the
      real Worker at `BASE4`: `/docs/cli/` 200 with `docs/cli/index.html`;
      `/docs/cli` and `/docs/cli/index.html` 307 to `/docs/cli/`; `/hiring`
      200 with `hiring.html`; `/hiring.html` and `/hiring/` 307 to `/hiring`;
      `/404` 200 with `404.html`; `/404.html` 307 to `/404`; `/nope`,
      `/docs/nope/nothing`, `/docs/nope/nothing/` and `/css/nope.css` 404
      with `404.html`'s bytes as `text/html`; `/blog/feed.xml` 200 as
      `application/xml`. Every answer carries the `content-security-policy`
      value of `site/src/worker.ts`, read from that file; the preview does
      not start if it cannot read it. Controls: a preview that answers
      `/nope` 200 fails; one that answers `/docs/cli` 200 without the
      redirect fails; one that omits the policy fails. **These three are
      named, not demonstrated:** the preview does not exist on the design
      branch, and they count for nothing until the implementation shows
      each red to H8's standard. The registry is as
      Phase 3 left it: `cd registry && rm -rf dist && npm run build` and
      `node tools/preview.mjs`, and its sweep still closes
      `sweep: 174 of 174 cases ok; 0 failed; case list is the 174 lines of phase3-cases.txt, each once`.
      **`registry/tools/preview.mjs` does not serve the site** and is not
      made to. What cannot be served locally is listed in phase-four.md
      section 8 and repeated in the ledger: the Registry link is an absolute
      production address and leaves the preview; the registry preview is
      fixtures; analytics is a third party; `POST /api/waitlist` answers 501;
      HTTPS and HSTS are the Worker's (`cd site && npm run dev`).

### W — every page, read as a document

- [ ] **W1** The words did not change. `oracles words` exits 0 and prints
      `words: 356 slots read, 356 pinned, 0 changed` (`BASE4`: the same, and
      it must be). The 356 are title, crumb, body, facts, code, code bars,
      images and links for each of the 43 **and for the three pages
      converted before this phase**, in `design/tools/phase4-words.txt`.
      **The pin moved, and this is the move:** it was
      `f6719d0dd12124aa52244d19faf8474f49b069c71a57e9c39a9acd09d30e1080`,
      335 slots over the 43; it is
      `ffa37748f677e6fcc0b01039eb64720448fdd3b17ab174454befdf359ee0ec1b`,
      356 slots over 46. The 335 lines are unchanged; 21 were added
      (`git diff` of the file: 21 insertions, no deletion). The reason: this
      phase edits `getting-started` and `errors` (the sidebar; one callout),
      and the first draft pinned neither. The spec gate replaced a paragraph
      of `getting-started` with "The compiler does not check electrical
      connections." and `words` printed `335 … 0 changed`. It hashes each
      slot's contents; order is part of them. Controls, each exits 1 and
      names page and slot: a table cell reworded; a space added in a code
      block; a link pointed elsewhere; a title repunctuated; a record's
      crumb dropped; a paragraph removed; a fact in the margin changed;
      **that paragraph of `getting-started` replaced**; one word added to
      `errors`. Passing: one page given only what a conversion may do; and
      the two guides as the phase leaves them — the whole sidebar on both,
      `errors`' callout a heading and a paragraph.
- [ ] **W2** One skeleton a kind, one shell, one sidebar. `oracles skeleton`
      exits 0 and prints `skeleton: 46 pages read, 0 not their skeleton`
      (`BASE4`: exit 1, `46 pages read, 45 not their skeleton`; the one is
      the docs index). The 46 are the 43 and the three reference pages. It
      checks each page against the projection in phase-four.md section 4:
      the shell's links; the head; what follows it for the kind; the crumb
      where the kind has one and its absence where it does not; unique ids;
      what an article may hold; every `pre` in a `figure.code`; every table a
      `table.tbl` with a `thead` of `th scope="col"`, and `tbl--labelled`
      with `data-label` on every `td` from four columns up; the
      documentation groups equal to `docs/errors`' three at `BASE4` —
      each group's heading, its links and where it ends (Start here: 2,
      Reference: 5, The record: 2) — with `aria-current="true"` once, on the
      page's own; in a labelled table, every value one `span.tbl__val`
      inside its `td`; On this page equal
      to the article's `h2` ids, in order. Controls, each exits 1 and names
      the fault: a guide with half the sidebar; an `h2` with no id; a heading
      the sidebar does not list; a documentation link dropped; the current
      page marked on another link; the sidebar after the article; an `aside`
      in the article; a table with no class and no header; a `pre` outside a
      code figure; a crumb on a guide; a seven-column table without its
      labels; the same table with each value loose in its cell; a link gone
      from the masthead; **a documentation group renamed**
      (`documentation group 1 is headed 'Wrong documentation group', wants 'Start here'`);
      **a link moved across a group's boundary with the nine still in
      order** (`documentation group 1 'Start here' lists 1 links, wants these 2`).
      The first draft compared the nine links as one list, and the spec gate
      renamed a group and it passed. The docs index alone, a guide with the
      whole sidebar, and `errors` as the phase leaves it, exit 0.
- [ ] **W3** Nothing of the old page is left in the markup. `oracles markup`
      exits 0 and prints `markup: 46 pages read, 0 with old markup` (`BASE4`:
      exit 1, `46 pages read, 44 with old markup`). Exactly the three sheets;
      no `style` attribute or element; no `em` or `i`; no `→` in running
      text; no character hidden from a screen reader and shown as an icon;
      **and every class on the page is selected by one of the three sheets**
      — which is how an old class, or a new one nobody wrote a rule for, is
      caught without a list of either. Controls: a class no sheet selects, an
      `em`, an arrow in prose, a `style` attribute, a fourth stylesheet, a
      hidden `↗` — each exits 1. An arrow in a `meta` description and an
      arrow in a code block exit 0.
- [ ] **W4** Every link lands. `oracles anchors` exits 0 and prints
      `anchors: 58 converted pages read, N links, M to a heading, 0 pages with a link that does not land`
      (`BASE4`: exit 0, `15 converted pages read, 207 links, 22 to a heading, 0 …`).
      On every page on the three sheets: every `href` and `src` is
      root-absolute or `https:`, `mailto:` or `data:`; every link finds a
      page or a file of the tree; every fragment names an id on the page it
      points at; every `src`, and every `href` that is not a link, finds a
      file. **A link to `/missing.html#absent` is a missing target.** The
      first draft took any last segment with a dot for a download and did
      not look; the spec gate added that link and the line still ended
      `0 pages with a link that does not land`. Controls, each exits 1 for
      the reason in the manifest: a sidebar link to a heading that is not
      there; a link to a page that is not there; a link to a heading that is
      not on the other page; a relative link; **a link to a heading on an
      `.html` page that is not there**; a link to a file that is not there;
      an image that is not there. A link to a file that is there
      (`/blog/feed.xml`) and to a page by its file name (`/hiring.html`)
      exits 0.
- [ ] **W5** The generator writes its pages, byte for byte. `oracles gen`
      exits 0 and prints
      `gen: 34 generated pages; 28 from the checkout's sources, 6 from a pinned older source, 0 not reproduced`
      (`BASE4`: exit 1, `0 … 0 … 34 not reproduced`, and
      `the generator's own template links css/style.css`). It runs the
      checkout's generator twice in a scratch tree, on today's `docs/design`
      and with the six sources of `phase4-generator-sources.txt` (sha256
      `c1ac06cec426a26b5d165761a2557faee484eb29a3c43c764f030c2b2e8c971f`) at
      their pinned revisions, and compares files. The generator writes
      exactly the 34. Controls: one generated page edited by one space; all
      34 regenerated from today's sources (six pages' words moved: the
      message names the pin to amend); the pages reproduced by a generator
      that still writes the old links; a generated page missing — each exits
      1. A generator with the three sheets and every page as it writes it
      exits 0.
- [ ] **W6** The static tests read every page, not a list of some.
      `python3 -I site/tools/test_static.py` ends `OK`, and its `PAGES` is
      every `*.html` under `site/public`, found by walking the tree (`BASE4`:
      a list of 15, `Ran 18 tests`). The number of tests before and after is
      stated in the commit that changes it.
      `test_published_content_not_truncated` covers the 43.

### E — every case, in a browser

The sweep prints one line a case, `<kind> <address> <viewport> ok|FAIL`.
Each row below is asserted in every case it applies to, and names a control
that the sweep's own controls run must show red first. A line of the form
`sweep controls: N as wanted, 0 wrong` is not that showing: by H8, each
control fails for a reason written beside it, and what ran is held to a
manifest committed with the sweep. Until then the controls of E1 to E4, E6
and E8 to E11 are named and not demonstrated; E5's and E7's are demonstrated
on the design branch.

- [ ] **E1** The cases are the named ones, and each is the page it says.
      Sorted and with the verdict removed, the sweep's lines are the 141
      lines of `phase4-cases.txt` (sha256
      `e90f0eae0f057dbdc9e0b286099237e437ea2d3bda28d626de56a79243747ad2`),
      each once; a line missing, extra or repeated fails the run, and no
      count is compared with a count. `oracles cases` exits 0 and prints
      `cases: 141 cases, 47 addresses at 3 widths (sha256 e90f0eae0f057dbd)`.
      A case's identity: the document's status is 200, or 404 for the two
      404 addresses; the address after loading is the one asked; there is
      one `h1` and its text is the page's pinned title. A case whose identity
      does not hold is `FAIL` whatever else is true. Controls: a case dropped
      from the pin (`oracles cases` exits 1); a page served with another's
      `h1`.
- [ ] **E2** Three sheets, by identity, and nothing else asked for. The
      distinct URLs over `document.styleSheets` and every
      `link[rel~="stylesheet"]` are `/css/tokens.css`, `/css/system.css`,
      `/css/site.css`, in that order; no sheet is without an `href`;
      `document.adoptedStyleSheets` is empty; no element has a `style`
      attribute. No `securitypolicyviolation` event fires under the Worker's
      policy. Every request is to the preview or is one of the analytics
      addresses, blocked and counted by address; no response is 400 or
      above but the 404 cases' document. Controls: a `style` attribute added
      to a served page; a fourth `link`; an inline `<style>` (the policy
      blocks it and the event is counted). The sweep's log of requests is
      part of H5b's set: a request for one of the four old sheets at any
      point of any case, whatever the sweep was doing, fails the case by
      address.
- [ ] **E3** The page does not scroll sideways. At each width
      `document.documentElement.scrollWidth <= clientWidth`, and no element
      of `main` ends to the right of the viewport unless it is inside an
      element that scrolls. Control: a 2,000 px unbroken word in a paragraph.
- [ ] **E4** Code can be read to the end of the line. Every `pre` either
      fits (`scrollWidth - clientWidth <= 1`) or has `tabindex="0"` and an
      `aria-label`, and scrolled to its end shows the last character of its
      longest line; its figure is no wider than `site.css` allows a code
      figure and never wider than the viewport less the gutters (§5.8). The
      named case: `/docs/packages/`, whose longest line is 223 characters,
      scrolls at all three widths. `COUNT E4 pre: 141` and of them, fitting
      and scrolling, are printed per width. Controls: a scrolling `pre`
      without `tabindex`; a `pre` given `overflow: hidden`. Since 2 January
      2027 a `pre` that scrolls on a docs page or a post also shows its
      scrollbar; control: a thumb with no colour.
- [ ] **E5** A table can be read at every width. The predicate is the
      design's, `tablesAtWidth` in `design/tools/phase4_browser.mjs`; the
      sweep imports it and does not restate it. **At every width**, 390
      included: no cell's text is clipped (`scrollWidth <= clientWidth + 1`)
      and no cell ends past the viewport. Above 47rem the header row is
      shown. At 47rem and below, in a `tbl--labelled` table: no header row
      is shown; each value starts under the one before it; each `td`'s
      `::before` content is its column's heading; **and the value is one
      flow of text**: every element with text inside the cell, other than
      the one `span.tbl__val` that wraps it, is laid out `inline`, and no
      unbroken word is split across lines that would fit on one.
      That last clause is what the first draft lacked. The spec gate took
      RFC-008's real Compat value — "High (breaks all existing pin
      declarations + any device using implicit `passive`)" — under
      `.tbl--bom`'s rule given the new name, and every predicate then
      written passed while the word `passive` was a flex item of its own,
      28.61 px wide and three lines tall. `browser tables --address /docs/rfcs/rfc-008-pattern-matching/ --viewport 390x844`
      on that fixture now exits 1 and prints
      `<code> "passive" is laid out as block, 28.61 px wide and 3 lines tall: a box of its own, not part of the value's line`.
      `COUNT E5 tables: 46`, `COUNT E5 of four or more columns: 34`,
      `COUNT E5 of seven: 31` for the 43 pages. The named cases: every
      record at 390, RFC-008 first; `/docs/spec/` (five columns, ten rows).
      Controls, in the browser manifest, on RFC-008: labelled lines with
      each value one flow, at 390, exit 0; the same table at 1440, exit 0;
      the BOM rule with values loose, exit 1 as above; the values kept on
      one line and the cell cut, exit 1,
      `a cell's text is clipped (601 px of text in 350)`; the cells without
      their labels, exit 1; the seven values side by side, exit 1.
- [ ] **E6** Content lists keep their shape. A content list is a `ul` or
      `ol` inside an article. Of the 338 lists on the 43 pages, 56 are
      ordered, and 40 of those are breadcrumbs (`ol.crumbs`: a record's
      becomes a crumb line and a guide's goes, so none is a list
      afterwards); **16 are ordered content lists**.
      In a content list every `ul` item has a disc and every `ol` item its
      numeral, in `--tx-3`, and the text of an `ol` item starts where a
      `ul` item's does. A list inside a list item starts one indent step to
      the right of its parent's text and keeps its markers. The sidebar's
      lists and the pager are navigation: their items are
      `list-style-type: none`, and that is asserted too, so that the rule
      for content cannot be met by giving the sidebar bullets. None of the
      43 nests a list, so the nested rule is held by a control and by the
      first page that does: the control injects a nested list and asserts
      the indent, and a second one removes the indent and must fail.
- [ ] **E7** A link to a heading shows the heading. The predicate is the
      design's, `headingLanded` in `phase4_browser.mjs`; the sweep imports
      it. For every link of every On this page group, at every width, after
      the link is followed and the page has stood still: `location.hash` is
      the link's; the heading's top is within one line (`--lh`) below the
      top of the viewport, or the page is at its end with the heading on
      screen; **and what is painted at the heading's own first line is the
      heading or one of its descendants** (`document.elementFromPoint` at a
      point inside the first rectangle of its text). The same for the page
      opened at that fragment. Position is not visibility: with the scroll
      padding removed and a bar stuck to the top, the spec gate measured
      `headingTop: 0`, `withinOneLine: true`, `notUnderSidebar: true`, and
      the bar painted over the heading. `browser headings --address /docs/getting-started/`
      on that fixture now exits 1 and prints
      `what is painted at its own first line (434, 81) is div.occluding-bar, not the heading`.
      `COUNT E7 links followed` is printed and is the number of `h2` on
      those pages. Controls, in the browser manifest: the six links of
      `getting-started` at 1440 and at 390, exit 0; no scroll padding and a
      bar over the heading's line, exit 1 as above; a scroll padding of
      twelve rem, exit 1, `its top is 192 px below the viewport's`.
- [ ] **E8** The sidebar is where the reader left it. At 1440 and 1024 it is
      in columns 1–3, to the left of the article, and its first line is on
      the article's first line; scrolled 2,000 px it is still in the
      viewport; **every one of its links can be brought into the viewport**,
      the longest included (`/docs/spec/`: 9 documentation links and 26
      headings); the current page's link is `aria-current="true"`, weight
      600, and in view on load. At 390 it is above the article, not sticky,
      and no taller than the viewport. Controls: a sidebar taller than the
      viewport with no scroll of its own; `aria-current` removed.
- [ ] **E9** The 404 works where it is served. At `/nope` and
      `/docs/nope/nothing`: status 404; the three sheets load (E2); the
      masthead's and the page's links are the same absolute addresses at
      both depths; the `h1` is "Nothing routes here." and the sentence's
      three links are `/docs/`, `/blog/` and `/`; nothing is centred and
      there is no icon (§5.13). Control: one `href` in the page made
      relative (the deep case fails and the shallow one does not; `anchors`
      fails both).
- [ ] **E10** The rows written before this phase hold on these pages. Every
      per-page block of the harness (type, measure G5, contrast, focus ring
      and keyboard order, the bans) runs on all 58 pages, not on 15, and
      `DECLARED_TOTAL` moves in a commit whose message states the count
      before and after (`BASE4`: 1436). The article is no wider than
      `--measure`; there is one `h1`.
- [ ] **E11** There is something to look at. The sweep writes one picture a
      case, 141, named for kind, address and width, and prints where. The
      pictures assert nothing; they are for the owner and the gate to read.

### X — known, explained, and not green

- [ ] **X1** Six generated pages are behind `docs/design`, and RFC-032 to
      RFC-035 have no page. This phase converts and does not re-publish
      (phase-four.md sections 1 and 9). It is accepted while W1 and W5 are
      green as written: the six reproduce from their pinned revisions and
      from nothing newer.
- [ ] **X2** `docs/spec` goes from an `h2` to an `h4` once. The level is its
      source's, and the generator does not rewrite a source's structure. No
      row asserts that heading levels do not skip; this line is why.
- [ ] **X3** Phase 3's X2 is unchanged: one registry unit test times out
      under load. The registry is not touched (H7), so its four conditions
      are read again as written and nothing is added to them.
- [ ] **X4** Every timing in the ledger is measured at resting load with the
      load averages beside it. No load is generated to test a figure; a
      figure that needs a quiet machine is taken on a CI runner and said to
      be.
