# registry.cohdl.org

The CoHDL package registry (RFC-030) — API + web UI in one Cloudflare
Worker.

RFC-030 deliberately specifies only the registry's *external contract*
(namespace rules, API shape, CLI verbs). This implementation's stack, per
direct instruction: **all Cloudflare services** —

| Service | Role |
|---|---|
| Workers | the API + UI host (one worker, `run_worker_first` API routes) |
| D1 | the index: accounts, brands, tokens, packages, versions, component requests |
| R2 | package content (uncompressed tar archives) |
| KV | web sessions |
| Workers Assets | the SPA (single-page-application fallback) |

The web UI is **React + Vite + TanStack** (Router for the SPA routes,
Query for data), with the **Vite Plus** toolchain (`vite-plus`, plus its
constituent `vitest`/`oxlint`) as devDependencies.

## The contract (what `cohdl` speaks)

- `GET /packages/{name}` → `{ name, versions: [...] }`
- `GET /packages/{name}/{ver}` → `{ name, version, hash, size,
  published_at, description, license, repository, docs }`
- `GET /packages/{name}/{ver}.tar` → the content (R2)
- `POST /packages/{name}/{ver}` → publish (Bearer token). The server
  **re-computes the RFC-029 content hash itself** — its hash is the
  authoritative identity every consumer's `cohdl.lock` verifies
  (`test/hash.test.ts` pins a cross-language vector against the Rust
  implementation). It also re-reads `cohdl.toml` **from inside the
  archive**: a declared name or version that disagrees with the URL is
  refused, because the manifest is the sole identity authority.
- `PUT /packages/{name}/{ver}/docs` → upload the version's API-docs
  sidecar (`cohdl docs --publish` / the post-publish step; Bearer token,
  package owner only, the version must already be published). The body is
  the `schema_version: 1` JSON of `docs/apidocs.md`, at most 200 MB. Through
  16,000,000 bytes the server fully parses its envelope and projects bounded
  public-part search rows. Larger bodies require canonical compact compiler
  bytes plus fixed length/schema/SHA-256 headers; the Worker validates their
  real prefix and streams them checksum-verified into R2 without a full JSON
  object or part-search projection. Deep schema validation stays with the
  emitter, and the UI renders every field as inert text/SVG. Unlike the tar
  the sidecar is a derived,
  re-generatable view, **not** identity: re-uploading replaces it (last
  write wins), e.g. after a compiler upgrade.
- `GET /search?q={term}&kind={all|package|part}&limit={1..50}&offset={0..10000}`
  → the stable, unauthenticated CLI discovery contract. `q` is trimmed,
  contains no Unicode control characters, is at least three Unicode scalar
  values and at most 128 UTF-8 bytes. `kind` defaults to `all`, `limit` to
  20, and `offset` to 0. Package and part results are paged independently;
  each response family has `results` and `has_more`, never a total count.
  The exact fields are pinned in RFC-030. This endpoint is deliberately
  separate from the browser's existing package-only `/api/search`, whose
  response stays unchanged.
  Package names are searched in full; descriptions use and return a bounded
  prefix of 1024 Unicode scalar values.

## What a package can say about itself

Beyond `name` and `version`, `[package]` takes `license`, `description`,
and `repository` — recorded per published version (a version is one
immutable identity, so its metadata is too; anything package-level derives
from the newest version). `cohdl publish` echoes them, naming any optional
key the manifest omits.

**`license` is required to publish.** A package a design can pin is a
package whose terms that design's owner must be able to read, so a version
declaring none is refused — by the server (400) and by the CLI's pre-flight,
so a license-less package is never packed or uploaded at all. The value is
not checked against a license list: proprietary and custom terms are
legitimate, and `""` counts as silence. `description` and `repository`
stay optional.

Documents come from the source itself: every RFC-017 `#[doc("path")]`
reference is indexed at publish (`docs.ts`, mirroring `parse.rs`'s
package-relative path grammar) and rendered on the package page —
Markdown and text inline, anything else served for download.
`GET /api/doc?pkg&version&path` serves one file out of the immutable tar
with `Content-Security-Policy: sandbox` and `nosniff`; figures referenced
from inside a document resolve the same way. Rendering goes through a
Markdown subset that emits React elements only (`markdown.tsx`) — no raw
HTML, no `dangerouslySetInnerHTML`, URLs limited to http/https/mailto and
same-version relative paths.

