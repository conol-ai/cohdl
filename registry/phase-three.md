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
