# Registry Route-State Matrix and Class Audit

Proof of the complete `registry.cohdl.org` UI surface against `registry/src/ui/routes.tsx`, `registry/src/ui/router.tsx`, `design/tools/phase3-cases.txt`, `registry/tools/verify.mjs`, `registry/tools/sweep.mjs`, and `registry/tools/verify-extra.mjs`.

## 1. Registered Route Inventory (10 UI identities)

Verified mechanically against the live TanStack `routeTree` by `registry/test/route-inventory.test.ts` (L4 (i)):

- **8 registered paths**: `/`, `/packages`, `/package/$`, `/account`, `/docs`, `/request`, `/admin`, `/admin/requests`
- **2 router fallbacks**: `(not found)` (`NotFound`), `(route error)` (`RouteErrorPanel`)
- **Single CSS entry**: `registry/src/ui/main.tsx:9-11` (`site/public/css/tokens.css` → `site/public/css/system.css` → `./registry.css`). No legacy stylesheet, no path-dependent styling.

### Non-UI / Data / Dev-Only Endpoints (no application UI route)

| Path pattern | Classification | Reason |
|---|---|---|
| `/search` | Data API | Unauthenticated CLI/browser JSON discovery endpoint (`src/worker/search.ts`) |
| `/packages/{name}`, `/packages/{name}/{ver}`, `/packages/{name}/{ver}.tar`, `/packages/{name}/{ver}/docs` | Data API | Package metadata, tarball, and sidecar JSON/binary routes (`src/worker/index.ts`) |
| `POST /login` | Data API | CLI bearer-token verification returning JSON grants |
| `/suppliers/*`, `/manufacturers/*` | Data API | Supplier catalog and alias JSON endpoints (`src/worker/suppliers.ts`, `supplier-parts.ts`, `manufacturers.ts`) |
| `/api/*` | Data API | Browser JSON/document/mesh endpoints (`/api/me`, `/api/config`, `/api/search`, `/api/packages/*`, `/api/apidocs`, `/api/lands`, `/api/models`, `/api/model-file`, `/api/model-mesh`, `/api/doc`, `/api/tokens`, `/api/session`, `/api/signup`, `/api/component-requests`, `/api/admin/*`) |
| `/states` | Dev preview only | Served only by `node registry/tools/preview.mjs --states` (`tools/preview-states.mjs`); never bundled or shipped by the Worker |

---

## 2. Route-by-State Coverage Matrix

Every cell names its exact automated fixture/check ID (`sweep:` = `tools/sweep.mjs` 174-case Phase 3 sweep; `verify:` = `tools/verify.mjs` 1,107-assertion harness; `extra:` = `tools/verify-extra.mjs` supplemental suite; `unit:` = `vitest`) or states the concrete reason that branch cannot apply. Every context in `verify-extra.mjs` also enforces zero `pageerror`, zero unexpected console errors, zero CSP violations (`securitypolicyviolation`), and zero external network requests.

