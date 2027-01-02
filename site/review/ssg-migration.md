# The site moves to a build: ledger

Spec: section 3 of the integration job's delivery plan. Branch
`new-design/site`, base `fee142b1`. The reference for the bytes is
`site/public` at `a8bae7cb` with the two Discord invites `fee142b1` replaced.
Nothing here is pushed, merged or deployed.

## The migration

| Commit | What |
| --- | --- |
| `c8579673` | The pages, feed and sitemap are built by Eleventy 3.2.0 from `site/content`; the generator writes fragments; Wrangler runs the build |
| `5ae7ef5b` | Static contracts, previews, browser harness and the phase 3 and 4 oracles read `site/dist`; `test_collections.py` |
| `3bb7b2b2` | CI |
| `8ffecdd6` | README. The migration checkpoint: the commit the byte comparison and the gates below were run on |

At that checkpoint, before the 0.12.0 post, all 86 served files (58 pages, the feed, the sitemap, 26 static files) are the
reference's bytes: from `npm run build`, from the build Wrangler runs itself on
a tree with no `dist`, and from `git archive` of `site` alone, installed fresh
and with no git history.

## Gates on `8ffecdd6`

| Gate | Result |
| --- | --- |
| `npm ci`, typecheck | pass |
| `gen_design_docs.py --pinned … --check` | 34 fragments, 6 from a pinned older source, 0 faults |
| the same with a page tampered with, missing, added, and in a shallow clone | exit 1 each time, naming the path (or the revision it cannot read) |
| `wrangler deploy --dry-run`, no `dist` | pass; it runs the build, so no `predeploy` step was needed |
| two further builds against it | identical |
| `test_static.py` | 29 of 29 (the 18 there were, 11 new) |
| `test_collections.py` | 4 of 4 |
| JSON, routes, sitemap, Atom | pass: 58 pages, 57 addresses, 10 entries |
| Worker, `css/`, `fonts/`, `js/`, `img/`, `og.png` against `a8bae7cb` | no difference |
| `check_site_bytes parity`, and on the archived snapshot | 86 files match, twice |
| `npm run dev` | a change to each of `content/`, `_includes/`, `_data/`, `public/` and `eleventy.config.mjs` is served after one rebuild; idle, it does not build again |
| `phase3_oracles.py` cases, words, skeleton, markup | 58 states and 174 cases; 79 slots, 0 changed; 10 posts, 0 faults; 0 old markup |
| `phase4_oracles.py` inventory, cases, skeleton, markup, scripts | 43 pages; 141 cases; 46 pages, 0 faults; 0 old markup; 2 served, 2 used |
| `phase4_oracles.py anchors` | 2,470 links, 668 to a heading, 0 that do not land |
| `phase4_oracles.py gen` | 34 pages: 28 from the checkout, 6 from an older source, 0 not reproduced |
| `old-sheet --end`, `order --head a8bae7cb --end` | 58 of 58 on the three sheets; 0 later commits to the served tree |
| **`phase4_oracles.py words`** | **fails: 356 slots, 1 changed** (below) |
| `phase3_controls.py base`, `phase4_controls.py base` | 29 as wanted, 0 wrong; 95 as wanted, 0 wrong |
| **`phase4_controls.py end`** | **9 of 10**: the row not met is that same `words` |
| Local Worker over HTTPS, 24 addresses, against the one at `fee142b1` | statuses, redirects, headers and bodies the same; only `ETag` and `CF-Cache-Status` differ |
| `verify.mjs`, four shards and `--merge 4` | 4,575 of 4,575 assertions, 410 blocks, 348 cases, 0 failures (one shard run again: below) |
| `verify.mjs --sweep`, one viewport a run | 141 of 141 cases; 13 of 13 served addresses in each run |
| `sweep-controls.mjs`, `phase4_controls.py browser` | 25 as wanted, 0 wrong; 16 as wanted, 0 wrong |

**One case failed once.** In the first run of shard 1, at a load average of
50 to 70, `rfc-001-units-as-types` at 1440 threw "Expected body/main missing"
before its assertions ran; the merge failed at 4,564 of 4,575. The page holds
one `body` and one `main`. Two full runs of that shard then passed 1,080 of
1,080, and the verdict above merges the second with the first run's other
three. The cause was not found; 16 further loads of the page did not show it.

