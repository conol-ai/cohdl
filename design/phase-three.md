# Phase 3 — the old sheet's last pages

Specification, 9 December 2026. Base: `redesign/site-registry` at `2077ae12`
(called `BASE3` below). This is the design; nothing here is built yet.
Section numbers refer to [`DESIGN.md`](../DESIGN.md); row names (`L4`, `R2`,
`A3`) refer to the Phase 3 section of
[`DESIGN-CHECKLIST.md`](../DESIGN-CHECKLIST.md).

Phases 1 and 2 converted six site pages and three registry routes. Everything
else still renders from the sheets the redesign was meant to replace. This
phase converts the pages a reader reaches in one click from a converted one,
and closes the mechanism that let them stay behind unnoticed.

## 1. What is in the phase

| Surface | Pages | Old sheet today |
| --- | --- | --- |
| Registry | `/account`, `/docs`, `/request`, `/admin`, `/admin/requests`, the not-found page, the route-error panel | `registry/src/ui/styles.css` (4,593 lines) and `lands.css`, loaded by path |
| Site | nine posts under `site/public/blog/` (`cohdl-0-5-0` to `cohdl-0-10-0`, and the essay) | `style.css` and `prose.css` |

Two corrections to the scope as it was reported:

- **It is seven registry surfaces, not five.** `/admin/requests`
  (`routes.tsx:1109`) is a route of its own and takes the same path through the
  seam. The route-error panel (`RouteErrorPanel`, `routes.tsx:73`) is the
  router's default error component; it is written in the old components and
  can appear on any route, converted or not.
- **The posts are not the same class of page as the routes, but they belong
  here anyway.** A legacy registry route is an old body inside the new header
  and footer. An old post is an old page entire: old masthead, old footer, old
  sheet. They belong in this phase for a different reason: the blog index is
  converted, every row of it links to a post, and nine of those ten links land
  on the old site. The template already exists (`design/prototypes/site/post.html`)
  and has been applied once.

Not in the phase: the other 43 site pages that still link `style.css` (listed
in section 8, with what holds them in place meanwhile).

## 2. The seam

`RegistryLayout` decides which sheet a route gets by reading the path:

```
registry/src/ui/registry-pages.tsx:37
const legacy = !["/", "/packages"].includes(pathname) && !pathname.startsWith("/package/");
```

The test names the converted routes and treats **everything else** as legacy.
A route added tomorrow is legacy without anyone deciding so: it is wrapped in
`.legacy-page` (`:64`) and an effect appends two stylesheet links to the
document (`:42-48`, the `?url` imports at `:1-2`). Nothing fails. That default
is the defect. Converting seven surfaces and leaving it in place leaves the
next route exactly where these seven were.

### What replaces it

**One shell for every route, and no path test anywhere in it.** The shell is
already shared (`.bar`, `main`, `.rfoot`); what goes is the branch.

1. `RegistryLayout` renders `<Outlet />` directly inside `main`. No `legacy`
   constant, no `.legacy-page` wrapper, no effect that touches `document.head`,
   no `?url` import. The layout does not read the path to decide anything
   about style.
2. The registry has **one place that imports a stylesheet**: `main.tsx`, three
   imports in order (`tokens.css`, `system.css`, `registry.css`). No other
   file under `registry/src/ui` imports CSS in any form, and no file creates a
   `link` or `style` element.
3. A page's layout is a class on the page's own root element, chosen by the
   component that renders it. The route table carries paths and components and
   nothing about appearance.

### What stops the next route from landing on the old sheet

In order of how early each one catches it:

| Guard | Catches | Row |
| --- | --- | --- |
| There is no second sheet to load. Once nothing loads `styles.css` it is deleted, in a commit of its own. | Everything, permanently | L6 |
| A static test: three CSS imports, all in `main.tsx`; no `?url` CSS import; no `createElement("link")` or `createElement("style")` under `registry/src/ui`. | Someone rebuilding the side door | L1, L2 |
| The build emits exactly one `.css` asset. Today it emits three (`index-*.css`, `styles-*.css`, `lands-*.css`). | A second sheet arriving by any import route | L3 |
| The sweep reads the route table out of `routes.tsx` and visits every route. A route it has no entry for is a failure that names the route. | A new route nobody looked at | L4 |

