# Design checklist

What an implementation of [`DESIGN.md`](DESIGN.md) is checked against. Every item
is a yes or a no. Section numbers refer to DESIGN.md. Where a command is given, run
it from the repository root; it must print nothing.

`PAGES` below means the files you changed: for the site, the page's `.html` and its
`.css`; for the registry, `registry/src/ui/*.css` and `*.tsx`.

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
- [ ] **Y5** No glyph outside the subset. `grep -n '→\|←\|✓\|◆\|•' PAGES`
- [ ] **Y6** One `h1`; Display is used once on a marketing page and never in the
      registry; one Lead paragraph per page.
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
      28 px plus 28 px of padding; a one-line data row is 35 px.
- [ ] **G3** No `border-top` / `border-bottom` used as a rule; rules are inset
      shadows (§4.1). `grep -nE 'border-(top|bottom):' PAGES` prints only the
      correction's leader, which is an absolutely positioned pseudo-element and
      takes no space.
- [ ] **G4** `document.documentElement.scrollWidth === innerWidth` at 1440, 1024
      and 390.
- [ ] **G5** Body paragraphs run 55–68 characters; none exceeds `--measure`.
- [ ] **G6** No two consecutive section gaps on a page are equal, and each is a
      whole number of lines between 4 and 8 (§4.2).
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
- [ ] **K6** Every numeral on a land drawing is computed from footprint data; the
      drawing has a `<title>` and `<desc>` that state them; no dimension line
      touches a pad (§5.10).
- [ ] **K7** Empty, loading and error states exist for every view that fetches,
      in the §5.13–5.15 forms.
- [ ] **K8** Hover changes colour only; nothing moves or resizes.

## Motion

- [ ] **M1** With `prefers-reduced-motion: reduce`, the page's first paint is its
      final state and nothing transitions.
- [ ] **M2** With JavaScript disabled, the page is complete: both figures drawn,
      all text present, all links working.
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
- [ ] **B3** No section numbers, HUD, marquee, tilt or reveal-on-scroll.
      `grep -niE '§|data-tilt|marquee|edge-hud|class="[^"]*reveal' PAGES`
- [ ] **B4** No group of three or more sibling boxes with the same structure used
      as content; it is a table or prose.
- [ ] **B5** No box with a coloured stripe on one side.
- [ ] **B6** No section that is a frame round nothing: each has source, output, a
      drawing, a render or a photograph, or it is a sentence.
- [ ] **B7** No heading in the form "X, not Y", no three-word triad, no sentence
      that could describe another product.

## Platform constraints (§10)

- [ ] **P1** Site pages have no inline `style=""` and no inline `<script>`.
      `grep -nE 'style="|<script(>| [^s])' site/public/**/*.html`
- [ ] **P2** No change to the Worker's security policy or either CSP.
      `git diff main -- registry/src/worker site/src/worker.ts | grep -iE 'content-security|script-src|style-src|font-src'`
- [ ] **P3** No page requests three.js unless a body is present and asked for: the
      registry's main chunk contains no `WebGLRenderer`, and a package page with no
      body requests no viewer chunk and no mesh (check the network panel).
      `grep -l WebGLRenderer registry/dist/client/assets/index-*.js`
- [ ] **P4** `git diff main --stat -- lib/` is empty.
- [ ] **P5** The site still has no build step.
- [ ] **P6** Registry: `npm run typecheck`, `npm run lint`, `npm test` and
      `npm run build` pass.
