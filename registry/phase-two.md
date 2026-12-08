# Registry Phase 2 — implementation ledger

Branch: `implement/registry-phase-two`, from Phase 1 `ee9a0956`.
PR base: `implement/site-phase-one`. Implementation is present; the final browser run completed with the named open defects below. No merge or deployment.
Frozen reference: fourteen registry prototypes at `f4430728`.

## Initial route recon (before the owner unblock)

All locations below are in `registry/src/worker/` at `ee9a0956`.

| Route | Handler location | Contract relevant to Phase 2 |
| --- | --- | --- |
| GET /api/search?q=&tier=&sort= | index.ts:551 | Package-only listing/search; total and truncated; optional closed tier; name or updated order. SQL at index.ts:580 has LIMIT 50, no limit/offset parsing. |
| GET /api/recent | index.ts:592 | Latest version per package, LIMIT 10 at index.ts:603; no complete listing. |
| GET /api/packages/{encoded-name} | index.ts:608 | One package with versions and manifest metadata. |
| GET /api/packages | index.ts:809 | No handler: API fallback returns 404. A dedicated listing handler would live beside index.ts:608, before this fallback. |
| GET /search | index.ts:190; search.ts:380 | Public package/part search; per-family has_more, no totals. Query requires 3+ characters (search.ts:188); bounded limit/offset at search.ts:202. Cannot enumerate with an empty query. |
| GET /api/apidocs?pkg=&version= | index.ts:784 | Compiler sidecar; required source for real parts and footprint geometry. |
| GET /api/models?pkg=&version= | index.ts:690 | Body states from sidecar or tar fallback. |
| GET /api/model-file | index.ts:726 | Published STEP bytes. |
| GET or PUT /api/model-mesh | index.ts:767 | On-demand viewer mesh cache. |
| GET /api/doc?pkg=&version=&path= | index.ts:645 | Package document bytes. |
| /packages/{name}/{version}[.tar] | index.ts:185; index.ts:242 | CLI package metadata/archive contract. |
| Other non-API paths | index.ts:225 | SPA assets binding. |

## Pre-change production evidence — 8 December 2026

- Unfiltered /api/search?q=&sort=name: HTTP 200, 50 rows, total 69, truncated true.
- official: 34 rows / total 34 / truncated false.
- brand: 10 rows / total 10 / truncated false.
- contrib: 25 rows / total 25 / truncated false.
- Tier union: 69 unique names; 34 + 10 + 25 = 69.
- Adding limit=200&offset=50 returns the identical unfiltered JSON: pagination parameters are ignored.
- /api/recent: 10 rows.
- /api/packages: HTTP 404, {"error":"not found"}.
- Newest-publication dates across the tier union: 2026-07-31: 1;
  2026-08-11: 7; 2026-11-06: 1; 2026-11-09: 2; 2026-12-05: 58.

**69 is the catalogue total. 58 is the 5 December publication cohort**, which
is this week relative to both the frozen prototype date and this recon date.
The frozen home already distinguishes these numbers; frozen search-loading.html:47
says Searching 69 packages. Using 58 as a catalogue total would be wrong.
Raw responses were saved outside the repository in /tmp/cohdl-registry-recon.json.
Python urllib received 403; curl succeeded, so the evidence uses curl responses.

## Initial blocker, resolved by owner ruling

At recon the listing was capped at 50 with no usable pagination. Work stopped
there, and the owner then authorized the additive route change and the registry
implementation. The original recon checks ran 8/8 with no failures.

## Owner unblock and additive route contract

The owner authorized optional pagination and the remaining implementation.
`GET /api/search` now accepts `limit` (default 50, range 1–50) and `offset`
(default 0, non-negative safe integer). The hard cap is **50**, retaining the old per-request work ceiling and forcing
today’s 69-package index to paginate. Complete catalogues must walk pages. Legacy limit inputs are converted to a number, truncated and clamped to 1–50; non-finite/non-numeric inputs retain the default 50. This preserves successful old calls such as limit=200, 0, -1, 1e3 and a space-prefixed 10. Invalid/negative/non-integer offsets still receive HTTP 400. Query and tier filtering
precede ORDER BY and LIMIT/OFFSET. Updated ordering retains updated DESC and adds
name ASC as a deterministic tie-breaker; name ordering is unchanged.