Not run: the pictures `verify.mjs` takes (`REVIEW_SCREENSHOTS=0`; they timed
out at that load), and a whole browser run on the base, which was stopped at
about a minute a case. The base's 86 files are these 86 files, byte for byte.
The sweep's 141 pictures were taken.

## `words` failed at the base too (settled after review: next to last section)

`phase4_oracles.py words` reads 356 slots and finds one changed:
`use-cases/index.html links`. It is the Discord invite: `fee142b1` changed the
link after phase four pinned it. The same line fails on `site/public` at
`fee142b1`, and with the old invite put back into a copy of the built page the
command reports `356 pinned, 0 changed`. The pin is phase four's record and is
not rewritten here, so the command exits 1, and `phase4_controls.py end` counts
that row as not yet, until its owner decides.

## Checks that are about history

- `order` proves how phase four took the old sheets away. It is read at phase
  four's last commit, `a8bae7cb` (`--head`), in `phase4_controls.py end` too;
  it says nothing of later commits.
- `inventory` and both `cases` read pinned lists and old commits, not `dist`.
- `gen` still runs an old generator on its own terms (it writes whole pages);
  for this one it builds the site from freshly written fragments in a scratch
  copy, and also holds the committed fragments to them.

## Decisions

- **Dates are quoted strings.** YAML would read a bare date as one, and an
  unquoted time without a zone as local. A post whose date is not
  `YYYY-MM-DDTHH:MM:SSZ` stops the build.
- **Four releases share an instant.** `tieOrder` in the four files says which
  comes first. Two posts tied without it stop the build.
- **Some front matter is about source layout only** (`headStyle`,
  `ledeIndent`, `endGap`). The hand-written pages differed in line breaks; the
  fields keep the bytes. A new page needs none of them.
- **Analytics is answered by the browser harness.** The pages keep the real
  tags. Requests to the two Google origins get an empty success; one to any
  other origin fails the page.
- **`verify.mjs` can run in shards.** The parts are added up by `--merge`,
  which wants every block once and the whole declared total.

## Corrected after the checkpoint

Five links in two posts opened the registry's JSON prefix, `/packages/`; they
now open the reader's `/package/`: `@st/stm32`, `@espressif/esp32`,
`@sifli/sf32` in 0.6.0; `can`, `motor-driver` in 0.7.0. Nothing else that is
served changed, and `test_static.py` now allows no such link.

## After the first review

| Commit | What |
| --- | --- |
| `1c536c7a` | The five package links. Both reviewers had confirmed parity on `8ffecdd6`. `check_site_bytes final`: 86 files match |
| `c5dbee26` | Merge of `origin/main` at `4f39acf8` |
| `aaeb9d72` | Browser harness: an added post is checked as a post |
| `dcf55e3b` | Oracles: the one invite and the one post since the pins |
| `1d8626d3` | `site/tools/check_bytes.py` |
| `e430cc98` | `--check` names a stray page beside the specification |
| `ca937421` | `PRODUCT.md`, `DESIGN.md`, `site/README.md` |
| `06787801` | Sweep: a request the harness lost is named |

**The 0.12.0 post.** Pull request 211 published it as a page of the old design
while the pages were moving, and edited the blog index, the feed and the
sitemap by hand. Here it is one file in `site/content/blog`. The feed and the
sitemap the build makes are that commit's files, byte for byte; the index has
one row more and says eleven. The post's title, lede, text, code, links,
headings, lists and head are compared with the page published, by
`phase3_oracles.py words`. Two things differ from it in markup and none in words:
`<em>` around one word is `<strong>`, as in the posts converted before it, and its code samples are the design's figures. The site is now 87
files: 59 pages, 58 addresses, 11 entries.

**`words` and the pins.** No pin was changed. The oracles now require two named
changes, the invite `fee142b1` put in `use-cases/index.html` and the 0.12.0
post, and refuse everything else as before. The invite must be there once and
the old one not at all; it is then put back, so the pinned digest still judges
its place and every other link. `--historical` reads the pins alone and fails
by naming those two and nothing more. `phase4_since_controls.py` shows this 21
ways; the 29 and 95 controls of phases 3 and 4 are unchanged and run with
`--historical`, since their fixtures are the old pages.

