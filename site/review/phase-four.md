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

## The final gate's must-fix: requests made while a page unloads (2026-12-10)

The final gate returned `68dac6cc` with CHANGES. A `pagehide` keepalive
fetch to `/css/style.css` was answered 10 times by the server while the
sweep printed `1 of 1 cases ok` and the unmodified census printed `0`;
`sendBeacon`, a `pagehide` image and a `visibilitychange` fetch the same.
E2 says "at any point of any case" and H5b "writes every request down";
the fix makes that true instead of narrowing it.

`c9f46e0d`: `preview.mjs --log` records every request it receives, at
arrival, with the status it answered, listed at `/__preview/requests?from=N`
(without `--log` that address is a 404 and nothing is recorded). The sweep
refuses a preview without it (exit 2), unloads each case's page, waits for
the server to be quiet, and counts every request the server received in the
case's window. Not by user agent: the first try filtered on the sweep's
user agent and missed the very request it was for, because a keepalive sent
after its page is gone carries no user-agent override. So the sweep runs on
a preview of its own (15312 here); the owner's 15311 is untouched.

- `E2 c6`, the keepalive fetch on `pagehide`. Red with `68dac6cc`'s sweep
  (load 2.25/2.68/3.06 → 1.99/2.66/2.93): `wants fail, exit 0 [WRONG]`,
  `sweep: 1 of 1 cases ok`, `the preview answered /css/style.css 10 times`.
  Green with `c9f46e0d` (2.97/2.75/2.93 → 3.69/3.42/3.18): `FAIL E2
  requested /css/style.css (answered 404)`, the preview again 10 times.
- By hand, `sendBeacon` (prose.css), a `pagehide` image (hiring.css) and a
  `visibilitychange` keepalive fetch (home.css) in one case: `to the four
  old sheets: 30 (style.css 0, prose.css 10, hiring.css 10, home.css 10)`,
  the server's own counts (the beacon is a POST, answered 405).
- **The census cannot see this, and is not changed** (it is under `design/`,
  frozen by H8): on the keepalive fixture it prints `0`. Its 0 at the parent
  and the head therefore speaks for requests made while a page is open.
  At the parent nothing served can request on unload: the only scripts are
  `analytics.js` and `site.js` (plus the third-party tag both tools block),
  and `git grep -nE "pagehide|unload|visibilitychange|sendBeacon|keepalive|window\.open" 7fbf0ce6 -- site/public`
  finds nothing. At the head the sweep's server count covers unload too.

**The route that died.** `route.abort()` in the sweep's route threw when a
slow popup was closed mid-request, and the run ended before its report.
`c9f46e0d` guards fetch, fulfil and abort, writes unexpected errors down as
faults, and prints the closing line whatever stopped the cases. On a
fixture whose heading clicks open a popup the preview holds 8 s:
`68dac6cc`'s sweep (only its import paths changed, to run from outside the
repo) printed `TargetClosedError2: "route.abort: Target page, context or
browser has been closed" while running route callback.` and exited 1 with no
closing line; `c9f46e0d` printed `sweep: 1 of 1 cases ok`, exit 0; with a
load-time request for `style.css` added, `FAIL E2 requested /css/style.css
(answered 404)` and `sweep: 0 of 1 cases ok; 1 failed; …`, exit 1. Control
`E2 c7` (want pass) was `[WRONG]`, exit 1, under the old sweep and is as
wanted now.

Controls after the fix: `sweep controls: 24 as wanted, 0 wrong; 19 shown
failing for the reason written, 5 shown passing; manifest sha256
2092b602000209d4`.

Re-run @c9f46e0d:

- the sweep, against `preview.mjs --log` on 15312 (load 3.68/3.45/3.21 at
  05:05:26 → 2.58/2.77/2.78 at 05:57:33): `served: 13 of 13 as the Worker
  answers`; `at the server: 20505 requests while the cases ran; to the four
  old sheets: 0 (style.css 0, prose.css 0, hiring.css 0, home.css 0)`;
  `sweep: 141 of 141 cases ok; 0 failed; case list is the 141 lines of
  phase4-cases.txt, each once`; COUNT lines unchanged; 141 pictures. The
  preview's whole log afterwards: 20,518 entries (the 13 of the served block
  besides), none for an old sheet, so no case had one; its only 404s are the
  404 cases' documents and the served block's four 404 addresses;