At `registry/src/worker/index.ts:552` the route begins; limit/offset are parsed
at lines 571–573 and bound after ORDER BY at line 600; the row query binds
LIMIT/OFFSET after its ordering. Total remains the count of the same filtered
set, independent of offset. `truncated` means more rows exist **after this page**:
`offset < total && results.length < total - offset`. A page past the end is
empty with the same total and truncated false. Defaults preserve old callers.
`registry/test/listing.test.ts` executes the actual handler SQL against SQLite:
15 listing tests pass, covering default/past-end/filter/clamp/invalid-offset cases and an orphan package excluded from both joined populations.

The client index (`src/ui/index-model.ts:6`) always requests the next offset,
including an empty terminal page. It rejects changing totals, duplicate package
identities, contradictory truncated flags, and an early end. Six unit tests
exercise these failure paths. No response is treated as a complete index until
its unique-row count equals the server total.

### Independent land geometry — verified prototype premise mismatch

The package record at `/api/packages/{name}` contains versions and manifest
metadata, **zero footprint records**. The frozen spec assumes geometry is in
that record. `GET /api/lands?pkg=&version=` now projects the existing compiler
sidecar independently of the full API-tab fetch (`src/worker/index.ts:802`,
projection branch at line 817; `src/worker/lands.ts`). Exact footprint/pad records,
foreign geometry, declaration counts and a bounded three-part source preview
are returned; no second stored inventory or sidecar is written.

The projection reuses the existing 16,000,000-byte parse budget. Above it the
route returns 413 before parsing, and the browser projects the existing streamed
full document locally. The ordinary `/api/apidocs` response remains byte-for-byte
unchanged. Six worker tests cover exact geometry, the route, unchanged full
bytes, oversize rejection before parse, malformed envelopes and sidecar-keyed edge cache hits/invalidation (with a KV-read tripwire).

The plate and its drawings can therefore remain present while the API tab is
loading or failed. Models remain a separate request; full API docs load only
when the API view is selected. No prototype geometry is shipped as live data.

### Prototype corrections confirmed by the second review

- **Fabrication at 390: 98 → 140 px per row (+42 px).** Identity/Sourcing already
  require 140 px. D3 forbids a set switch from changing row height; D4 caps every
  offered set at 147 px. All three now use 140 px without smaller type or missing
  fields. Over 8,977 rows, the height difference is 377,034 px of dead space (43% further travel for Fabrication). The designer confirmed this is a design error, not an implementation departure; keep 140 pending its D3 amendment.
- **Current group at 390: static → sticky at 112 px**, directly below the mobile
  bar. The frozen mobile rule made every group static; that loses the current
  landmark on the real long list. Exactly one group is marked current and kept
  readable. The prototype is wrong: D2/D6 as written require this at 390 too. This is compliance, not a departure.

### Real data and protected shared system

- `passive 1.3.4`: **8,977 public parts, 17 groups**, 21 footprints, 21 pad definitions.
- Published sidecar: 5,045,572 bytes; SHA-256
  `2f211a0da27c066a9cbd11630b66a976aa41e3cbff78f8b417f0e52c0c6b7e51`.
- Body still: 49,616 bytes, VP8X + ALPH, within 65,536 bytes. It is the own-render
  asset already verified in Phase 1, not the prototype's still.
- `site/public/css/system.css` is unchanged from Phase 1 (`f0138654…`). Relative to
  the frozen `19172a6a…` sheet, only the accepted token-path comment and `.fit`
  ratio default differ. Tokens, CSP, `lib/`, manifests and lockfiles are untouched.

### First implementation run (historical; superseded by review-two results below)

`1068/1068 assertions ran; 8 failures; 99/99 blocks ran; focus stops checked: 2303`

The owner instructed submission after this second full router run, including known
failures rather than a third router attempt. No assertions or blocks were skipped.

| Open assertion | Measured result | Required |
| --- | --- | --- |
| D1(f) 1440 reload 1000 | restored 700 px | within 35 px of 1000 |
| D1(f) 1024 reload 300 | restored 0 px | within 35 px of 300 |
| D1(f) 1024 reload 700 | restored 0 px | within 35 px of 700 |
| D1(f) 1024 reload 1000 | restored 0 px | within 35 px of 1000 |
| D3 1440 sourcing filter | 326.3 ms | <100 ms |
| D3 1024 identity filter | 135.3 ms | <100 ms |
| D3 1024 fab filter | 527.6 ms | <100 ms |
| D3 390 identity filter | 216.9 ms | <100 ms |

