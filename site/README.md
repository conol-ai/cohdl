# cohdl.org

The CoHDL project site: landing page, documentation, blog, use cases, and hiring.
(The pre-release waitlist form is gone from the landing page since the v0.3.0
open-source release; the Worker endpoint and D1 table remain so the collected
addresses can be exported for the promised one-time announcement.)

The site is static HTML built by [Eleventy](https://www.11ty.dev/) from
`content/` into `dist/`, plus one small Worker. The Worker fronts every request
so HTTPS, HSTS and the CSP are enforced in code rather than in zone settings,
and anything that is not `/api/*` falls through to Workers Assets
(`auto-trailing-slash`, so `/docs/` serves `docs/index.html`). Nothing is
rendered in the browser and no script is needed to read a page.

```
content/             the pages: a literal HTML body under front matter, one file a page
  index.html         landing (its hero is front matter: it sits in the cover, before main)
  docs/              docs index + the seven guides, one directory per page
  docs/spec/         the language specification — GENERATED, do not hand-edit
  docs/rfcs/         RFC index + one page per RFC — GENERATED, do not hand-edit
  blog/              one directory per post; index.njk and feed.njk are made from them
  use-cases/         use-case index + openmicrokbd/ case study
  hiring.html, 404.html, sitemap.njk
_includes/layouts/   base, home, index, guide, record, post, case
_includes/partials/  head, masthead, nav, footer, title, docs-nav, pager, postmeta, analytics
_data/site.json      origin, navigation, analytics id, feed metadata
_data/docsNav.json   the documentation sidebar's three groups, and the guides' reading order
_data/headStyles.json  the order of the tags in <head>, by name
eleventy.config.mjs  the build: collections, filters, and what it refuses
highlight.mjs        syntax colour for code samples, added by the build
public/              copied to dist/ as it is: css, fonts, js, img, favicon, og.png, robots.txt
  css/tokens.css     the design tokens cohdl.org and the registry share (frozen)
  css/system.css     the component layer both surfaces share (frozen)
  css/site.css       the rules of this site's pages, on top of the two
  js/site.js         the clipboard button (home and getting started)
  js/analytics.js    the gtag bootstrap, so the CSP needs no inline script
dist/                the built site. Ignored by git; never edit it
src/worker.ts        security headers + POST /api/waitlist
schema.sql           the D1 waitlist table
```

The registry imports `public/css/tokens.css` and `system.css` from here
directly, so it builds without this site being built.

```sh
npm ci --prefix site
npm run build --prefix site       # empties site/dist, then writes all of it
npm test --prefix site            # build, static contracts, collections (needs python3)
npm run preview --prefix site     # build, then http://127.0.0.1:15311
```

Every page links `css/tokens.css`, then `css/system.css` and `css/site.css`,
and nothing else. The pages work without JavaScript. Only home and getting
started load `js/site.js`, which progressively exposes a clipboard button when
the API is available. The build colours code samples
(below); their text and units must come from real compiler output.

## Writing a page

A page's body is published as it is written. It is never run through a template
engine, so a code sample may hold any braces it needs; escape `&`, `<` and `>`
as in any HTML. The layout makes everything around the body: do not copy a
masthead, sidebar, pager or footer into it. Files that end in `.njk` (the blog
index and the two XML files) are templates.

| Front matter | What it does |
|---|---|
| `layout` | `layouts/index.njk` (a table of things), `guide.njk` (sidebar and article), `post.njk`, `case.njk` (article and facts), `record.njk` (generated), `home.njk`, or `base.njk` (the head alone) |
| `heading` | The `h1`, and `og:title` unless `ogTitle` is given |
| `title` | `<title>`. Left out, it is the heading and `— CoHDL` |
| `description`, `ogDescription` | The meta description, and the social one if it differs |
| `ogType`, `twitterCard`, `image` | `website`, `summary` and no image unless given. `image` has `path`, and optionally `width`, `height`, `alt` |
| `section` | Which masthead link is current: `docs`, `blog`, `hiring`. `docs/` and `blog/` set their own |
| `lede` | The paragraph under the heading, as HTML. `ledeLine` is the same as plain text on one line |
| `headExtra` | Anything else in the page's head, as HTML |
| `crumb` | The way up: a list of `label`, with `href` or `mono` |
| `preloadMono`, `scripts` | Preload the mono face (for code above the fold); deferred scripts |
| `sitemap` | `order`, `priority` (quoted) and `changefreq`; or `false`. A page with neither stops the build |
| `pager` | `prev` and `next`, each `href` and `label`. A guide's comes from `docsNav.json` |
| `facts` | The margin of a post or case: `term`, `value` as HTML, `mono: true` for an identifier |
| `noindex`, `permalink` | The 404's `robots`; an output name that is not the source's (`hiring.html`, `404.html`) |
| `headStyle`, `ledeIndent`, `endGap` | Source layout only, for pages published before the build. Leave them out of new pages |

A code sample says what language it is in, and the build colours it:

```html
<figure class="code"><pre data-lang="console" tabindex="0" aria-label="Code sample"><code>$ cohdl check .
  No errors found.</code></pre></figure>
```

`data-lang` is `cohdl`, `toml`, `json`, `csv`, `sh` (commands alone), `console`
(commands after `$ ` with what they print, or a diagnostic), `rust`,
`typescript`, `lua`, or `text` for what has no syntax. A sample without one, in
an unknown one, or in one that matches nothing in it stops the build. The
attribute is not published. Write no spans yourself: the older samples that
have `k`/`t`/`u`/`s`/`c` spans keep them as written. In the design record the
language is the Markdown fence's (`FENCES` in `gen_design_docs.py`).

“On this page” is made from the article: every `<h2 id="…">` in it, in order.
The canonical and social addresses are made from the page's route.

- **A guide**: `content/docs/<name>/index.html`, layout `guide.njk`, and its
  link in `_data/docsNav.json` with `"guide": true`; the sidebar on every
  guide and the pagers of its neighbours follow. The documentation index's
  table is written by hand: add its row.
- **A post**: one file, `content/blog/<slug>/index.html`, and nothing else. The
  index, its count, the feed and the sitemap are made from it:

  ```yaml
  ---
  layout: layouts/post.njk
  heading: "CoHDL 0.12.0: What It Is Called"
  description: "The meta description."
  kind: release                          # the index's last column; or essay
  release: v0.12.0                       # releases only
  published: "2027-01-15T00:00:00Z"      # quoted, UTC
  blurb: "The index row, as plain text."
  summary: "The feed's summary, as plain text."
  lede: |-
    The paragraph under the title, as <strong>HTML</strong>.
  ---
  ```

  `modified` (when it is revised) moves the feed's and the sitemap's dates.
  `author` is Tony Huang unless given. Two posts published at one instant each
  need a `tieOrder`, lowest first. `articlePublished` exists for four early
  posts whose page and feed were published with different times.
- **Any other page**: a file at its address, a layout, `sitemap`, and a link to
  it from somewhere a reader starting at home can get to.

## The design record

The specification and RFC pages are bodies with front matter written from
`docs/design/` by one command, run from the repository root, and committed:

```sh
python3 -I site/tools/gen_design_docs.py --pinned design/tools/phase4-generator-sources.txt
python3 -I site/tools/gen_design_docs.py --pinned design/tools/phase4-generator-sources.txt --check
```

`--pinned` holds six pages at the older source revisions they were published
from (the site converts and does not re-publish; `design/phase-four.md` section
1). It reads them with `git show`, so it **needs full history**: in a shallow
clone it stops, and never uses the newer text instead. `--check` writes
nothing; it names every page that is missing, extra or edited by hand, and is
`npm run check:record`. Leaving `--pinned` out would re-publish the six, and is
allowed only with `--out DIR`, into a scratch directory. For a new RFC, add its
filename and one-line summary to that script's lists first. Building the site
needs neither Python nor git: the fragments are in the tree.

## Tests

```sh
npm run build --prefix site
node site/tools/test-highlight.mjs          # each language's colours, and what is refused
python3 -I site/tools/test_static.py        # the built tree's contracts
python3 -I site/tools/test_collections.py   # a post added and removed; pages the build refuses

# These need full history and read site/dist. The loop stops at the first that fails.
(set -e
 python3 -I site/tools/check_bytes.py       # the move to a build, against the bytes served before it
 for gate in words skeleton markup; do python3 -I design/tools/phase3_oracles.py "$gate"; done
 python3 -I design/tools/phase4_controls.py end          # all of phase 4's, each held to its closing line
 python3 -I design/tools/phase4_since_controls.py)
```

The oracles' pins are phase 3's and 4's own and are not rewritten. What has been
published since on purpose is written beside them, in `phase3_oracles.py`:
`SINCE_POSTS`, a post and the commit it was published in, `SINCE_LINK`, a
pinned link and the address it has now, and `SINCE_FOOT`, the Discord invite
that ends every footer. The oracles require exactly those and
refuse any other page or change; `--historical` reads the pins alone, and today
fails by naming those three. A new post goes into `SINCE_POSTS` only if it was
published somewhere it can be compared with. One written here first has nothing
to be compared with, and these gates, which prove two finished conversions, will
name it. A change to the sheets is written out in `check_bytes.py`, as the post
layout is in `LAYOUT`. The syntax colour is its default step, `syntax`: take the
build's spans out and a page must be the bytes it was. The earlier modes still
describe the earlier trees.

## Looking at it locally

```sh
npm run build --prefix site
node site/tools/preview.mjs          # http://127.0.0.1:15311 (Ctrl-C stops it)
```

It serves `dist/` as last built (`--root DIR` serves another tree) and does not
rebuild; `npm run dev` below does.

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
dependency is added to this package. Serve `dist/` with the preview and the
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
page of the tree (59, of the 87 files served); the 43 converted in Phase 4 have no prototype and skip
only the three prototype comparisons. A post added since is found by the same
walk and joins the article checks; the declared totals of the baseline stay
written down, and what an added page must add is written beside them.
`--registration` prints both totals without a browser and fails if they differ.

The pages carry the real Google Analytics tags. The harness answers those two
origins itself, with an empty success, so a review neither counts as a visit
nor waits on a third party; the page's policy still judges each request, and a
request to any other origin fails the page (`REVIEW_ANALYTICS=live` lets the
real ones through).

On a slow machine, run it in parts and add them up:

```sh
for k in 1 2 3 4; do node site/tools/verify.mjs --shard $k/4 & done; wait
node site/tools/verify.mjs --merge 4      # the verdict: every block once, the whole total
```

Each part records a digest of the tree it judged, and parts of two builds, or
two addresses, do not add up: give every commit a `REVIEW_OUT` of its own.

`REVIEW_SCREENSHOTS=0` skips the pictures and no assertion.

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

Wrangler builds the site before it starts, and again when anything in
`content/`, `_includes/`, `_data/`, `public/`, `eleventy.config.mjs` or
`highlight.mjs` changes.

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

## CI and deploys

The root workflow's `site` job typechecks the Worker, checks the generated
record against `docs/design/` (with full history), builds the site, runs the
highlighter, static and collection tests, and builds the Worker with `wrangler deploy
--dry-run`. It needs no credentials.

**Merging to `main` deploys.** Cloudflare Workers Builds deploys every push to
`main` to production. `wrangler.jsonc` names the site's build, so `wrangler
deploy`, `wrangler dev` and a dry run all write `dist/` themselves, from a
clean checkout with the packages installed; no build step is set by hand
anywhere else. The build uses Node only.