| Route & renderer (`registry/src/ui`) | Entry URL & params | Pending | Empty | Success | Failure / Retry | Signed-out | Forbidden | Role / Action | Responsive (`1440` / `1024` / `390`) |
|---|---|---|---|---|---|---|---|---|---|
| `/` · `RegistryIndex` (`registry-pages.tsx`) | `/`, `/?order={namespace\|name\|published}`, `/?q=...` | `extra: R2 held /api/search on /` (250/400 ms clock) | `extra: R2 zero-package index` (0 rows → neutral empty state) | `sweep: index` (3 widths), `verify: home`, `verify: home-recent` (69 real packages, order seg, recent count) | `extra: R1 / index failure + Retry` (500 → exact §5.15 alert → recovers 69 rows), `unit: index-model.test.ts` | N/A — public catalogue; no auth gate | N/A — public catalogue | Order toggle (`verify: home-recent`), query handoff to `RegistrySearch`, footer `/request` (`extra: R5`) | `sweep: index` × 3 widths, `verify: home` / `home-recent` × 3 widths × 2 motion |
| `/packages` · `RegistryIndex` / `RegistrySearch` (`registry-pages.tsx`) | `/packages`, `?q=`, `?order=`, `?tier=`, `?sort=`, `?kind=`, `?supplier=`, repeated `?class=` | `verify: search-loading` (`Searching 69 packages.`) | `verify: search-empty` (`pcf85163` + suggestion + `/request`), `extra: R5 short query (<3 chars)` | `sweep: search` (3 widths), `verify: search` (8 results), `extra: R5 tier/sort`, `extra: R5 repeated class & supplier` | `verify: search-error` (503 → `E1204` + Retry), `extra: R5 server 400` (validation error distinct from `E1204`) | N/A — public search | N/A — public search | Editing filtered search preserves `supplier` + repeated `class` across reload + `Clear filters` (`extra: R5`), independent paging for parts & packages (`extra: R5`), `/request?part=` link (`extra: R5`), `unit: catalogue-model` | `sweep: search` × 3 widths, `verify: search*` × 3 widths × 2 motion |
| `/package/$` · `RegistryPackage` + `Explorer` + `PartsTable` + `DocumentsView` + `FootprintPage` + `ModelViewer` | `/package/<name>` (bare & `@scope/name`), `?version=`, `?view={api\|versions\|documents}`, `?cols=`, `?filter=`, `?item=`, `?land=`, `?q=`, `?kind=`, `?body=1` | `verify: package-loading`, `extra: R2 held /api/lands` (250/400 ms), `extra: R2 held /api/models` (250/400 ms), `extra: R2 footprint pending /api/apidocs`, `extra: R3 held /api/doc` (250/400 ms) | `extra: R2 api_docs:false`, `extra: R2 /api/apidocs 404 (null)`, `extra: R2 missing version`, `extra: R2 missing item/land`, `extra: R2 empty SourceExcerpt/deps`, `extra: R2 zero-pad LandDrawing`, `extra: R2 completed unmatched /api/models -> unknown` (distinct from declared `none`), `extra: R3 empty docs list`, `extra: R3 empty text doc`, `verify: footprint-nobody`, `verify: footprint-pending` | `sweep: package/{overview,parts,footprint}`, `verify: package`, `verify: package-passive` (8,977 real parts D1–D6), `verify: footprint`, `extra: R3 inline Markdown/sibling image/link/txt/pdf`, `extra: R4 all 8 API kinds + padFacts inset + 3D viewer ready + live token tracking` | `sweep: package/failed`, `verify: package-error`, `verify: footprint-viewer-error`, `extra: R1 failed pkg h1 + §5.15 alert + 4 negative controls`, `extra: R2 failed /api/models + Retry (Overview & Footprint)`, `extra: R2 footprint failed /api/apidocs`, `extra: R2 413 /api/lands fallback`, `extra: R3 doc error + Retry`, `extra: R4 viewer failure §5.15 typography + verbatim quoted diagnostic + Retry/Land`, `extra: R4 missing mesh (neutral status)` | N/A — public package read surface | N/A — public package read surface | Copy install command, tab switching, `PartsTable` D1–D6 (`verify:`), scrolled 9k `Explorer` `q` & `kind` narrowing + keyboard select + reload + Clear filters (`extra: R4`), `DocumentsView` sibling navigation (`extra: R3`), `FootprintPage` `Land \| 3D body` + STEP download (`extra: R4`) | `sweep: package/*` × 3 widths, `verify: package*` & `footprint*` × 3 widths × 2 motion, `verify: real passive D1–D6` × 3 widths, `extra: R1/R3/motion sweep (overview, api, documents, footprint-land, footprint-3d-ready)` × 3 widths × 2 motion |
| `/account` · `Account` (`account.tsx`) | `/account`, `/account?mode=signup` | `sweep: account/checking` (250/400 ms clock), `sweep: account/submitting`, `extra: R0 /account config pending`, `extra: R0 /account token mint busy` | N/A — always resolves to sign-in, create, or signed-in account view | `sweep: account/{sign-in,create,contrib,brand,official,token,token-admin}` | `sweep: account/{check-failed,sign-in-failed,unavailable,token-failed,sign-out-failed}`, `extra: R0 /account signup failure`, `extra: R1 §5.15 negative controls` | `sweep: account/sign-in`, `sweep: account/create` (`/api/me` 401) | N/A — signed-in non-official users simply do not see official-only actions (`sweep: account/contrib`, `sweep: account/brand`, `extra: R5 /account (contrib\|brand)`) | `contrib` / `brand` / `official` tier tables; mint publish & admin tokens (`extra: R0 token mint busy + Copy`); official-only `Administration` links to `/admin` & `/admin/requests` (`extra: R5`); Sign out returning to `/` (`extra: R0`) | `sweep: account/*` (14 states × 3 widths = 42 cases) |
| `/docs` · `PublishGuide` (`publish-guide.tsx`) | `/docs`, `#access`, `#namespace`, `#manifest`, `#documents`, `#publish`, `#consume` | N/A — static page, sends zero `/api/` requests (`sweep: docs`) | N/A — static content | `sweep: docs` (6 h2 anchors, 3-row namespace table, `cohdl.toml` code block, 3 install strips) | N/A — no network requests | N/A — public static guide | N/A — public static guide | Copy command strips with `"Copied"` and clipboard-refused `"Selected"` fallback (`extra: R0 /docs copy`) | `sweep: docs` × 3 widths |
| `/request` · `ComponentRequestPage` (`component-requests.tsx`) | `/request`, `/request?part=<mpn>` | `sweep: request/submitting` (button disabled, `aria-busy`), `extra: R0 /request config pending` | `sweep: request/disabled` (`component_requests_enabled: false`, neutral one-link state) | `sweep: request/{form,prefilled,received,duplicate}` | `sweep: request/{invalid,failed,unavailable}` (retains typed values), `extra: R0 /request client validation + focus first invalid` | N/A — anonymous public form | N/A — anonymous public form | Pre-fill from `?part=` (reached from search results `extra: R5`), client & server validation, duplicate demand notice, reset to submit another | `sweep: request/*` (9 states × 3 widths = 27 cases) |
| `/admin` · `AdminGate` / `AdminPublishers` (`admin.tsx`) | `/admin`, `/admin?account=<id>` | `sweep: admin/checking`, `sweep: admin/loading` (both timed at 250/400 ms), `extra: R0 /admin grant busy`, `extra: R0 /admin Revoke dialog busy` | `sweep: admin/{none-selected,no-match,selected-empty}`, `extra: R0 /admin empty registry` | `sweep: admin/{selected,updated,unchanged}`, `extra: R0 /admin truncated accounts`, `extra: R0 /admin re-enable reserved @st/*`, `extra: R0 /admin Revoke success` | `sweep: admin/{check-failed,load-failed,revoke-failed}` (dialog alert), `extra: R0 /admin grant failure` | `sweep: admin/signed-out` (neutral one-link to `/account`, zero `/api/admin/` calls) | `sweep: admin/denied` (neutral one-link to `/account`, names email, zero `/api/admin/` calls) | Official-only gate, account search, namespace grant (`PUT`), re-enable reserved claim (`extra: R0`), revoke modal (`<dialog>`, focus starts on Cancel, Cancel & Escape return focus to Revoke, `DELETE` busy & success) | `sweep: admin/*` (14 states × 3 widths = 42 cases) |
| `/admin/requests` · `AdminGate` / `AdminComponentRequestsPage` (`component-requests.tsx`) | `/admin/requests` | `sweep: admin-requests/checking`, `sweep: admin-requests/loading` (both timed at 250/400 ms), `extra: R0 /admin/requests mobile Resolve & Reopen busy` | `sweep: admin-requests/{empty-open,empty-filter}` | `sweep: admin-requests/{list,updated,unchanged}`, `extra: R0 /admin/requests truncated notice`, `extra: R0 /admin/requests status switching` | `sweep: admin-requests/{check-failed,load-failed,update-failed}` | `sweep: admin-requests/signed-out` (neutral one-link, zero `/api/admin/` calls) | `sweep: admin-requests/denied` (neutral one-link, zero `/api/admin/` calls) | Status filter (`Open`/`Resolved`/`All`), sort (`Most requested`/`Newest`), search + Clear filters, Resolve/Reopen (`PUT`), mobile 390px stacked table rows (`sweep: admin-requests/*`, `extra: R0 /admin/requests mobile`) | `sweep: admin-requests/*` (12 states × 3 widths = 36 cases), `extra: R0 /admin/requests mobile 390px` |
| `(not found)` · `NotFound` (`routes.tsx`) | Any unmatched GET path, e.g. `/login` | N/A — synchronous fallback | `sweep: not-found` (names path in Mono, neutral one-link to `/`) | `sweep: not-found` | N/A — not an error state (no alert, no `--bad`) | N/A — public fallback | N/A — public fallback | Return link to `/` | `sweep: not-found` × 3 widths |
| `(route error)` · `RouteErrorPanel` (`routes.tsx`) | Any route rendering exception (e.g. malformed `/api/me` body) | N/A — synchronous error boundary | N/A — error state | N/A — error state | `sweep: route-error` (inside shell, title `Error — CoHDL registry`, §5.15 alert with message + Reload button) | N/A | N/A | Reload button (`window.location.reload()`) | `sweep: route-error` × 3 widths |