The **100 ms filter gate is unchanged**. Per-keystroke serialization and lowercasing
of all 8,977 immutable part records was removed: a WeakMap caches the searchable
text once; synchronous filtering also resets the virtual window. This did not
bring every measured update under the gate; the four failures remain open.

`/api/search` retains a **50-row ceiling**, with the filtered total in the payload.
The six hidden-panel cases prove the land panel is hidden and its Land control
exists; they are **proofs of absence, not skips**.

| Page/state | Result at 1440, 1024, 390; default and reduced motion |
| --- | --- |
| Index: home, recent | Page matrix passes; complete paginated real catalogue |
| Search: results, empty, loading, failure | Page matrix passes; 69-package loading count |
| Package: rtc, passive, loading, failure | Page matrix passes; non-wrapping plates and body entry |
| Footprint: body, no-body, pending, viewer failure | Page matrix passes; real geometry, draw-once and finished reduced-motion states |

All fourteen states were compared on both sides: **84 comparisons**, with maximum
measured title-box, main x/width and masthead-box deltas **0 px**. This is frame/title
fidelity, not a claim of full-page pixel parity; real content lengths differ.
Both sides were screenshotted. Thirty-three density positions (first, middle,
last across eleven width/set cases) used the real 8,977-row document. DOM row
counts were **46–78**, desktop row height 35 px, mobile 140 px. The combined
D2+D6 budget/identifier/head/current-group assertions and their paired controls
passed, as did the blank-band sweep. D1 and D3 are not fully passing, as above;
D4 mobile density and D5 canonical cols/filter links passed. M3 exercises the
shared stagger lifecycle with default motion and a paired reset control.

Raw local evidence (not checked into the repository):
`/tmp/cohdl-registry-owner-fixed.log`,
`/tmp/cohdl-registry-owner-fixed/measurements.json`, and the paired screenshots
in that directory. These local files are not portable PR attachments.

### Final checks

- Full unit suite: **372 passed, 3 failed / 375**, both in the browser-concurrent run and in the serial rerun (same 5,000 ms timeout; no skips or timeout changes). The serial rerun failures are existing tests in untouched files:
  - `test/search.test.ts:332`: bounds catalog lookups for a page of parts with many distinct PNs to one batch — 18,334 ms.
  - `test/search.test.ts:350`: retains cumulative and per-part projection bounds with suppliers — 14,187 ms.
  - `test/suppliers.test.ts:213`: replaces one supplier's whole catalog at the row cap and leaves others alone — 6,507 ms.
  These remain named test failures, not assumed harmless contention. The earlier concurrent values were 14,540 / 9,376 / 5,324 ms. Serial log: `/tmp/cohdl-registry-unit-serial.log`; concurrent log: `/tmp/cohdl-registry-unit-final.log`.


- Registry static: **8/8 passed**; site static: **15/15 passed**.
- Typecheck and lint passed; production build passed (lazy viewer chunk-size warning).
- `git diff --check` passed. No compiler source changed; compiler tests were not rerun.
- Canonical system.css, tokens.css and the complete Worker production-security
  function are byte-identical to Phase 1. No changes outside registry; no new
  dependencies, manifests, lockfiles, lib changes, CSP changes, merge or deployment.
- The preview used the actual modified listing Worker over a recorded real
  catalogue and unmodified public API documents. No production data was written.
- Registry prototype digest: 42512faf2819c824f389fec24097e1162e097e4d09fb154ee80e775aa7c5f83d
  (sorted filenames, each filename + NUL + its frozen f4430728 HTML bytes).


## Review two — correction ledger

| Item | Change and evidence |
| --- | --- |
| 1 — view scroll owner | API parts views of all package names surrender router restoration; item/land/overview routes remain router-owned. Unit cases include passive, rtc and misc. |
| 2 — synchronous filtering | Input handler now only sets filter. The new filter renders the first matching window; layout/scroll reset happens after the filtered commit, URL writing in an effect. No flushSync/view rebuild/layout read/history write in the handler. 100 ms gate unchanged. |
| 3 — legacy limit compatibility | Numeric limits clamp to 1–50; unknown/non-finite use 50; offset validation unchanged. Worker tests cover 200, 0, -1, 1e3, space-prefixed 10, foo. |
| 4 — reproducibility | tools/preview.mjs verifies checked-in public snapshots and seeds actual listing/lands handlers over in-memory SQLite/R2; no network fallback or writes. README gives clone-to-run commands. --independent needs no backend and passes 3/3 in 2/2 blocks. |
| 5 — joined populations | Count is COUNT(DISTINCT p.name) over the same packages JOIN versions as pages, filters identical. Orphan-package regression passes. |
| 6 — lands cache | Edge cache key includes the selected content-addressed sidecar key. Cache hit does not fetch/parse R2; pointer replacement misses. Zero-KV regression passes. |
| 7 — legacy scope | Legacy sheet is inside @scope (.legacy-page), including custom properties and former root/body rules. Shared shell remains canonical; three shell cases added. |
| 8 — typing | Four individually dispatched keystrokes R, _, 1, 0; waits for each corresponding data-filter commit and measures four latencies, all required below 100 ms. No paste substitutes for typing. |
| 9 — frozen shared sheet | Reverse only the two accepted deltas, then compare the frozen 19172a6a… SHA-256. No git subprocess or base-commit pin; works in shallow clones. |
| 10 — gradient ban | Static ban covers both radial-gradient and linear-gradient. |