- the harness (2.29/2.68/2.75 at 05:58:11 → 2.59/3.23/3.12 at 06:14:16):
  `4575/4575 assertions ran; 0 failures`;
- the census at `7fbf0ce6`'s tree (checked byte for byte against
  `git archive`; 2.30/3.14/3.09 → 2.61/2.77/2.90) and at `c9f46e0d`
  (2.76/2.80/2.91 → 2.30/2.41/2.66): each `1344 requests to the site; to the
  four old sheets: 0`, exit 0.

**The `-amp-` anchors.** 31 records publish `id="tooling-amp-operations"`
(the generator slugged the escaped `&amp;`); no other escaped id exists.
Kept as the only address. A clean slug or an alias means regenerating 31
records after the deletion, which H5c fails by name unless the design branch
lists the commit — so it is the owner's and the design branch's to decide,
not this branch's. Kept, nothing breaks: `anchors` exits 0 (2470 links, 668
to a heading); `browser headings` on RFC-008 follows and opens all 16 links,
0 faults; and the old address opened cold on 15311,
`/docs/rfcs/rfc-030-registry-service/#tooling-amp-operations`, lands on
"Tooling & operations" at 1440 and 390 with `headingLanded` reporting none.

**What the reader saw, which no oracle found.** Left to the owner and not
redesigned. Checked for one-line slips: hiring's sidebar lists both of its
`h2` (`#positions`, `#apply`), as "every `h2`" asks; the use-case photo
before its heading is the old showcase's source order; "Use cases" off the
masthead is spec section 9 item 3's default; the record callouts became
paragraphs by the spec's own mapping; the records' code was never
highlighted (`c-kw` count 0 on RFC-008 at `d4d1ee1e`). None is a slip, and
any page change now would be a served change after the deletion (H5c).

## The gate's last finding: both logs (`1ba154ff`, 2026-12-10)

Counting at the server (`c9f46e0d`) closed the unload gap and opened
another: a request the browser answers itself never reaches the server.
`1ba154ff` judges a case from both logs. A case fails if EITHER saw a
request for an old sheet: the server's (unload, keepalive, beacons) or the
browser's, where a request that finished without the route forwarding it is
`answered in the browser, not by the server`. Control `E2 c8` is a service
worker at the root (`/sw.js`) answering `/css/style.css` itself: under
`d5bd15fc`'s sweep `1 of 1 cases ok`, exit 0, the server received the sheet
0 times; under `1ba154ff`, `FAIL E2 requested /css/style.css (answered in
the browser, not by the server)`. Three closing lines were added, so the
claims are the tool's: `in the browser only`, `at the server only`,
`outside any case window`.

**The full run at `1ba154ff`.** Worktree detached at `1ba154ff`; my own
`preview.mjs --log` on 15412, which nobody else used; the owner's 15311 was
untouched.

- Controls (load 3.79/3.48/4.18 at 08:11:51 → 3.74/3.66/3.95 at 08:23:46):
  `phase4_controls.py base`: `controls: 95 as wanted, 0 wrong; 70 shown
  failing for the reason written, 25 shown passing; manifest sha256
  b37b23c8e4fc7176`; `browser`: `controls: 16 as wanted, 0 wrong; 10 shown
  failing for the reason written, 6 shown passing; manifest sha256
  6163b756644e0edd`; `end`: `end state: 10 of 10 as required`;
  `sweep-controls.mjs`: `sweep controls: 25 as wanted, 0 wrong; 20 shown
  failing for the reason written, 5 shown passing; manifest sha256
  389c29482e4b487b`. Each exited 0.