---

## 3. Original 58-State Sweep Mapping (`design/tools/phase3-cases.txt`, 174 cases)

All 58 states × 3 viewports (`1440×900`, `1024×768`, `390×844`) = **174 cases**, preserved byte-for-byte in `design/tools/phase3-cases.txt`:

- `/` (1 state, 3 cases): `index`
- `/packages` (1 state, 3 cases): `search`
- `/package/$` (4 states, 12 cases): `package/overview`, `package/parts`, `package/footprint`, `package/failed`
- `/account` (14 states, 42 cases): `account/{checking,check-failed,sign-in,create,submitting,sign-in-failed,unavailable,contrib,brand,official,token,token-admin,token-failed,sign-out-failed}`
- `/docs` (1 state, 3 cases): `docs`
- `/request` (9 states, 27 cases): `request/{form,prefilled,invalid,submitting,failed,unavailable,disabled,received,duplicate}`
- `/admin` (14 states, 42 cases): `admin/{checking,check-failed,signed-out,denied,loading,load-failed,none-selected,no-match,selected,selected-empty,confirm,revoke-failed,updated,unchanged}`
- `/admin/requests` (12 states, 36 cases): `admin-requests/{checking,check-failed,signed-out,denied,loading,load-failed,empty-open,empty-filter,list,update-failed,updated,unchanged}`
- `(not found)` (1 state, 3 cases): `not-found`
- `(route error)` (1 state, 3 cases): `route-error`

