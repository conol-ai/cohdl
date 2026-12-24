# Error-code registry (formal, v2 baseline — RFC-011)

A code is issued once and never repurposed. If a check's behavior changes
enough that its old meaning no longer applies, retire the code (mark
`[DEPRECATED]`, keep the row, keep the meaning documented) and issue a new one
— never edit an existing code's meaning in place.

**Organizing principle** (RFC-011): a block is chosen by **kind of mistake**,
not by which compiler pass happens to catch it. That is why unit-mismatch
diagnostics live in E1xx even when the mismatch is caught at a *generic*
substitution site — unit-mismatch is unit-mismatch regardless of call site.

Severities: all `Exxx` are errors; `Dxxx` severity is per-rule.

## Block ownership

| Block | Owner mechanism |
|---|---|
| E00x | CLI invocation (pre-pipeline — not a source diagnostic) |
| E0xx | Lexing & parsing |
| E1xx | Unit system (RFC-001) — all unit-mismatch/unit-literal diagnostics, regardless of call site |
| E2xx | Name resolution |
| E3xx | Trait satisfaction at impl (RFC-003) |
| E4xx | Generics (RFC-007), excluding unit-mismatch (that is E1xx) |
| E5xx | Sub-circuit fns (RFC-006) |
| E6xx | Design assembly & nets |
| E7xx | Pin connection obligations (RFC-002) |
| E8xx | Designators & parts (RFC-005) |
| E9xx | Structural variants (RFC-008) |
| E10xx | Layout constraints (RFC-013) |
| E11xx | Package resolution (RFC-029) — manifest `[dependencies]` + cohdl.lock, pre-pipeline |
| E12xx | Registry interaction (RFC-030) — login/publish/search and dependency-management traffic against registry.cohdl.org; a different kind of mistake from E11xx's local resolution/hash failures |
| E15xx | Contract clauses (RFC-036 draft, **prototype** — provisional allocation, not an Accepted RFC) — `requires`/`ensures`/`theorem`/`quantity` placement, naming, references and proposition kinds, parameterised quantities, `sequence` blocks; unit mismatches inside a clause stay E110 |
| D00x | Residual DRC (RFC-004) — exactly four, never more |

**Enforcement**: `tests/error_registry.rs` runs the RFC-011 completeness check
in both directions on every build — every code literal in `src/` appears as a
row here, and every row here that is not `[DEPRECATED]` / `[RESERVED]` /
CLI-only has at least one real call site in `src/`.

## E00x — CLI invocation (not a source diagnostic)

