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
today’s 69-package index to paginate. Complete catalogues must walk pages. Invalid,
negative, non-numeric, fractional or above-cap inputs receive HTTP 400. An
above-cap request is rejected, never silently clamped. Query and tier filtering
precede ORDER BY and LIMIT/OFFSET. Updated ordering retains updated DESC and adds
name ASC as a deterministic tie-breaker; name ordering is unchanged.

At `registry/src/worker/index.ts:552` the route begins; limit/offset are parsed
at lines 569–570 and bound after ORDER BY at line 595; the row query binds
LIMIT/OFFSET after its ordering. Total remains the count of the same filtered
set, independent of offset. `truncated` means more rows exist **after this page**:
`offset < total && results.length < total - offset`. A page past the end is
empty with the same total and truncated false. Defaults preserve old callers.
`registry/test/listing.test.ts` executes the actual handler SQL against SQLite:
12 tests passed, covering the required default/past-end/filter/cap/invalid cases.

The client index (`src/ui/index-model.ts:6`) always requests the next offset,
including an empty terminal page. It rejects changing totals, duplicate package
identities, contradictory truncated flags, and an early end. Six unit tests
exercise these failure paths. No response is treated as a complete index until
its unique-row count equals the server total.

### Independent land geometry — verified prototype premise mismatch

The package record at `/api/packages/{name}` contains versions and manifest
metadata, **zero footprint records**. The frozen spec assumes geometry is in
that record. `GET /api/lands?pkg=&version=` now projects the existing compiler
sidecar independently of the full API-tab fetch (`src/worker/index.ts:799`,
projection branch at line 815; `src/worker/lands.ts`). Exact footprint/pad records,
foreign geometry, declaration counts and a bounded three-part source preview
are returned; no second stored inventory or sidecar is written.

The projection reuses the existing 16,000,000-byte parse budget. Above it the
route returns 413 before parsing, and the browser projects the existing streamed
full document locally. The ordinary `/api/apidocs` response remains byte-for-byte
unchanged. Five worker tests cover exact geometry, the route, unchanged full
bytes, oversize rejection before parse, and malformed envelopes.

The plate and its drawings can therefore remain present while the API tab is
loading or failed. Models remain a separate request; full API docs load only
when the API view is selected. No prototype geometry is shipped as live data.

### Self-declared design departures

- **Fabrication at 390: 98 → 140 px per row (+42 px).** Identity/Sourcing already
  require 140 px. D3 forbids a set switch from changing row height; D4 caps every
  offered set at 147 px. All three now use 140 px without smaller type or missing
  fields. Over 8,977 rows, the prototype's height difference would be 377,034 px.
- **Current group at 390: static → sticky at 112 px**, directly below the mobile
  bar. The frozen mobile rule made every group static; that loses the current
  landmark on the real long list. Exactly one group is marked current and kept
  readable, rather than treating the 150-row budget as permission to drop it.

### Real data and protected shared system

- `passive 1.3.4`: **8,977 public parts, 17 groups**, 21 footprints, 21 pad definitions.
- Published sidecar: 5,045,572 bytes; SHA-256
  `2f211a0da27c066a9cbd11630b66a976aa41e3cbff78f8b417f0e52c0c6b7e51`.
- Body still: 49,616 bytes, VP8X + ALPH, within 65,536 bytes. It is the own-render
  asset already verified in Phase 1, not the prototype's still.
- `site/public/css/system.css` is unchanged from Phase 1 (`f0138654…`). Relative to
  the frozen `19172a6a…` sheet, only the accepted token-path comment and `.fit`
  ratio default differ. Tokens, CSP, `lib/`, manifests and lockfiles are untouched.

### Completed browser run and known open defects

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