- The sweep, 141 cases in 51 min 10 s (load 3.44/3.60/3.92 at 08:24:03 →
  2.74/2.64/2.89 at 09:15:13), exit 0:

  ```
  served: 13 of 13 as the Worker answers
  COUNT E4 pre: 141 at 1024x768 (88 fit, 53 scroll; the 43 pages; the three reference pages add 10)
  COUNT E5 tables: 46 at 1024x768; of four or more columns: 34; of seven: 31 (the 43 pages' articles; and 1 index table)
  COUNT E7 links followed: 608 at 1024x768
  COUNT E4 pre: 141 at 1440x900 (125 fit, 16 scroll; the 43 pages; the three reference pages add 10)
  COUNT E5 tables: 46 at 1440x900; of four or more columns: 34; of seven: 31 (the 43 pages' articles; and 1 index table)
  COUNT E7 links followed: 608 at 1440x900
  COUNT E4 pre: 141 at 390x844 (18 fit, 123 scroll; the 43 pages; the three reference pages add 10)
  COUNT E5 tables: 46 at 390x844; of four or more columns: 34; of seven: 31 (the 43 pages' articles; and 1 index table)
  COUNT E7 links followed: 608 at 390x844
  blocked, other origins: www.googletagmanager.com 1965
  at the server: 20505 requests while the cases ran; to the four old sheets: 0 (style.css 0, prose.css 0, hiring.css 0, home.css 0)
  in the browser only: 0 requests the browser made and the server never received (answered in the browser, or abandoned before they were sent); to the four old sheets: 0 (style.css 0, prose.css 0, hiring.css 0, home.css 0)
  at the server only: 0 requests in the cases' windows that this run's browser did not report (sent as a page unloaded, or by someone else using the preview). The server's count can only be wrong upward, and this is how far: the preview was the sweep's alone
  outside any case window: 13 received before the first case (GET /docs/cli/ 200, GET /docs/cli 307, GET /docs/cli/index.html 307, GET /hiring 200, GET /hiring.html 307, …); 0 after the last (none)
  sweep: 141 of 141 cases ok; 0 failed; case list is the 141 lines of phase4-cases.txt, each once
  ```

  **Every COUNT line is unchanged** from the runs before the union: E4 pre
  141 at each width (125/16, 88/53, 18/123 fit/scroll), E5 tables 46, of
  four or more columns 34, of seven 31, E7 links followed 608. The server's
  20505 equals `c9f46e0d`'s, and the two logs agree completely (0 browser
  only, 0 server only): the union added nothing on this tree. The preview's
  whole log afterwards held 20,518 entries, as at `c9f46e0d`, and none was
  for an old sheet.
- **The 141 pictures are byte-identical** to `c9f46e0d`'s run (copied
  aside before this run overwrote them; sha256 of all 141 compared, 0
  differences).
- The harness, against 15412 with the repository root on 15410 (from 09:16
  to 09:31:50, load 4.75/4.50/3.85 at the end): `4575/4575 assertions ran;
  0 failures; 410/410 blocks ran; 348/348 case blocks; keyboard stops
  checked: 17670`. **Its exit code was not captured**: the wrapper shell
  returned while the harness was still running, so the printed line, 0
  failures, is all this run can claim.
- The twelve oracle invocations, each exit 0 (09:31:56 → 09:32:10, load
  4.53 → 4.35), each line as under "Oracles at the head" above, but `order`
  now reads 22 commits after `d4d1ee1e`, and `order --end` prints `deletion
  7e09f3b0: 4 paths touched, all deletions of the four sheets: True; pages on
  them at its parent: 0; files naming them afterwards: 0` and `commits
  changing the served tree after it: 0`.
- The census at `7fbf0ce6`'s tree (`git archive`, 90 files checked against
  git's blobs; 09:32:26 → 09:36:29, load 3.83 → 3.86) and at `1ba154ff`
  (09:36:32 → 09:40:46, 3.86 → 3.25): each `requests: 141 cases, each
  loaded, scrolled to its end a screen at a time and back; 1344 requests to
  the site; to the four old sheets: 0 (style.css 0, prose.css 0, hiring.css
  0, home.css 0)`, exit 0.