Current unit suite: **379/379**, 26/26 files, unchanged 5,000 ms timeout. Static registry **8/8**. Backend-independent browser: `3/3 assertions ran; 0 failures; 2/2 blocks ran; focus stops checked: 0`.

Final full browser result: see review three.

## Review three — reported settled-run results (closure superseded by code review below)

The seed was checked first, because it decides whether anything below can be
re-run by anyone else. From a fresh clone of this branch, following
`registry/README.md` alone — `npm ci`, `npm run build`, `preview.mjs`,
`verify.mjs` — the backend answers `/api/search` byte-identically to
production (sha256 `f58c580b…`, 50 rows, total 69, truncated true), serves the
real `passive 1.3.4` sidecar (5,045,572 bytes, sha256 `2f211a0d…`, 8,977
public parts in 17 groups, 21 footprints, 21 pads), and clamps `limit=200` to
50. The one hole was an unhandled `EADDRINUSE`: on a machine where 15322 is
taken, the first thing a reviewer saw was a listen stack trace rather than the
override the README documents. `dd49a9ab` names the variable instead.

### The four typing cases

They were two different things, and only one of them was the table.

Per filter on the published document (8,977 rows, 5,011,461 characters of
search text), the per-row index — a `Map` lookup and an `includes()` call for
each row — cost 16.6 ms for `r`, 41.4 for `r_`, 70.2 for `r_1`, 60.8 for
`r_10`. One NUL-separated haystack per group walked with `indexOf` costs 5.1,
4.4, 20.4 and 20.2 ms for the same queries, and returns the same rows in the
same order (`db511e9d`). Note that the two- and three-character lengths are
the expensive ones, and they are exactly what typing produces: the review's
claim that this matching was 1.2-3.5 ms came from benchmarking one- and
four-plus-character queries only, and was wrong.

But the gate was never failing because of that alone. The same commit, same
eleven width/set cases, 88 keystrokes of `R_10` measured the way verify.mjs
measures them:

| parts-table | measurement | median | p90 | worst | over 100 ms |
| --- | --- | --- | --- | --- | --- |
| `55cc13a9` | as it was | 21.0 ms | 30 | 48 | 0 of 88 |
| `55cc13a9` | settled first | 20.0 ms | 27 | 37 | 0 of 88 |
| `47578aa8` | as it was | 13.0 ms | 18 | 42 | 0 of 88 |
| `47578aa8` | settled first | 15.0 ms | 22 | 60 | 0 of 88 |

All four cells were measured back to back at load average 6-10 on ten cores,
and **all four pass**. The same `55cc13a9` measured 119-324 ms per keystroke at
load average 27. The code review below does not accept the startup explanation or closure claim: the harness types after density sweeps and set switches, not as soon as the table appears, and 80.1, 192.6, 300.9, 159.4 ms is not a decaying sequence. The new index is worth having (it takes
a third off the median and most of the match cost) but it was not what stood
between this branch and the gate.

The 100 ms gate is untouched. `verify.mjs` gained a 300 ms settle before the
typing block and a `MACHINE` line reporting cpu count and load average, so the
next reader of these numbers can tell the two regimes apart. No threshold, no
assertion and no declared total moved; `DECLARED_TOTAL` is 1071 as before.

### The six restoration cases

A real defect, and deterministic. `scroll()` ran
`flushSync(() => setView(start()))` and only then reached
`setTimeout(persist, 250)`, so the debounce began after the table had
re-rendered. A reload 300 ms after a scroll found `registryPlace` absent or
holding the previous iteration's `y`; with `history.scrollRestoration` already
`"manual"` on that entry, nothing restored and the reader landed at 0.
`pagehide` is not a backstop: its `replaceState` is dropped on a reload about
half the time.

