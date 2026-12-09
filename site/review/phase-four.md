# Phase 4 ledger

Spec: `design/phase-four.md` at `40b7e5b9` (`SPEC4`), merged into
`implement/phase-four` at `a1fbe387`; base `implement/phase-three` at
`454ec3e3` (one commit after `BASE4`, `d4d1ee1e`, as section 8 allows).
Nothing here is merged, deployed or tagged; `origin/main` is `a21f2be1`
(`git ls-remote`, 2026-12-10). This machine's local `main` branch, in the
primary checkout, is `10c41efb`: an ancestor of `a21f2be1`, 25 commits
behind it and none ahead — a stale local ref, not a moved remote. Neither
was changed. Every
timing is taken at the load printed beside it (X4); none was generated to
test a figure. Another agent's work shared the machine throughout.

## The base, before any edit

At `a1fbe387` (the merge, no edit yet), the twelve invocations:

| Oracle | Exit | Line |
| --- | --- | --- |
| `inventory` | 0 | `inventory: 43 pages at d4d1ee1e (sha256 4c922c0796a1b512); 34 generated, 9 hand-written; …` |
| `old-sheet` | 0 | `pinned 43 …, now 43, added 0, removed 0, of which converted 0` |
| `old-sheet --end` | 1 | `end: 43 pages on the old sheets; 15 of 58 pages on the three, in order; css holds 7 sheets: …` |
| `words` | 0 | `356 slots read, 356 pinned, 0 changed` |
| `skeleton` | 1 | `46 pages read, 45 not their skeleton` |
| `markup` | 1 | `46 pages read, 44 with old markup` |
| `anchors` | 0 | `15 converted pages read, 207 links, 22 to a heading, 0 …` |
| `gen` | 1 | `0 from the checkout's sources, 0 from a pinned older source, 34 not reproduced` |
| `order` | 0 | `2 commits read after d4d1ee1e; … deletion: none; …` |
| `order --end` | 1 | `no commit deletes the old sheets` |
| `scripts` | 1 | `4 served, 2 loaded by a page, 2 by none` |
| `cases` | 0 | `141 cases, 47 addresses at 3 widths (sha256 e90f0eae0f057dbd)` |

`phase4_controls.py base` at the base: exit 0, `controls: 95 as wanted, 0
wrong; 70 shown failing for the reason written, 25 shown passing; manifest
sha256 b37b23c8e4fc7176` (load 16.88/14.44/10.22 at 19:09, 10.26/12.97/10.02
at 19:10).

## The order, broken once on purpose

Before wave 1 was committed, a throwaway commit (`8935ab1c`, built with
plumbing on `7cd95f38`, never on the branch) converted RFC-020 alone:

```
FAIL 8935ab1c: docs/rfcs/rfc-020-board-outline-dxf/index.html (and 0 more of wave 2) left the old sheets while 7 of the seven the docs index links were still on them: docs/cli/index.html
order: 4 commits read after d4d1ee1e; pages left the old sheets in 1 of them; 42 pages still on them; …
exit 1
```

The branch then converted the five guides (`f9c88095`), then the generator,
which writes the record index and the spec (the last two of wave 1) together
with the 32 records (`8942e369`) — a commit may convert the last of wave 1
and some of wave 2 together — then the four wave-2 hand pages (`f0cad260`).

## Decisions made here, and why

- **The generator holds six pages at their pinned sources by one flag.**
  `gen_design_docs.py --pinned design/tools/phase4-generator-sources.txt`
  writes each of the six from `git show REV:docs/design/FILE` and the rest
  from the checkout. Without the flag the six are re-published (a change to
  what the site says, X1); `gen` would then fail them by name.
- **A documentation article is 31rem, not 32.** The first harness run found
  four records and the spec with a line of 73 or 74 characters at 1440 and
  1024 (G5 caps Body at 72): dense punctuation and inline code. 31rem is on
  the measure and under it; posts keep 32rem.
- **The sidebar scrolls on its own above 47rem.** The spec's sidebar is nine
  documents and 26 headings, taller than 900px while it is stuck; without a
  scroll its last links could not be reached (E8). Its height is whole
  quarter lines (`round(down, 100vh - 2lh, q)`).
- **Ω on four pages.** `test_static.py`'s glyph ban now walks all 58 pages.
  Checklist Y5 records the owner's decision of 8 December 2026: Ω is drawn
  by the system face and the subsets stay as they are; the four pages that
  show it (`docs/language`, `docs/spec`, RFC-001, RFC-011) are the ones whose
  words W1 pins. The test allows Ω on exactly those four and bans it
  elsewhere. **Y5 said these pages "will be revisited when they move to the
  new sheet". They moved, and the glyph stays, because their words may not
  change in this phase. That is the owner's to revisit.**