The fourth is the one that answers "silently". The sweep does not keep its own
list of routes to visit; it keeps a list of *example URLs and states per route
pattern*, and compares the patterns it knows against the `path:` literals in
`routes.tsx`. A pattern in the file with no entry in the sweep fails the run.
Adding a route therefore means adding its sweep entry, which means someone
looked at it under the new sheet.

### The order of work

The old sheet dies only when nothing loads it, and the sweep is what proves
nothing does. So:

1. Write the sweep first. Run it on `BASE3`. It must fail on six paths and
   name them, and pass on three (L5 a). That run is the control; record it.
2. Convert the seven surfaces. `styles.css` and `lands.css` are not edited at
   any point: `git diff BASE3 -- registry/src/ui/styles.css registry/src/ui/lands.css`
   stays empty until step 5.
3. Remove the seam.
4. Sweep green on every route and state.
5. Delete `styles.css` and `lands.css` in one commit that changes nothing
   else. Its message states three numbers: boxes measured across the sweep
   before the deletion, boxes measured after, boxes changed. The third is 0.

The harness has three blocks that assert the seam exists
(`registry/tools/verify.mjs:547-566`, "preserves canonical shared shell" for
`/account`, `/docs` and `/admin`: each waits for `.legacy-page` and for an
`@scope (.legacy-page)` rule). They were right for Phase 2 and are wrong after
step 3. They are retired in the same commit that removes the seam, and
`DECLARED_TOTAL` moves in a commit whose message gives the count before, the
count removed and the count added.

## 3. What every converted registry page shares

These are pages, not panels. The model is the head of a package page with the
Mono taken out.

- **Frame.** `.wrap` and the twelve-column grid (§4.3). One `h1`, Sans, Section
  step (`--title-*`; Display is never used in the registry, §3.1), starting at
  column 1. Under it at most one sentence in Body `--tx-2`, capped at
  `--measure`. Then the content, `--space-block` below.
- **Columns.** Text and forms take columns 1–6. A second column, when a page
  has one, is 9–12 (§4.3, "margin note, aside, facts"). Nothing is centred;
  nothing floats in the middle of the page.
- **No box round the content.** A form, a state or a section sits on the page
  ground. The only filled or edged things are a field, a button, a chip, a
  code block, an install strip and a dialog.
- **Title.** `<what the page is> — CoHDL registry`, as the converted routes
  write it (`registry-pages.tsx:99`). The old `usePageTitle`
  (`routes.tsx:46-48`, "· CoHDL Registry") goes.
- **States use the three existing forms and no fourth.** Empty §5.13, loading
  §5.14, error §5.15. `Loading` and `ErrorState` already implement the last
  two (`registry-pages.tsx:76`, `:83`); export and reuse them.
- **Being signed out is not an error, and neither is being refused.** Red says
  "this failed" (§2.3). A signed-out visitor on `/admin` and a signed-in one
  without the right are both told so in a sentence with one link (the §5.13
  form). `role="alert"` and `--bad` are for a request that failed.

### What these pages must not become

Each of these is in the old pages today. The ban is named so a gate can cite it.

| Not this | Ban | Where it is now |
| --- | --- | --- |
| An uppercase tracked label above a heading | §8 ban 1 | 25 `eyebrow`s: `routes.tsx` 18, `component-requests.tsx` 6, `components.tsx` 1 |
| A wash, a glow, a coloured button shadow | ban 3 | the sign-in page's blue ground; `box-shadow: rgba(38,133,211,.16) 0 9px 24px` on its button |
| A floating rounded panel | ban 4, §5 (square corners) | `auth-card`, `content-panel`, `identity-card` |
| Numbered steps as ornament | ban 6 | `step-number` `01`–`06` on `/docs` |
| A grid of like boxes | ban 7 | `namespace-grid` (three), `account-grid`, `request-admin-list` of `request-admin-card`s |
| A second palette | ban 10 | every blue on these pages |
| System-font headings | ban 11 | the 70 px `ui-sans-serif` `h1` on `/account` |
| An icon standing for a word | ban 13, §5.5, §5.13 | `Icon` (`hash`, `shield`, `cube`, `search`, `terminal`, `check`, `external`), `BrandMark` inside the content, `identity-avatar` |
| A slogan | ban 14 | "Welcome back.", "Start publishing hardware libraries.", "Ship a trusted hardware library.", "Tell us what’s missing", "Access your account", "Create your identity"; the three-item benefit list on sign-in |
| A frame round nothing | ban 15 | `identity-proof` ("Session protected") |
| Skeleton rows | §5.14 | `LoadingRows` |
| Anything the API does not return | ban 16 | (a guard: no list of existing tokens, no last-seen dates, no counts the endpoints do not give) |