`6e81f239` writes the place on the leading edge of a scroll, before the render,
while layout is still clean, throttled to one write per 120 ms with a trailing
write for the final position. Measured by replicating verify.mjs:322-336
exactly — scroll, settle 300 ms, reload, read `scrollY` — three runs of eight
cases at 1440x900 and 1024x768:

| parts-table | result |
| --- | --- |
| `55cc13a9` | 6 of 6 restoration assertions failing, as reported |
| `db511e9d` (index only) | 5 of 24 failed: 300 restored 0 twice, 1000 restored 700 three times. `registryPlace` was absent or one iteration stale in every failure, so the faster render did not fix this |
| `6e81f239` | 24 of 24 passed, and the saved place was the current scroll position every time |
| `6e81f239`, settle cut to 100 ms | 8 of 8 passed |

D1(f) keeps its 35 px tolerance and its 0/300/700/1000 positions. Requesting 0
writes nothing, because scrolling to 0 from 0 fires no scroll event; that case
restores 0 by doing nothing, which is where the reader was.

### Final run

Fresh clone, README procedure, `47578aa8`:

```
REGISTRY PROTOTYPE PIN 42512faf2819c824f389fec24097e1162e097e4d09fb154ee80e775aa7c5f83d DECLARED 1071 REGISTERED 1071
MACHINE 10 cpus, load 17.6 14.0 15.0
1071/1071 assertions ran; 0 failures; 102/102 blocks ran; focus stops checked: 2302
```

Exit 0. The reference digest is the frozen `f4430728` fourteen, recomputed from
git independently of the harness. The eleven `FILTER` lines of that run read
7.2-38.7 ms per keystroke, every one of the 44 updates inside the gate.

Alongside it: unit suite **382/382** in 26/26 files (the three new
`parts-table.test.ts` cases included; one run on a contended machine failed
`test/search.test.ts`'s existing catalogue-bounds case at over 5,000 ms, which
is the pre-existing load-dependent timeout in an untouched file), registry
static **8/8**, site static **15/15**, backend-independent browser
`3/3 assertions ran; 0 failures; 2/2 blocks ran`.

## Code review of ed94f682 — VERDICT: CHANGES

The historical 1071/1071, zero-failure run below is a real recorded result, but
**D1/D3 are not closed, and at least one block is green for the wrong reason**.

1. **Scroll ordering remains a race** (`src/ui/parts-table.tsx:231–237`).
   Two independent rapid-scroll/reload probes restored correctly in 14/16 and
   13/16 cases (2 and 3 failures respectively). Every failure was **700 → 300**;
   examples read the saved 300 at 16.7/21.1 ms after the preceding write while
   the actual viewport was already 700. The 120 ms throttle deferred the latest
   truth, and pagehide did not reliably rescue it. Persist the current place
   synchronously on each handled scroll before render/navigation can consume
   it; throttle ancillary work, not the only authoritative saved position.
   Add a rapid second scroll followed by reload inside the throttle interval.
   Passing after a 300 ms settle does not establish write-before-read ordering.

2. **The filter gate does not assert the requested rows**
   (`tools/verify.mjs:315–339`). In a disposable clone only, calling
   `partGroups(doc, "")` regardless of input left **8,977 rows** for `R_10`,
   where an independent per-record computation returns **176**. The browser
   block still passed **18/18**, and the index units passed **5/5**. Assert the
   independently computed matching row set/count and the matching identities
   rendered by the virtual window for each prefix; do not use echoed
   data-filter or agreement between two equally wrong reloads as that oracle.
   The clock itself is live: injecting 160 ms into the cloned query computation
   produced 179.1/178.7/190.1/177.0 ms and a named D3 failure (18/18 executed).

3. **The extra settle weakens D3** (`tools/verify.mjs:307–310`). D3 includes
   the first keystroke a reader can make and typing immediately after a set
   switch; it grants no 300 ms grace. This probe already follows density sweeps
   and column switches, so the claim that it types as soon as the table appears
   is incorrect. Keep a first-available/immediate-post-switch probe at 100 ms;
   a settled benchmark may be additional evidence, not its replacement. A
   separate no-added-settle probe recorded one 169.4 ms R_ update at 1024.

