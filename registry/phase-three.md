# Phase 3 — implementation ledger

The spec is `design/phase-three.md`; the rows are in `DESIGN-CHECKLIST.md`
("Phase 3"). This file records what was run and what it printed. `BASE3` is
`2077ae12`; the branch is `implement/phase-three`, based on `39c05745`.
Every timing or browser run has the machine's load average beside it.

`PW` below is a `playwright-core` (1.64.1) outside the repository:
`PLAYWRIGHT_MODULE=<path> REGISTRY_URL=http://127.0.0.1:15422`. The site is
`node registry/tools/preview.mjs` over `registry/dist/client`.

## 1. The oracles on the base

Run at `39c05745` before any change (`python3 -I design/tools/phase3_oracles.py <name>`):

| Oracle | Exit | Output |
| --- | --- | --- |
| `words` | 0 | `79 slots read, 79 pinned, 0 changed` |
| `skeleton` | 1 | `10 posts read, 9 not the template` |
| `markup` | 1 | `10 posts read, 9 with old markup` |
| `old-sheet` | 0 | `pinned 52 (sha256 36791e4d91b3b8fb), now 52, added 0, removed 0, of which converted 0` |
| `old-sheet --phase-end` | 1 | nine `not done` lines; `phase end: 9 posts due, 0 left the old sheet, 0 others left it` |
| `cases` | 0 | `58 states, 174 cases, 10 route identities` |
| `old-classes` | 0 | `342 names at 2077ae12` |
| `phase3_controls.py` | 0 | `controls: 29 as wanted, 0 wrong` |

`npm run build` at the base emitted three stylesheets: `index-CrluLtmY.css`,
`styles-DpaUL6TJ.css`, `lands-BxQTimEh.css` (L3's control).

## 2. L5 (a): the predicates on the base

`registry/tools/sweep-predicates.mjs`, the nine default URLs at 1440 × 900,
base build, load 3.7/4.8/6.2. Identities are not asserted in this run.

```
/                  (a) 1  (b1) 0  (b2) 1  (c) 0   (d) 0   (e) 0 / 0 / 0   fails: b2
/packages?q=0402   (a) 1  (b1) 0  (b2) 1  (c) 0   (d) 0   (e) 0 / 0 / 0   fails: b2
/package/passive   (a) 1  (b1) 0  (b2) 1  (c) 0   (d) 0   (e) 0 / 0 / 0   fails: b2
/account           (a) 3  (b1) 1  (b2) 2  (c) 15  (d) 2   (e) 3 / 6 / 2   fails: a,b1,b2,c,d,e
/docs              (a) 3  (b1) 1  (b2) 2  (c) 63  (d) 14  (e) 8 / 39 / 1  fails: a,b1,b2,c,d,e
/request           (a) 3  (b1) 1  (b2) 2  (c) 17  (d) 2   (e) 3 / 7 / 2   fails: a,b1,b2,c,d,e
/admin             (a) 3  (b1) 1  (b2) 2  (c) 3   (d) 0   (e) 2 / 3 / 1   fails: a,b1,b2,c,e
/admin/requests    (a) 3  (b1) 1  (b2) 2  (c) 3   (d) 0   (e) 2 / 3 / 1   fails: a,b1,b2,c,e
/login             (a) 3  (b1) 1  (b2) 2  (c) 3   (d) 0   (e) 2 / 3 / 1   fails: a,b1,b2,c,e
```

That is the checklist's table, number for number: (a), (b1), (c), (e) fail on
the six legacy URLs and pass on the three converted ones; (b2) fails on all
nine; (d) fails on `/account`, `/docs`, `/request` only.

## 3. The seam (L1, L2, L3, L8)

Commit `886f77eb`. `RegistryLayout` renders `<Outlet />` directly inside
`main`; no `legacy`, no wrapper, no effect on `document.head`, no `?url`
import, no read of the path.

```
$ grep -rnE 'legacy-page|\.css\?url|createElement\(.(link|style)' registry/src/ui
registry/src/ui/styles.css:2:@scope (.legacy-page) {
$ grep -n 'pathname' registry/src/ui/registry-pages.tsx
$ grep -rnE '^import .*\.css' registry/src/ui
registry/src/ui/main.tsx:9:import "../../../site/public/css/tokens.css";
registry/src/ui/main.tsx:10:import "../../../site/public/css/system.css";
registry/src/ui/main.tsx:11:import "./registry.css";
$ ls registry/dist/client/assets/*.css | wc -l
       1
```

Both rows are static tests (`tools/test_static.py`,
`test_shell_does_not_choose_a_stylesheet`, `test_one_file_imports_css`); the
first allows `styles.css:2` only while `styles.css` exists.

L8: the three blocks `<route> preserves canonical shared shell` (`/account`,
`/docs`, `/admin`, one assertion each) asserted the seam and were retired in
the same commit. `DECLARED_TOTAL`: 1110 before, 3 removed, 0 added, 1107.

**Order.** The spec's order of work converts the seven surfaces before it
removes the seam. This branch removed the seam first, as instructed; between
`886f77eb` and `d8b5849d` the seven surfaces rendered old class names that no
loaded sheet styled. `styles.css` and `lands.css` are unedited throughout.

## 4. The routes are the registered ones (L4 (i), L5 (d))

`registry/src/ui/router.tsx` holds the router so a test can import it;
`test/route-inventory.test.ts` walks `router.routesById`, adds the root's
`notFoundComponent` and the router's `defaultErrorComponent`, and compares the
names with column 1 of `design/tools/phase3-cases.txt`.

L5 (d), run in the worktree and reverted (`git checkout`):

```
const ninth = "/ninth";
const ninthRoute = createRoute({ getParentRoute: () => rootRoute, path: ninth, component: NotFound });
export const routeTree = rootRoute.addChildren([ninthRoute, homeRoute, …
$ grep -c "path: \"/ninth\"" registry/src/ui/routes.tsx
0
$ npx vitest run test/route-inventory.test.ts
 × route inventory > every registered route has a case, and every case a registered route
-   "registered with no case": [],
+   "registered with no case": [
+     "/ninth",
+   ],
```

Declared (and exported) but not passed to `addChildren`:
`✓ test/route-inventory.test.ts (2 tests)`. It is not a route.

## 5. The sweep (L4 (ii), (iii); R1–R13)

`node registry/tools/verify.mjs --sweep` (`tools/sweep.mjs`, fixtures in
`test/fixtures/sweep.ts`). Load 4.2/4.0/4.1 at the start, 4.2/4.4/4.3 at the
end; about seven minutes, one headless Chrome.

```
ASSET http://127.0.0.1:15422/assets/index-o1xMHub9.css
sweep: 174 of 174 cases ok; 0 failed; case list is the 174 lines of phase3-cases.txt, each once
```

The printed lines, verdict removed and sorted, and the file sorted, have the
same sha256 (`814d604a…e9b6`); the file itself is `001ef9dd…fb0a`.

How each row is read off the page is in `rRows` in `tools/sweep.mjs`. Readings
that are a judgement, each of which a gate may overrule:

- **R1, "no computed `text-align: center`".** A browser's own style for a
  `button` is `text-align: center`. The system centres a label with its flex
  box, so `registry.css` sets `.page button { text-align: inherit }`: the
  row then holds literally and nothing moves. An open `dialog` is placed by
  the top layer and is not counted as "a block centred in its column".
- **R2, "the only elements with a ground or an edge".** The allow-list is a
  field, a text area, a button, a chip, a code block and inline code, an
  install strip, the dialog, and the system's own rules on a table (§5.1,
  §5.3), the tab row (§5.4) and an item list (§5.12). A form, a section, a
  state and every layout block have none, and that is asserted.