Old components that do not survive on these routes: `StatePanel`,
`LoadingRows`, `TierBadge` (a neutral chip, §5.5), `CommandBox` (the install
strip, `.cmd`), `Icon`, `BrandMark` in content, `PackageCard`, `PartCard`.
`apidocs.tsx:29` and `lands.tsx:10` also import `Icon`, `StatePanel` and
`SupplierBindings` — old-sheet components on a route that is already converted
and does not load the old sheet. Each remaining use is either removed or shown
to be styled by `registry.css` (R8); the deletion in step 5 may not be the
first time anyone finds out.

### Three additions to §5

`DESIGN.md` has a search field and no form. These three live in `registry.css`
(`system.css` stays byte-identical) and are folded into §5 when the phase
passes its gate.

**Labelled field.** A `label` in the Label step, `--tx-2`, one hair
(`--space-hair`) above its control. The control is `.field` (42 px, `--s1`,
`inset 0 0 0 1px var(--line-2)`, `--line-3` on focus-within, §5.16 ring on the
input). Fields are one line (`--lh`) apart. Help or error is one Small line a
hair below the control. Every field is required unless its label ends
"(optional)"; no asterisk. A placeholder is an example of the format and is
used only where the format is not obvious (a part number, a URL); it is never
the label. An identifier is typed in Mono (part number, namespace); language
in Sans. **Error:** the control's edge becomes `--bad`, the line below says
what is wrong in Small `--bad`, the input carries `aria-invalid="true"` and
`aria-describedby` pointing at that line.

**Text area.** The same ground and edge; padding `var(--q) 0.75rem`; Body;
height a whole number of lines, five to start; `resize: vertical`.