4. **Load reporting is honest but only a run-start sample**
   (`tools/verify.mjs:445`). No code branches on load and the 100 ms threshold
   remains intact. The selected production block passed at starting load 4.8
   with 16.9/23.3/22.5/47.4 ms. Under bounded review pressure it started at 27.1,
   measured 247.8/230.1/116.2/208.9 ms, failed D3 by name, and exited 1 with
   18/18 assertions executed. Load at FILTER was 33.6, not the header's 27.1.
   Record timestamped load alongside latency samples and retain hard failures;
   do not treat a header reading as the load throughout a full run. All review
   pressure workers were stopped.

Review mutations were confined to a disposable clone and restored afterwards.
No implementation code was changed by this review. Local evidence:
`/tmp/cohdl-review-scroll.log`, `/tmp/cohdl-review-scroll-cdp.log`,
`/tmp/cohdl-review-disconnected.log`, `/tmp/cohdl-review-disconnected-unit.log`,
`/tmp/cohdl-review-delay.log`, `/tmp/cohdl-review-load-gate.log`, and
`/tmp/cohdl-review-pressure.log`.


## Implementation of the ed94f682 review — 8 December 2026

All four findings are in, each measured before it was committed: `c3347969`
(scroll), `b0996511` (oracle), `165a5bf1` (no-settle D3), `1d356b17`
(per-measurement machine record).

### 1. The place is written on every scroll, not on a timer

The review was right. A 120 ms leading-edge throttle is a race won more often,
not a fix: a second scroll inside the interval and an immediate reload restored
the **first** position — 700 coming back as 300, the reader reading 17–21 ms
after the preceding write.

`persist` now runs synchronously inside the scroll handler, before the render
and before any navigation can read it, and nothing defers it. It no longer
writes to `history.state`, because it cannot: outside Chromium `replaceState`
is metered — WebKit throws a `SecurityError` past 100 calls in 10 seconds, and
one call a frame reaches that in under two seconds of dragging — and a throw in
a passive scroll listener would take the row render with it. The entry carries a
`registryPlaceId`, written once; the place lives in `sessionStorage` under that
id: synchronous, unmetered, exactly the entry's lifetime. A pushed entry mints a
fresh id, so the All pane's scroll cannot overwrite the place of the entry
beneath it.

| probe | result |
| --- | --- |
| **codex's exact case** — scroll 300, scroll 700 twenty ms later, reload with no settle — **16 attempts, 8 per desktop width** | **16 of 16 restored to 700** |
| the same case against the throttled build `f75b3014` | both widths restored **300**, deterministic |
| rapid sequences at a 5 ms gap: `[300,700]` `[200,400,900,650]` `[1000,500]` `[120,240,360,480,600]`, both widths | 8 of 8 |
| the settled 0/300/700/1000 loop, three passes, both widths | 30 of 30 |
| All-pane reload place, pane row survives exit, cross-document round trip | 6 of 6 |

The harness gained that case as one assertion per desktop width, each scroll
awaited to its own event so the handler has provably run.

### 2. The filter block now has an oracle it can fail

It measured how fast an update committed and never checked what the update
produced. Each commit now records the filtered total and the rendered window in
DOM order, and the block compares both against rows computed independently from
the raw sidecar — a per-record `JSON.stringify().toLowerCase().includes()` scan
in group order, sharing no code with the client's search index.

Proved the way its absence was proved. In the disposable clone, `partGroups`
returning every group regardless of its filter argument, the **block itself**
now says:

```
FAIL D3 1440 identity first available typing renders exactly the matching rows, in order {"query":"R_","total":8977,"expected":8343}
FAIL D3 1440 identity post-switch updates render exactly the matching rows, in order {"query":"R_","total":8977,"expected":8343}
FAIL D3 1440 sourcing first available typing renders exactly the matching rows, in order {"query":"R_","total":8977,"expected":8343}
```

Three named failures in the first two blocks, after which the run was stopped
and the clone restored. The same build passed the old block 18 of 18 at
4.6–14.5 ms — faster, because it did no work.

A second control covers the order half: rows filtered correctly but reversed
keeps every total right and still fails, `row 2 rendered IND_4U7_WPN201610U,
expected IND_2N0_COILCRAFT_0402DC`. A total-only oracle would pass that build.

### 3. D3 is measured where a reader meets it

The 300 ms settle is gone and the measurement moved to the top of the block —
before any sweep, screenshot or set switch. Two gated measurements at the same
100 ms replace the one settled measurement: the first keystroke available, and
typing the instant a set switch has committed. The oracle document is fetched
once, node side, for the whole run, because the harness's own 5 MB sidecar fetch
had no business sitting in the reader's keystrokes.