- **R3, "the element before an `h1` or `h2`".** Read literally: every
  heading in the state body is its parent's first element. Sections are
  `section` elements for that reason.
- **R5, "and no other request".** Asserted literally: in the 250 ms after
  the press the log holds exactly the one request. A grant, a revocation
  and a status change therefore do not re-read their list; they bring the
  lists already read up to the answer (`setQueriesData`).
- **R4, loading.** Asserted on the page's clock, at exactly 250 ms and
  exactly 400 ms (Playwright `clock`). By wall clock this headless browser
  cannot show it: a 300 ms timer set on an idle page fired after 404, 492
  and 493 ms at load 3.6–3.8, and the loading line arrived after 407–450 ms.
  Neither number moved.

## 6. The controls

`node registry/tools/verify.mjs --sweep-controls`, load 3.5/4.1/4.2:

```
as wanted  L5 (b) a second stylesheet link to a different URL fails (a), there and nowhere else
    account/sign-in FAIL: (a) … {"identities":["data:text/css,","…/assets/index-Bnvksqhf.css"],…}
    docs ok
as wanted  L5 (b) a second link to the same asset is one identity and passes
as wanted  L5 (c) one uppercase element above an h1 fails (d)
    docs FAIL: (d) no text-transform: uppercase ["p"]; (R3) nothing stands above a heading
as wanted  L5 (e) account/brand served the contributor fails (id)
as wanted  L5 (e) admin/selected with the two accounts' claims exchanged fails (id)
as wanted  L5 (e) admin-requests/list served other part numbers fails (id)
as wanted  R4 with the footer's links counted, every exactly-one-link state fails   (six states)
as wanted  R5 a primary whose handler sends nothing fails
    account/sign-in FAIL: (R5) "Sign in" sends POST /api/session … and nothing else []
as wanted  R5 a second primary in a state fails
    account/contrib FAIL: (R5) … {"found":["Sign out","Create CLI token"],"named":["Create CLI token"]}
as wanted  R5 a row action that sends the other row's id (22) fails
as wanted  R5 a grant that sends the other account's id (12) fails
    admin/selected FAIL: … [{"method":"PUT","path":"/api/admin/accounts/12/brands","body":{"brand":"nxp"}}]
as wanted  R6 a search field given field--sm fails, on the class and on 35 px
    admin/none-selected FAIL: (R6) no field--sm; (R6) a single-line input is 42 px {"id":"admin-search","height":35}
as wanted  R6 a text area of 42 px fails
as wanted  R8 a StatePanel left in a converted state fails by its class names
    not-found FAIL: (R8) … ["state-copy","state-panel"]
as wanted  L5 (f) the case list as it is passes
as wanted  L5 (f) one line dropped is named      missing: /account account/sign-out-failed 1024x768
as wanted  L5 (f) one line added is named        extra: /ninth ninth 1440x900
as wanted  L5 (f) one line printed twice is named  repeated: /account account/sign-out-failed 1024x768
sweep controls: 18 as wanted, 0 wrong
```

Two more, at the source:

```
L5 (c), second half — a copy of registry/src/ui with one element given the class:
before: 0 lines
registry/src/ui/page.tsx:23:    <p className="eyebrow">Registry</p><h1 className="t-title">{heading}</h1>

R13 — test/fixtures/_control.ts: { account, official, brands, message: "welcome" } satisfies Me
test/fixtures/_control.ts(2,86): error TS2353: Object literal may only specify known properties, and 'message' does not exist in type 'Me'.
typecheck exit 2          (after removing the file: tsc exit 0)
```

## 7. Where the spec and the tree disagree

None of these is resolved by editing `design/`; each is implemented one way
and said here.

1. **`request/submitting` and the primary-button table.** The table "The one
   primary button" lists `account/submitting` ("the same button, disabled")
   and not `request/submitting`, so R5 read literally wants no primary
   there. The state's own row says "the primary is disabled and reads
   'Submitting…'". Implemented as its row says, and swept as
   `account/submitting` is.
2. **A disabled submit button where nothing can be submitted.**
   `account/unavailable` and `request/unavailable` keep their button,
   disabled, as their rows say; the table gives those states no primary. The
   button is drawn as a secondary there (copper says "press this").
3. **A primary behind the dialog.** `admin/confirm` and `admin/revoke-failed`
   have no primary in the table, and the page under the dialog has "Grant".
   While the dialog is open that button is drawn as a secondary.
4. **`apidocs.tsx` and `lands.tsx` were not rendered.** Section 4 says they
   "render three of them on a route that is already converted" and that the
   `sr-only` on the parts view is the consequence. No module imported
   `ApiExplorer` or `LandsPanel`; with `apidocs.tsx`, `lands.tsx` and
   `components.tsx` removed, all six built assets are byte-identical
   (sha256). The `sr-only` on `package/parts` is `parts-table.tsx:330`, and
   `registry.css` now defines the class. R8 (ii): 18 uses, now 0. R3: the
   last `eyebrow` (`components.tsx:390`) went with the file. Unit tests: 384
   before, 372 now (the 12 of `test/components.test.ts`).

## 8. Unit and static

```
$ python3 -I registry/tools/test_static.py        Ran 10 tests … OK
$ npm run typecheck                                (clean)
$ npm test                                         Tests 1 failed | 371 passed (372)
```

The one failure is `test/search.test.ts`, "bounds catalog lookups for a page
of parts with many distinct PNs to one batch": a 5 s timeout in a Worker test
this branch does not touch (5,424 ms in the full run at load 4.6; alone,
`Tests 37 passed (37)`). It failed the same way on `implement/registry-phase-two`.

**X2 is only provable at resting load** (added after the final gate; section
16). Under other work's load, conditions (c) "alone it passes" and (d)
"nothing else fails" both stop holding, while every failure observed is a
timeout and never an assertion. The record stays 371 of 372.

## 9. The posts (A1–A10)

The nine posts on the old sheet now have the skeleton `cohdl-0-11-0` has
(`aab6dfc6`). The four oracles, before and after:

```
before (39c05745)                                                           exit
words: 79 slots read, 79 pinned, 0 changed                                  0
skeleton: 10 posts read, 9 not the template                                 1
markup: 10 posts read, 9 with old markup                                    1
old-sheet: pinned 52 (sha256 36791e4d91b3b8fb), now 52, added 0, removed 0, of which converted 0     0
phase end: 9 posts due, 0 left the old sheet, 0 others left it              1

after (aab6dfc6)
words: 79 slots read, 79 pinned, 0 changed                                  0
skeleton: 10 posts read, 0 not the template                                 0
markup: 10 posts read, 0 with old markup                                    0
old-sheet: pinned 52 (sha256 36791e4d91b3b8fb), now 43, added 0, removed 9, of which converted 9     0
phase end: 9 posts due, 9 left the old sheet, 0 others left it              0
```

`words` reads `0 changed` on both sides, and has to: the pin is the base's
words, so the number that moves is none. (The brief asked for it to go "from
9 changed to 0"; on the base it was already 0, as section 1 records.)

- **A1.** `grep -lE 'css/(style|prose|home|hiring)\.css' site/public/blog/*/index.html`
  prints nothing; all ten link `tokens.css`, `system.css`, `site.css` in
  that order and no other sheet (`test_token_order_and_preloads`).
- **A3.** `test_a_post_has_one_name_and_one_date`: for each of the ten the
  `h1`, the index row, the feed entry and `og:title` are one string, the
  `<title>` is that string and ` — CoHDL`, `canonical` is present, and
  `article:published_time`, the Published fact and the index row carry one
  date. `cohdl-0-11-0` takes "3D Models for Footprints" (section 10's
  default); `0-5-0`, `0-6-0`, `0-7-0` and the essay gain
  `article:published_time`.
- **A7.** The index's ten Published cells are `time[datetime]`;
  `test_the_index_counts_its_posts` holds the number in the lede ("Ten"),
  the rows and the feed's `<entry>` elements to one number.
- **A8, and one narrowed check.** `test_design_bans` read the whole file for
  the glyphs outside the subset. `cohdl-0-6-0` has one arrow in an
  `og:description` in `head` (line 25), which A8 says is not counted. For an
  `.html` file the ban now reads from `<body>`; for a stylesheet it reads the
  file as before. `test_glyph_ban_reads_the_body` pins both sides.
- **Three rules in `site.css`**: `.prose blockquote` (Body step, `--tx`,
  the list indent, no side rule, no glyph), `.fig--photo` (the essay
  photograph's own ratio, 788 / 1400, where `.fig--body` states the render's
  829 / 1400) and `.fig--mark` (the 0.5.0 mark stays eight lines wide).
- **Not done, by instruction:** `404.html` and `hiring.html` stay on the old
  sheet; `style.css` and `prose.css` are not deleted.

`python3 -I site/tools/test_static.py`: `Ran 15 tests` before, `Ran 18 tests … OK` now.

**A5, A6, A10: the site harness** (`c7fdc862`). `pages` in
`site/tools/verify.mjs` and `PAGES` in `test_static.py` hold all ten posts.

| | Before | After |
| --- | --- | --- |
| `DECLARED_TOTAL` | 575 | 1436 |
| Blocks | 45 | 109 |
| Pages, case blocks | 6, 36 | 15, 90 |

(+819: nine posts at 91 assertions a page. +42: a block "posts as posts",
A6 at three widths and A5 at 1440 for each of the ten, and two controls.
Nothing removed. The commit's message says 46 blocks before; 45 is right:
109 less 63 for the nine pages less the one new block.)

The nine are measured against the one post prototype, `post.html`; the
prototype set is the same six frozen files and `PROTOTYPE_SHA256` did not
change. A prototype with another post's words has no title box to offer, so
for the nine the title assertion is the prototype's frame and type and a
whole number of title lines. `cohdl-0-11-0` keeps the exact box.

```
$ node site/tools/verify.mjs        load 3.60/6.62/6.79 at the start, 8.81/7.34/6.98 at the end
1436/1436 assertions ran; 2 failures; 109/109 blocks ran; 90/90 case blocks; keyboard stops checked: 2148
```

Another process on the machine (`next-server`, not this work's) held one to
four cores through these runs; the harness has no timing assertion, and the
load is recorded as it was.

### Two things in this phase that cannot be made green from here

**1. `post@1024` "prototype title fidelity" (site harness), two assertions.**
Three written things cannot all hold at 1024 px:

- A3: the post's `h1` is the string its index row, its feed entry and its
  `og:title` have, and those read "CoHDL 0.11.0: 3D Models for Footprints";
- section 10's default for the capitals: "Models", as the feed published it;
- the harness's title-box assertion against the frozen prototype, whose
  `h1` (`design/prototypes/site/post.html:34`) is "CoHDL 0.11.0: 3D models
  for footprints".

At 1024 the title column is 614.59 px. The lower-case title is one line of
49 px; with the two capitals it is two (98 px). At 1440 and 390 both titles
take the same number of lines and the assertion holds.

```
FAIL post@1024/no-preference prototype title fidelity {"site":{"x":45.046875,"y":203,"width":614.59375,"height":98},"prototype":{"x":45.046875,"y":203,"width":614.59375,"height":49}}
FAIL post@1024/reduce        prototype title fidelity (the same boxes)
```

The default was followed and the assertion was left as it is, so these two
are red. What would turn them green is not the implementation's to do: the
prototype's title and `PROTOTYPE_SHA256` are the design branch's; or the
owner chooses "3D models", and the `h1`, `<title>`, `og:title`, the index row
and the feed entry all take the lower case.

**2. L9, second half.** `python3 -I design/tools/phase3_controls.py` cannot
print `controls: 29 as wanted, 0 wrong` on a tree whose posts are converted.
`fresh()` builds each control from a copy of the checkout's `site/public`,
and the controls presuppose the base:

- `A2 base (0-11-0 only)` wants `skeleton` to fail on the untouched copy. It
  fails only while nine posts are unconverted, which is what A2 forbids.
- `A4 c3` re-indents `    <span class="c-kw">ports</span>` in `cohdl-0-7-0`;
  after A8 that span is `class="k"`, and the script stops on its own
  `assert`.
- `A9 c8` and `c9` want `--phase-end` to fail on a copy with nothing, and
  with eight of nine, converted; the copy already has nine.

```
$ python3 -I design/tools/phase3_controls.py        (this branch)
A2 base (0-11-0 only): wants fail, exit 0 [WRONG]
AssertionError: ('blog/cohdl-0-7-0/index.html', '    <span class="c-kw">ports</span>')
exit 1

$ the same file, unedited, in a clone holding design/tools and site/public as of 39c05745
controls: 29 as wanted, 0 wrong
exit 0
```

`cmp` finds `phase3_controls.py` and `phase3_oracles.py` on this branch
byte-identical to those at `39c05745`, so the oracles that judged this branch
are the ones the 29 controls exercise. The row's first half holds:
`git diff 39c05745 --stat -- design DESIGN.md DESIGN-CHECKLIST.md` prints
nothing (0 lines; no box was ticked). The script was not edited and the row
was not adjusted.

## 10. The old sheets are gone (L6)

`a013471d` deletes `registry/src/ui/styles.css` (4593 lines) and `lands.css`
(165) and touches no other file. Nothing imported them after the seam went
(`886f77eb`); `git diff 2077ae12 --stat` for the two files printed nothing at
every commit before it.

**Before the deletion** (`c7914cf6`), load 3.3/5.3/7.0 at the start and
5.8/5.1/5.9 at the end:
`sweep: 174 of 174 cases ok; 0 failed; case list is the 174 lines of phase3-cases.txt, each once`.
Predicate (a) holds in every case — one stylesheet, by identity, and it is
`index-Bnvksqhf.css` — so no route loaded either file.

**The comparison** (`node registry/tools/verify.mjs --sweep-compare=before,after`,
two captures made by `--sweep --capture=DIR`, motion off):

```
compared: 174 cases, 9885 elements; 0 cases whose element identities differ, 0 cases with no element; 0 elements differing in box or computed property; 0 screenshots differing (3 cases pictured in part, the page being too tall to capture whole; 0 pictures that never settled)
exit 0
```

| | |
| --- | --- |
| Cases compared | 174 |
| Elements compared (path from `main`, box, and the row's 20 computed properties) | 9885 |
| Cases whose set of element identities differs; cases with no element | 0; 0 |
| Elements differing in (2) | 0 |
| Screenshots differing in (3) | 0 |

**Where (3) is not what the row asks.** 171 cases are pictured whole. Three
are not: `package/parts` is 315,826 px tall at 1440, 315,798 at 1024 and
1,258,551 at 390 (section 14 has the tool's own lines; this sentence first
gave the 1024 height for all three). Chrome
refuses to picture it whole at 390, and at 1024 two pictures of one build
differed in 47,241 pixels while all 677 elements were identical. Those three
are pictured down to 16,384 px (a rule by height, the same on both sides)
and their 1,878 elements are all compared under (1) and (2).

**The build.** `dist/client` has 12 files; the sha256 of each is the same
with the two sheets present and with them gone.

**The capture had to be made repeatable first** (`c7914cf6`). The first
comparison, of two builds with identical bytes, reported 7 elements and 3
screenshots differing: a row's `:hover` ground left or not by the pointer's
last click (`admin/confirm`, `admin-requests/unchanged`), a page still
scrolled to its focused field while the picture was stitched
(`request/invalid`, 390), and the tall page above. Now the pointer leaves the
page, the page goes to its top, and the picture is retaken until two in a row
are the same; a case that never settles fails the comparison by name.

**Control.** One rule removed from the served sheet instead
(`.page__lead{margin-top:var(--q);color:var(--tx-2)}`), `request/form`
recaptured, the same comparison:

```
compared: 174 cases, 9885 elements; 0 cases whose element identities differ, 0 cases with no element; 87 elements differing in box or computed property; 3 screenshots differing (…)
compare exit 1
```

The served sheet was put back and its sha256 checked (`93fb8414…f756b`).

**After the deletion**, load 5.4/5.1/5.9 and 4.2/4.0/4.9:
`sweep: 174 of 174 cases ok; 0 failed; …`, and

```
$ ls registry/src/ui/styles.css registry/src/ui/lands.css
ls: registry/src/ui/lands.css: No such file or directory
ls: registry/src/ui/styles.css: No such file or directory
$ grep -rnE 'legacy-page|\.css\?url|createElement\(.(link|style)' registry/src/ui      (0 lines: L1)
$ grep -n 'pathname' registry/src/ui/registry-pages.tsx                                (0 lines)
```

## 11. The rows that needed the finished build

The sweep now prints what R4, R5, R6, R8 (iii) and R9 had in front of them
(`6ce7f4d2`; no assertion added or removed). On the final tree, after the
deletion, and identical line for line to the run before it:

```
COUNT R4 states that must hold exactly one link: 18          (6 states at 3 widths)
COUNT R4 links in those state bodies: 18
COUNT R4 links in footer.rfoot beside them, not counted: 54
COUNT R4 error states: 45
COUNT R4 role="alert" elements in them: 45
COUNT R4 loading states, read on the page clock at 250 and 400 ms: 15
COUNT R5 cases whose row names a primary: 60
COUNT R5 visible primaries in the state body: 60
COUNT R5 cases whose row names none: 96                      (60 + 96 = the 156 cases of the seven surfaces)
COUNT R6 single-line inputs: 156
COUNT R6 single-line inputs at 42 px: 156
COUNT R6 buttons outside a wrapped strip: 336
COUNT R6 buttons outside a wrapped strip at 42 px: 336
COUNT R6 exception 1, text areas: 18
COUNT R6 exception 1, text areas at 154 px that resize vertically: 18
COUNT R6 exception 2, Copy buttons of a wrapped strip: 9
COUNT R6 exception 2, as tall as their strip and not under 42 px: 9
COUNT R6 elements with field--sm: 0
COUNT R8 (iii) elements carrying a class: 7764
COUNT R8 (iii) names of the old sheets among them, each selected by the built sheet: 21
COUNT R8 (iii) names left unstyled: 0
COUNT R9 titles of the form "<what the page is> — CoHDL registry": 156
sweep: 174 of 174 cases ok; 0 failed; case list is the 174 lines of phase3-cases.txt, each once
```

- **R4, R5.** The state body is `main`'s children less `footer.rfoot`: the 18
  one-link cases have one link each in the body and three in the footer, and
  the control that counts the footer's fails all six states. Every case whose
  row names a primary shows exactly that one; the other 96 show none.
- **R6.** 42 px for every single-line input and every button, and the two
  exceptions and no third: 18 text areas at 154 px with `resize: vertical`;
  9 Copy buttons of a wrapped install strip, each as tall as its strip.
  No `field--sm`. Controls: `field--sm` fails on the class and on 35 px; a
  text area of 42 px fails.
- **R8 (iii).** 7,764 elements carry a class; 21 of the 342 old names are
  among those classes and the built sheet selects every one; none is left
  unstyled. `python3 -I design/tools/phase3_oracles.py old-classes` prints
  `342 names`. (i) and (ii): 0 lines; `apidocs.tsx` and `lands.tsx` are gone.
- **R9.** 156 titles in the form; the index's `CoHDL registry` is asserted by
  the `index` case. `grep -rn 'CoHDL Registry' registry/src/ui --include='*.tsx'`: 0 lines.
- **R13.** `git diff 2077ae12 --stat -- registry/src/worker`: 0 lines.
  `registry/test/fixtures/sweep.ts` has 28 `satisfies` against the client's
  types; the control fixture with a `message` field fails `npm run typecheck`
  (`error TS2353 … 'message' does not exist in type 'Me'`).
- **L2, L3.** One file imports CSS, three imports
  (`main.tsx:9-11`: `tokens.css`, `system.css`, `registry.css`); the build
  emits one stylesheet, `dist/client/assets/index-Bnvksqhf.css`.
- **L7.** `git diff 2077ae12 --stat -- site/public/css/system.css site/public/css/tokens.css`: 0 lines.
- **L9.** `git diff 39c05745 --stat -- design DESIGN.md DESIGN-CHECKLIST.md`:
  0 lines. Its second half is red; see section 9.
- **Section 10's default for the nav**: the link reads "Account" (`b4511369`).

The sweep's own controls on the final tree, load 4.35/4.08/4.84 at the start
and 5.16/4.41/4.87 at the end: `sweep controls: 18 as wanted, 0 wrong`, the
same 18 lines as section 6.

## 12. The final tree

Every run below is one browser, one at a time, at the machine's resting load;
the load is beside it. Nothing was run to load the machine.

| Run | Closing line | Load, start → end |
| --- | --- | --- |
| Sweep (`verify.mjs --sweep`) | `sweep: 174 of 174 cases ok; 0 failed; case list is the 174 lines of phase3-cases.txt, each once` | 5.4/5.1/5.9 → 4.2/4.0/4.9 |
| Sweep controls (`--sweep-controls`) | `sweep controls: 18 as wanted, 0 wrong` | 4.35/4.08/4.84 → 5.16/4.41/4.87 |
| L6 comparison (`--sweep-compare`) | `compared: 174 cases, 9885 elements; … 0 elements differing …; 0 screenshots differing (3 cases pictured in part …; 0 pictures that never settled)` | — |
| Registry prototype harness (`verify.mjs`) | `1107/1107 assertions ran; 0 failures; 100/100 blocks ran; focus stops checked: 2302` | 4.4/4.4/4.8 → 4.9/4.5/4.7 |
| Site harness (`site/tools/verify.mjs`) | `1436/1436 assertions ran; 2 failures; 109/109 blocks ran; 90/90 case blocks; keyboard stops checked: 2148` | 3.60/6.62/6.79 → 8.81/7.34/6.98 |
| Registry unit suite (`npm test`) | `Tests  1 failed \| 371 passed (372)` | 3.94/4.27/4.56 → 6.19/4.75/4.72 |
| Registry static (`tools/test_static.py`) | `Ran 10 tests … OK` | — |
| Site static (`site/tools/test_static.py`) | `Ran 18 tests … OK` | — |
| `npm run typecheck` | exit 0 | — |

The oracles (`python3 -I design/tools/phase3_oracles.py <name>`):

```
words                   79 slots read, 79 pinned, 0 changed                                         exit 0
skeleton                10 posts read, 0 not the template                                           exit 0
markup                  10 posts read, 0 with old markup                                            exit 0
old-sheet               pinned 52 (sha256 36791e4d91b3b8fb), now 43, added 0, removed 9, of which converted 9   exit 0
old-sheet --phase-end   phase end: 9 posts due, 9 left the old sheet, 0 others left it              exit 0
cases                   58 states, 174 cases, 10 route identities                                   exit 0
old-classes             342 names at 2077ae12                                                       exit 0
```

**Red, by name.**

1. **Site harness, `post@1024/no-preference` and `post@1024/reduce`,
   "prototype title fidelity"** — the 0.11.0 title with the capitals A3 and
   section 10's default give it, against a frozen prototype with the lower
   case (section 9).
2. **L9, second half** — `phase3_controls.py` on a tree whose posts are
   converted: one `WRONG`, then its own `assert` (section 9). On the base the
   same file prints `controls: 29 as wanted, 0 wrong`.
3. **L6 (3), three cases of 174** — `package/parts` is not pictured whole;
   its first 16,384 px and all 1,878 of its elements are compared
   (section 10).
4. **Unit suite, one test** — `test/search.test.ts`, "bounds catalog lookups
   for a page of parts with many distinct PNs to one batch": a 5 s timeout in
   a Worker test this branch does not touch (`git diff 2077ae12 --stat` for
   the file and for `src/worker`: 0 lines). Alone:
   `Tests  37 passed (37)`. It failed the same way on
   `implement/registry-phase-two`.

Not red, and not ticked: no box in `DESIGN-CHECKLIST.md` was edited.

**A run that was stopped.** The first L6 capture was started as one blocking
foreground call of about seven minutes and was stopped by the owner part-way
(18 cases written). It was not retried in that form: every long run since is
started in the background, one at a time, and watched through its log.

## 13. After the design branch moved (`662c0d91`)

The design branch changed after reading this build: the post prototype's
title has its capitals and its pin moved with it, L9 is three parts (frozen,
base, end), L6 states its picture rule, and section X records the two
accepted items. `origin/design/phase-three` at `662c0d91` is merged here as
`f322b958`. Sections 9 to 12 above are the record as it stood at `384cbf28`
and are left as written; this section is what changed.

**The merge.** One conflict, in `site/tools/verify.mjs`, where this branch
had rewritten the lines above the pin. This branch's lines were kept and the
design branch's pin taken:

```
PROTOTYPE_SHA256  279a71cd43fa5ff9…10b2f0e  →  be4661acf8b724bb…4e1c59e
```

The file differs from `384cbf28` by three lines, the pin and the two strings
that print it. The pin was checked and not copied: the six merged prototype
files, hashed as the harness hashes them, give `be4661ac…1c59e`. Apart from
that file, nothing outside `design/`, `DESIGN.md` and `DESIGN-CHECKLIST.md`
differs from `384cbf28`, and those three are the design branch's, byte for
byte (`git diff origin/design/phase-three --stat` over them: 0 lines). The
registry builds the same 12 files with the same sha256.

**What was red in section 12, now.**

1. `post@1024` "prototype title fidelity", both motion modes: **green.** The
   prototype has the title the post has.
2. L9: **green in all three parts.**
3. L6 (3), the three `package/parts` pictures: the row now says this itself
   (pictured to 16,384 px above that height) and X1 records it. Not re-run.
4. The `search.test.ts` timeout: X2 records it, counted as a failure, 371 of
   372. X2's four conditions as measured at `384cbf28`: (a) the diff over the
   test and `src/worker` is 0 lines; (b) the failure is the 5 s timeout;
   (c) alone, `Tests  37 passed (37)`; (d) no other test fails. Not re-run.

```
$ python3 -I design/tools/phase3_controls.py base
mode: base. The 29 controls, on copies of the 58 pages 2077ae12 holds, read from git. This checkout's own pages are not read.
controls: 29 as wanted, 0 wrong                                              exit 0

$ python3 -I design/tools/phase3_controls.py end
mode: end. The oracles on this checkout's pages (…/site/public), against the lines a finished Phase 3 prints.
as required  words: 79 slots read, 79 pinned, 0 changed
as required  skeleton: 10 posts read, 0 not the template
as required  markup: 10 posts read, 0 with old markup
as required  old-sheet: pinned 52 (sha256 36791e4d91b3b8fb), now 43, added 0, removed 9, of which converted 9
             phase end: 9 posts due, 9 left the old sheet, 0 others left it
as required  cases: 58 states, 174 cases, 10 route identities
as required  old-classes: 342 names at 2077ae12
end state: 6 of 6 as required                                                exit 0

$ python3 -I design/tools/phase3_controls.py base --root site/public        (the control of the control)
REFUSED: …/site/public is not the base. Of the 58 pages 2077ae12 holds, 11 differ, 0 are missing and 0 are new here (…)
exit 2

$ python3 -I design/tools/phase3_controls.py                                 (no mode)
Say which: base or end.                                                      exit 2

$ python3 -I design/tools/phase3_oracles.py old-sheet
old-sheet: pinned 52 (sha256 36791e4d91b3b8fb), now 43, added 0, removed 9, of which converted 9     exit 0
```

L9 (frozen): `git diff 662c0d91 --stat -- design DESIGN.md DESIGN-CHECKLIST.md`
prints nothing, and the branch contains `662c0d91`. No box was ticked.

**The browser runs on the merged tree** (`f322b958`), one at a time. Two
`next-server` processes from other work on the machine were busy through
them; this work's share was one headless browser. The load is as it read.

| Run | Closing line | Load, start → end |
| --- | --- | --- |
| Site harness | `1436/1436 assertions ran; 0 failures; 109/109 blocks ran; 90/90 case blocks; keyboard stops checked: 2148` (exit 0) | 3.63/4.69/4.69 → 15.27/11.35/7.68 |
| Sweep | `sweep: 174 of 174 cases ok; 0 failed; case list is the 174 lines of phase3-cases.txt, each once` (exit 0) | 13.6/11.7/8.1 → 6.8/11.4/10.2 |
| Sweep controls | `sweep controls: 18 as wanted, 0 wrong` (exit 0) | 6.8/11.4/10.2 → 4.27/9.08/9.41 |

The harness printed
`PROTOTYPE sha256=be4661ac…1c59e expected=be4661ac…1c59e`. The sweep ran on
`index-Bnvksqhf.css`, and its `COUNT` lines are the ones in section 11, line
for line. Static: registry `Ran 10 tests … OK`, site `Ran 18 tests … OK`.

Not re-run on the merged tree, because the merge changed nothing they read
(the registry's 12 built files have the same sha256, and its prototype pin
`42512faf…` did not move): the registry prototype harness (1107 of 1107 at
`384cbf28`), the unit suite (371 of 372, X2), and the L6 comparison.

**Left as they are, for the reviewer.** Section 7's items 2 and 3 — a
disabled submit drawn as a secondary in `account/unavailable` and
`request/unavailable`, and "Grant" drawn as a secondary while the revoke
dialog is open — are unchanged. Item 1 is settled by the design: its
primary-button table now lists `request/submitting` beside
`account/submitting`, as it was built.

**One thing the revised L6 asks that the tool did not print.** A case
pictured in part is to be "named, with its height", and the rule enforced.
At `9ae2224f` `--sweep-compare` printed the number of such cases only and
refused nothing. Section 14 closes that.

## 14. L6: the cases pictured in part are named, and the rule is held

`--sweep-compare` now prints one `PART` line for each case pictured in part,
with its page's height, and refuses, by name, any picture that is against the
height rule. The capture records the page's height beside each picture
(`tall`), and one constant, `TALLEST = 16384`, is what the capture cuts by and
what the comparison holds it to.

**The refusal is a guard.** The capture decides by height alone, so it cannot
cut a short page today. The check is there for the day someone changes the
capture. It fails a case when:

| The capture says | Refused when |
| --- | --- |
| nothing about the page's height | always |
| whole page | the measured height is over 16,384 px, or the picture itself is |
| first 16,384 px | the measured height is not over 16,384 px; or the picture is not 16,384 px tall; or no element measured after the picture reaches below 16,384 px |
| anything else (the old `viewport` fallback) | always |
| one rule before and another after | always |

**The comparison, re-run on the merged tree.** Before: the merged tree with
the two sheets put back as they were at `2077ae12` (untracked, byte for
byte). After: the tree as committed. `dist/client` is the same 12 files by
sha256 on both sides. Each capture printed
`sweep: 174 of 174 cases ok; 0 failed; case list is the 174 lines of phase3-cases.txt, each once`
(exit 0). The machine was busy with other work throughout (a `cargo` build,
two `next-server` processes, other browsers); this work's share was one
headless browser. Load, start → end: before 8.3/8.4/9.0 → 20.9/24.0/19.6,
after 19.2/23.1/19.5 → 6.8/12.7/16.3, the comparison at 6.08/11.62/15.68.
No number below is a timing.

```
$ node registry/tools/verify.mjs --sweep-compare=/tmp/opus5/p3g-before,/tmp/opus5/p3g-after
NOTE /package/$ package/overview 1440x900 (before): measured at 1876 px before its picture and pictured whole at 1897 px; the page moved while the picture settled
NOTE /package/$ package/overview 1440x900 (after): measured at 1876 px before its picture and pictured whole at 1897 px; the page moved while the picture settled
NOTE /package/$ package/overview 1024x768 (after): measured at 2142 px before its picture and pictured whole at 2163 px; the page moved while the picture settled
NOTE /package/$ package/overview 390x844 (after): measured at 2289 px before its picture and pictured whole at 2310 px; the page moved while the picture settled
PART /package/$ package/parts 1440x900: page 315826 px tall, pictured to its first 16384 px; 745 elements, all compared
PART /package/$ package/parts 1024x768: page 315798 px tall, pictured to its first 16384 px; 677 elements, all compared
PART /package/$ package/parts 390x844: page 1258551 px tall, pictured to its first 16384 px; 456 elements, all compared
compared: 174 cases, 9885 elements; 0 cases whose element identities differ, 0 cases with no element; 0 elements differing in box or computed property; 0 pictures differing; 171 cases pictured whole, 3 in part (named above, each taller than 16384 px), 0 against the height rule; 0 pictures that never settled
exit 0
```

174 cases, 9,885 elements, 0 differing, 171 pictured whole and 3 in part:
the numbers of section 10, with the three now named. 745 + 677 + 456 is the
1,878 of section 10.

**What the guard found on its first run.** Its first form also required a
whole picture to be exactly as tall as the height measured, and it refused
`package/overview` at 1440: measured at 1,876 px, pictured at 1,897. The
capture measures the height, then retakes the picture until two in a row
agree, and that page grows by 21 px in between (in four of its six captures
here the measurement came first). The pictures and all elements are the same
on both sides. So the measured height is what the capture decided by, and it
is not always the height pictured. The guard was changed to say that: a
whole picture is held to the limit by its own height, a picture in part by
what was measured after it settled, and a page that moved is printed as a
`NOTE`, which fails nothing. The capture was not changed.

**Proof, on a doctored copy.** Both captures copied, and in each copy
`docs@1440.json` (a whole page, 2,289 px) marked `"first 16384 px"`:

```
$ sh /tmp/opus5/tools/l6_guard.sh <worktree> /tmp/opus5/p3g-before /tmp/opus5/p3g-after
before: /docs docs 1440x900 was "whole page" at 2289 px; marked "first 16384 px"
after: /docs docs 1440x900 was "whole page" at 2289 px; marked "first 16384 px"
FAIL picture against the height rule (before): /docs docs 1440x900: pictured in part though its page is 2289 px, not over 16384
FAIL picture against the height rule (after): /docs docs 1440x900: pictured in part though its page is 2289 px, not over 16384
PART /package/$ package/parts 1440x900: page 315826 px tall, pictured to its first 16384 px; 745 elements, all compared
PART /package/$ package/parts 1024x768: page 315798 px tall, pictured to its first 16384 px; 677 elements, all compared
PART /package/$ package/parts 390x844: page 1258551 px tall, pictured to its first 16384 px; 456 elements, all compared
compared: 174 cases, 9885 elements; 0 cases whose element identities differ, 0 cases with no element; 0 elements differing in box or computed property; 0 pictures differing; 170 cases pictured whole, 3 in part (named above, each taller than 16384 px), 1 against the height rule; 0 pictures that never settled
exit 1
```

(The four `NOTE` lines are the same as above and are left out.) The other
two refusals of a picture in part, on a second doctored copy — the same case
with its height also changed to 20,000, and `package/parts` at 1440 left
with only the 654 of its 745 elements that end above the cut:

```
FAIL picture against the height rule (before): /docs docs 1440x900: pictured to 2289 px, not 16384
FAIL picture against the height rule (before): /package/$ package/parts 1440x900: pictured in part though its lowest element ends at 2164 px, not below 16384
compared: 174 cases, 9794 elements; … 170 cases pictured whole, 2 in part (named above, each taller than 16384 px), 2 against the height rule; 0 pictures that never settled
exit 1
```

(Each line was printed for the after side too.) The captures of section 10
carry no height, and the comparison now refuses them: 348 lines of
`no page height was recorded`, exit 1.

Not re-run for this: the registry prototype harness, the unit suite, the
site harness. No box was ticked.

## 15. L6 (0): the built client is the same bytes; and the edge of the pictures

The design branch moved to `2d0936ff` and is merged (`62d9eb69`; it changed
`DESIGN-CHECKLIST.md` and `design/phase-three.md` only, no conflict).
`git diff 2d0936ff --stat -- design DESIGN.md DESIGN-CHECKLIST.md` prints
nothing. L6 now rests on clause (0), and sections 10 and 14 are what
corroborates it. No capture was redone for this and no property was added to
the twenty.

**(0), run here.** In this worktree, with its one `registry/node_modules`:
`git checkout --detach` to the deletion's parent, `rm -rf registry/dist`,
`npm run build`, the row's listing; the same at the deletion; then back on
the branch. Load 15.80/8.00/7.64 at the start and 13.79/8.44/7.82 at the end
(other work's; nothing here is a timing).

```
$ (cd registry/dist/client && find . -type f | sort | xargs shasum -a 256)      on each side, then shasum -a 256 of the list
parent: c7914cf6, 12 files, list sha256 9106f1ceec7b0acffc2844fa0a47d1aa069c66ca1745ce4cae4305a74741424d
commit: a013471d, 12 files, list sha256 9106f1ceec7b0acffc2844fa0a47d1aa069c66ca1745ce4cae4305a74741424d
(0): ONE LIST
```

| Side | Sheets present | Files | sha256 of the list |
| --- | --- | --- | --- |
| Parent, `c7914cf6` | `styles.css`, `lands.css` | 12 | `9106f1ce…1424d` |
| Deletion, `a013471d` | neither | 12 | `9106f1ce…1424d` |

`diff` of the two lists prints nothing. The branch's head builds the same
list (`9106f1ce…1424d`, from an empty `dist`): nothing under `registry/src`
or the build's configuration changed after `a013471d`.

**Control (i): the rule changes four built files.** At `a013471d`, with
`main footer { filter: invert(1) !important; }` appended to
`registry/src/ui/registry.css` (one line added, nothing else changed), built
from an empty `dist`: 12 files, list sha256
`830d8fe94b1bab47433b68ced9e0679d17ac1f22b33f327d9552e0931163f736`.
Eight files are the same. Four are not:

| At the deletion | With the rule |
| --- | --- |
| `assets/index-Bnvksqhf.css` (the stylesheet) | `assets/index-WqlK5_pZ.css` |
| `assets/index-nt3Fe2Os.js` | `assets/index-CFyhuNBg.js` |
| `assets/viewer3d-BKVZwblS.js` | `assets/viewer3d-B_ApYgcu.js` |
| `index.html` (`6b957759…`) | `index.html` (`90f58a5b…`) |

`registry.css` was put back with `git checkout`.

**Controls (ii) and (iii): the same rule, rendered.** The head with the rule
appended, built (the same list, `830d8fe9…`), served; the served sheet holds
`main footer{filter:invert(1)!important}` once. `/docs` and `package/parts`
were captured at the three widths:
`sweep (partial, not the gate): 6 of 6 cases run ok` — the sweep itself sees
nothing in the rule (a partial sweep exits 1 whatever it finds). Load
11.8/8.4/7.8 → 10.9/8.4/7.8. Each case's six files were then laid over a
copy of section 14's after capture and compared with that capture.

(ii) On a page pictured whole, the picture goes red. `/docs` is 2,289, 2,485
and 2,849 px tall and its footer is at y = 2,184, 2,380 and 2,716:

```
DIFF screenshot /docs docs 1440x900
DIFF screenshot /docs docs 1024x768
DIFF screenshot /docs docs 390x844
compared: 174 cases, 9885 elements; 0 cases whose element identities differ, 0 cases with no element; 0 elements differing in box or computed property; 3 pictures differing; 171 cases pictured whole, 3 in part (named above, each taller than 16384 px), 0 against the height rule; 0 pictures that never settled
exit 1
```

Only (3) saw it: 0 elements differ, because `filter` is not one of the
twenty properties.

(iii) **On `package/parts` the rendered comparison prints no difference.**
This is a negative, recorded as it is:

```
compared: 174 cases, 9885 elements; 0 cases whose element identities differ, 0 cases with no element; 0 elements differing in box or computed property; 0 pictures differing; 171 cases pictured whole, 3 in part (named above, each taller than 16384 px), 0 against the height rule; 0 pictures that never settled
exit 0
```

The footer there is `main/footer:3` at y = 315,721 (1440), 315,693 (1024)
and 1,258,418 (390), below the 16,384 px cut at every width. All six files
of the capture made with the rule — three pictures, three element records —
are byte for byte the files of the capture made without it (`cmp`). A footer
drawn inverted is invisible to (1), (2) and (3) on that page.

**That is the edge of the rendered evidence.** Below 16,384 px on the three
`package/parts` cases, sections 10 and 14 show element identity, box and the
twenty properties, and nothing about paint outside them. What says a reader
sees nothing different there is (0): the same 12 files. The same rule that
(1) to (3) cannot see on that page changes four of them.

The tree and the build were put back: `git status --short` prints nothing,
and the client rebuilt from an empty `dist` lists as `9106f1ce…1424d`. Not
re-run: the 174-case captures, the sweep, the harnesses, the unit suite. No
box was ticked.

## 16. After the final gate: two faults the sweep could not see, and X2's load

The final gate passed the branch at `a88ea5d2` with no must-fix and two
should-fix faults, both in places no R row measures. `0f1fb986` fixes both
and adds the assertion that would have caught each.

| | Fault | Fix (`registry.css`) | Assertion |
| --- | --- | --- | --- |
| G1 | "Sign out" on the Account facts line carried `margin-left: 0.75rem` beside the line's 0.75rem gap: 24 px after the chip, and 12 px inside the `h1`'s edge where it wrapped | the rule `.page__facts .btn` is removed | every item of a facts line either starts a line on the `h1`'s left edge or follows the item before it by the gap, once |
| G2 | the Action heading stood at the left of a column whose buttons are at the right | `.claims thead th:last-child, .requests thead th:last-child { text-align: right }` | where the column's heading is shown as a cell, each `td.act`'s content ends where the heading's text ends |

G1 and G2 are not rows of the checklist and are named so in the tool. Both
run in every case at 1440, 1024 and 390, to 0.5 px.

**Red first**, on the unfixed build (`index-Bnvksqhf.css`): the five states
`account/contrib`, `account/brand`, `account/official`, `admin/selected` and
`admin-requests/list` (and `admin/selected-empty`, which has no table), 14 of
18 cases failing, each by name. At the widths the gate measured:

```
/account account/contrib 390x844    (G1) an item that starts a facts line stands on the h1's left edge {"item":"Sign out","left":32,"wanted":20}
/account account/contrib 1024x768   (G1) an item of the facts line follows the one before it by the gap, once {"item":"Sign out","left":303.23,"wanted":291.23}
/admin admin/selected 1440x900      (G2) an action cell ends where its column's heading ends {"table":"tbl tbl--data claims","heading":"Action","row":0,"heading_ends":1065.7,"cell_ends":1320}
/admin admin/selected 1024x768      (G2) an action cell ends where its column's heading ends {"table":"tbl tbl--data claims","heading":"Action","row":0,"heading_ends":816.59,"cell_ends":978.95}
```

**Then green**, on the fixed build (`index-DpVAG5i2.css`; 12 files, list
sha256 `97291081…4c9c0`). The machine was busy with other work (a test binary
of another project, other browsers); load as read.

| Run | Closing line | Load, start → end |
| --- | --- | --- |
| Sweep | `sweep: 174 of 174 cases ok; 0 failed; case list is the 174 lines of phase3-cases.txt, each once` (exit 0) | 14.7/8.8/9.5 → 8.4/13.9/12.5 |
| Sweep controls | `sweep controls: 21 as wanted, 0 wrong` (exit 0) | 6.2/10.9/11.5 → 4.77/8.72/10.53 |

```
COUNT G1 facts lines: 21
COUNT G1 items on them: 63
COUNT G1 items that start a line, on the h1's left edge: 21
COUNT G1 items that follow another, one gap after it: 42
COUNT G2 tables with a column of row actions: 27
COUNT G2 of them, with its heading shown as a cell: 23
COUNT G2 action cells under those headings: 52
COUNT G2 action cells ending where their heading ends: 52
```

The 22 `COUNT R` lines of that run are section 11's, line for line (`diff`
prints nothing): R4's, R5's and R6's counts did not move. The eight `G` lines
are new. Four of the 27 tables have no heading cell and nothing is asserted
of them: the requests table at 390 (`list`, `unchanged`, `update-failed`,
`updated`), where a row is a block and its action is at the left.

**What the fix changed at 390.** With the margin, "Sign out" wrapped in
`account/contrib` and `account/official` by 0.08 px (370.08 in 370). Without
it the three items fit on one line, so no case now has an item other than
the first starting a line: 21 lines, 21 starts. A control makes one, so that
branch of G1 stays exercised.

**Controls**, three added to the 18, each on the fixed build with the fault
put back on the page:

```
as wanted  G1 a button on the facts line given a margin beside the gap fails, by its left edge
    account/contrib 1440x900 FAIL: (G1) an item of the facts line follows the one before it by the gap, once {"item":"Sign out","left":378.19,"wanted":366.19}
as wanted  G1 the same margin on a facts line made to wrap fails, by the h1's left edge
    account/contrib 1440x900 FAIL: (G1) an item that starts a facts line stands on the h1's left edge {"item":"Sign out","left":132,"wanted":120}
as wanted  G2 an Action heading left where its cells are right fails, once for each row
    admin/selected 1440x900 FAIL: (G2) an action cell ends where its column's heading ends {"table":"tbl tbl--data claims","heading":"Action","row":0,"heading_ends":1065.7,"cell_ends":1320}; …
```

The first run of the controls, before the wrapped one was written, printed
`sweep controls: 20 as wanted, 0 wrong`. The sweep above ran before it too;
that edit adds an entry to the controls' list and changes nothing the sweep
runs. Static, on the changed sheet: `Ran 10 tests … OK`,
`end state: 6 of 6 as required`, and L7's diff of the frozen sheets is empty.

**L6 is not disturbed.** L6 compares the deletion (`a013471d`) with its
parent, and these commits come after it; no capture was redone. The head's
client is now a different list from section 15's `9106f1ce…`, as it must be:
a rule was removed and one added.

**X2 is only provable at resting load.** The final gate's own runs, not
re-run here: Vitest has no configuration in this package, so every test has
the 5,000 ms default; at load 14 the whole of `search.test.ts` took
6,963 ms, and at 4.9 the X2 test still timed out at 5,122 ms. Under other
work's load, conditions (c) "alone it passes" and (d) "nothing else fails"
both stop holding. Every failure observed is a timeout and never an
assertion. The record stays **371 of 372**.

**Not this branch's, and left as they are** — raised by the gate, for the
owner to decide: the roughly 8.4 s before `/api/config`'s alert appears (the
base's own three retries); the route-error panel printing the raw exception
(§5.7 asks for it verbatim); the pull quote as a 1.25 rem indent with no
rule or glyph (§7 exactly).

No capture was made, nothing was re-cut and no box was ticked.