**Dialog.** A native `dialog` opened with `showModal()`. Ground `--s1`, edge
`inset 0 0 0 1px var(--line-2)`, `--shadow` (it overlaps another surface, the
one case §5 allows), square, at most five columns wide, padding `--lh`. The
backdrop is `color-mix(in srgb, var(--bg) 70%, transparent)` with no blur
(ban 4). Content: an `h2` in Sub that names the object ("Revoke `@ti/*` from
`a@example.com`?"), one Body sentence saying what will happen, then two
secondary buttons: "Cancel" and the action spelled out ("Revoke @ti/*").
**Neither is primary.** Copper means "press this" (§2.2), and a revocation is
not the recommended action. Focus starts on Cancel; Escape cancels; a failure
is a §5.15 block inside the dialog, which stays open.

## 4. The routes

Each state has a name. The sweep visits every one at 1440 × 900, 1024 × 768
and 390 × 844 (L4, R4). Session and data states are produced by answering
`/api/me`, `/api/config` and the admin endpoints inside the harness, with the
shapes in `registry/src/ui/api.ts`; nothing is sent to production and no write
leaves the browser.

### 4.1 `/account`

**For:** getting a publisher a token for `cohdl login`, and telling them
which names they may publish under. Signed out, it is the way in.

**Signed out.** `h1` "Sign in" (or "Create an account"). One sentence: what an
account is for. The form in columns 1–5: Email address, Password, the primary
button. In create mode, one help line under the password ("At least 8
characters."). Under the form, one Small paragraph: the password signs in to
this site only; the CLI uses a token created after signing in. Then the
switch: "Create an account" / "Sign in".

- The switch is a **link** (§5.7), not a button dressed as text: it changes
  what the page is, so it changes the URL (`/account?mode=signup`; sign-in is
  the default and is omitted), and Back returns.
- No pitch column, no benefit list, no mark above the form, no panel round it.

**Signed in.** `h1` "Account". A facts line under it, as a package head has:
the account's email in Mono, its tier as a neutral chip (`official`, `brand`,
`contrib`), and a secondary "Sign out" button. Then two sections, stacked in
columns 1–8, in this order:

1. `h2` "CLI tokens". One paragraph (a token is shown once; the registry keeps
   only its hash). The primary button "Create CLI token" — the page's one
   primary. For an official account, a second paragraph and a secondary
   "Create admin token". After a token is made: the token in an install strip
   (`.cmd`, with its Copy button, §5.6), a `--warn` chip "shown once" beside
   its label, the sentence "Copy it now. It is not shown again.", and a second
   strip with the command to run next. The region is `role="status"`.
   There is **no list of existing tokens**: the API has none to give (ban 16).
2. `h2` "Namespaces". A reading table (§5.1): row heading the namespace in
   Mono (`@contrib/*`, `@ti/*`, "bare names"), one cell saying who may publish
   there, the tier chip right-aligned. Not three boxes. An account with no
   manufacturer namespace gets one more sentence and a link to the publishing
   guide.

| State | What shows |
| --- | --- |
| `account/checking` | `h1` "Account"; nothing for 300 ms, then "Loading your account…" (§5.14) |
| `account/check-failed` | §5.15: "Could not check your session", the message verbatim, "Try again" |
| `account/sign-in` | the sign-in form |
| `account/create` | the create form (`?mode=signup`) |
| `account/submitting` | button reads "Signing in…" / "Creating account…", disabled |
| `account/sign-in-failed` | §5.15 under the button, the server's message verbatim; no "Try again" (the form is the retry) |
| `account/unavailable` | `/api/config` failed: §5.15 "Sign-in is unavailable", "Try again" refetches it; the submit button is disabled |
| `account/contrib` | signed in, `@contrib/*` only |
| `account/brand` | signed in, one manufacturer namespace |
| `account/official` | signed in, official: bare names, the admin-token paragraph and button |
| `account/token` | a CLI token revealed |
| `account/token-admin` | an admin token revealed, with its expiry |
| `account/token-failed` | §5.15 under the buttons |
| `account/sign-out-failed` | §5.15 under the facts line |

Empty does not apply: the namespace table always has the `@contrib/*` row.
Permission-denied does not apply: every signed-in account may see itself.

### 4.2 `/docs` (the nav's "Publish")

**For:** telling a publisher the six steps from an account to a published
version, and what a consumer then pins.

A reading page in the registry's reading column (`.detail--read`, from column
4, capped at `--measure`), with the list of its six sections in the margin
(`.side`, columns 10–12) as plain links. `h1` "Publishing a package".

- Six `h2` sections in their present order (access, namespace, manifest,
  documents, publish, consume). The order is the sequence; the headings carry
  it. **No numerals** set beside them (ban 6) and no label above them (ban 1).
- The three namespace tiers are a **reading table** (§5.1), three rows: the
  form of the name in Mono, who may publish it, how that is established. They
  are three boxes today, which is ban 7 to the letter.
- The manifest is a code block (§5.8) with a file bar reading `cohdl.toml`. It
  is a manifest that would publish: it has `license`, which the registry
  requires (ban 16).
- Each command (`cohdl login`, `cohdl publish`, `cohdl add <name>@<version>`)
  is an install strip.
- Every heading says what the step is. "Ship a trusted hardware library." goes
  (ban 14).

| State | What shows |
| --- | --- |
| `docs` | the page |

The page is static: it makes no request, so loading, error, empty, signed-in,
signed-out and permission-denied do not apply. It is identical for everyone.

### 4.3 `/request`

**For:** letting anyone, signed in or not, ask for a part the registry does
not have.

`h1` "Request a component". One sentence. The form in columns 1–6:
Manufacturer and Part number side by side (3 + 3 columns; stacked at ≤ 47rem),
Datasheet URL, "Description (optional)" as a text area. The part number is
typed in Mono. The primary button "Submit request"; beside it a plain link
"All packages". `?part=` fills the part number, as now.

After a request is accepted the form is **replaced** by what was recorded: the
manufacturer and the part number (Mono), a chip (`received` in `--ok`, or the
neutral `already requested`), one sentence, a secondary "Request another
component" and the "All packages" link. No panel, no tick. Focus moves to the
result, which is `role="status"`.

| State | What shows |
| --- | --- |
| `request/form` | the empty form |
| `request/prefilled` | `?part=TPS63070RNMR`: the part number filled |
| `request/invalid` | the server named fields: each has its error line (section 3); one §5.15 block above the button says how many |
| `request/submitting` | "Submitting…", disabled, `aria-busy` on the form |
| `request/failed` | §5.15 under the button, message verbatim |
| `request/unavailable` | `/api/config` failed: §5.15 "Component requests are unavailable", "Try again"; the button is disabled |
| `request/received` | the result, chip `received` |
| `request/duplicate` | the result, chip `already requested` |