After the run `git status -- site/public` shows 0 changes; `origin/main` is
`a21f2be1`.

**An old sheet outside any case window now fails the run.** Before this
commit, `outside any case window` printed what the preview received before
the first case and after the last, and nothing there could fail the run:
a run could say `to the four old sheets: 0` on one line while the next
showed one. Only a foreign request can land there. It is still an old sheet
the preview was asked for while the run held it, so it is a fault. The line
now carries its own old-sheet count, each such request gets a
`FAIL E2 … reached the preview outside any case window, before the first
case|after the last` line, the closing line adds the count, and the exit is
1. The probe is the gate's shape: `curl` the preview before the first case
and again just after the last case's line is printed, on one case (`guide
/docs/cli/ 1440x900`, a preview of its own on 15413-15415):

- red, `1ba154ff`'s sweep, `curl /css/style.css` before and after (load
  3.78/3.79/3.76): `outside any case window: 14 received before the first
  case (GET /css/style.css 404, …); 1 after the last (GET /css/style.css
  404)`, `sweep: 1 of 1 cases ok; 0 failed; …`, exit 0; the preview's log
  holds `/css/style.css` at seq 0 and 123;
- green, this commit, the same probe (3.44/3.75/3.75 → 2.97/3.63/3.71):
  `…; to the four old sheets: 2 (style.css 2, prose.css 0, hiring.css 0,
  home.css 0)`, `FAIL E2 GET /css/style.css (answered 404) reached the
  preview outside any case window, before the first case`, the same `after
  the last`, `sweep: 1 of 1 cases ok; 0 failed; case list is the 1 lines of
  case.txt, each once; 2 old-sheet requests outside any case window`, exit 1;
- `curl /docs/` before and after, this commit: printed in the line
  (`GET /docs/ 200`), `to the four old sheets: 0`, exit 0. A foreign request
  for a page is shown, not failed. Only an old sheet fails the run.

No case is judged differently, so the full sweep was not re-run for this
change. Controls after it (load 3.64/3.76/3.75 at 09:52:12 →
4.37/4.24/3.98 at 09:57:38): `sweep controls: 25 as wanted, 0 wrong; 20
shown failing for the reason written, 5 shown passing; manifest sha256
389c29482e4b487b`, exit 0.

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
- **The sweep has a blind spot that neither log covers.** A keepalive fetch
  sent at `pagehide` and answered by a root service worker is invisible to
  both logs. The worker answers it, so the server never receives it. The
  page is already unloading, so the browser's log never reports it. The
  gate proved it: `1 of 1 cases ok`, the worker answered the sheet 10 times,
  and the server received it 0 times. It is recorded as a limit, like
  `requests c4`, and not fixed.
  **Why the finished tree cannot produce it.** The tree itself rules it
  out, at the deletion's parent and at the head: `site/public` serves no
  worker. Its only same-origin scripts are `/js/analytics.js` and
  `/js/site.js`, and no page has an inline script. A grep for
  `serviceWorker|pagehide|unload|visibilitychange|sendBeacon|keepalive|window\.open|importScripts`
  over `site/public` finds nothing. The policy (`script-src 'self'
  https://www.googletagmanager.com`) admits one third-party script, which
  every sweep and census blocks. A worker that controls the pages must be a
  same-origin script whose scope covers them, and no such file is served
  (a script under `/js/` can control only `/js/`). H5c fails any served
  change after the deletion unless the design branch lists it. **This rests
  on the tree's bytes and on H5c, not on an oracle.** The `scripts` oracle
  does NOT catch a root worker: as the gate corrected itself, a tree with
  one still prints `2 served, 2 loaded, 0 by none`. A served change that
  added a worker would get past every tool here except H5c.
- Two counts printed by the sweep differ in form from the rows' wording and
  are split rather than bent: E4's 141 is the 43 pages (the reference pages'
  10 printed apart); E5's 46 is the article tables (the record index's table
  printed apart).