| Code | Meaning |
|---|---|
| E000 | invocation-level failure — bad flags, an invalid flag for the command, missing path/project, design-selection failure, or nothing-to-build. Exit code 2, prose on stderr, never inside a `--json` diagnostics array; source diagnostics collected before the failure still render to stderr first. CLI-only; not a source diagnostic, so it has no `Diagnostic` call site by design. (Classifying post-collection selection failures here is a documented deviation from RFC-010's pre-collection wording, pending amendment.) |

## E0xx — lexing & parsing

| Code | Meaning |
|---|---|
| E001 | unexpected character (includes the targeted `°C` → `C` guidance; standalone `Ω` is E107) |
| E002 | unterminated string literal |
| E010 | unexpected token (expected …, found …) |

## E1xx — unit system (RFC-001)

| Code | Meaning |
|---|---|
| E101 | non-ASCII unit spelling (`Ω`, `°C`) directly after a number |
| E102 | negative bare number in legacy pin/pad/mount-hole number positions; also syntax/AST nesting deeper than 96, reported before recursive descent or constructing an over-limit tree (distinct from the 64-frame expansion budget, E1405); also the per-file syntax-error budget — the error that would be a file's 201st (`parse::MAX_PARSE_ERRORS`) is replaced by one E102 "too many syntax errors" and parsing of that file stops, which also bounds any recovery path that fails to make progress. A file stopped by either limit has not had all its declarations read, so that check reports syntax errors only: name resolution and design checks are skipped rather than reporting declarations that exist as unknown |
| E103 | unknown unit suffix |
| E104 | SI prefix not allowed for this unit (incl. any prefix on `Temperature`/`Tolerance`) |
| E105 | leading `-` on a unit literal whose type is not signed (only `Temperature` and `Length` may carry a sign) |
| E106 | literal not exactly representable (too precise / out of range) |
| E107 | standalone Unicode `Ω` (no preceding number) — narrower than E101, so the message can be maximally specific (RFC-011) |
| E110 | unit-type mismatch — always names expected vs. actual (e.g. "expected `Voltage`, found `Capacitance`") |
| E111 | bare number where a unit-typed value is required |
| E112 | unit-type generic argument has the wrong unit type (RFC-011: relocated from the retired E402 — unit-mismatch belongs in E1xx) |
| E113 | bare number as a unit-type generic argument (RFC-011: relocated from the retired E404) |

## E2xx — name resolution

| Code | Meaning |
|---|---|
| E201 | duplicate declaration — a top-level name declared twice at one module path, or a local name (instance, array, subdesign use site, const, loop label or loop variable) that collides with anything visible in its scope |
| E202 | unknown name |
| E203 | unknown pin on device/trait |
| E204 | `[RESERVED, not yet implemented]` unknown spec field — no call site yet |
| E205 | name is the wrong kind (e.g. a trait used where a device is required) |
| E206 | instance/net names beginning with `__` are reserved for compiler-generated expansion names |
| E207 | ambiguous unqualified name (RFC-016) — declared at more than one module path; names every candidate, suggests qualifying or `use` |
| E208 | `use` collision (RFC-016) — one local name imported from two different paths; names both |
| E209 | visibility violation (RFC-016) — a non-`pub` item referenced from another package; names the item and its declaring package |
| E210 | unspellable module-path segment (RFC-016) — the package root, a `src/`/`std/` subdirectory, or a nested-file name is a keyword or non-identifier, so its declarations cannot be referenced by any qualified path |
| E211 | malformed or misplaced array-typed instance / indexed reference (RFC-024) — an array length below 1 in `inst NAME: [Device; N]`; a bare unindexed reference to an array-typed instance (`NAME` alone is never a valid reference — index it, `NAME[0]`); an index applied to something that is not array-typed; a non-whole-number index; an empty range or a stride below 1; or a range/index-list used outside a net's member list (`place`, `nc`, `fn`-call arguments, and `#[bypass(NAME[i].PIN, …)]` each take a single element `NAME[i]`, since "a range at once" has no single meaning there — one capacitor cannot bypass three pins). A well-formed index that is simply outside the array's declared length is E202, not this. |

## E3xx — trait satisfaction at impl (RFC-003)

| Code | Meaning |
|---|---|
| E301 | `impl Trait for Device` unsatisfied — names the trait, the device, and the exact missing/mismatched pin role or spec field |
| E302 | missing sub-trait impl — names the required sibling `impl` (chain diagnostic) |
| E303 | duplicate `impl` for the same (trait, device) — points at the earlier one |
| E304 | impl mapping names a role/field the trait does not require |
| E305 | impl mapping target is not a pin/spec of the device |
| E306 | cyclic sub-trait bounds |

## E4xx — generics (RFC-007)

E4xx is generics-*specific* mistakes only; unit-mismatch at a generic site is
E1xx (E112/E113), not here — see the organizing principle above.

| Code | Meaning |
|---|---|
| E401 | wrong number of generic arguments |
| E402 | `[DEPRECATED → E112]` unit-type generic argument has the wrong unit type — retired name, relocated to E1xx by RFC-011 |
| E403 | trait-bound not satisfied at instantiation — names the missing trait and the concrete type |
| E404 | `[DEPRECATED → E113]` bare number as a unit-type generic argument — retired name, relocated to E1xx by RFC-011 |
| E405 | generic argument is not concrete after substitution |
| E406 | invalid generic parameter declaration (e.g. default on a trait-bound parameter) |

## E5xx — sub-circuit fns (RFC-006)

| Code | Meaning |
|---|---|
| E501 | cyclic fn call chain — the message shows the full cycle |
| E502 | wrong number of call arguments |
| E503 | call argument kind mismatch (pin vs. instance) |
| E504 | unknown fn |

## E6xx — design assembly & nets

| Code | Meaning |
|---|---|
| E601 | `[RESERVED, not yet implemented]` floating net — a net resolving to zero instance pins (planned reclassification of RFC-004's W002); no call site yet |
| E602 | net/nc member is not a known pin |
| E603 | contradictory annotations on a merged net (two voltages, or voltage + `gnd`) |

## E7xx — pin connection obligations (RFC-002)

| Code | Meaning |
|---|---|
| E701 | required pin unresolved — appears in neither `net` nor `nc` |
| E702 | required pin contradictory — appears in both `net` and `nc` |

## E8xx — designators & parts (RFC-005, provisional part binding)

| Code | Meaning |
|---|---|
| E801 | instance not part-bound at `build` (netlist/BOM would lie); also gates `cohdl suppliers` before any query |
| E802 | invalid `part` declaration (missing `mpn`/`footprint` on `primary`, missing `mpn` on `alt`, non-concrete device) |
| E803 | `#[designator]` override collision |
| E804 | invalid designator format (must be PREFIX + number, e.g. `U7`) |
| E805 | invalid `pad` declaration (RFC-018) — missing/unknown field, non-`Length` dimension, non-positive size/drill/paste extent, size arity vs shape, or the `drill` ⇔ `plated_through_hole` biconditional. Also the slot form `drill: (w, l)` (provisional, see docs/provisional-syntax.md §9): wrong arity, a slot on a `circle` pad, or a slot larger than the pad on either axis; and bounded SMD controls such as an invalid/mutually-exclusive `chamfer` or `corner_radius` |
| E806 | invalid `footprint` body (RFC-018) — malformed member, duplicate courtyard/silkscreen_ref, non-`Length` coordinate, non-positive extent; also invalid provisional `keepout` fields or non-rectangular keepout geometry. Repeating an electrical pad number is valid: one terminal may have multiple copper/paste/via placements. |
| E807 | footprint/device pad mismatch at `build` (RFC-018) — the footprint's pad numbers must exactly match the bound device's physical pin numbers; names the missing/extra numbers |
| E808 | malformed IPC-7351 footprint name (RFC-021) — a `footprint` identifier whose prefix IS a closed IPC-7351 family (QFP/QFN/SOIC/SOP/SOT/BGA/CHIP/MELF) but does not parse against that family's grammar (missing/invalid density suffix `{N,L,M}`, non-numeric or misordered dimension field, trailing characters); names the specific parse failure. A name whose prefix is outside the closed set is a free-form identifier and is not checked. |
| E809 | IPC-7351 name-vs-geometry mismatch (RFC-021) — the footprint identifier's declared pin count or pitch disagrees with the footprint's own pad placements (pins = distinct electrical pad-number count, minus the `_1EP` exposed pad; pitch = closest spacing between distinct pad numbers); names the footprint and both values |
| E810 | malformed `mount_hole` (RFC-022, extended by RFC-023) — a footprint's mechanical locating hole is ill-formed: a duplicate `mount_hole` number within one footprint, a non-`Length` (or out-of-range) offset/dimension, a non-positive `diameter`/`size`, a `PLATING` value outside the closed set `{non_plated, plated}`, a `shape:` outside the closed set `{rect, circle, oval}`, a `size:` tuple that is not exactly `(w, h)`, or a geometry field that disagrees with the (explicit or defaulted) shape — `circle` takes `diameter D`, `rect`/`oval` take `size: (w, h)`. When no `shape:` is written the hole defaults to `circle`, and the mismatch diagnostic says so. `mount_hole` numbers are their own namespace, never checked against `pad` numbers or the bound device's pins. |
| E811 | invalid pad-placement rotation (RFC-025) — `pad N: Sym at (x, y) rotate ANGLE` with `ANGLE` outside `0..=359`, or not a whole number of degrees. Tracks `place`'s own range (see E1007), which since the arbitrary-angle deviation is any whole degree rather than RFC-020's closed `{0, 90, 180, 270}`. A full turn is `0`, so `360` and above is rejected rather than reduced. Checked at declaration, like the rest of the footprint-body checks. |
| E812 | invalid `silkscreen` graphic (RFC-031) — unknown statement kind, malformed primitive (a `polygon` under three vertices, a non-`Length` or non-positive dimension), an invalid closed-set value (`fill`, marker `shape`), a marker naming a pad number the footprint does not declare, `polarity_marker` on a footprint with fewer than two distinct electrical pad numbers (repeated physical placements of one number are one terminal), or more than one `silkscreen` block |
| E813 | invalid supplier binding (RFC-034, Accepted 2026-10-30; error-code number provisional) — malformed or over-long supplier ID, reserved ID `mpn` or `mfr` (its upper-case form collides with the `MPN`/`MFR` netlist field; the diagnostic span is the ID), empty/over-long/control-character supplier part number, duplicate supplier in one AVL entry, more than 16 supplier clauses, the same exact `(supplier, part number)` bound to differing `(mfr, mpn)` identities anywhere in the compiled package set (empty MPNs retain their distinct source-unspecified identity), rotation outside `0..=359` or not a whole degree, or a non-`Length`/bare-number mapping offset. Cross-entry conflicts carry both clause spans. |
| E814 | **[PROVISIONAL]** incomplete supplier selection (RFC-034; error-code number provisional) — a build-only warning, only with `--supplier ID`: one per instantiated part with no eligible binding, naming its designators in natural order, or one per requested ID bound nowhere among instantiated parts, listing the design's actual bound IDs. Declared-but-unused parts never produce E814; an alt whose effective footprint differs from the primary footprint is not eligible. |
| E815 | **[PROVISIONAL]** incomplete neutral CPL (RFC-034; error-code number provisional) — one physical-build warning when machine-placed instances have no real design placement; reports their count and designators in natural order. Emitter staging is not a placement; `--logical-only` writes no CPL and reports no E815. |

## E9xx — structural variants (RFC-008)

| Code | Meaning |
|---|---|
| E901 | device pin has no role annotation — every pin needs an explicit role; the message lists the six valid roles |
| E902 | a declared variant has no `pins[VARIANT]` block (exhaustiveness at the device declaration, naming the missing variant) |
| E903 | a `[VARIANT]` selector names an undeclared variant — the message lists the valid set |
| E904 | `[VARIANT]` selector omitted on a device that declares variants (no implicit default) — the message lists the valid set |
| E905 | `[VARIANT]` selector on a device with no variants, or on a part (parts already select theirs) |
| E906 | duplicate variant name in `variants { }` (checked at parse) |
| E907 | `pins[X]`/`spec[X]` qualifier names an undeclared variant |
| E908 | unqualified `pins { }` block on a device that declares variants |

**Reconciliation with RFC-011's E9xx table — a deviation pending amendment,
not compliance.** RFC-011's Accepted text proposes a five-code block
(E901–E905) with E902 = "missing selector", E904 = "missing `pins[VARIANT]`",
E905 = "duplicate variant"; this repository issues the eight codes above
instead. The engineering reasons to keep them: the eight predate the accepted
table (RFC-011 was drafted against a snapshot where the variant diagnostics
were "not yet wired"), they have real call sites and fixture tests, and
RFC-011's own stability rule forbids repurposing an already-issued code —
renumbering E902/E904/E906 to match the table would violate that rule on day
one. But implemented-first is a reason to *amend the note*, not a claim that
the Accepted text is satisfied: until the RFC-011 table is amended to the
eight-code assignment, this block is a **documented deviation**
(docs/compliance-report.md tracks it).

## E10xx — layout constraints (RFC-013)

Structural validation of `layout {}` constraints against their own closed
vocabulary — never a connectivity/DRC check, never affecting the netlist bytes.

| Code | Meaning |
|---|---|
| E1001 | a layout constraint references a net that is not declared in the design |
| E1002 | duplicate `net_class` name |
| E1003 | `diff_pair` does not name exactly two nets |
| E1004 | `length_match` names fewer than two nets |
| E1005 | `[RESERVED, not yet implemented]` `net_class` referenced before declaration — activates only once a future constraint kind references a `net_class` by name (the four current kinds reference nets, not classes) |
| E1006 | invalid `board_outline: "path.dxf"` (RFC-020). Check-time sub-cases: the path is not project-relative (absolute, `..`-escaping, a URL, or a drive letter), more than one outline, or an outline inside a called `fn` rather than the design's own `layout {}` block. Build-time sub-cases (when the DXF is read): the file cannot be read, is not valid DXF, has no closed polyline on the `Edge.Cuts` layer, the outline polyline is not closed, or has fewer than 3 vertices. E10xx family |
| E1007 | invalid `place <inst> at (x, y) [rotate ANGLE]` (RFC-020): the named instance does not exist among the design's own top-level instances, a coordinate is not a `Length`/`mm` value or is out of geometry range, `rotate` is not a whole number of degrees in `0..=359` (a deviation from RFC-020's closed set `{0, 90, 180, 270}` — ledgered in `compliance-report.md`; `360` and above is rejected rather than reduced, since a full turn is `0` and `rotate 450` is likelier a slip than a deliberate 90), the instance is placed more than once, or the `place` appears inside a called `fn`. (Placing an instance declared inside a called `fn` is a disclosed, deferred gap — RFC-020 Non-goals.) E10xx family |
| E1008 | invalid placement side (RFC-026) — `place … side SIDE` with `SIDE` outside the closed set `{top, bottom}`. `side` defaults to `top` when omitted; it is a whole-component placement fact, independent of (and never implemented via) RFC-018's per-pad `layer`. E10xx family |
| E1009 | invalid physics-constraint attribute (RFC-027) — a `#[ground]`/`#[high_current]`/`#[impedance]`/`#[bypass]`/`#[crystal_oscillator]`/`#[switching_converter]`/`#[bga_fanout]` attribute is malformed or misplaced: attached to the wrong declaration kind (the first three are net-only, the rest inst-only, none valid elsewhere), duplicated on one declaration or one merged net, an unknown/duplicate argument name, a missing required argument (`switching_converter`'s `inductor:`), a ground kind outside `{primary, secondary}`, more than one `#[ground(primary)]` net per design, a reference to a non-existent instance or pin, a crystal signal pin mapping to more than one pad, an array-typed instance target, or a malformed `diff_pair` physics bracket (unknown/duplicate field). Unit-type mismatches on numeric arguments are E110 (unit system, per RFC-011's organizing principle), a documented deviation from RFC-027's literal E10xx reservation — see docs/compliance-report.md. E10xx family |

## E11xx — package resolution (RFC-029)

Enforced at project load, before any `.cohdl` file is opened: an invalid
dependency declaration, an unresolvable version, or a locked-hash mismatch
gates the whole pipeline. These diagnostics anchor to `cohdl.toml`/`cohdl.lock`
lines rather than source spans (nothing has been parsed yet); in `--json` mode
they ride the ordinary diagnostics array with a whole-line location (col 1).
E1105 is CLI prose on stderr in every mode — deliberately unsuppressable,
never part of a `--json` diagnostics array (documented deviation, mirroring
E000's classification).

| Code | Meaning |
|---|---|
| E1101 | invalid `[dependencies]` entry — a version range (`^`, `~`, `>=`, `<`, `*`, `,`), a malformed or non-canonical version (leading zeros), an invalid dependency name, or a duplicate entry. CoHDL requires exact `X.Y.Z` versions permanently (RFC-029: hardware has no "safe patch" assumption); the help suggests the nearest exact version when one is discoverable |
| E1102 | unresolvable dependency — no package on disk *declares* the pinned version (versions come from package manifests, never directory names). The help lists the searched family dirs (`<project>/deps/<name>`, then the registry root's `<name>/`) and every version actually available |
| E1103 | locked-hash mismatch — the resolved package content re-hashes differently from its `cohdl.lock` row. The load-bearing RFC-029 guarantee: a version number is a human label; the hash is the identity. Hard error, never a warning; names both hashes |
| E1104 | pre-RFC-029 manifest — no `[dependencies]` section (or no `std` pin without `--no-std`). The help carries the exact section to add and names `cohdl update` as the automatic migration |
| E1105 | (warning, CLI prose) std override active — `--std`/`COHDL_STD` bypasses the locked std; the build is not reproducible. Mandatory and unsuppressable on every affected run |
| E1106 | package identity error — a package under a family dir declares a different name, carries no/an unparseable `[package]` identity, or two packages declare the same (name, version): a version is one immutable identity |
| E1107 | unparseable `cohdl.lock` — machine-generated file corrupted or hand-edited; the help says to restore it from version control or delete and re-resolve |
| E1108 | dependency version conflict — two *dependencies* pin different exact versions of the same package and the project's own manifest pins none (RFC-029 amendment: resolution walks the transitive closure; the project pin is the single authority and wins silently when present). Exact pins cannot be merged; the help says to pin the package in the project's `[dependencies]` to choose explicitly. Anchors to the later requirer's manifest line and names both requirers and both versions |

## E12xx — registry interaction (RFC-030)

CLI-level failures talking to registry.cohdl.org — deliberately a separate
block from E11xx (RFC-011's organizing principle: registry-interaction
failures are a different kind of mistake from local resolution/hash
failures, and E1204 in particular must never be conflated with E1103).
Like E11xx these are pre-source `PackageDiag`s. Human commands surface them as
CLI prose; `cohdl search --json` instead emits the existing diagnostic JSON
document on stdout when an E1204 registry/protocol failure occurs (successful
search output is the separate RFC-030 discovery schema). The API-docs sidecar upload
(`cohdl docs --publish` and the automatic upload after `cohdl publish` —
docs/apidocs.md) reuses this block unchanged: E1201 auth, E1202
server-refused (including the 200 MB sidecar cap), E1203 version not yet
published, E1204 unreachable. No new codes.

| Code | Meaning |
|---|---|
| E1201 | authentication missing or rejected — `cohdl publish` without a stored token, or the registry refused it; the help names `cohdl login` |
| E1202 | namespace rejection — a name outside the closed three-tier grammar (bare / `@brand/name` / `@contrib/name`), or the server refused a publish (bare name not owned by the official account, unverified brand, version already published, an archive whose own manifest disagrees with the publish, or a version declaring no `[package] license`). Checked locally pre-flight AND server-side (authoritative) |
| E1203 | package or version not published on the registry |
| E1204 | registry unreachable or response-protocol failure; dependency operations additionally name when no cached copy is available. Explicitly distinct from a hash mismatch (E1103): different kinds of mistakes, per RFC-030's failure modes |
| E1205 | `cohdl remove` of a name not in `[dependencies]` — the help lists the actual current dependency list, never a silent no-op |
| E1206 | client/server content-hash disagreement — a warning at publish time (the server's hash is authoritative for what cohdl.lock will verify); a hard error on download (corrupted content is never cached) |

### `cohdl suppliers` exit codes

The online audit runs only after the ordinary offline project check passes
and every instance binds to a part as at `build` (otherwise E801, exit 1).
It uses 0 when no audited binding is `unknown` or `mismatch` (including
`out-of-stock` and `unbound` reports), 3 when at least one binding is
`unknown` or `mismatch`, 1 for project-check or E1204 registry/protocol
failures, and 2 for invalid arguments. Exit code 3 belongs exclusively to
this command. Its `--json` success report is independent of RFC-010
diagnostics; an E1204 failure uses the existing diagnostic JSON document.
The report's shape (`schema_version: 1`) is specified in RFC-034 §5: one
object per supplier with `catalog` `listed` or `unlisted` and an `entries`
list, which is empty for an unlisted supplier. A value the registry cannot
be asked about (a `,` or control character, or over 256 bytes) is reported
per entry with a `note`, never as an E1204.

## E13xx — typed logical composition (RFC-032 `subdesign`)

A new kind of mistake per RFC-011's organizing principle: the composition
boundary's own contract — ports, containment, and the placement reach-in —
distinct from ordinary `fn`/`place` diagnostics. Array-typed use sites reuse
RFC-024's existing codes (E202/E211) unchanged, and unresolved names reuse
the RFC-016 classes (E202/E205), exactly as the RFC directs.

| Code | Meaning |
|---|---|
| E1301 | port-name mistake: a reference or connection names a port the subdesign does not declare (the help lists the real ports and names the port boundary), a port is connected more than once in one block, or a subdesign declares the same port twice |
| E1302 | required port not connected at the use site — the port's merged equivalence class never reaches outside the node (RFC-002 obligation semantics at the composition boundary) |
| E1303 | port-boundary type mistake: a non-`Pin` port type, a bare subdesign reference where a port is needed, a connection target that is neither a declared net nor an `INST.PIN`, a variant selector on a subdesign, or a port block on an array-typed use site |
| E1304 | recursive subdesign containment, direct or indirect — the full cycle is named, mirroring E501's discipline for cyclic `fn` calls |
| E1305 | placement reach-in path failure — the exact failing segment is named: an instance has no internals to walk into, or a segment is not an instance or subdesign inside the node (a `fn`-expanded instance retains no stable path) |
| E1306 | `nc` on a subdesign port — a port is a connection surface, not a device pin; an optional port is simply left unconnected |
| E1307 | a `subdesign` use site inside a `fn` body — a fn expands inline and retains no hierarchy path for the node to live under |

## E14xx — parameterized circuit construction (RFC-033)

| Code | Meaning |
|---|---|
| E1401 | expected a compile-time `Int` or `Length` (or a supported operand pairing) — a unit literal where a count is required, an Int where a `Length` coordinate is required, `Int + Length`, `Length * Length`, a non-`Int`/`Length` const type, or an expression given to a non-Int/Length generic parameter; a fractional numeric literal in an Int position is E1401, while an integer outside i64 is E1402 |
| E1402 | Int or Length overflow, `MIN / -1`, `MIN % -1`, an out-of-range integer literal, or a `Length / Int` that is not exactly representable (Length arithmetic never rounds) |
| E1403 | division or remainder by zero, including a known zero divisor inside a loop body that never runs |
| E1404 | reversed `for` range — the end is below the start (equal bounds are an empty loop, not an error) |
| E1405 | deterministic expansion budget exceeded: 100,000 entered iterations, 1,000,000 work items, or 64 active loop frames; reported before the excess object is materialized, never a partial build |
| E1406 | a declaration or operation not admitted in this context: `inst`/`subdesign` inside a `for` body (including an empty one), a directly authored named `net NAME: …` inside a `for` body (declare the named net outside the loop and join it inside via an anonymous `net _` through shared pins/ports; helper-fn private named nets called from loops are unaffected), or anything but `const`/`place`/`for` inside a layout loop |
| E1407 | cyclic constant / array-length dependency — the complete cycle is named (`N` → `leds.len` → `N`) |

## E15xx — contract clauses (RFC-036 draft — prototype)

**Provisional.** These codes back a prototype of the RFC-036 draft
("Contracts in CoHDL source"); the RFC is not Accepted and the block is not
centrally allocated. A clause's unit mismatch is not here — it is the
language's one unit-mismatch code, E110, exactly as RFC-011's organizing
principle requires.

| Code | Meaning |
|---|---|
| E1501 | a clause kind not admitted where it is written: `theorem` outside a `design`, `quantity` outside a `device` or closed design limit (no parameters, only arithmetic over constants and other design limits, available by `Design.name` to devices and subdesigns in a single-design compilation after local lookup), or any clause in a `fn` body or a `for` body |
| E1502 | clause-name mistake: two clauses (or quantities) of one declaration share a name, or a clause name collides with a pin, spec field, generic parameter, port, instance, use site or named net of the same declaration |
| E1503 | a clause reference does not resolve — the exact failing segment is named: not a pin/spec field/quantity/clause of the device, not a pin property (`voltage`/`current`/`resistance`), not a port or clause of a used subdesign (its internals stay behind its ports, RFC-032), a pin or instance named where a value is needed, or an array-typed instance (not referenceable in the prototype) |
| E1504 | value-kind mistake: a `requires`/`ensures`/`theorem` whose expression is not a proposition, a proposition used as an arithmetic/comparison operand, or a value given to `&&`/`\|\|`/`!` |
| E1505 | `#[source("…")]` rule: a device `ensures` (a trusted datasheet fact) without a source, or a source on any clause except device `ensures` or device `requires` (optional rating citation) |
| E1506 | cyclic clause reference inside one declaration — the full cycle is named (`a → b → a`) |
| E1507 | parameterised-quantity mistake: a quantity with parameters referenced without arguments, applied to the wrong number of arguments, a non-quantity applied to arguments, a parameter declared twice, or parameters on a non-`quantity` clause (argument units stay E110) |
| E1508 | `sequence` block mistake: an item names a net that is not a named design net or a controller that is not a non-array instance, a net/controller/assumption/invariant modelled twice, a guard that reads an item (or driven net) declared below it, an `assume` on a net no controller of the block drives, `under` naming no `assume`, or a value/quantity/quantifier inside a sequence expression (sequence expressions are propositional). A `sequence` outside a `design` body is E1501 |

## D00x — residual DRC (RFC-004; exactly four, never more)

| Code | Severity | Rule |
|---|---|---|
| D001 | error | voltage-exceed: `voltage_rating` spec < annotated net voltage |
| D002 | error | polarity-mismatch: `Polarized` anode pin on a `[gnd]` net |
| D003 | warning | single-driver: net whose only connected pin is a driver (`output`/`power_out`) — the driver drives nothing |
| D004 | error | multi-driver: net with ≥2 driver-type pins (`output`/`power_out`) |