Signed-in, signed-out and permission-denied do not apply: the page asks for no
session. Empty is the form itself.

### 4.4 `/admin`

**For:** an official account granting or revoking a manufacturer namespace
for a publisher.

`h1` "Registry administration". Under it, tabs (§5.4) as a `nav` of two
links, "Publishers" (`/admin`) and "Component requests" (`/admin/requests`),
with `aria-current="page"`. Then the registry's list-and-detail split (§4.3,
3 / 9):

- **List (3 columns).** A small search field (`.field--sm`) over an item list
  (§5.12) of account emails in Mono. Selected is ground `--s2` with
  `aria-current="true"` and no stripe (ban 4). When the server truncates, one
  Small line says so ("Showing the first 100 accounts.").
- **Detail (9 columns).** `h2` the selected email. A one-field form: label
  "Namespace to grant", a Mono input, a help line stating the rule (letters,
  digits, underscores and hyphens; not starting with a hyphen — it is in a
  `title` tooltip today, where nobody reads it), and the page's one primary
  button, "Grant". Then a data table (§5.3) of the account's claims: namespace
  (`@ti/*`, Mono, row heading), state as a chip (`verified` in `--ok`; neutral
  `reserved`), and a secondary button ("Revoke", or "Grant" on a reserved
  row). Revoke opens the dialog of section 3.

At ≤ 47rem the list comes first, the detail below it.

| State | What shows |
| --- | --- |
| `admin/checking` | `h1`; "Loading your session…" after 300 ms |
| `admin/check-failed` | §5.15 "Could not check your session", "Try again" |
| `admin/signed-out` | one sentence and a "Sign in" link to `/account` (§5.13). No tabs, no list, no red |
| `admin/denied` | signed in, not official: one sentence naming the account, and a link to `/account`. No tabs, no list, no red |
| `admin/loading` | tabs and frame; "Loading accounts…" where the list will be |
| `admin/load-failed` | §5.15 in the list column, "Try again" |
| `admin/none-selected` | list; the detail is one sentence ("Select an account to see its namespaces.") |
| `admin/no-match` | the list is one sentence naming the search text |
| `admin/selected` | the detail with at least one verified and one reserved claim |
| `admin/selected-empty` | the detail; where the table would be, "This account has no manufacturer namespace." |
| `admin/confirm` | the revoke dialog open |
| `admin/revoke-failed` | §5.15 inside the dialog |
| `admin/updated` | after a grant or revocation: one line, `role="status"`, with an `updated` chip and the server's sentence |

### 4.5 `/admin/requests`

**For:** an official account working through the queue of requested parts.

`h1` "Component requests"; the same two tabs. A filter line: a small search
field, and a segmented control (§5.6, secondary buttons with `aria-pressed`)
for Open / Resolved / All. The sort, a `select` today, is a second segmented
control. Then a **data table** (§5.3), one row a request: part number (Mono,
row heading), manufacturer, description, datasheet (a link whose text is the
host), times requested, last requested, state chip (neutral `open`,
`resolved` in `--ok`), and a secondary "Resolve" or "Reopen". No row action is
primary: there are as many as there are rows.

It is a list of cards today, each with the manufacturer as an eyebrow over the
part number. Many like boxes of words are a table (ban 7), and the eyebrow is
a column.

At ≤ 47rem each row becomes a block, as §5.1 describes.

| State | What shows |
| --- | --- |
| `admin-requests/checking` | as `admin/checking` |
| `admin-requests/check-failed` | as `admin/check-failed` |
| `admin-requests/signed-out` | as `admin/signed-out` |
| `admin-requests/denied` | as `admin/denied` |
| `admin-requests/loading` | tabs, filter line; "Loading requests…" |
| `admin-requests/load-failed` | §5.15, "Try again" |
| `admin-requests/empty-open` | "No open component requests." |
| `admin-requests/empty-filter` | "No request matches these filters." and a secondary "Clear filters" |
| `admin-requests/list` | the table, with open and resolved rows |
| `admin-requests/update-failed` | §5.15 above the table |
| `admin-requests/updated` | one `role="status"` line, as `admin/updated` |