The API-docs sidecar is served by `GET /api/apidocs?pkg&version` —
public, `Content-Type: application/json`, `nosniff`, and a ten-minute
public cache (the sidecar is replaceable, so never `immutable`); 404 when
that version has none. Each version row in `GET /api/packages/{name}`
carries `api_docs: true/false` (derived from D1's `api_docs_size`), the
UI's cue to offer the API explorer.

The same sidecar feeds part discovery. Only the most-recently-published
version is searchable, and only package-local `items` with `kind: "part"`
and `pub: true` are indexed — never private declarations or `foreign`
dependency items. Search covers the owning package name, symbol/FQ path,
device, intent, arguments/variant, and every primary or alternate AVL field
name/value within fixed projection budgets, so ordinary primary and alternate
manufacturer/MPN queries resolve. The FQ must belong to the server-derived
module root for the uploading package and end in its declared short name;
malformed or pathological excess projection data is skipped while the raw
sidecar remains available.
Uploading docs for the most-recently-published version atomically replaces
its rows; publishing a newer version clears the older index, and an
older-version docs upload never displaces the current index.

“Most-recently-published” is literal publication chronology, not the
greatest semantic version used by unversioned `cohdl add`/`cohdl update`.
Every package and part result therefore carries the exact searchable version.

After `migrations/0003-part-search.sql` (the content-addressed sidecar pointer
plus the `part_search` FTS5 trigram table) is deployed, each package's
most-recent existing R2 sidecar needs an explicit
backfill because D1 cannot derive its contents by migration alone.
Re-run `cohdl docs --publish` for each package's newest version; the sidecar
upload is idempotent and does not change the immutable package tar or hash.

RFC-035 3D bodies have three routes, none of which touches a package's
identity:

- `GET /api/models?pkg&version` — every footprint as `model` (path,
  transform, the file's offset in the tar), `no-body` (the record's
  `- Reason:` line), `pending` (only when the package's own
  `docs/RELEASE-STATUS.md` names it) or `none`. The `model` clause comes
  from a schema-v2 API-docs sidecar when there is one, else from a lexical
  scan of the tar's `.cohdl` sources (the fallback for versions published
  before `docsjson.rs` emits the clause). The tar is walked as a stream:
  memory is bounded, I/O is not — a tar has no index, so each request reads
  the whole archive once (cached at the edge).
- `GET /api/model-file?pkg&version&path&offset` — one model file by a ranged
  R2 read, after re-reading that entry's header.
- `GET`/`PUT /api/model-mesh?pkg&version&path&offset` — the body's derived
  GLB, stored at `meshes/<sha256 of the STEP>.glb` in the package bucket.
  The Worker only hashes the published STEP; it never converts. `PUT` takes
  the package owner's publish token and refuses a GLB whose own
  `asset.extras.source_sha256` is not that hash. Meshes are made by
  `node tools/gen-meshes.mjs [--registry URL] [--upload] NAME[@X.Y.Z]...`
  (Node + occt-import-js; each conversion runs twice and must match byte for
  byte; records are written beside each GLB). Like the API-docs sidecar, a
  mesh is replaceable and never part of a package's hash. Do not run it by
  hand after a publish: `tools/publish_package.py` runs it as part of the
  publish and then verifies every body (see `lib/README.md`).

- `POST /login` → token check → `{ account, official, brands }` (the CLI
  stores the grants for local publish pre-flight).

Namespace enforcement is server-side and structural (`namespace.ts`):
bare = official account only, `@brand/…` = verified brand rows in D1
(human-gated — managed by the official account), `@contrib/…` = any
authenticated account. Published versions are immutable (409 on re-publish).

## Official administration

