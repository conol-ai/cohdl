# Phase 3 — the old sheet's last pages

Specification, 9 December 2026; revised the same day after the spec gate
(section 11 lists what changed). Base: `redesign/site-registry` at `2077ae12`
(called `BASE3` below). This is the design. It has since been built on
`implement/phase-three`; section 11 ends with what the design changed after
reading that build.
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
in section 9, with what holds them in place meanwhile).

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

The seam has six lines on `BASE3`, in three files: the four above, the scope
itself (`styles.css:2`, `@scope (.legacy-page)`), and one in the **new** sheet
(`registry.css:1250`, which names `.legacy-page` beside `.bar` and `.rfoot`).
The last is why every route's built stylesheet carries a `legacy-page` rule
today, the converted ones included.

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
   `link` or `style` element. The build already bundles those three into one
   `index-*.css`, so this needs no change to the Vite configuration.
3. A page's layout is a class on the page's own root element, chosen by the
   component that renders it. The route table carries paths and components and
   nothing about appearance.

### What stops the next route from landing on the old sheet

In order of how early each one catches it:

| Guard | Catches | Row |
| --- | --- | --- |
| There is no second sheet to load. Once nothing loads `styles.css` it is deleted, in a commit of its own. | Everything, permanently | L6 |
| A static test: three CSS imports, all in `main.tsx`; no `?url` CSS import; no `createElement("link")` or `createElement("style")`; no `legacy-page` anywhere under `registry/src/ui`. | Someone rebuilding the side door | L1, L2 |
| The build emits exactly one `.css` asset. Today it emits three (`index-*.css`, `styles-*.css`, `lands-*.css`). | A second sheet arriving by any import route | L3 |
| The registered route tree is compared with the list of cases the sweep must report. A registered route with no case fails, and is named. | A new route nobody looked at | L4 |

The fourth is the one that answers "silently", and section 3 says exactly what
it compares.

### The order of work

The old sheet dies only when nothing loads it, and the sweep is what proves
nothing does. So:

1. Write the sweep first. Run it on `BASE3`. It must fail where L5 (a) says
   and nowhere else. That run is the control; record it.
2. Convert the seven surfaces. `styles.css` and `lands.css` are not edited at
   any point: `git diff BASE3 -- registry/src/ui/styles.css registry/src/ui/lands.css`
   stays empty until step 5.
3. Remove the seam.
4. Sweep green on every case.
5. Delete `styles.css` and `lands.css` in one commit that changes nothing
   else, with the evidence L6 asks for.

The harness has three blocks that assert the seam exists
(`registry/tools/verify.mjs:547-566`, "preserves canonical shared shell" for
`/account`, `/docs` and `/admin`: each waits for `.legacy-page` and for an
`@scope (.legacy-page)` rule). They were right for Phase 2 and are wrong after
step 3. They are retired in the same commit that removes the seam, and
`DECLARED_TOTAL` moves in a commit whose message gives the count before, the
count removed and the count added.

## 3. The sweep: what it must cover, and how it knows

A sweep that visits "every route in every state" proves nothing until three
things are fixed: what the routes are, what the cases are, and how a case
knows it is on the right screen. A count cannot stand in for any of them:
fifty-two labels on the wrong screens are still fifty-two.

### The routes are the registered ones

The inventory is taken from the **registered route tree**, not from the text
of `routes.tsx`. A unit test under `npm test` imports `routeTree`, walks it,
and collects every registered route's full path; with the root's not-found
component and the router's default error component that makes ten route
identities today:

`/`, `/packages`, `/package/$`, `/account`, `/docs`, `/request`, `/admin`,
`/admin/requests`, `(not found)`, `(route error)`.

The test compares that set, by name, with the first column of
`design/tools/phase3-cases.txt`. A registered path with no case fails and is
named; so does a case for a path that is not registered. Reading `path:`
literals out of the source would miss `const ninth = "/ninth";
createRoute({ path: ninth })` entirely; walking the tree does not care how
the path was written. L5 (d) is that control.

### The cases are named

`design/tools/phase3-cases.txt` lists every case the sweep must report, one a
line: route pattern, state, viewport. It is generated from the state tables in
sections 5 and 6 of this document and nothing else
(`python3 -I design/tools/phase3_oracles.py cases` checks that the two agree).
There are **58 states and 174 cases**:

| Family | States | Cases at three widths | What is asserted |
| --- | --- | --- | --- |
| Phase 3 states (section 5) | 52 | 156 | L4, and every R row |
| Converted-route regression (section 6) | 6 | 18 | L4 only: the stylesheet and ban assertions, and the case's own identity |

The sweep prints one line per case, `<pattern> <state> <viewport> ok|FAIL`.
The gate sorts those identities and compares them with the file. A case that
is missing, extra, or reported twice fails the run; so does a state reported
under another state's name, because of the next rule.

### A case knows its screen

Each state row in sections 5 and 6 has a "Known by" cell: facts that are true
of that screen and of no other state of the route. The sweep asserts them
before anything else, and a case whose identity fails reports `FAIL` whatever
else holds. They are what makes a wrong account, a wrong list or a wrong
screen fail instead of pass.

### The state body

`main` holds the route's content **and the shell's footer**
(`registry-pages.tsx:64-70`: `footer.rfoot`, three links). Wherever a row
counts or forbids something "in the page", it means the **state body**: every
child of `main` except `footer.rfoot`. The header and the footer are the
shell's and are not counted.

### The fixtures

Session and data states are produced by answering requests inside the
harness. Nothing is sent to production and no write leaves the browser.