### 4.6 Not found

**For:** saying the address matches nothing, and giving the way back.

`h1` "Page not found". One sentence with the path in Mono ("`/login` is not a
page on the registry."). One link, "All packages", to `/`. That is the §5.13
form exactly: no icon, no panel, no primary button, nothing centred.

| State | What shows |
| --- | --- |
| `not-found` | the page, reached at `/login` |

### 4.7 The route-error panel

**For:** the case where a route throws while rendering. It can appear on any
route, so it is written once, in the new components.

§5.15: "This page failed to render", the error's message verbatim, a secondary
"Reload". It keeps the shell.

| State | What shows |
| --- | --- |
| `route-error` | the panel, produced by a route made to throw in the harness |

That is 14 + 1 + 8 + 13 + 11 + 1 + 1 = **49 states**. The sweep's count of
states visited must equal the number of rows in these tables (R4).

## 5. The posts

One template, the one `cohdl-0-11-0` already uses, applied to nine files. The
site has no build step and keeps none: "template" means nine hand-written
files with the same skeleton, and A2 checks that they have it.

### The skeleton

```
header.mast                       the site masthead, as on every converted page
main
  div.wrap.grid.head
    p.head__meta                  Blog / v0.10.0
    h1.t-title                    the title
    p.head__lede.t-lead           the lede (the old page-lede, word for word)
  div.wrap.grid.page.page--post
    article.prose                 the post
    dl.postmeta                   the facts
footer.foot
```

`head`: `tokens.css`, `system.css`, `site.css`, in that order, and no other
sheet. The analytics pair unchanged. `<title>` is `<the h1> — CoHDL` on all
ten. `canonical`, the `og:` set and `article:published_time` on all ten (four
lack the last today: `cohdl-0-5-0`, `-0-6-0`, `-0-7-0` and the essay).

### What makes a post a post, and not a docs page

A docs page is consulted; a post is read once, from the top. The differences
are these and no others:

- **The text column stands alone.** It starts at column 4 and is capped at
  `--measure` (`.prose`, `site.css:327`), with nothing to its left. No section list: a post has no sections anyone returns
  to.
- **It has a date and an author, in the margin.** `dl.postmeta`, columns
  11–12, sticky: Published, Author, and for a release post Release (the tag,
  Mono). RFC and New codes appear only where the post's own text names them.
  A docs page has neither a date nor an author. Nothing is added to the margin
  that the post does not say (ban 16).
- **The crumb carries the release.** `Blog / v0.10.0`; for the essay, `Blog`
  alone.
- **Code stays inside the measure.** A code figure (`figure.code.code--tight`)
  is as wide as the text and no wider. The widening rule Gate D added is for docs pages and names `.page--post` as
  its exception (`site.css:664`). A block that does not fit scrolls, and then
  it is focusable and labelled (A6).
- **One figure at most that is not code**, a photograph or a render
  (`.fig--body`), with a one-sentence caption (§5.18).
- **No controls.** No buttons, no tabs. A command to copy is a code block.

### Mapping the old markup

| Old | New | Why |
| --- | --- | --- |
| `div.shell`, `header.masthead`, old footer | the converted masthead and footer | one chrome |
| `ol.crumbs` | `p.head__meta` | as `cohdl-0-11-0` |
| `h1.page-title` with `<br /><em>…</em>` (all nine) | `h1.t-title`, the same words on one run | no synthesised italic (§3.2 rule 4, ban 11); a break is for a Display heading (§3.2 rule 6) |
| `p.page-lede` | `p.head__lede.t-lead` | the page's one Lead |
| `p.post-meta` (author · date) | `dl.postmeta` | the facts go to the margin |
| `figure.code-figure`, `.code-file`, `.code-hint` | `figure.code`, `.code__bar` (`b` the file, `span` the state) | §5.8; no window chrome |
| `c-kw` `c-ty` `c-unit` `c-str` `c-cm` `c-at` | `k` `t` `u` `s` `c` `c` | §5.8's roles; an attribute takes the comment's colour |
| `<em>` in running text (`0-5-0:128`, `0-6-0:117`, `0-7-0:92`, `:151`) | `strong`, or nothing | §3.2 rule 4. The author's emphasis is kept as weight |
| `→` in running text (`0-6-0`: "File → Import → Netlist", "File → Import → KiCad"; `0-7-0`: "Extensions → Install Dev Extension" and the arrow after it) | `›` | not in the subset (§3.2 rule 5, Y5) |
| `div.callout` with `strong.callout-title` (the essay, `:250`) | a paragraph whose first sentence is `strong` | a box round four sentences is ban 15; the words stay |
| `blockquote` (the essay, `:150`) | `blockquote`, styled | below |
| `figure` with an inline `style` (`0-5-0`) | `figure.fit`, no `style` | P1; the CSP already discards it |

**The words do not change.** Apart from the substitutions in that table, the
text of each article after the conversion is the text before it, character for
character (A4). Headings are not improved, sentences are not tightened, and
nothing is cut. Where a heading breaks a ban, it is listed for the author and
left alone.

**Block quotation**, the one new rule `site.css` needs. Body step, `--tx`,
indented by the list indent (`1.25rem`), one line above and below. No rule
down the side (ban 4), no quotation glyph (ban 13), no italic, not the Lead
step (a page has one Lead). A quotation from someone else names its source in
a Small line below it.

## 6. The blog index

Checked against the ten posts and the feed. It is converted, it lists all ten,
and it needs no redesign. Three small things, all in this phase:

1. **Its titles are right and one post disagrees with it.** Nine rows match
   their post's `h1`, the feed entry and `og:title` character for character.
   The tenth, `cohdl-0-11-0`, is "3D **M**odels for **F**ootprints" in the
   index, the feed and `og:title`, and "3D models for footprints" in the
   post's `h1` and `<title>`. The index is not the outlier; the post is. A3
   makes the four agree for all ten.
2. **Its dates are text.** Each "Published" cell becomes a `time` with a
   `datetime`, as the posts have.
3. **"Ten posts since August 2026" is a count written by hand.** It is right
   today. A static check ties the number in that sentence to the number of
   rows and the number of feed entries (A7), so the eleventh post cannot leave
   it wrong.

SPEC.md's note stands: at about thirty rows the index gets year groups, not
pages.

## 7. For the owner

None of these blocks the implementer; each has a default.

| Question | Default if nothing is said | Why it is yours |
| --- | --- | --- |
| The nav says "Log in" to a visitor who is already signed in. Change it to "Account"? | Yes: "Account", in both states, with no session request on public pages. | It is the label you called the page by. |
| `cohdl-0-5-0` opens with the old teal mark at 200 px. Keep it? | Remove it. It shows nothing the post says, and its teal tile is the second palette. | It is your post. |
| `cohdl-0-11-0`: "3D Models" or "3D models"? | "Models", as the feed already published it. | It is your title. |
| The essay's callout sentence, "A compiler is a guardrail, not a physics oracle.", is in the "X, not Y" form ban 14 names. | Leave it: as a sentence in a paragraph it is prose, and the ban is on headings. | It is your sentence. |
| `site/public/404.html` and `hiring.html` are on the old sheet. "Hiring" is in the new masthead of every page. Add the two to this phase? | Not added. I would add them: they are two files, one click from every converted page. | It widens what you authorised. |

## 8. What is still on the old sheet afterwards

Counted on `BASE3`: 52 site pages link `style.css`. This phase converts nine.
The 43 that remain:

| Pages | Count | Note |
| --- | --- | --- |
| `docs/rfcs/` (the index, 31 RFCs, GC-002) and `docs/spec/` | 34 | written by `site/tools/gen_design_docs.py`: one generator to convert, not 34 pages |
| `docs/cli`, `editors`, `language`, `layout`, `packages` | 5 | hand-written; `docs/language` is one of the four pages Y5's `Ω` waits on |
| `use-cases/` and `use-cases/openmicrokbd/` | 2 | |
| `404.html`, `hiring.html` | 2 | section 7 |

They are not left to the same silence the registry routes were. A9 writes the
list down in `site/tools/test_static.py`: a page that links the old sheet and
is not on the list fails, and a page on the list that no longer links it fails
until the list is shortened. The number can only go down, and it is 43 at the
end of this phase.

`site/public/css/home.css` (46 KB) is linked by no page on `BASE3`. It is
already dead and is not this phase's to delete; it is noted so nobody counts
it as in use.