- **Arrows in code stay.** The glyph ban skips `pre` and `code`
  (phase-four.md section 4: code is compared exactly; an arrow there is
  content).
- **`docs/cli`'s three-column artifacts table is labelled.** It pushed the
  page 29px sideways at 390. `tbl--labelled` is required from four columns;
  nothing forbids it at three, and the widening rule above 47rem applies only
  from four (`:has(thead th:nth-child(4))`).
- **The code bar may take a second line at 47rem and below** (a long path and
  its note do not fit 350px), at whole quarter lines.
- **E5's count.** The row writes `COUNT E5 tables: 46`; the sweep counts 46
  in the 43 pages' articles and prints the record index's table apart (it
  became a table in this phase, §5.19), so the line reads `46 …; and 1 index
  table`.

## Evidence

Each line is the command's own. `@x` is the commit the tree was at.

**Oracles at the head** (all twelve invocations exit 0; before any edit six
were red, table above):

```
inventory: 43 pages at d4d1ee1e (sha256 4c922c0796a1b512); 34 generated, 9 hand-written; wave 1 7, wave 2 36; case 1, case-index 1, guide 5, hiring 1, not-found 1, record 32, record-index 1, spec 1
old-sheet: pinned 43 (sha256 4c922c0796a1b512), now 0, added 0, removed 43, of which converted 43
end: 0 pages on the old sheets; 58 of 58 pages on the three, in order; css holds 3 sheets: site.css, system.css, tokens.css
words: 356 slots read, 356 pinned, 0 changed
skeleton: 46 pages read, 0 not their skeleton
markup: 46 pages read, 0 with old markup
anchors: 58 converted pages read, 2470 links, 668 to a heading, 0 pages with a link that does not land
gen: 34 generated pages; 28 from the checkout's sources, 6 from a pinned older source, 0 not reproduced
deletion 7e09f3b0: 4 paths touched, all deletions of the four sheets: True; pages on them at its parent: 0; files naming them afterwards: 0
order: … 0 pages still on them; deletion: 7e09f3b0; commits changing the served tree after it: 0, of which listed by the design: 0
scripts: 2 served, 2 loaded by a page, 0 by none
cases: 141 cases, 47 addresses at 3 widths (sha256 e90f0eae0f057dbd)
```

`old-sheet` and `order` exit 0 at every first-parent commit after
`d4d1ee1e` (each commit's tree extracted with `git archive`). This ledger
first said "fifteen": that was the count up to `a096fd2c`, written as if it
were the head's, and the review corrected it. At `11ba4567` there are 17
first-parent commits after `d4d1ee1e` (16 after `454ec3e3`); run again at
`471aaeb0`: 18 checked (17 after `454ec3e3`), 0 with a non-zero exit.

**Controls.** `phase4_controls.py base` at the head: `controls: 95 as
wanted, 0 wrong; 70 shown failing for the reason written, 25 shown passing;
manifest sha256 b37b23c8e4fc7176`. `browser` @a096fd2c (load 3.89/4.11/4.20
→ 4.57/4.16/4.19): `controls: 16 as wanted, 0 wrong; 10 shown failing for
the reason written, 6 shown passing; manifest sha256 6163b756644e0edd`.
`end`: `end state: 10 of 10 as required`.

**The census (H5b).** `phase4_browser.mjs requests`:

- @7fbf0ce6, the deletion's parent (load 6.50/7.08/7.83 → 3.56/5.23/6.85):
  `requests: 141 cases, each loaded, scrolled to its end a screen at a time and back; 1344 requests to the site; to the four old sheets: 0 (style.css 0, prose.css 0, hiring.css 0, home.css 0)`
- @e61d0f66, after it (3.68/4.75/6.42 → 4.05/4.41/5.86): the same line, 0.

**The static tests (W6).** `python3 -I site/tools/test_static.py`: `Ran 18
tests … OK`, before (15 pages) and after (58).

**The harness (E10).** `verify.mjs` @a096fd2c against the preview on 15311
(load 5.04/4.63/4.37 at 23:28:40 → 3.81/5.83/5.70 at 23:45:10):
`4575/4575 assertions ran; 0 failures; 410/410 blocks ran; 348/348 case
blocks; keyboard stops checked: 17670`. Its first run on the converted
pages (load 2.17/5.03/6.82 at 19:27, before be86afe5) found 17 G5 and 2 G4
faults; be86afe5 is what they asked for. Run again @7fbf0ce6, the
deletion's parent: 4575/4575, 0 failures (load 8.77/7.10/7.93 →
6.64/7.11/7.85).

**The sweep's controls** (`site/tools/sweep-controls.mjs`, manifest
`site/tools/sweep-controls.txt`, 21 entries). Each failing control fails for
the reason written beside it:

| Control | Wants | Its line |
| --- | --- | --- |
| served c1, /nope answered 200 | fail | `FAIL served /nope: answered 200, the Worker answers 404` |
| served c2, /docs/cli 200 without the redirect | fail | `FAIL served /docs/cli: answered 200, the Worker answers 307; location null, wants /docs/cli/` |
| served c3, no policy | fail | `FAIL served /docs/cli/: content-security-policy is null, not site/src/worker.ts's` |
| E1 c1, another page's h1 | fail | `FAIL E1 the h1 is "Editor support", not docs/cli/index.html's pinned title` |
| E2 c1, a style attribute | fail | `FAIL E2 an element has a style attribute: p style="color:red"` |
| E2 c2, a fourth link | fail | `FAIL E2 the stylesheets are [… "/css/extra.css"], wants tokens, system, site` |
| E2 c3, an inline style element | fail | `FAIL E2 securitypolicyviolation: style-src-elem blocked inline` |
| E2 c4, a script building style.css's address | fail | `FAIL E2 requested /css/style.css (answered 404)` (200 at the parent) |
| E3 c1, a 2,000 px word, word-breaking removed | fail | `FAIL E3 span.mono ends at 2874 px, past the viewport (1440)` |
| E3 c2, the same word under site.css | pass | |
| E4 c1, a scrolling pre without tabindex | fail | `FAIL E4 a pre scrolls 200 px and is not a named keyboard stop (tabindex null, …)` |
| E4 c2, a pre with overflow: hidden | fail | `FAIL E4 a pre does not fit and cannot be scrolled (overflow-x: hidden)` |
| E6 c1, a nested list injected | pass | |
| E6 c2, the nested indent removed | fail | `FAIL E6 a list inside an item starts 0 px right of its parent's text, wants one indent step (20)` |
| E6 c3, the sidebar given bullets | fail | `FAIL E6 a navigation item has a marker (disc)` |
| E8 c1, a sidebar taller than the viewport, no scroll | fail | `FAIL E8 12 sidebar links cannot be brought into the viewport: …` |
| E8 c2, aria-current removed | fail | `FAIL E8 the current page's link is not marked aria-current="true"` |
| E9 c1, one 404 href relative, deep | fail | `FAIL E9 the sentence's links resolve to ["/docs/nope/docs/","/blog/","/"], …` |
| E9 c2, the same, shallow | pass | |
| E10 c1, the article let out to its grid columns | fail | `FAIL E10 the article is 690 px wide, wider than --measure (512)` |
| sweep base | pass | |

E2 c4 was **WRONG** once, at e61d0f66: after the deletion the browser
refused the 404 answer as a stylesheet and fired no response event, so the
sweep's log (kept from response events) never held the request; the case
failed for another reason. a096fd2c logs every request when it is made,
with the server's status. Latest run: `sweep controls: 21 as wanted, 0
wrong; 17 shown failing for the reason written, 4 shown passing; manifest
sha256 a8612a69fddd2fef` (load 4.54/5.89/5.72 → 3.86/4.65/5.21).

**The registry (H9).** `npm ci --prefix registry`, `rm -rf dist && npm run
build`, `node registry/tools/preview.mjs`, then `verify.mjs --sweep`
@a096fd2c (load 4.70/4.21/4.20 at 23:23:21 → 5.71/4.70/4.39 at 23:28:17):
`sweep: 174 of 174 cases ok; 0 failed; case list is the 174 lines of
phase3-cases.txt, each once`.

**H4, H7, H8.** `grep -rnE '@import' site/public/css` and the script grep
print nothing; `grep -c 'rel="stylesheet"' site/tools/gen_design_docs.py`
prints 3. `git diff d4d1ee1e --stat -- <H7's paths>` is empty and the
prototype pin is unchanged (`grep -c` prints 1). `git diff 40b7e5b9 --stat
-- design DESIGN.md DESIGN-CHECKLIST.md` is empty; the branch contains
`40b7e5b9`.

**The sweep** (`verify.mjs --sweep` against `node site/tools/preview.mjs` on
15311), @54b06c49 (load 3.42/4.53/5.16 at 23:51:51 → 2.68/2.93/3.33 at
00:41:52), 141 pictures in `/tmp/cohdl-site-review/phase-four/sweep`:

```
served: 13 of 13 as the Worker answers
COUNT E4 pre: 141 at 1440x900 (125 fit, 16 scroll; the 43 pages; the three reference pages add 10)
COUNT E4 pre: 141 at 1024x768 (88 fit, 53 scroll; …)
COUNT E4 pre: 141 at 390x844 (18 fit, 123 scroll; …)
COUNT E5 tables: 46 at each width; of four or more columns: 34; of seven: 31 (the 43 pages' articles; and 1 index table)
COUNT E7 links followed: 608 at each width
blocked, other origins: www.googletagmanager.com 1965
sweep: 141 of 141 cases ok; 0 failed; case list is the 141 lines of phase4-cases.txt, each once
```