From the full run at resting load, 22 measurements, 88 updates:

| | n | median | p90 | worst | over 100 ms |
| --- | --- | --- | --- | --- | --- |
| first available | 44 | 13.5 | 15.8 | 17.3 | 0 |
| immediately after a set switch | 44 | 12.3 | 17.0 | 24.3 | 0 |

The 1024 `R_` update the review clocked at 169.4 ms reads **17.3 / 13.7 / 12.4 /
14.2 ms** first-available across identity / sourcing / fab / all, and 14.1 /
24.3 / 12.4 / 13.1 ms after the switch. The totals are exactly 8,977 / 8,343 /
2,199 / 176 for `R` / `R_` / `R_1` / `R_10` in all 22 measurements.

The settle bought nothing measurable: settled, 88 updates read a 15.0 ms median
and a 60.0 ms worst; unsettled, 264 updates read 14.2 and 80.2. The old 80.1 /
192.6 / 300.9 / 159.4 ms sequence remains the machine at load 27 against the
per-row index. The in-page sidecar fetch was the other suspect and is not one
either (22 of 22, median 14.4, worst 71.5 with it in front of the keystrokes).

### 4. The machine is recorded beside each latency line

`machine()` — an ISO timestamp and the three load averages — now rides on both
`FILTER` lines per block and on D2's blank band, which previously logged nothing
unless it failed. The run prints `MACHINE … start` and `MACHINE … end`. Nothing
branches on load; a degraded run stays red.

### Both runs of the suite

From a fresh clone following `registry/README.md` alone, at the machine's
resting load:

```
REGISTRY PROTOTYPE PIN 42512faf2819c824f389fec24097e1162e097e4d09fb154ee80e775aa7c5f83d DECLARED 1106 REGISTERED 1106
MACHINE 10 cpus, start 2026-12-08T08:41:29.128Z load 5.5/6.2/7.3
MACHINE 10 cpus, end 2026-12-08T08:48:10.091Z load 5.2/6.4/7.1
1106/1106 assertions ran; 0 failures; 102/102 blocks ran; focus stops checked: 2302
```

Exit 0, six minutes forty-one seconds, every `FILTER` and `BLANK` line inside
its budget.

A first attempt at a loaded run overshot: two overlapping batches of pressure
workers put the machine at load 46–50, and **Chrome itself was killed** at the
twenty-fourth block — `browser.newContext: Target page, context or browser has
been closed` — after which every later block threw. It ended
`602/1106 assertions ran; 47 failures; 102/102 blocks ran`, exit 1, and produced
**no `FILTER` line at all**, so it says nothing about D3 at load 27; it says the
harness does not survive load 46. Recorded because a reader of this file should
not have to rediscover it.

### Load dependence, and where that measurement belongs

The loaded run was **not repeated**, and deliberately: pressure runs cost the
owner's machine minutes of full CPU, and the first attempt showed the cost
without buying the number. The evidence for load dependence is therefore the two
samples already on record, both ten cores, both the old settled block on
`ed94f682`, plus this branch's resting-load run after the four fixes:

| machine at the measurement | four `R_10` updates | D3 |
| --- | --- | --- |
| load 4.8 at start (review of `ed94f682`) | 16.9 / 23.3 / 22.5 / 47.4 ms | pass |
| load 27.1 at start, **33.6 at the measurement** (same review) | **247.8 / 230.1 / 116.2 / 208.9 ms** | failed by name, exit 1, 18/18 executed |
| load 5.5–6.9 (this branch, four fixes in, 88 updates) | median 13.0, p90 16.3, worst 24.3 ms | pass, none over 100 |

So D3's two latency assertions and D2's blank band are the three assertions in
the suite whose verdict the machine can change, and a laptop carrying a build is
not the instrument for them. **A CI job on a quiet runner is where that
measurement belongs**; `machine()` beside each line is what makes a red run on
any other machine readable rather than mysterious.

### What is red

Nothing, in the resting-load run: 1106/1106, zero failures, exit 0.

What can go red without the branch changing:

- **D3's two typing assertions and D2's blank band**, on a loaded machine. The
  table above is the range. Not suppressed, not widened, and the gate is
  untouched at 100 ms.