**The harness.** With a post more it declared 4,652 assertions and registered
4,648: the four article checks chose posts by the harness's own names for them.
They choose by address now, and `test_collections.py` compares the two totals
on a tree with a post more. A shard records a digest of the tree it judged. The
failure above did not come back; if it does, the page's status, source and
picture are kept.

Gates on `ca937421`:

| Gate | Result |
| --- | --- |
| Install, typecheck, record check, cold and prebuilt dry runs, repeat builds, frozen files, data check | pass |
| `test_static.py`, `test_collections.py` | 29 of 29, 5 of 5 |
| `check_bytes.py`, here and on `git archive` installed fresh | 87 files, 86 byte for byte and the new post; 0 faults |
| Phase 3 and 4 oracles | all exit 0; 11 posts, 59 pages, 2,482 links, 669 to a heading |
| `phase4_controls.py end` | 10 of 10 |
| Controls: `phase3 base`, `phase4 base`, `phase4_since` | 29, 95 and 21 as wanted, 0 wrong |
| `verify.mjs`, four shards and `--merge 4` | 4,652 of 4,652 assertions, 417 blocks, 354 cases, 0 failures, first run |
| `phase4_controls.py browser` | 16 as wanted, 0 wrong |
| `verify.mjs --sweep`, on `06787801` | 141 of 141 cases; the 47 at 390 took a second run (below) |
| `sweep-controls.mjs`, on `06787801` | 25 as wanted, 0 wrong |

`06787801` changes one printed line of the sweep, and the built tree is the
same, so the gates above it were not run again.

**Two sweep cases failed once each.** On `ca937421`, `docs/errors` at 1024
was judged with a link's weight 400 and its sidebar out of reach. Its picture
shows the page without `site.css`. Dropping the connection for that one file
on purpose gives the same three faults, word for word: the harness had lost a
request, not the page a rule. What broke the connection is not known; holding
a client past the preview's idle limit did not do it in 8 tries. The sweep had
recorded the loss and not said so, and now prints it. The full 1024 list then
passed. On `06787801`, with three sweeps at once, a click on `rfc-009-fmt` at
390 timed out after 30 seconds, with nothing lost. The cause was not found;
the full 390 list, run alone at a load average under 10, passed.

The sweep's list is phase 4's 47 addresses and holds no post; the new post is
covered by `verify.mjs`.

## The Discord invite is back in the footer

The design before this one ended every footer with "Join on Discord". Its
new footer did not, and the owner asked for the link back on 1 January 2027.
`b751f1c7` adds it to `site/_includes/partials/footer.njk`, last in the
footer's nav, with `main`'s words, address and label. So all 59 pages have it.

- `main` ends the link with a hidden `↗`. That is left out: the design bans
  arrows, hidden ones too (ban 13), and none of the site's fonts has the glyph.
- `main`'s home page also has the link in its masthead and its mobile menu.
  Those were not asked for and are not here.
- At 1440 and 1024 the footer is as tall as before. At 390 the link takes a
  second row, 28 px. Nothing overflows down to 320. No stylesheet changed.

This differs from the pins on purpose, and is written beside them:

- `check_bytes.py footer`, now the default, puts exactly this link into each
  of the 58 reference pages and compares every byte. `parity`, `final` and
  `release` still describe the earlier trees, so `release` fails on this one,
  by the 58 pages.
- `SINCE_FOOT` in `phase3_oracles.py`: phase 4's `skeleton` wants the docs
  index's footer links as pinned and then this one, last and once.
  `skeleton --historical` holds the footer to the pin alone, and fails by the
  footer of all 46 pages it reads and by nothing else.
- `phase4_since_controls.py` has nine more controls for it, 30 in all. As first
  written, the one for `--historical` passed if any footer failed. After review
  it names the 46 pages, and every control wants each of its lines once.
- `test_static.py` looks for the link on all 59 pages, once in the footer and
  never in the masthead. That covers the posts and the home page, which
  `skeleton` does not read.