---

## 4. R1 Class-Coverage Classification (`registry/tools/class_coverage.py`)

Enforced automatically by `registry/tools/class_coverage.py` and `registry/tools/test_static.py`:

| Class(es) inspected | Source file | Classification | Resolution & Consumer |
|---|---|---|---|
| `md`, `md-code`, `md-table` | `src/ui/markdown.tsx` | **Live styling** | Added token-based prose, heading scale, list markers, blockquote, keyboard-scrollable code and table rules in `src/ui/registry.css` (R3) |
| `viewer3d`, `viewer3d-credit`, `viewer3d-missing`, `viewer3d-failed` | `src/ui/viewer3d.tsx` | **Live styling** | Styled 3D frame, facts, attribution, neutral missing-mesh state, and §5.15 alert state (`.viewer3d-failed.error`) in `src/ui/registry.css` (R4) |
| `sym-optional` | `src/ui/preview.tsx` | **Live styling** | Added `.sym-optional .sym-pin { stroke-dasharray: 4 3; }` in `src/ui/registry.css` matching the optional-pin contract (R4) |
| `sym-pin-g` | `src/ui/preview.tsx` | **Dead** | Removed; zero CSS or JS/test consumers |
| `virtual-explorer` | `src/ui/api-explorer.tsx` (was `registry-pages.tsx`) | **Live styling** | Moved static `max-height: calc(var(--lh) * 9); overflow-y: auto; scrollbar-width: thin;` into `src/ui/registry.css`; kept dynamic spacer/row heights inline |
| `requests__text` | `src/ui/component-requests.tsx` | **Live styling** | Added `.requests__text { max-width: var(--measure-small); overflow-wrap: break-word; }` in `src/ui/registry.css` |
| `tab` | `src/ui/registry-pages.tsx` | **Dead** | Removed; package tabs are styled by `.tabs button` in `system.css:445` and had zero `.tab` consumers |
| `queue` | `src/ui/component-requests.tsx` | **Dead** | Removed; zero CSS or JS/test consumers |
| `pkg-intro` | `src/ui/registry-pages.tsx` | **Behavior hook** | Kept and verified in `class_coverage.py`; consumed by `src/ui/parts-table.tsx` (`document.querySelectorAll(".pkghead,.pkg-intro,.rfoot")` for All-mode `inert`) |
| `parts-section` | `src/ui/parts-table.tsx` | **Test hook** | Kept and verified in `class_coverage.py`; consumed by `tools/verify.mjs` All-mode/mobile assertions (`.parts-section`) |
| `dim` | `src/ui/land-drawing.tsx` | **Test hook** | Kept and verified in `class_coverage.py`; consumed by `tools/verify.mjs` K6 dimension assertions (`.dim .fig`) |
| `fp-copper-fill`, `fp-copper-stroke`, `fp-hole`, `fp-silk`, `fp-silk-fill` | `src/ui/preview.tsx` (`PadCopper`, `SilkShape`) | **Live styling** | Kept; actively used by `LandDrawing` and `PadDetail` and styled in `src/ui/registry.css` |
| `fp-svg`, `fp-courtyard`, `fp-window`, `fp-pad`, `fp-mount`, `fp-plated`, `fp-npth`, `fp-num`, `fp-signal`, `fp-ref`, `fp-scalebar-g`, `fp-scalebar`, `fp-scalebar-label` | `src/ui/preview.tsx` (`FootprintPreview`) | **Dead** | Removed together with the unused `FootprintPreview` export and its private `OutlineShape` helper (zero consumers across `src/`, `test/`, `tools/`) |
| `doc-head`, `doc-pick`, `doc-article`, `api-kinds`, `api-facts`, `pad-preview` | `src/ui/documents.tsx`, `src/ui/api-explorer.tsx` | **Live styling** | New R3/R4 UI rules defined in `src/ui/registry.css` using shared tokens only |
