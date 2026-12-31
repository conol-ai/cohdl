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

All 86 served files (58 pages, the feed, the sitemap, 26 static files) are the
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

## `words` fails at the base too, and why it is left failing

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

## Known, and not changed here

- Five links in two posts open the registry's JSON prefix, `/packages/`,
  instead of the reader's `/package/`: `@st/stm32`, `@espressif/esp32`,
  `@sifli/sf32` in 0.6.0; `can`, `motor-driver` in 0.7.0. `test_static.py`
  names exactly these five and fails on a sixth. They are corrected in one
  commit after the checkpoint is reviewed.
- `og.png` is the blue circuit artwork of `8567143e`, which predates this
  design; no source for it is in the tree. A new social card is separate work.
