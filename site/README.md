# cohdl.org

The CoHDL project site: landing page, documentation, blog, use cases, and hiring.
(The pre-release waitlist form is gone from the landing page since the v0.3.0
open-source release; the Worker endpoint and D1 table remain so the collected
addresses can be exported for the promised one-time announcement.)

Hand-authored static pages plus one small Worker — no framework and no build
step. The Worker fronts every request so HTTPS, HSTS and the CSP are enforced
in code rather than in zone settings, and anything that is not `/api/*` falls
through to Workers Assets (`auto-trailing-slash`, so `/docs/` serves
`docs/index.html`).

```
public/
  index.html         landing: hero, principles, pipeline, case study, install
  docs/              docs index + getting-started, language, cli, packages,
                     layout, errors, editors (one directory per page)
  docs/spec/         the language specification — GENERATED, do not hand-edit
  docs/rfcs/         RFC index + one page per RFC — GENERATED, do not hand-edit
  blog/              blog index, one directory per post, Atom feed.xml
  use-cases/         use-case index + openmicrokbd/ case study
  hiring.html        remote openings for designers, product managers and engineers
  img/openmicrokbd/  case-study photos (WebP, from the openmicrokbd repo, MIT)
  css/tokens.css     the design tokens cohdl.org and the registry share (frozen)
  css/system.css     the component layer both surfaces share (frozen)
  css/site.css       the rules of this site's pages, on top of the two
  js/site.js         the clipboard button (home and getting started)
  js/analytics.js    the gtag bootstrap, so the CSP needs no inline script
  logo.svg, og.png   landing mark and social preview card
  404.html, favicon.svg, robots.txt, sitemap.xml
src/worker.ts        security headers + POST /api/waitlist
schema.sql           the D1 waitlist table
```

Every page links `css/tokens.css`, then `css/system.css` and `css/site.css`,
and nothing else; the old sheets (`style.css`, `prose.css`, `hiring.css`,
`home.css`) were deleted at the end of Phase 4 (`design/phase-four.md`). There
is no frontend build or template expansion. For a new page, copy the head,
masthead and footer from `docs/index.html`; a guide also copies the
documentation sidebar's three groups from `docs/errors/index.html`.

The pages work without JavaScript. Only home and getting started load
`js/site.js`, which progressively exposes a clipboard button when the API is
available. Code samples use the `k`/`t`/`u`/`c`/`s`/`e` syntax spans; text and
units must come from real compiler output. Generated spec and RFC pages belong
to `tools/gen_design_docs.py`; do not hand-edit them — the gate
(`design/tools/phase4_oracles.py gen`) fails a generated page edited by hand.

Operational notes:

- A new blog post needs its directory, an entry in `blog/index.html`, and an
  `<entry>` in `blog/feed.xml`.
- Add every new route to `sitemap.xml`.
- The spec and RFC pages are written by one command:

  ```sh
  python3 site/tools/gen_design_docs.py --pinned design/tools/phase4-generator-sources.txt
  ```

  `--pinned` holds six pages at the older source revisions they were
  published from (the site converts and does not re-publish; phase-four.md
  section 1). Without it every page is written from today's `docs/design/`,
  which re-publishes those six — a change to what the site says. For a new
  RFC, add its filename and one-line summary to that script's lists first.

Static contract tests (no dependencies):

```sh
python3 -I site/tools/test_static.py    # from repository root
```

## Looking at it locally

```sh
node site/tools/preview.mjs          # http://127.0.0.1:15311 (Ctrl-C stops it)
```

Node's standard library, no dependency, loopback only, read-only. It answers
the way the site's Worker does (measured on the real Worker; phase-four.md
section 8): `/docs/cli` and `/docs/cli/index.html` 307 to `/docs/cli/`,
`/hiring.html` and `/hiring/` 307 to `/hiring`, anything it does not own 404
with the root `404.html` at any depth, and every answer carries the Worker's
content-security-policy read from `src/worker.ts` (it refuses to start
without it). What it cannot do: the Registry link is the production address
and leaves the preview; analytics is a third party your browser will contact;
`POST /api/waitlist` answers 501; HTTPS and HSTS are the Worker's (`npm run dev`
below runs the real one).

## The browser harness and the sweep

Both use an **already installed** `playwright-core` and Chrome; no browser
dependency is added to this package. Serve `public/` with the preview and the
repository root on a second loopback origin, then run from the repository root:

```sh
PLAYWRIGHT_MODULE=/absolute/path/to/playwright-core \
SITE_URL=http://127.0.0.1:15311 \
PROTOTYPE_URL=http://127.0.0.1:15310/design/prototypes/site \
node site/tools/verify.mjs
```

It writes both versions at 1440 × 900, 1024 × 768 and 390 × 844 in default
and reduced-motion modes, plus measured geometry and the Figure 2 occlusion
controls, to `/tmp/cohdl-site-review/revision` (`REVIEW_OUT` overrides that location).
The implementation evidence and deliberate differences are in
[`review/phase-one.md`](review/phase-one.md). The per-page blocks run on every
page of the tree (58); the 43 converted in Phase 4 have no prototype and skip
only the three prototype comparisons.

The Phase 4 sweep is the same script with `--sweep`, against a preview of
its own started with `--log` (the preview then records every request it
receives; without `--log` the sweep refuses to run). A case is judged from
both logs: the server's, which sees what a page sends as it unloads, and the
browser's, which sees what the browser answers itself (a service worker). A
request either saw is the case's. The closing lines say how far the two
disagree, and the server's count can only be wrong upward, by whatever
someone else asks the same preview. An old sheet the preview receives
outside every case window fails the run by name. Neither log sees a
keepalive sent at `pagehide` that a root service worker answers, and the
tree serves no worker (`review/phase-four.md`, "Known, and not green").
Use a port nobody else is clicking:

```sh
node site/tools/preview.mjs --log --port 15312
PLAYWRIGHT_MODULE=/absolute/path/to/playwright-core \
SITE_URL=http://127.0.0.1:15312 node site/tools/verify.mjs --sweep
```

It asks the preview the thirteen measured addresses (`served: 13 of 13 as the
Worker answers`), then opens the 141 cases of `design/tools/phase4-cases.txt`
and prints one line a case, the faults under a failing one, the COUNT lines
and `sweep: N of 141 cases ok; …`. Pictures, one a case, go to
`$REVIEW_OUT/sweep/`. Its controls — each spoils a copy of the tree or of the
preview's answers one way and wants the sweep to fail for the reason written —
are `node site/tools/sweep-controls.mjs`, held entry for entry to
`tools/sweep-controls.txt`.

## Local development

```sh
npm install
npm run db:init:local     # create the waitlist table in the local D1
npm run dev               # https://localhost:8788
```

`npm run dev` deliberately serves **https**. `wrangler dev` presents requests
using the hostname from the `routes` block (`cohdl.org`), not `localhost`, so
the Worker's loopback exemption never applies locally and a plain-http dev
server would be caught by the http→https redirect and loop. Your browser will
warn about wrangler's self-signed certificate; that is expected.

## First deploy

The `cohdl-site` D1 database already exists and its id is in `wrangler.jsonc`
(wrangler provisioned it on 2026-08-12), but it is still empty:

```sh
npm run db:init                          # create the waitlist table remotely
npx wrangler secret put IP_SALT          # any long random string
npm run deploy
```

Recreating it from scratch elsewhere means `npx wrangler d1 create cohdl-site`
and pasting the printed id over `database_id`.

`IP_SALT` is optional but recommended: it salts the SHA-256 that stands in for
the client IP. Without it a constant fallback is used, which still avoids
storing raw addresses but is weaker against an offline guess of which IPs
signed up.

The `routes` block claims `cohdl.org` and `www.cohdl.org` as custom domains,
so the zone must exist on the Cloudflare account; wrangler provisions the DNS
records and certificates itself.

## The waitlist (retired form, live data)

The pre-release landing page carried a signup form; it was removed with the
v0.3.0 open-source release, so nothing on the site posts to
`POST /api/waitlist` any longer. The endpoint and the D1 table
are kept as they were (the form's script, `js/main.js`, which no page loaded, was
removed in Phase 4) — the endpoint still behaves correctly if hit directly
(strict shape check, idempotent insert, no enumeration oracle, honeypot,
5/IP/hour rate limit, salted IP hash) — because the collected addresses are
still owed their one promised announcement email.

Reading the list for that send:

```sh
npm run waitlist:count
npm run waitlist:export     # email, created_at, source as JSON
```

The `source` column holds the `?ref=…` attribution captured while the form
was live. Once the announcement has gone out, the endpoint, `schema.sql` and
the D1 binding can all be deleted together (`js/main.js`, the form's script,
is already gone).

## CI

The root workflow's `site` job typechecks the Worker and builds its bundle
with `wrangler deploy --dry-run`. Deploys are manual and need no credentials
in CI.