- **`test/search.test.ts` — "bounds catalog lookups for a page of parts with
  many distinct PNs to one batch"**, a 5,000 ms vitest wall budget that times out
  under load and passes on its own (37/37 in that file, 382/382 overall at rest).
  Pre-existing, unrelated to these four fixes, and the same class of problem: a
  wall-clock budget with no record of the machine.

## Gate D — the designer's final review, 8 December 2026

Reviewed at `7578d56e`. No file under `registry/src`, `lib/`, either Worker or
any manifest changed; `system.css` is still `f0138654…` and the rebuilt client
is byte-identical to the one on disk (`index-BOL6q1Ln.js`, sha256 `2b331f6d…`
before and after `npm run build`).

### The run

One run, started when the 1-minute load had fallen to 5.6:

```
REGISTRY PROTOTYPE PIN 42512faf2819c824f389fec24097e1162e097e4d09fb154ee80e775aa7c5f83d DECLARED 1110 REGISTERED 1110
MACHINE 10 cpus, start 2026-12-08T11:00:43.850Z load 5.7/7.7/7.9
MACHINE 10 cpus, end 2026-12-08T11:08:39.018Z load 11.6/10.1/8.9
1110/1110 assertions ran; 0 failures; 103/103 blocks ran; focus stops checked: 2302
```

Exit 0. It started at rest and did not stay there: the 1-minute load beside the
33 latency lines ran from 6.6 to 16.9, the harness's own Chrome plus whatever
else the machine was doing (no pressure was generated). So this is one more
sample, not a guarantee.

| | n | median | p90 | worst | over 100 ms |
| --- | --- | --- | --- | --- | --- |
| first available | 44 | 18.0 | 37.9 | 59.2 | 0 |
| immediately after a set switch | 44 | 15.8 | 21.0 | 25.4 | 0 |

The worst, 59.2 ms, is `R_10` at 1440 Identity, load 11.4. The twelve updates
taken at load 16.2-16.9 read 8.8 to 34.2 ms. D2's blank band is 0 ms in all
eleven sweeps. Totals are 8,977 / 8,343 / 2,199 / 176 in all 22 lines.

Beside it: site harness `575/575 assertions ran; 0 failures; 45/45 blocks ran`,
prototype harness `222 of 222 assertions ran`, site static 15/15, registry
static 8/8. The unit suite was not re-run: nothing it tests changed.

### What changed, and why the totals moved

| Total | Was | Is | Why |
| --- | --- | --- | --- |
| registry `verify.mjs` | 1106 in 102 blocks | 1110 in 103 | D4's five-name list, measured in the built table for the first time (4) |
| site `verify.mjs` | 572 in 44 blocks | 575 in 45 | article code figures at 1440, with a control (3) |
| prototype `verify.mjs` | 221 | 222 | the D4 width assertion repaired and given its control (1) |

No threshold moved. The review's should-fix is in: the D3 oracle is built
before the page opens, so its fetch and parse no longer sit between the table
appearing and the first key of the first block.

### The five rulings (text in `DESIGN-CHECKLIST.md`)

1. **The 140 px card at 390 is the design, with its price stated** (D3). There
   the reader's place is a scroll offset, and an offset names the same card in
   every set only if every set's card is one height. Fabrication's fields need
   98 px on 144 of 144 sampled rows, so that set shows 5 cards a screen where
   it could show 7.
2. **Seven code blocks at 1440** (K5): one on `docs/errors`, six on
   `docs/getting-started`, 512 px wide with 54 to 362 px out of view, identical
   in the frozen prototype. Fixed in `site.css`; 36 of 4,833 element boxes
   moved, all inside those figures, none at 390. Open: at 1024 four still
   scroll (26 to 180 px), at 390 eight, and no `pre` carries an `aria-label`.
3. **`D4 1440 "All" does not widen` could not fail** (D4). With the alternates
   rule deleted it printed `ok` at `1513px -> 1471px`. Repaired: healthy
   `1298.9 -> 1319.9` ok; rule deleted `1298.9 -> 1471.5` FAIL; hook removed,
   both lines FAIL.
4. **`Ω` is in none of the three font files and is not added here** (Y5). No
   page on this system shows one; four pages on the old sheet show fifteen, and
   seven text files under `lib/` carry it. The files are the studio's, byte for
   byte, so the glyph is added upstream or not at all.
5. **P1's grep reads the tag** (P1). The old pattern: six hits on six compliant
   pages, none on `<script src="">`. The new one prints nothing on the six.

### Not signed

Cross-browser restoration (every run here is Chrome), and the 100 ms budgets on
any machine but this one at these loads.