Phase 4's design text says the footer has the docs index's links. It
describes that phase and was not edited.

Gates on `b751f1c7`. The oracles, controls and static checks ran on the same
files just before they were committed; the browser checks ran after:

| Gate | Result |
| --- | --- |
| Typecheck, record check, data check, frozen files | pass |
| `test_static.py`, `test_collections.py` | 30 of 30, 5 of 5 |
| `check_bytes.py` | 87 files, 86 byte for byte and the new post; 0 faults |
| Phase 3 and 4 oracles | all exit 0; 11 posts, 59 pages, 2,482 links, 669 to a heading |
| Controls: `phase3 base`, `phase4 base`, `phase4 end`, `phase4_since` | 29, 95, 10 and 30 as wanted, 0 wrong |
| `verify.mjs`, four shards and `--merge 4` | 4,652 of 4,652 assertions, 417 blocks, 354 cases, 0 failures (below) |
| `verify.mjs --sweep`, one width at a time | 141 of 141 cases, first run |
| `sweep-controls.mjs`, `phase4_controls.py browser` | 25 and 16 as wanted, 0 wrong |
| A clean checkout, built by Wrangler's dry run | the same 87 files |
| Local Worker over HTTPS | 20 addresses as before, bodies match |

The first run of the shards was cut off when the session driving it ended and
its browser was closed. It was set aside, and all four were run again.
The Worker, its headers and its routes did not change.

## A post starts under its title

On 1 January 2027 the owner asked why a post's text stood so far to the right,
and had it moved. `2b334e2f` does it. The design's side is
`design/phase-three.md`, sections 7 and 11.

| At 1440 | Before | After |
| --- | --- | --- |
| Article starts at | 426 px, column 4 | 120 px, column 1, with its title |
| Text | 512 px | 512 px |
| A code figure, at most | 512 px | 894 px, nine columns |
| Blocks that scroll, of 32 | 16, by up to 443 px | 1, by 61 px |
| The same at 1024, at 390 | 17, 22 | 10, 22 |

- **What was cut off.** The blocks could be scrolled, but where the system
  hides scrollbars a cut line looked like a whole one: `… -o board.net` in the
  0.12.0 post went on for another 160 px. A block that still does not fit now
  shows its scrollbar. In a browser without `::-webkit-scrollbar` it keeps the
  browser's own.
- **Only `.page--post` moved:** the 11 posts and the case study. The other 47
  pages have all 15,178 boxes where they were, at each of the three widths.
  The docs pages have long code lines too, and keep the scrollbar they had.
- **What the checks say now.** `check_bytes.py posts`, the default, writes out
  the four places of `site.css` that changed; `footer` still describes the
  tree before, and fails on this one by that file alone. Row A5 wants column 1
  where it wanted column 4. `DECLARED_TOTAL` is 4,666 where it was 4,652: one
  check more on each of 11 posts and three controls. The sweep has three more
  controls. No pin, case list or prototype changed: the frozen post prototype
  still shows column 4, and is compared for its title and frame, not for this.

Gates on `2b334e2f`:

| Gate | Result |
| --- | --- |
| Typecheck, record check, data check, files that may not change | pass |
| `test_static.py`, `test_collections.py` | 31 of 31, 5 of 5 |
| `check_bytes.py`, here and on a clean checkout built by Wrangler's dry run | 87 files, 86 byte for byte and the 0.12.0 post; 0 faults |
| Phase 3 and 4 oracles | all exit 0; 11 posts, 59 pages, 2,482 links, 669 to a heading |
| Controls: `phase3 base`, `phase4 base`, `phase4 end`, `phase4_since` | 29, 95, 10 and 30 as wanted, 0 wrong |
| `verify.mjs`, four shards and `--merge 4` | 4,666 of 4,666 assertions, 417 blocks, 354 cases, 0 failures |
| `verify.mjs --sweep`, in 16 pieces, two at a time | 141 of 141 cases |
| `sweep-controls.mjs`, `phase4_controls.py browser` | 28 and 16 as wanted, 0 wrong |
| Local Worker over HTTPS | 20 addresses as before, bodies match |

