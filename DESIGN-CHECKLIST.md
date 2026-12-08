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
      boxes moved, all inside those figures, none at 390). Not on a post,
      whose facts hold columns 11-12. `site/tools/verify.mjs` asserts it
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
