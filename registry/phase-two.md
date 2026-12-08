# Phase 2 recon — stopped at listing blocker

Branch: `implement/registry-phase-two`, from Phase 1 `ee9a0956`.
Intended PR base: `implement/site-phase-one`. No implementation or PR yet.
Frozen reference: fourteen registry prototypes at `f4430728`.

## Relevant worker route table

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

## Live read-only evidence — 8 December 2026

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

## Blocker and remaining work

The endpoint exists but cannot satisfy a complete index as a durable contract.
The three tiers fit today, but official reaching 51 would silently omit a row.
The frozen SPEC.md:76–99 explicitly identifies this as an API blocker and says
three tiers under 50 is luck, not design. No data source was invented.

Required unblock: add bounded pagination to /api/search at index.ts:551–589,
or a complete GET /api/packages handler beside index.ts:608 with its own total.
No API, security policy, shared sheet, UI, library or dependency was changed.

Per the requested order and stop-at-first-genuine-blocker instruction, work
stopped after recon. Index/search states, package/plate/3D entry, footprint/body,
real 8,977-row D1–D6, browser harness and PR remain unimplemented/unmeasured.
No new prototype pin or browser counts are claimed. No merge or deployment.

Recon checks against the saved live responses:

    8/8 recon assertions ran; 0 failures; 0 browser assertions ran (blocked before implementation)