### After the reviews

Both reviewers passed the change and named the same two small faults. `cc5469f3`
closes them, 2 January 2027:

- **Docs pages cut code without saying so, as posts had.** Their blocks now have
  the posts' scrollbar. Measured with scrollbars drawn, against `main`, on the
  42 docs pages: no box has another left edge or width at 1440, 1024 or 390, and
  every block that scrolls (14, 55 and 127 of them) has a 7 px bar where none
  had. Such a block is 7 px taller, as on a post; with scrollbars hidden, as in
  the pinned harness, nothing moves.
- **A scrollbar nobody can see passed the check.** It read the bar's height and
  not its thumb. It now wants the thumb in `--scrollbar`'s colour, and the sweep
  asks it of every docs page and post. One more control each: `DECLARED_TOTAL`
  is 4,667, and the sweep has 29 controls.

Every gate in the table above was run again on `cc5469f3` and passes, with these
counts changed: 4,667 of 4,667 assertions, 29 sweep controls.

## Code samples have colour

On 2 January 2027 the owner reported that posts had no syntax colour after the
redesign. `0632dfcd` adds it. The redesign had not taken any away: the old
site had colour on CoHDL only, as spans written by hand in 38 samples and the
home listing, and all 38 came across with the same roles. Shell, output, TOML,
JSON and the records' code were plain on both, and the 0.12.0 post has nothing
else.

| The 181 samples | Before | After |
| --- | --- | --- |
| Marked by hand | 39 | 39, the same bytes |
| Coloured by the build | 0 | 133 |
| Plain | 142 | 9, in the records, declared `text` |

- **How.** `highlight.mjs` adds the spans `system.css` already colours, when the
  site is built. No sheet, script, font or policy changed. A sample declares its
  language, and the build stops at one that does not.
- **What did not move.** The size and place of every `pre`, `figure` and `h2` on
  the 50 pages with code are the same at 1440, 1024 and 390.
- **Contrast** on a sample's ground: 5.88 or more for each role that carries
  meaning. The `$ ` prompt is 3.93, decoration, as `DESIGN.md` 5.8 has it.
- **What the checks say now.** `check_bytes.py syntax`, the default, takes the
  added spans out and wants the bytes of before, and holds the counts (39, 129
  and 9; the 0.12.0 post's four are outside its reference). `posts` still
  describes the tree before. `test_static.py` fails if a post or guide loses its
  colour. Phase 4's `gen` oracle copies `highlight.mjs` with the build's other
  files; no pin, case list or control changed.
- Pictures: `shots/syntax-post-1440.png`, `shots/syntax-post-390.png`.

Gates on `0632dfcd`:

| Gate | Result |
| --- | --- |
| Typecheck, record check, Wrangler's dry run | pass; the dry run built the same 87 files |
| `test-highlight.mjs`, `test_static.py`, `test_collections.py` | 17 of 17, 32 of 32, 5 of 5 |
| `check_bytes.py` | 87 files, 86 byte for byte without the added spans, and the 0.12.0 post; 0 faults |
| Phase 3 and 4 oracles | all exit 0 |
| Controls: `phase3 base`, `phase4 base`, `phase4 end`, `phase4_since` | 29, 95, 10 and 30 as wanted, 0 wrong |
| `verify.mjs`, four shards and `--merge 4` | 4,667 of 4,667 assertions, 417 blocks, 354 cases, 0 failures (shards 3 and 4 on their second run, below) |
| `verify.mjs --sweep`, in 12 pieces, two at a time | 141 of 141 cases |
| `sweep-controls.mjs`, `phase4_controls.py browser` | 29 and 16 as wanted, 0 wrong |

Shards 3 and 4 were run twice. The first time, with other work holding the load
average near 100, three page loads (two posts, one record) threw "Expected
body/main missing", the unexplained race `verify.mjs` notes beside that check.
The server had answered 200 and each page kept as evidence has its `body` and
`main`. At a load under 20 both shards passed whole, with nothing changed.

## Known, and not changed here

- `og.png` is the blue circuit artwork of `8567143e`, which predates this
  design; no source for it is in the tree. A new social card is separate work.