Earlier runs, kept because each found something: run 1 (load 4.57/6.29/6.58,
stopped by a 30-minute tool limit after 135 of 141) found the Phase 1 guides'
unnamed scrolling blocks and RFC-004's hyphen break; run 2 @5b73d82f, 141 of
141; run 3 @e61d0f66 and run 4 @a096fd2c, 141 of 141 each.

## The review's must-fix: a popup's requests (2026-12-10)

The review returned `11ba4567` with CHANGES. `sweep.mjs` listened for
requests on the page; routing is on the context. A popup is another page of
the same context, routed and answered and never logged. The review's probe —
nine heading clicks, each `window.open(['/c','ss/st','yle.c','ss'].join(''),
'reviewPopup')` — had the server answer nine old-sheet requests while the
sweep printed `1 of 1 cases ok` and exited 0.

`471aaeb0` logs `request`, `requestfinished` and `requestfailed` on the
context, keeps the server's status and the failure text, marks a request
from another window `in a popup`, and closes a case's other windows (after
they load) before reading its log. Control `E2 c5` is that probe:

- red, `11ba4567` + the control (load 3.27/5.44/8.32 → 3.09/4.21/6.99):
  `E2 c5 …: wants fail, exit 0 [WRONG]`, `sweep: 1 of 1 cases ok`, and the
  preview's own count, `answered /css/style.css 9 times during E2 c5`;
- green, `471aaeb0` (2.81/4.08/6.88 → 4.73/4.02/5.71):
  `FAIL E2 requested /css/style.css (answered 404) in a popup`, the preview
  again 9 times; `sweep controls: 22 as wanted, 0 wrong; 18 shown failing
  for the reason written, 4 shown passing; manifest sha256 b06f22a4861a3cb2`.

**The census is a different tool, and is context-wide.**
`design/tools/phase4_browser.mjs` writes its log inside the context's route,
line 69 `await context.route('**/*', route => {` and line 76
`log.push({ url: url.pathname, status: a.status });`. Every request of every
page of the context passes through it, popups included. Measured, with the
census unmodified (it is under `design/`, which H8 freezes, so the probe the
review asked to be added to it is run as a fixture instead), on `7fbf0ce6`'s
tree with the probe loaded on `/docs/cli/`, its three cases:

- the popup on a heading click: `to the four old sheets: 0`, exit 0. The
  census never clicks: a blind spot of the same kind as `requests c4`;
- the same popup opened at load: `to the four old sheets: 3 (style.css 3,
  …)`, exit 1, one per case — the popup's request is counted.

So the census's 0 is not under-counted by the popup fault. Re-run
(load 4.31/3.99/5.60 at 01:34:25 → 2.21/2.69/3.84 at 01:47:51): at the
deletion's parent `7fbf0ce6` and at `471aaeb0`, each `141 cases … 1344
requests to the site; to the four old sheets: 0`. The number did not move.

Re-run after the fix, @471aaeb0:

- the sweep against the preview on 15311 (load 2.03/2.63/3.80 at 01:48:03 →
  3.48/3.29/3.15 at 02:38:02): `served: 13 of 13 as the Worker answers`,
  `sweep: 141 of 141 cases ok; 0 failed; case list is the 141 lines of
  phase4-cases.txt, each once`, COUNT lines as above (E4 141, E5 46/34/31,
  E7 608 at each width), 141 pictures;
- the harness (3.63/3.33/3.17 at 02:38:12 → 4.49/4.35/3.87 at 02:53:24):
  `4575/4575 assertions ran; 0 failures; 410/410 blocks ran; 348/348 case
  blocks; keyboard stops checked: 17670`.

## Known, and not green

- The six pinned pages are behind `docs/design` and RFC-032 to RFC-035 have
  no page (X1): the generator writes them from their pinned revisions and
  from nothing newer.
- `docs/spec` skips from `h2` to `h4` once (X2): the source's level.
- Ω on four pages is the system face's (Y5, above).
- The census is a finite set: the gate's double-click script still passes it
  (`requests c4`, H5b's recorded limit), and so does a popup opened on a
  heading click (measured above). Nothing here says the four deleted
  sheets are unreachable.
- Two counts printed by the sweep differ in form from the rows' wording and
  are split rather than bent: E4's 141 is the 43 pages (the reference pages'
  10 printed apart); E5's 46 is the article tables (the record index's table
  printed apart).