- **A fixture is a value of the type the client already declares** and is
  checked against it by the compiler, not by eye: `Me`, `RegistryConfig`,
  `AdminAccount`, `ComponentRequestRow` and `ComponentRequestResponse` in
  `registry/src/ui/api.ts`; the two list answers as `api.ts:615` and `:631`
  type them (`{ accounts, truncated }`, `{ requests, truncated }`); and
  `MintedToken`, which is declared in `routes.tsx:194` and not exported. It
  may move to `api.ts` so a fixture can name it, with its three keys as they
  are (`token`, `scope`, `expires_at`: what `worker/index.ts:547` sends). **A fixture does not carry
  a field the Worker does not send.** Where the design wanted something the
  response does not have, the design changed (section 5, "What the server
  says and what the page says"); the response did not.
- The identities the "Known by" cells use:

| Fixture | Value |
| --- | --- |
| Signed out | `/api/me` answers 401 |
| A contributor | `Me`: `account` `contrib@example.test`, `official` false, `brands` empty |
| A manufacturer's account | `account` `brand@example.test`, `brands` `["ti"]` |
| An official account | `account` `official@example.test`, `official` true |
| The accounts list | two `AdminAccount`s: id 11 `ada@example.test` with `ti` verified and `st` not; id 12 `grace@example.test` with none; `truncated` false |
| The requests list | two `ComponentRequestRow`s: id 21 `TPS63070RNMR`, Texas Instruments, `open`, `request_count` 3; id 22 `W25Q128JVSIQ`, Winbond, `resolved`, `request_count` 1 |
| A failure | the status and an `{ "error": "<text>" }` body, which is the shape the Worker's failures have; the text is the harness's and the page must show it verbatim |

## 4. What every converted registry page shares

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
- **Title.** `<what the page is> — CoHDL registry` on these seven surfaces.
  The index's title is exactly `CoHDL registry` and stays so
  (`registry-pages.tsx:99`). The old `usePageTitle` (`routes.tsx:46-48`,
  "· CoHDL Registry") goes.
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
| Anything the API does not return | ban 16 | (a guard: no list of existing tokens, no last-seen dates, no sentence the response does not carry) |

Old components that do not survive on these routes: `StatePanel`,
`LoadingRows`, `TierBadge` (a neutral chip, §5.5), `CommandBox` (the install
strip, `.cmd`), `Icon`, `BrandMark` in content, `PackageCard`, `PartCard`.

`apidocs.tsx` and `lands.tsx` render three of them on a route that is already
converted and does not load the old sheet: 18 uses on `BASE3` (11
`<StatePanel`, 6 `<Icon`, 1 `<SupplierBindings`), behind two import lines.
One consequence is visible today: the parts view of a package renders a
`sr-only` span, a class only `styles.css` defines, on a page that never loads
`styles.css`. R8 settles each of the 18: it is removed, or `registry.css`
gains the rule that styles it. The deletion in step 5 may not be the first
time anyone finds out.

### Three additions to §5

`DESIGN.md` has a search field and no form. These three live in `registry.css`
(`system.css` stays byte-identical) and are folded into §5 when the phase
passes its gate.

**Labelled field.** A `label` in the Label step, `--tx-2`, one hair
(`--space-hair`) above its control. The control is `.field`: 42 px high
(six quarter-lines), `--s1`, `inset 0 0 0 1px var(--line-2)`, `--line-3` on
focus-within, the §5.16 ring on the input. Fields are one line (`--lh`)
apart. Help or error is one Small line a hair below the control. Every field
is required unless its label ends "(optional)"; no asterisk. A placeholder is
an example of the format and is used only where the format is not obvious (a
part number, a URL); it is never the label. An identifier is typed in Mono
(part number, namespace); language in Sans. **Error:** the control's edge
becomes `--bad`, the line below says what is wrong in Small `--bad`, the input
carries `aria-invalid="true"` and `aria-describedby` pointing at that line.

**Text area.** The same ground and edge; padding `var(--q) 0.75rem`; Body.
At rest it is **154 px** high: five lines of 28 px with 7 px above and below.
It is the one control that is not 42 px, and it is `resize: vertical`, so its
height after a reader drags it is theirs.

**Dialog.** A native `dialog` opened with `showModal()`. Ground `--s1`, edge
`inset 0 0 0 1px var(--line-2)`, `--shadow` (it overlaps another surface, the
one case §5 allows), square, at most five columns wide, padding `--lh`. The
backdrop is `color-mix(in srgb, var(--bg) 70%, transparent)` with no blur
(ban 4). Content: an `h2` in Sub that names the object ("Revoke `@ti/*` from
`ada@example.test`?"), one Body sentence saying what will happen, then two
secondary buttons: "Cancel" and the action spelled out ("Revoke @ti/*").
**Neither is primary.** Copper means "press this" (§2.2), and a revocation is
not the recommended action. Focus starts on Cancel; Escape cancels; a failure
is a §5.15 block inside the dialog, which stays open.

### Control heights

Every single-line input and every button on the seven surfaces is **42 px**
high, the height `.field` and `.btn` already have. That includes the two
search fields on the admin pages and the buttons of a segmented control.
`.field--sm` is the sheet's 35 px field (`system.css:561-565`); **it is not
used on these surfaces**, where a search field is also a touch target at 390.
There are two exceptions and no third. The text area above is 154 px. And
the Copy button of an install strip that wraps (`.cmd--wrap .btn`,
`system.css:608-611`) is as tall as its strip, which is never under 42 px:
a token is long, and at 390 its strip wraps. R6 asserts exactly this.

## 5. The routes

Every state has a name, what it shows, and what the sweep knows it by.

### What the server says and what the page says

The first draft asked two states to show "the server's sentence". There is no
such sentence. A grant or revocation answers
`{ account_id, brand, verified, changed }` (`worker/admin.ts:230-236`); a
status change answers `{ request, changed }`
(`worker/component-requests.ts:436-447`). **No API change is asked for.** The
page writes the line itself, from those fields and from the row the reader
acted on, and says nothing the fields do not establish:

| Response | The line | Chip |
| --- | --- | --- |
| grant, `verified` true, `changed` true | "`@nxp/*` is verified for `ada@example.test`." | `updated` (`--ok`) |
| grant, `changed` false | "`@nxp/*` was already verified for `ada@example.test`. Nothing changed." | `unchanged` (neutral) |
| revoke, `verified` false, `changed` true | "`@ti/*` is no longer verified for `ada@example.test`." | `updated` |
| revoke, `changed` false | "`@ti/*` was not verified for `ada@example.test`. Nothing changed." | `unchanged` |
| status, `request.status` resolved, `changed` true | "`TPS63070RNMR` is resolved." | `updated` |
| status, `request.status` open, `changed` true | "`TPS63070RNMR` is open again." | `updated` |
| status, `changed` false | "`TPS63070RNMR` was already resolved. Nothing changed." (or "already open") | `unchanged` |

The namespace is `brand` from the response; the email is the selected
account's, and the line is shown only if the response's `account_id` is that
account's id; the part number and status are `request`'s. The old page says
"The account may now publish every package under @ti/*" and "The unverified
claim is preserved", which the response does not say; they go.

A failure is different: the Worker's failures are `{ error }`, and that text
is shown verbatim (§5.15).

### The one primary button

At most one primary button is visible in any state (§2.2), and where a state
has an action to recommend it is this one. R5 asserts the label, and that
pressing it sends the request named here and no other.

| States | Primary | Pressing it sends |
| --- | --- | --- |
| `account/sign-in`, `account/sign-in-failed` | "Sign in" | `POST /api/session` with the typed email |
| `account/create` | "Create account" | `POST /api/signup` with the typed email |
| `account/submitting`, `request/submitting` | the same button, disabled | nothing |
| `account/contrib`, `account/brand`, `account/official`, `account/token`, `account/token-admin`, `account/token-failed`, `account/sign-out-failed` | "Create CLI token" | `POST /api/tokens` with `{ "scope": "publish" }` |
| `request/form`, `request/prefilled`, `request/invalid`, `request/failed` | "Submit request" | `POST /api/component-requests` with the four typed values |
| `admin/selected`, `admin/selected-empty`, `admin/updated`, `admin/unchanged` | "Grant" | `PUT /api/admin/accounts/<the selected id>/brands` with the typed namespace |
| every other state | none | — |

The secondary actions are checked the same way: "Revoke @ti/*" in the dialog
sends `DELETE /api/admin/accounts/11/brands` with `ti`; "Resolve" on the
`TPS63070RNMR` row sends `PUT /api/admin/component-requests/21` with
`{ "status": "resolved" }`. An id from another row is a failure.

### 5.1 `/account`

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
   only its hash). The primary button "Create CLI token". For an official
   account, a second paragraph and a secondary "Create admin token". After a
   token is made: the token in an install strip (`.cmd`, with its Copy button,
   §5.6), a `--warn` chip "shown once" beside its label, the sentence "Copy it
   now. It is not shown again.", and a second strip with the command to run
   next. The region is `role="status"`. There is **no list of existing
   tokens**: the API has none to give (ban 16).
2. `h2` "Namespaces". A reading table (§5.1): row heading the namespace in
   Mono (`@contrib/*`, `@ti/*`, "bare names"), one cell saying who may publish
   there, the tier chip right-aligned. Not three boxes. An account with no
   manufacturer namespace gets one more sentence and a link to the publishing
   guide.

| State | What shows | Known by |
| --- | --- | --- |
| `account/checking` | `h1` "Account"; nothing for 300 ms, then "Loading your account…" (§5.14) | `/api/me` held open: no form, no table, no alert; the live region is empty at 250 ms and reads "Loading your account…" at 400 ms |
| `account/check-failed` | §5.15: "Could not check your session", the message verbatim, "Try again" | `/api/me` 500: one alert holding the fixture's text; pressing "Try again" sends a second `GET /api/me` |
| `account/sign-in` | the sign-in form | `h1` "Sign in"; the password field is `autocomplete="current-password"`; a link to `/account?mode=signup` |
| `account/create` | the create form (`?mode=signup`) | `h1` "Create an account"; the password field is `new-password` with `minlength` 8; the help line; a link to `/account` |
| `account/submitting` | button reads "Signing in…", disabled | `POST /api/session` held open: the primary is disabled and reads "Signing in…" |
| `account/sign-in-failed` | §5.15 under the button, the message verbatim; no "Try again" (the form is the retry) | `POST /api/session` 401: one alert with the fixture's text; the email field still holds what was typed |
| `account/unavailable` | `/api/config` failed: §5.15 "Sign-in is unavailable", "Try again"; the submit button is disabled | `/api/config` 500: one alert; "Try again" sends a second `GET /api/config` |
| `account/contrib` | signed in, `@contrib/*` only | `contrib@example.test`; chip `contrib`; the table has one row, `@contrib/*`; no "Create admin token" |
| `account/brand` | signed in, one manufacturer namespace | `brand@example.test`; chip `brand`; two rows, `@ti/*` then `@contrib/*` |
| `account/official` | signed in, official: bare names, the admin-token paragraph and button | `official@example.test`; chip `official`; a "bare names" row; "Create admin token" is present |
| `account/token` | a CLI token revealed | after the primary: the strip holds the fixture's `token` exactly; chip "shown once"; a second strip `cohdl login` |
| `account/token-admin` | an admin token revealed, with its expiry | `POST /api/tokens` was sent with `{ "scope": "admin" }`; the strip holds the token; the date is the fixture's `expires_at` |
| `account/token-failed` | §5.15 under the buttons | `POST /api/tokens` 500: one alert with the fixture's text; no token strip |
| `account/sign-out-failed` | §5.15 under the facts line | `DELETE /api/session` 500: one alert; the email is still shown |

Empty does not apply: the namespace table always has the `@contrib/*` row.
Permission-denied does not apply: every signed-in account may see itself.

### 5.2 `/docs` (the nav's "Publish")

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

| State | What shows | Known by |
| --- | --- | --- |
| `docs` | the page | `h1` "Publishing a package"; six `h2`; a table of three rows; a code block whose bar reads `cohdl.toml`; three install strips; the page sends no `/api/` request |

The page is static: it makes no request, so loading, error, empty, signed-in,
signed-out and permission-denied do not apply. It is identical for everyone.

### 5.3 `/request`

**For:** letting anyone, signed in or not, ask for a part the registry does
not have.

`h1` "Request a component". One sentence. The form in columns 1–6:
Manufacturer and Part number side by side (3 + 3 columns; stacked at ≤ 47rem),
Datasheet URL, "Description (optional)" as a text area. The part number is
typed in Mono. The primary button "Submit request"; beside it a plain link
"All packages". `?part=` fills the part number, as now.

After a request is accepted the form is **replaced** by what was recorded: the
manufacturer and the part number (Mono) as the reader typed them, a chip
(`received` in `--ok`, or the neutral `already requested`, from the
response's `duplicate`), one sentence, a secondary "Request another
component" and the "All packages" link. No panel, no tick. Focus moves to the
result, which is `role="status"`.

| State | What shows | Known by |
| --- | --- | --- |
| `request/form` | the empty form | `h1` "Request a component"; four empty controls; no alert |
| `request/prefilled` | `?part=TPS63070RNMR`: the part number filled | the part-number input's value is `TPS63070RNMR`; the other three are empty |
| `request/invalid` | the server named fields: each has its error line (section 4); one §5.15 block above the button says how many | the response's `fields` names `datasheet_url`: that input alone is `aria-invalid`, and the element its `aria-describedby` names holds the fixture's text |
| `request/submitting` | "Submitting…", disabled, `aria-busy` on the form | the `POST` held open: the primary is disabled and reads "Submitting…" |
| `request/failed` | §5.15 under the button, message verbatim | `POST` 500: one alert with the fixture's text; the four typed values are still there |
| `request/unavailable` | `/api/config` failed: §5.15 "Component requests are unavailable", "Try again"; the button is disabled | `/api/config` 500: one alert; "Try again" sends a second `GET /api/config` |
| `request/disabled` | the registry has requests switched off: one sentence saying so and the "All packages" link. No form, and no red: nothing failed | `component_requests_enabled` false: no `form`, no alert, exactly one link in the state body, to `/` |
| `request/received` | the result, chip `received` | `duplicate` false: the typed manufacturer and part number; chip `received`; no `form` |
| `request/duplicate` | the result, chip `already requested` | `duplicate` true: chip `already requested`; no `form` |

Signed-in, signed-out and permission-denied do not apply: the page asks for no
session. Empty is the form itself.

### 5.4 `/admin`

**For:** an official account granting or revoking a manufacturer namespace
for a publisher.

`h1` "Registry administration". Under it, tabs (§5.4) as a `nav` of two
links, "Publishers" (`/admin`) and "Component requests" (`/admin/requests`),
with `aria-current="page"`. Then the registry's list-and-detail split (§4.3,
3 / 9):

- **List (3 columns).** A search field (`.field`, 42 px) over an item list
  (§5.12) of account emails in Mono. Selected is ground `--s2` with
  `aria-current="true"` and no stripe (ban 4). When the response's `truncated`
  is true, one Small line says so ("Showing the first 100 accounts.").
- **Detail (9 columns).** `h2` the selected email. A one-field form: label
  "Namespace to grant", a Mono input, a help line stating the rule (letters,
  digits, underscores and hyphens; not starting with a hyphen — it is in a
  `title` tooltip today, where nobody reads it), and the primary button,
  "Grant". Then a data table (§5.3) of the account's claims: namespace
  (`@ti/*`, Mono, row heading), state as a chip (`verified` in `--ok`; neutral
  `reserved`), and a secondary button ("Revoke", or "Grant" on a reserved
  row). Revoke opens the dialog of section 4.

At ≤ 47rem the list comes first, the detail below it.

| State | What shows | Known by |
| --- | --- | --- |
| `admin/checking` | `h1`; "Loading your session…" after 300 ms | `/api/me` held open: no tabs, no list, no alert |
| `admin/check-failed` | §5.15 "Could not check your session", "Try again" | `/api/me` 500: one alert with the fixture's text; "Try again" sends a second `GET /api/me` |
| `admin/signed-out` | one sentence and a "Sign in" link to `/account` (§5.13). No tabs, no list, no red | `/api/me` 401: exactly one link in the state body, to `/account`; no alert; no tabs; no request to `/api/admin/` |
| `admin/denied` | signed in, not official: one sentence naming the account, and a link to `/account`. No tabs, no list, no red | the contributor: the sentence holds `contrib@example.test`; exactly one link, to `/account`; no alert; no tabs; no request to `/api/admin/` |
| `admin/loading` | tabs and frame; "Loading accounts…" where the list will be | official, the accounts request held open: tabs with "Publishers" current; no list items |
| `admin/load-failed` | §5.15 in the list column, "Try again" | the accounts request 500: one alert, inside the list column |
| `admin/none-selected` | list; the detail is one sentence ("Select an account to see its namespaces.") | two list items, `ada@example.test` then `grace@example.test`; none is `aria-current`; no table |
| `admin/no-match` | the list is one sentence naming the search text | searching `zz` returns none: the sentence holds `zz`; no list items |
| `admin/selected` | the detail with a verified and a reserved claim | `ada@example.test` selected: `h2` is that email; two rows — `@ti/*`, chip `verified`, "Revoke"; `@st/*`, chip `reserved`, "Grant" |
| `admin/selected-empty` | the detail; where the table would be, "This account has no manufacturer namespace." | `grace@example.test` selected: `h2` is that email; no table |
| `admin/confirm` | the revoke dialog open | an open `dialog` whose `h2` holds `@ti/*` and `ada@example.test`; focus is on "Cancel" |
| `admin/revoke-failed` | §5.15 inside the dialog | the `DELETE` 500: one alert inside the still-open dialog |
| `admin/updated` | one `role="status"` line with an `updated` chip | granting `nxp` to id 11, `changed` true: the line reads "@nxp/* is verified for ada@example.test." |
| `admin/unchanged` | the same line's other form, chip `unchanged` | the same grant, `changed` false: "@nxp/* was already verified for ada@example.test. Nothing changed." |

### 5.5 `/admin/requests`

**For:** an official account working through the queue of requested parts.

`h1` "Component requests"; the same two tabs. A filter line: a search field
(`.field`, 42 px), and a segmented control (§5.6, secondary buttons with
`aria-pressed`) for Open / Resolved / All. The sort, a `select` today, is a
second segmented control. Then a **data table** (§5.3), one row a request:
part number (Mono, row heading), manufacturer, description, datasheet (a link
whose text is the host), times requested, last requested, state chip (neutral
`open`, `resolved` in `--ok`), and a secondary "Resolve" or "Reopen". No row
action is primary: there are as many as there are rows.

It is a list of cards today, each with the manufacturer as an eyebrow over the
part number. Many like boxes of words are a table (ban 7), and the eyebrow is
a column.

At ≤ 47rem each row becomes a block, as §5.1 describes.

| State | What shows | Known by |
| --- | --- | --- |
| `admin-requests/checking` | as `admin/checking` | `/api/me` held open: `h1` "Component requests"; no tabs, no table |
| `admin-requests/check-failed` | as `admin/check-failed` | `/api/me` 500: one alert with the fixture's text |
| `admin-requests/signed-out` | as `admin/signed-out` | `/api/me` 401: exactly one link in the state body, to `/account`; no alert; no tabs; no request to `/api/admin/` |
| `admin-requests/denied` | as `admin/denied` | the contributor: the sentence holds `contrib@example.test`; one link; no alert; no request to `/api/admin/` |
| `admin-requests/loading` | tabs, filter line; "Loading requests…" | official, the list request held open: tabs with "Component requests" current; no table |
| `admin-requests/load-failed` | §5.15, "Try again" | the list request 500: one alert |
| `admin-requests/empty-open` | "No open component requests." | an empty list under Open: that sentence; no table |
| `admin-requests/empty-filter` | "No request matches these filters." and a secondary "Clear filters" | searching `zz` returns none: that sentence; pressing "Clear filters" empties the search field |
| `admin-requests/list` | the table, with an open and a resolved row | two rows: `TPS63070RNMR`, Texas Instruments, `3`, chip `open`, "Resolve"; `W25Q128JVSIQ`, Winbond, chip `resolved`, "Reopen" |
| `admin-requests/update-failed` | §5.15 above the table | the `PUT` 500: one alert; both rows still there |
| `admin-requests/updated` | one `role="status"` line, chip `updated` | resolving id 21, `changed` true: "TPS63070RNMR is resolved." |
| `admin-requests/unchanged` | the line's other form, chip `unchanged` | the same, `changed` false: "TPS63070RNMR was already resolved. Nothing changed." |

### 5.6 Not found

**For:** saying the address matches nothing, and giving the way back.

`h1` "Page not found". One sentence with the path in Mono ("`/login` is not a
page on the registry."). One link, "All packages", to `/`. That is the §5.13
form exactly: no icon, no panel, no primary button, nothing centred.

| State | What shows | Known by |
| --- | --- | --- |
| `not-found` | the page, reached at `/login` | `h1` "Page not found"; the sentence holds `/login`; exactly one link in the state body, to `/`; the title is "Not found — CoHDL registry" |

### 5.7 The route-error panel

**For:** the case where a route throws while rendering. It can appear on any
route, so it is written once, in the new components.

§5.15: "This page failed to render", the error's message verbatim, a secondary
"Reload". It keeps the shell.

| State | What shows | Known by |
| --- | --- | --- |
| `route-error` | the panel | the harness makes one route throw while rendering, by answering one of its requests with a body of the wrong shape; it adds no hook to the application. One alert headed "This page failed to render"; a "Reload" button; `.bar` and `.rfoot` are still there |

That is 14 + 1 + 9 + 14 + 12 + 1 + 1 = **52 states**.

## 6. The converted routes, as regression

`/`, `/packages` and `/package/$` were converted in Phase 2 and have no
Phase 3 design. They are swept so that removing the seam and deleting the old
sheet cannot change them unseen. Only L4 applies to these six cases; the R
rows do not.

| State | What shows | Known by |
| --- | --- | --- |
| `index` | `/` | the title is exactly "CoHDL registry"; 69 package links, the fixture catalogue's count |
| `search` | `/packages?q=0402` | the title is "0402 — CoHDL registry"; `h1` "Results for 0402"; 8 package links |
| `package/overview` | `/package/passive` | `h1` "passive"; the title is "passive 1.3.4 — CoHDL registry"; four tabs |
| `package/parts` | `/package/passive?version=1.3.4&view=api` | the parts table reports 8,977 parts |
| `package/footprint` | `/package/@contrib/rtc?view=api&item=contrib_rtc%3A%3ASOP8P65X490X110N` | `h1` "SOP8P65X490X110N" |
| `package/failed` | `/package/qfn`, which the offline fixture does not hold | `h1` "qfn"; one alert |

## 7. The posts

One template, the one `cohdl-0-11-0` already uses, applied to nine files. The
site has no build step and keeps none: "template" means nine hand-written
files with the same skeleton, and A2 checks each against the skeleton written
here, not against one another. Ten files that agree with each other and with
nothing else would pass a comparison among themselves.

### The skeleton

```
body
  a.skip                          first element of body
  header.mast.wrap                the site masthead, as on every converted page
  main
    div.wrap.grid.head
      p.head__meta                Blog / v0.10.0
      h1.t-title                  the title
      p.head__lede.t-lead         the lede
    div.wrap.grid.page.page--post
      article.prose               the post
      dl.postmeta                 the facts
  footer.foot
```

`head`: `tokens.css`, `system.css`, `site.css`, in that order, and no other
sheet. The analytics pair unchanged. `<title>` is `<the h1> — CoHDL` on all
ten. `canonical`, the `og:` set and `article:published_time` on all ten (four
lack the last today: `cohdl-0-5-0`, `-0-6-0`, `-0-7-0` and the essay).

A2's projection, as `design/tools/phase3_oracles.py skeleton` implements it:

- **The outer skeleton is fixed.** Take the block-level element children
  (everything but `a`, `span`, `code`, `b`, `strong`, `time`, `br`, `wbr`,
  `small` and `script`), named by tag and sorted classes. `body` must hold
  exactly `header.mast.wrap`, `main`, `footer.foot` after a first-element
  `a.skip`; `main` exactly the two `div`s above; each `div` exactly its
  children above, in that order. A node moved, missing or added is a failure
  that names what the parent holds.
- **The article is excluded from the skeleton and has its own rule.** It may
  hold only `p`, `h2`, `h3`, `ul`, `ol`, `li`, `figure`, `figcaption`, `pre`,
  `code`, `blockquote`, `img`, `a`, `strong`, `b`, `span`, `time`, and a `div`
  whose class is exactly `code__bar`. An `aside`, an `em`, a `nav` or any
  other `div` inside it fails.
- **The margin has a schema.** `dl.postmeta` is `dt`/`dd` pairs; its terms are
  a subsequence of Published, Author, Release, RFC, New codes and begin with
  the first two; Published reads as "D Month YYYY"; Release is present on a
  release post and is the slug's version (`cohdl-0-10-0` gives `v0.10.0`), and
  absent on the essay.

On `BASE3` it reports "10 posts read, 9 not the template". Its controls, each
run on a copy of the converted post: the lede moved beside the article, the
lede removed, an `aside` inside the article, an `aside` outside it, a fact
named "Reading time" in the margin. All five fail and name the fault.

### What makes a post a post, and not a docs page

A docs page is consulted; a post is read once, from the top. The differences
are these and no others:

- **The text column stands alone.** It starts at column 1, under the title,
  and its text is capped at `--measure` (`.page--post > .prose`, `site.css`),
  with nothing to its left. The space left over is on the right. No section
  list: a post has no sections anyone returns to. (Until 1 January 2027 it
  started at column 4, where a docs page has its sidebar; section 11.)
- **It has a date and an author, in the margin.** `dl.postmeta`, columns
  11–12, sticky: Published, Author, and for a release post Release (the tag,
  Mono). RFC and New codes appear only where the post's own text names them.
  A docs page has neither a date nor an author. Nothing is added to the margin
  that the post does not say (ban 16).
- **The crumb carries the release.** `Blog / v0.10.0`; for the essay, `Blog`
  alone.
- **Text keeps the measure; code does not have one.** A code figure
  (`figure.code.code--tight`) that fits the text column is as wide as it. One
  that does not grows to its longest line and stops at the end of column 9,
  clear of the facts: the rule Gate D made for docs pages, now for posts too.
  A table of four or more columns follows it. A landscape picture
  (`.fig--body`, `.fig--board`) takes the nine columns; its caption keeps its
  measure. A block that still does not fit scrolls, is focusable and labelled
  (A6), and shows a scrollbar that does not hide (`--scrollbar`, one quarter
  line high).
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
| `figure.code-figure`, `figcaption.code-caption`, `.code-file`, `.code-hint` | `figure.code`, `div.code__bar` (`b` the file, `span` the state) | §5.8; no window chrome |
| `c-kw` `c-ty` `c-unit` `c-str` `c-cm` `c-at` | `k` `t` `u` `s` `c` `c` | §5.8's roles; an attribute takes the comment's colour |
| `<em>` in running text (`0-5-0:128`, `0-6-0:117`, `0-7-0:92`, `:151`) | `strong`, or nothing | §3.2 rule 4. The author's emphasis is kept as weight |
| `→` in running text (`0-6-0`: "File → Import → Netlist", "File → Import → KiCad"; `0-7-0`: "Extensions → Install Dev Extension" and the arrow after it) | `›` | not in the subset (§3.2 rule 5, Y5) |
| `div.callout` with `strong.callout-title` (the essay, `:250`) | a paragraph whose first sentence is `strong` | a box round four sentences is ban 15; the words stay |
| `blockquote` (the essay, `:150`) | `blockquote`, styled | below |
| `nav.pager` at the foot of the essay's article ("← Blog") | removed | the crumb is the way back, and `←` is not in the subset |
| `figure` with an inline `style` (`0-5-0`) | `figure.fit`, no `style` | P1; the CSP already discards it |

**Block quotation**, the one new rule `site.css` needs. Body step, `--tx`,
indented by the list indent (`1.25rem`), one line above and below. No rule
down the side (ban 4), no quotation glyph (ban 13), no italic, not the Lead
step (a page has one Lead). A quotation from someone else names its source in
a Small line below it.

### The words do not change

Not the article's, and not the ones outside it. A post's words live in eight
places, and A4 pins every one of them for all ten posts
(`design/tools/phase3-post-words.txt`, 79 slots: eight a post, less
`cohdl-0-11-0`'s title, whose capitals are an open question in section 10):

| Slot | Old markup | New markup | Compared as |
| --- | --- | --- | --- |
| `title` | `h1.page-title` | `h1.t-title` | text |
| `lede` | `p.page-lede` | `p.head__lede` | text |
| `prose` | `article`, less code, code bars and the pager | the same | text |
| `code` | every `pre` in the article | the same | **exact**: every space and line break |
| `bars` | `figcaption.code-caption` | `div.code__bar` | text |
| `images` | each `img` in the article: `src` and `alt` | the same | exact |
| `author` | the text before the separator in `p.post-meta` | the Author fact | text |
| `published` | the first `time`'s `datetime` in `p.post-meta` | the Published fact, read as a date | ISO date |

"Text" is the slot's text content with the tags gone. A block element and a
`br` separate words; an inline element does not, so `<em>` becoming `<strong>`
or nothing changes no text. White space is collapsed. The **allowed
substitutions are exactly these**, and the oracle's canonical form is how it
allows them:

1. any change of tag or class that leaves the text as it was (every row of the
   mapping above but the next two);
2. `→` for `›`, in any slot — the canonical form reads both as `›`, so A4 does
   not care which is there and A8 is what requires the change;
3. the essay's pager, which is not in any slot.

Nothing else. A lede rewritten, a paragraph dropped, a heading "improved", a
code sample re-indented, an author's name shortened: each changes a digest,
and each is one of A4's controls. Where a heading breaks a ban it is listed
for the author and left alone.

## 8. The blog index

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

## 9. What is still on the old sheet afterwards

Counted on `BASE3`: 52 site pages link `style.css`. This phase converts nine.
The 43 that remain:

| Pages | Count | Note |
| --- | --- | --- |
| `docs/rfcs/` (the index, 31 RFCs, GC-002) and `docs/spec/` | 34 | written by `site/tools/gen_design_docs.py`: one generator to convert, not 34 pages |
| `docs/cli`, `editors`, `language`, `layout`, `packages` | 5 | hand-written; `docs/language` is one of the four pages Y5's `Ω` waits on |
| `use-cases/` and `use-cases/openmicrokbd/` | 2 | |
| `404.html`, `hiring.html` | 2 | section 10 |

They are not left to the same silence the registry routes were, and **the
list is not the implementation's to keep**. A list in a test file that the
same commit can lengthen proves only that someone lengthened it. So the 52
are pinned where the implementation cannot reach: they are what commit
`2077ae12` holds, they are written out in
`design/tools/phase3-old-sheet-base3.txt`, and that file's SHA-256 is printed
in row A9. The oracle then requires:

- every page that links the old sheet now is **one of the 52** (nothing
  joins);
- every one of the 52 that no longer links it **exists and links
  `tokens.css`, `system.css`, `site.css` in that order and nothing else**
  (it was converted, not emptied);
- a page that is gone fails. Retiring a page is a decision recorded by
  amending row A9, never a deletion the check happens to accept;
- for this phase, the pages that left are exactly the nine posts
  (`old-sheet --phase-end`). A tenth page converted on the way is a failure
  too: the last question of section 10 is the owner's, and it is answered on
  the design branch, in the oracle and in row A9.

`site/public/css/home.css` (46 KB) is linked by no page on `BASE3`. It is
already dead and is not this phase's to delete; it is noted so nobody counts
it as in use.

## 10. For the owner

None of these blocks the implementer; each has a default.

| Question | Default if nothing is said | Why it is yours |
| --- | --- | --- |
| The nav says "Log in" to a visitor who is already signed in. Change it to "Account"? | Yes: "Account", in both states, with no session request on public pages. | It is the label you called the page by. |
| `cohdl-0-5-0` opens with the old teal mark at 200 px. Keep it? | **Kept**, as a `figure.fit` without its inline style. I would remove it: it shows nothing the post says and its teal tile is the second palette. But it is in the post, and A4 pins the post. Removing it is your word and one line of the pin. | It is your post. |
| `cohdl-0-11-0`: "3D Models" or "3D models"? | "Models", as the feed already published it. **Taken**, and the post prototype now says so too (row A3 has the pin, before and after). | It is your title. Lower case is still yours to choose: five places, and the prototype's two lines back. |
| The essay's callout sentence, "A compiler is a guardrail, not a physics oracle.", is in the "X, not Y" form ban 14 names. | Leave it: as a sentence in a paragraph it is prose, and the ban is on headings. | It is your sentence. |
| `site/public/404.html` and `hiring.html` are on the old sheet. "Hiring" is in the new masthead of every page. Add the two to this phase? | Not added. I would add them: they are two files, one click from every converted page. | It widens what you authorised. |

## 11. The oracles, and what the spec gate changed

`design/tools/` holds what the gate runs and the implementation may not edit
(L9): `phase3_oracles.py`, four pinned lists, and `phase3_controls.py`. In
`base` mode it runs the post and old-sheet oracles against 29 disposable
copies of the base's pages, each wrong or right in one known way, and reports
`controls: 29 as wanted, 0 wrong`; the pages come out of git at `BASE3`, so
the answer does not depend on the tree it is run in. In `end` mode it holds
the oracles' six lines on the checkout to what a finished phase prints. The other controls (L5, and those in R4,
R5, R6, R8, R13) need the built registry and belong to the implementation's
gate; their expected outcomes are written in their rows.

| Command | What it is | On `BASE3` |
| --- | --- | --- |
| `phase3_oracles.py words` | A4: 79 prose slots against their pins | 79 read, 79 pinned, 0 changed |
| `phase3_oracles.py skeleton` | A2: the projection of section 7 | 10 posts read, 9 not the template |
| `phase3_oracles.py markup` | A8: `em`, `i`, `style`, old classes, and `→` in the body | 10 posts read, 9 with old markup |
| `phase3_oracles.py old-sheet` | A9: nothing joined; what left was converted | exit 0: pinned 52, now 52, added 0, removed 0 |
| `phase3_oracles.py old-sheet --phase-end` | A9: and the nine posts are what left | exit 1: nine `not done` lines; 9 posts due, 0 left |
| `phase3_oracles.py cases` | L4: the case list agrees with this document | 58 states, 174 cases, 10 route identities |
| `phase3_oracles.py old-classes` | R8: the 342 class names `styles.css` and `lands.css` select | 342 names |

Changed after the spec gate, 9 December 2026:

- Two baseline counts were wrong: the seam is six lines, not four; the old
  components in `apidocs.tsx` and `lands.tsx` are on 31 lines, of which 18
  are rendered uses.
- Control heights are stated with their two exceptions, and the 35 px field
  is not used.
- "The server's sentence" did not exist. The page writes the line; the API is
  unchanged; fixtures are typed.
- The sweep has a coverage contract: registered routes, named cases, an
  identity for each, regression cases for the converted routes, one
  stylesheet counted by identity.
- The old-sheet list is pinned to `BASE3`, not to a file the implementation
  edits, and the phase's nine are named by that pin.
- The post skeleton is a stated projection with controls, and the words
  oracle covers the lede and every other slot, not the article alone.
- The arrow check is scoped to the body, so a `meta` description is exempt in
  fact and not only in words.
- The deletion's evidence is paint and computed style, not rectangles; states
  have a body that excludes the shell's footer; the title rule excepts the
  index.

Changed after the implementation was read (`implement/phase-three` at
`384cbf28`), 9 December 2026:

- **The 0.11.0 title has its capitals, and the post prototype was wrong.**
  Section 10's default was followed by the implementation and collided with
  the frozen post prototype, which alone had the lower case. The prototype's
  two lines changed and its pin moved in the same commit, from
  `279a71cd…2f0e` to `be4661ac…c59e`. At 1024 × 768 the title is two lines
  (98 px) where the lower case was one (49 px); at 1440 × 900 and 390 × 844
  the line count is the same either way.
- **L9 was wrong, not the implementation.** Its controls copied the
  checkout's pages, so they were right on the base and meaningless on a
  finished tree. The row is now three named parts (frozen, base, end), the
  script names its mode, and the base controls read the base from git. The
  29 controls are the same 29.
- **L6 says what its pictures are worth.** Element identities and computed
  styles are the evidence; a picture above 16,384 px is best effort, on
  stated conditions.
- **One inherited unit-test timeout is recorded as a failure** (row X2), with
  the conditions under which it is accepted for this phase.
- The primary-button table omitted `request/submitting`, which its own state
  row describes; it is beside `account/submitting` now. The implementation
  had read the state row, correctly.

Changed after the review of `db954d7a`, 9 December 2026:

- **L6 claimed more than its pictures measure.** The review inverted the
  footer of `package/parts` with one rule, at y = 315,721, below the
  16,384 px cut, and the rendered comparison reported nothing. The recorded
  properties were exactly the row's list, so the fault was the row's claim.
  The claim "nothing a reader can see" now rests on the one thing that can
  bear it: the built client is the same files with the same digests before
  the deletion and after it (12 files on `a013471d`). The rendered
  comparison stays, as corroboration, with its reach written into the row:
  below the cut it is element identity, box and twenty named properties, and
  paint outside them is not evidence there. The property list was not
  lengthened: a list cannot be closed, and the build's bytes are.

Changed after publication, on the owner's direction, 1 January 2027:

- **A post starts at column 1.** It stood at column 4, the docs pages' text
  column, and kept three columns free for a sidebar it does not have. At 1440
  the title began at 120 px and the text under it at 426.
- **A post's code is no longer held to the measure.** At 1440, 16 of the 32
  code blocks on the posts and the case study were wider than their 512 px,
  by up to 443, and scrolled. Where the system hides scrollbars, nothing said
  so, and a cut line read as a whole one. With nine columns (894 px) one block
  of the 32 scrolls, by 61 px; at 1024 it is 10 where it was 17, and at 390
  the same 22. Each now shows its scrollbar.
- The case study has the post's layout (`.page--post`) and moves with it. No
  other page does: 47 pages have every box where it was at 1440, 1024 and 390.

Changed the next day, 2 January 2027, after the reviews:

- **The docs pages' code shows its scrollbar too.** Their blocks had the same
  fault: a line cut off with nothing to say so. The bar is the one posts have.
  A docs page keeps its columns and widths. Where the browser draws the bar,
  a block that scrolls is one quarter line (7 px) taller, as on a post.