An account whose D1 `accounts.is_official` value is `1` gets an **Admin**
link and the `/admin` dashboard. The dashboard can search accounts, create
or re-enable a verified manufacturer-brand claim, and revoke verification.
Every dashboard API independently re-resolves the web session and checks
`is_official`; hiding the link is only a UI convenience.

Brand management is deliberately conservative:

- a grant authorizes the target account to publish the entire
  `@brand/…` namespace, not just one package;
- granting a brand already claimed by another account returns a conflict
  and never transfers ownership;
- revocation sets `verified = 0` but preserves the claim, so another
  account cannot silently take the namespace;
- the dashboard cannot create another official account or move a brand
  between accounts. Those exceptional trust changes remain direct
  operator actions in D1.

Cookie-authenticated admin writes require same-origin JSON requests in
addition to the session cookie's `HttpOnly`, `Secure`, and `SameSite=Lax`
attributes. Admin responses are never cached.

### Token scopes

Every CLI token holds exactly one scope (migration 0006, `tokens.scope`):

- **`publish`** — `POST /login`, `POST /packages/…` and the API-docs `PUT`.
  The account page's **Create CLI token** mints one (prefix `cohdl_`), with no
  expiry. Every token minted before 0006 is a publish token.
- **`admin`** — the official supplier-data writes only:
  `PUT /api/admin/suppliers/{id}/snapshot` and
  `PUT|DELETE /api/admin/manufacturer-aliases/{alias}`. Only an official
  account can mint one (**Create admin token**, prefix `cohdl_admin_`), and it
  expires 30 days after minting, because tokens cannot yet be revoked.

A token never resolves outside its scope, so the publish token that lives on
every publishing machine cannot replace supplier data, and an admin token
cannot publish. `tools/upload_supplier_snapshot.py upload` sends an admin
token as `Authorization: Bearer` (from `~/.cohdl/admin-token`, owner-only, or
`COHDL_ADMIN_TOKEN`) and refuses a publish token before sending anything.

On those two supplier routes, a request that carries a bearer token is
judged by the token alone and never falls back to a cookie it may also
carry. The same-origin check applies to the cookie route only: it guards a
credential the browser attaches by itself, which a bearer token never is.
Every write logs `via: "admin_token" | "session"`. The rest of the admin
surface (`/admin`, brand claims, component requests) stays session-only.

## Missing component requests

The catalogue exposes a public `/request` form for a component that is not
yet covered by a published library. It asks only for the manufacturer, exact
part number, an HTTPS datasheet/product-page URL, and an optional description;
it does not collect a requester email or require an account.

`POST /api/component-requests` is a browser-only, same-origin JSON endpoint.
It streams at most 12 KiB, validates and bounds every field, verifies the
existing reCAPTCHA v3 action `component_request`, and applies both a five-per-
minute source limiter and a 100-per-minute route pressure valve. The rate
limit bindings are location-local and permissive by design, so verification
and the D1 uniqueness constraint remain part of the abuse boundary. No source
IP, user agent, or CAPTCHA token is stored.

Manufacturer and part number are canonicalized for equality without removing
meaningful punctuation. Repeated requests atomically increment demand and the
last-requested timestamp; they never overwrite the original datasheet or
description and never reopen a resolved item. A new submission returns 202,
an existing pair returns 200, and neither response exposes the internal row ID.

Official web sessions can review the queue at `/admin/requests`. The internal
API can search by manufacturer/part number, sort by demand or recency, and
filter open/resolved requests. Resolve/reopen is idempotent and audit-logged;
there is intentionally no delete operation, so demand history is preserved.
CLI bearer tokens never authorize these controls.

The anonymous endpoint fails closed outside loopback when either reCAPTCHA
dashboard key is absent. Keep `RECAPTCHA_SITE_KEY` as a dashboard variable and
`RECAPTCHA_SECRET_KEY` as a Worker secret before enabling the production form.

## Deploys

**Merging to `main` deploys the registry to production.** The same is true
of the site (`site/`). Cloudflare Workers Builds is connected to this
repository for both Workers, so a merge is a deploy decision. Nothing in CI
gates it, and `npm run deploy` is not the only way production changes.

We checked this on 2026-12-05 against Cloudflare's own records
(`wrangler deployments list` / `wrangler versions list`). Every push to
`main` that day appeared as a production deployment of both Workers, one to
three minutes later:

| push to `main` (UTC) | registry deployed | site deployed |
|---|---|---|
| 09:10:08 | 09:11:14 | 09:11:00 |
| 10:05:34 | 10:06:22 | 10:06:09 |
| 10:28:17 | 10:29:11 | 10:29:04 |
| 12:01:28 | 12:02:43 | 12:04:51 |
| 16:34:53 (merge of #159) | 16:36:21 | 16:35:57 |

A push to any other branch only uploaded a preview *version* and deployed
nothing. The registry got versions at 09:50, 09:51, 10:15, 11:45, 15:50
and 16:16, and the site at 10:14, 11:45, 15:49 and 16:15. So a branch
preview does not tell you what a merge will do. Before merging, apply any
D1 migration the change needs (below), because the new Worker takes
traffic within minutes.

## Develop / test / deploy

```sh
npm install
npm test              # vitest: hash vector, tar reader, namespace rules
npm run typecheck
npm run dev           # vite dev (workerd-backed via @cloudflare/vite-plugin)

wrangler d1 create cohdl-registry           # then paste the id into wrangler.jsonc
wrangler kv namespace create SESSIONS      # likewise
npm run db:init                             # fresh DB: the whole schema
npm run db:migrate                         # existing DB: additive column adds
npm run db:migrate:0002                    # …and the api-docs column
npm run db:migrate:0003                    # …and sidecar pointer + part-search FTS index
npm run db:migrate:0004                    # …and the component-request review queue
npm run db:migrate:0005                    # …and the RFC-034 supplier tables
npm run db:migrate:0006                    # …and token scopes + expiry
npm run deploy
```

Migration 0006 adds `tokens.scope` and `tokens.expires_at`. Apply it
**before** the Worker that reads them takes traffic: until it runs, every
token lookup fails, which breaks `cohdl login` and `cohdl publish` for
everyone. The old Worker ignores the new columns, so migrating first is safe.
Workers Builds deploys a merge to `main` on its own, so migrate before
merging.

Migration 0005 creates `suppliers`, `supplier_catalog` and
`manufacturer_aliases` (RFC-034). Apply it **before** a Worker that serves
RFC-034 takes traffic: until it runs, `/suppliers/{id}/parts`,
`/manufacturers/normalize` and supplier or class searches answer 500, and
so does any search whose results include a part with a supplier binding.
Cloudflare Workers Builds may deploy a merge to `main` on its own, so run
the migration before merging such a change, not after.

Deploy the registry before releasing a compiler that sends RFC-034
requests. An older registry ignores `search --supplier`/`--class` and
returns unfiltered results.

`db:init` is idempotent (`CREATE TABLE IF NOT EXISTS`) and therefore does
**not** add columns to a table that already exists — an already-deployed
DB takes the one-shot `migrations/` file instead. Local dev is reached
over plain http on loopback, which is the one place the worker skips its
https redirect and HSTS header.

The official account: sign up via the UI, then set `is_official = 1` on
its D1 row (there is exactly one; never self-service).

Standalone like `editors/vscode` — the compiler crate has zero
dependencies on this directory.

## Reproduce the Phase 2 browser review (offline backend)

From a clone, use Node 22.13+ (built-in `node:sqlite`) and the existing locked
registry toolchain. The browser driver is review tooling, not an application
dependency: provide an installed `playwright-core` 1.63 or newer via
`PLAYWRIGHT_MODULE` (or its normal Node resolution) and Google Chrome on the
machine — run through on 1.63.0 and on 1.64.1. No Cloudflare credentials,
production service, SQL seed commands or deployment are needed.

From the repository root:

```sh
npm ci --prefix registry
npm run build --prefix registry
node registry/tools/preview.mjs
```

Keep that terminal running. In another terminal, from the same root:

```sh
REGISTRY_URL=http://127.0.0.1:15322 \
REGISTRY_PROTOTYPE_URL=http://127.0.0.1:15323/design/prototypes/registry \
PLAYWRIGHT_MODULE=/absolute/path/to/playwright-core \
REVIEW_OUT=/tmp/cohdl-registry-review \
node registry/tools/verify.mjs
```

The preview seeds an in-memory SQLite catalogue from 69 real published packages,
uses the actual modified Worker for `/api/search` and `/api/lands`, and supplies
captured, unchanged public responses for the other read APIs. It verifies every
fixture hash before starting. The passive sidecar is the **real 8,977-row**
`passive 1.3.4` document, not generated density data. The four package/sidecar
snapshots are `misc 0.2.0`, `@contrib/imu 0.2.4`, `@contrib/rtc 0.2.4`, and
`passive 1.3.4`. `tools/fixtures/manifest.json` records source URLs, capture date,
uncompressed sizes and SHA-256 hashes. Compressed snapshots total about 214 KB.

**Looking at a state by hand (a dev preview, not the product and not evidence).**
`node registry/tools/preview.mjs --states` also lists the sweep's 58 states at
`/states`, each a link, and shows one when a page is opened with
`?state=<name>` (`/account?state=account/contrib`). The answers and the
interaction that reaches a state are read from `tools/sweep.mjs` and
`test/fixtures/sweep.ts`, never restated. It is not part of the build and is
not shipped, and no checklist row reads it: the rows read `verify.mjs --sweep`,
which is run against the preview *without* the flag. With the flag, a request
a state answers is answered from its fixture whatever its method; nothing is
stored, and every other non-GET request is still refused.
`node registry/tools/preview-states.mjs --check URL` opens every state in a
headless browser and reads the state's own "Known by" facts off the page.
The adapter has no network fallback, accepts GET only, returns 404 for uncaptured
API URLs, and keeps cache entries only in memory. Missing APIs cannot silently
become production calls. It is a review adapter, not an emulator of every Worker
binding; worker unit tests execute route SQL independently against SQLite.

It serves the built client at 15322 and the repository reference/assets at 15323.
Override these with `REGISTRY_PREVIEW_PORT` / `REGISTRY_REFERENCE_PORT` and the
matching harness variables if occupied; an occupied port says so and names the
variable to set. Ctrl-C stops both listeners. The
fourteen reference HTML files must match the frozen `f4430728` digest printed in
the header; an edited reference fails before fidelity assertions can use it.

Two assertions in each `real passive` block are latency budgets -- D2's blank
band and D3's filter -- so the machine is part of the measurement. Each of those
lines carries the time it was taken and the load averages at that moment
(`FILTER`, `BLANK`), and the run prints `MACHINE ... start` and
`MACHINE ... end`. Read them together with a failure: the same commit measured
13-73 ms per keystroke at load 10 and 119-324 ms at load 27 on ten cores, so a
red on these two under a load several times the core count is a statement about
the machine and not about the branch. Rerun it idle before reporting either way.

Backend-independent checks require neither this server nor a build:

```sh
python3 -I registry/tools/test_static.py
python3 -I registry/tools/class_coverage.py
PLAYWRIGHT_MODULE=/absolute/path/to/playwright-core node registry/tools/verify.mjs --independent
```

Supplemental route-state checks (R1–R5, local fixtures only, keeping the
historical 174-case sweep and 1,107-assertion harness intact):

```sh
REGISTRY_URL=http://127.0.0.1:15422 \
PLAYWRIGHT_MODULE=/absolute/path/to/playwright-core \
REVIEW_OUT=/tmp/cohdl-registry-review \
node registry/tools/verify-extra.mjs
```

That mode declares exactly three assertions in two blocks: the fourteen-file
reference pin, alpha/payload bound, and the actual React-rendered land's finished
CSS state with JavaScript disabled. It uses local source/assets and no HTTP
backend. The full run also includes these blocks, with declared totals registered
before launching Chrome. A thrown block is one named failure; subsequent blocks
continue and coverage shortfalls fail the final arithmetic gate. Screenshots and
`measurements.json` go to `REVIEW_OUT`, with the counts line on stdout and a
nonzero exit for either a failed assertion or incomplete coverage. This suite is
not a CI job; the procedure above is the reproducible review entry point.
