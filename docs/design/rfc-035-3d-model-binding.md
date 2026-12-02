# RFC-035: 3D model binding for footprints

> Accepted, 2026-12-02 (DR-040). RFC number and the E816/E817 pair confirmed in central allocation; the clause, the diagnostics and the emission contract below are settled. Supersedes the "not 3D models" non-goals of RFC-015, RFC-017, RFC-018 and RFC-022, one construct wide. Baseline: main `525799ea28468d55249fca8579a221810e1743f6` (2026-12-01), with RFC-033 and RFC-034 Accepted and included in note 10.

## Problem

Every loop that closes around a CoHDL board — reviewing it in KiCad, checking a connector against a mechanical assembly, letting a customer look at the product before it is built — currently ends where the pads end. Since RFC-018/022/023/025/031 a footprint carries real geometry; since RFC-020/026 the board carries a real outline and oriented placement; and `cohdl build` already hands KiCad a `.kicad_mod` library and a `.kicad_pcb`. What it never hands over is a single 3D model, so the board opens in KiCad as flat copper on an empty plane, and cohdl.ai has nothing to put in a 3D view.

That was a deliberate boundary, drawn four times: RFC-015 excluded "3D models" from the footprint-resolution scope, RFC-017 and RFC-018 excluded them from the library-content and footprint-format scope, RFC-022 repeated the exclusion for `mount_hole`. Each was correct at the time — there was no geometry to attach a model to. There is now, and the boundary has turned into the defect: a footprint library that cannot populate a 3D view is not the artefact a mechanical engineer, an assembler or a customer can sign off on, and "open it in KiCad and squint at the courtyard" is not a review.

## Goals

1. An author binds one 3D model to one footprint, in source, once — not per instance, not per design, not in a post-processing step.
2. The binding is package content: it travels inside the versioned, hash-verified package (RFC-029/030), so a design's 3D view is reproducible from its `cohdl.lock` exactly like its netlist or its datasheets.
3. KiCad sees it: both emitted KiCad artefacts carry KiCad's native `(model …)` clause, with the model resolvable inside the build output with no manual path setup.
4. cohdl.ai sees it without a CAD kernel: a neutral machine-readable manifest names each footprint's model file, its hash and its transform, so a viewer loads and places it without parsing the source or the STEP file's internals.
5. Zero schematic-correctness impact by construction, and no geometry understanding added to the compiler.
6. A broken or missing reference is reported, never silently ignored — a 3D model that quietly disappears turns a review into a wrong review.

## Non-goals

- **Not STEP/VRML parsing or inspection.** No bounding boxes, no unit detection inside the file, no vertex or solid checking. The compiler carries a reference and a transform, nothing more.
- **Not model authoring, generation, repair or fetching.** CoHDL does not synthesise, convert or download models.
- **Not external or variable paths** (`${KICAD10_3DMODEL_DIR}/…`, absolute paths) — see §2.
- **Not per-part or per-instance models, not multiple models per footprint, not scale**, not colour/material/appearance, not assembly drawings.
- **Not collision, interference or thermal checking** (DR-003's boundary is unchanged), and **not a DRC rule**: this RFC issues no D-code.
- **Not IPC-2581.** That document keeps carrying connectivity, specs and layout constraints; its 3D capability is out of scope here and no private extension is invented for it.
- **No change to `.net`, BOM, CPL or supplier artefacts.**

## Design

### 1. The clause

A footprint body gains one optional statement, a peer of `pad`, `mount_hole`, `courtyard`, `window` and `silkscreen`:

```cohdl
pub footprint SOT23_3 {
    pad 1: Rect_0_4x0_6mm at (-0.95mm, -1.05mm)
    pad 2: Rect_0_4x0_6mm at (0.95mm, -1.05mm)
    pad 3: Rect_0_4x0_6mm at (0mm, 1.05mm)

    courtyard { shape: rect, at: (0mm, 0mm), size: (3.0mm, 3.4mm) }

    model "3d/SOT-23.step" at (0mm, 0mm, 0.55mm) rotate (0, 0, 180)
}
```

```text
model_stmt := 'model' STRING [ 'at' '(' LEN ',' LEN ',' LEN ')' ] [ 'rotate' '(' INT ',' INT ',' INT ')' ]
```

- **`at (x, y, z)`** — three `Length` values in the footprint's own local frame, the same frame `pad` positions already use; omitted it is `(0mm, 0mm, 0mm)`. `z` may be negative: a body that sits below its own origin, or a model whose origin is at the lead tips. **Consumers convert, the language does not (2026-12-02, owner ruling):** the frame is the footprint's, +y down, in every place CoHDL states a model transform — source, `fmt`, and the neutral `<design>-models.json`. A consumer whose model frame differs converts on the way out: KiCad's 3D model frame has +y up (the board's −y), so the emitted KiCad clause carries `(offset (xyz x −y z))`, pinned by `tests/rfc035_emit.rs`. `rotate` reaches KiCad unchanged. A model file is in its consumer's model frame — a STEP bound for KiCad has +y up — which is why `tools/gen_models.py` writes y negated and `tools/check_models.py` reads it back the same way.
- **`rotate (rx, ry, rz)`** — three whole degrees in `0..=359`, applied X then Y then Z about the model's own origin: the same convention, and the same range, that board-level `place … rotate` has carried since the 2026-12-01 amendment (RFC-020). Omitted it is `(0, 0, 0)`.
- **Defaults render as absence.** `model "x.step"` with no transform is canonical form; `at (0mm, 0mm, 0mm) rotate (0, 0, 0)` is never emitted by `fmt` and is rejected on input as a redundant restatement of the default (E816).
- **No `scale`.** KiCad permits one. A scale here is a workaround for a model authored at the wrong size, it is invisible in the source, and getting it wrong makes a board look right in 3D while being wrong — exactly the failure this RFC exists to prevent. Models are authored 1:1 in millimetres. Recorded as an open question rather than left silently missing.
- **At most one `model` per footprint.** KiCad permits several (a body plus a thermal slug, a two-piece connector body). CoHDL does not, because *which* piece is the part is not a fact the compiler can check and two clauses claiming the same land is a review hazard. A duplicate is E816.
- **`model` is contextual inside a footprint body**, like `pad`: not a reserved word elsewhere, no other construct changes meaning.
- **The binding site is the land, and the library must keep that claim true.** A body is emitted into a footprint artefact (§4a), so the model is written where a footprint is written: one land, one body. Where one land currently serves two bodies, the defect is the land, not the binding — §5 fixes the five chip lands that do.

### 2. Path: package-relative, and why nothing else

One string literal, resolved relative to the package root of the footprint's own package — the same base `#[doc(...)]` (RFC-017) already uses, with the same discipline: the author states where the file is, the compiler never guesses.

Closed extension set: `.step`, `.stp`, `.wrl`, case-insensitive. STEP (`.step`/`.stp`) is the first-class form — it is what KiCad 7+ reads, what mechanical CAD reads, and what a browser viewer can convert from. `.wrl` is accepted because a large part of the existing KiCad model library still ships it; it is legacy here, and a package that wants both for one land must vendor the STEP (one clause, §1).

**No external or variable paths, deliberately.** `${KICAD10_3DMODEL_DIR}/…` and absolute paths are rejected (E816). The reason is the doctrine RFC-029 made non-negotiable: a fabricated board cannot be hot-fixed, so its inputs must be pinned. A model reached through an environment variable is not pinned — it resolves differently on the next machine, and a browser cannot resolve it at all. A package that needs a KiCad model vendors the file, with its licence and its provenance (§5). This is stricter than KiCad's own convention, and that is the point.

### 3. What is checked, where, and what never is

| Fact | Checked by | Stage | Code |
|---|---|---|---|
| clause well-formed: arity, `Length` vs degree, no scale, no duplicate, no redundant defaults | compiler | `check` | E816 |
| path is package-relative (no `$`, no absolute), extension in the closed set | compiler | `check` | E816 |
| the file exists and is a regular file inside the package | compiler | `build`, `publish` | E817 |
| the model is the right part, the right way up, the right size | a human, in a viewer | never | — |

Existence is checked at `build` and `publish`, not at `check`, for the same reasons `board_outline`'s DXF entity is read at build (E1006) and a footprint's pad numbers are compared to its device at build (E807): those stages already touch the file system and already own "the artefact would be wrong" diagnostics, while `check` stays a source-only verdict. `publish` is the library gate, because a package with a dangling model is a package whose every consumer's 3D view is silently incomplete.

Nothing about the model's contents is ever validated. The compiler opens the file to hash it and to copy it, for no other reason.

### 4. Emission

**(a) `.kicad_mod`** — the footprint library file (RFC-018, `out/footprints/<base>.kicad_mod`) gains KiCad's own clause:

```text
(model "${KIPRJMOD}/3d/@st_stm32__SOT-23.step" (offset (xyz 0 0 0.55)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 180)))
```

and the model file is copied to `out/3d/<scope>__<basename>`, where `<scope>` is the owning package name with path separators mapped to `_` (`@st/stm32` → `@st_stm32`). The scope prefix is unconditional, not "only on collision": a build is a pure function of its inputs, and a name that depends on which other packages happen to be in the graph is not. `${KIPRJMOD}` is KiCad's own variable for the project directory, which is exactly what `out/` is when it is handed over.

A design that uses no models emits nothing new: no `out/3d/`, no clause, byte-identical artefacts.

**(b) `.kicad_pcb`** — the board artefact (RFC-020/026) embeds the same clause in each placed footprint that carries a model, from the same derivation as (a): one derivation, two renderings — the anti-drift shape RFC-031 already mandates for silkscreen.

**(c) A neutral manifest**, `out/<design>-models.json`, schema_version 1, written whenever at least one placed footprint carries a model:

```json
{
  "schema_version": 1,
  "models": [
    {
      "footprint": "@st/stm32::footprints::sot23::SOT23_3",
      "file": "3d/@st_stm32__SOT-23.step",
      "sha256": "3f0c…",
      "offset_mm": [0, 0, 0.55],
      "rotate_deg": [0, 0, 180]
    }
  ]
}
```

This is the artefact cohdl.ai consumes: paths relative to the output directory, millimetres, degrees, and a hash to verify the bytes it fetched. Additive: every existing artefact keeps its bytes, and `cohdl build --json`'s `build` object gains a `models` key only when the file is written.

**Not emitted: IPC-2581** (§Non-goals). The gap is recorded, not papered over with a private element.

### 5. Package content, and the library rules this RFC imposes

A package's content kinds (RFC-017) become four: `.cohdl` source, documents, footprint symbols, and **model files**. A model file is not a fifth declaration kind — it is reachable only through a `model` clause, its bytes travel in the package archive and are covered by the package hash, and it is never resolved as a name.

The package API docs document (`cohdl docs`, schema v2) gains, per footprint, an optional `model` object: `path`, `offset`, `rotate`, and the model's `sha256` when it is known.

The emitted copy is the model **file**, byte-identical, never converted. A conversion at emit time (STEP→glTF) would be a product feature with a version and a cache, not a compiler side effect.

Because the language can only carry what the library vendors, this RFC also fixes the library rules:

- **One land, one body.** A footprint carries the body of the parts it serves. A land that would need two bodies is two lands, named apart. The compiler cannot check this (§3); library review and the model's visibility can.
- **The chip-passive lands split by component class.** `CHIP_0201`…`CHIP_1206` each serve both `ChipResistor` and `MLCC` today — 6,070 part declarations on five lands, whose bodies differ by 43–78% in height (0402: 0.35 mm against 0.50 mm; 0603: 0.45 mm against 0.80 mm). Whichever body such a land carried, it would be wrong for the other class in every design. They split into a resistor family and a capacitor family named with IPC-7351's own prefixes, `RESC_{EIA}` and `CAPC_{EIA}` (`RESC_0402`, `CAPC_0402`, …), replacing the invented `CHIP_{EIA}` template; `CHIP_1210`/`CHIP_2010`/`CHIP_2512` become `RESC_*` (no MLCC parts use them). This is a breaking `passive` release generated by `tools/gen_passive.py`, and it is also the moment the resistor and capacitor land patterns stop being one compromise: the two classes carry different bodies, and from 0603 upward their termination bands differ as well, so IPC-7351 lands them differently there. At 0201 and 0402 the datum sheets put both classes on the same length, width and termination band — measured 2026-12-02 against the sheets vendored in `lib/passive/docs/` — so at those two sizes only the body separates them.
- **The datasheet check is the datasheet's own tolerance (2026-12-02, owner ruling).** A body passes when it lies inside the datasheet's stated min..max in every dimension (length, width, height), and its record states the deviation from nominal; where the datasheet states only a nominal, the body must be within 0.02 mm of it. Inside the part is a measurement, outside it is a defect: a KiCad SOD-123 body at 3.8 mm against Diodes' 3.55–3.85 mm passes and records +0.10 mm; a KiCad SOD-323 body at 1.11 mm against a 1.10 mm maximum fails, as the 0.64 mm KiCad crystal fails against the ABM8's 0.80 mm. Re-scoring the passive and ESP32 batches under this rule moved five lands, `RESC_0805`/`1206`/`1210`/`2010`/`2512`, from refused to vendored (each KiCad body lies inside its Yageo or Vishay row); no accepted body moved, since each sits on its nominal. **A maximum is an envelope, not a dimension (owner ruling):** where a datasheet states only a maximum (typically package height), that maximum may size a body CoHDL *generates* — the body is built at the maximum and its record says "maximum envelope; the datasheet states a maximum only", which never understates the part for clearance — but it can never *validate* a third party's body, KiCad's included: anything shorter passes "≤ max", which is exactly how the 0.64 mm KiCad crystal would pass a 0.80 mm maximum. A dimension stated only as a maximum leaves a third-party body unverified, and the land takes a generated body. `tools/check_models.py` enforces both halves.
- A model is vendored only when the package may redistribute it. Licence and exact provenance — upstream library, file, version, and any re-orientation performed — are recorded next to the file, the way a datasheet already is.
- A model that had to be rotated or offset to sit correctly records the transform **and** the fact of the adjustment; an unexplained `rotate (0, 0, 180)` is tomorrow's bug report.
- First tranche, by real demand rather than completeness: the passive chip lands (0402/0603/0805/1206), `SOT-23`/`SOT-23-6`/`SOT-223`, the SOIC/QFN/QFP lands the library already carries, the crystals, and the WR-PHD headers added on 2026-11-28.

## Type-system-first test

Does this belong in the type system? No, and the test says why: the type system owns facts that declarations alone can settle. A model reference settles nothing about the circuit — its only checkable properties are structural (E816) and existential (E817). It is equally not DRC: RFC-004's residual DRC is for checks emergent from the whole connectivity graph, and a 3D body is emergent from nothing. So the construct lands as one structural clause, one build-time existence check, zero D-codes and zero netlist semantics.

## Conceptual impact

- **Footprint** (note 2) gains one optional external artefact; its row moves from geometry-only to "geometry, and optionally one 3D model".
- **Package content** gains a fourth kind (§5), amending RFC-017's "exactly three content kinds".
- **The layout door** (note 1) stays exactly as narrow as it was. A 3D model is not a layout opinion, it is the part's own body; nothing here lets the compiler choose, place or route anything.
- RFC-015/017/018/022's "not 3D models" non-goals are superseded **by name**, rather than quietly contradicted.
- **Footprint naming** (RFC-021) gains two family templates, `RESC_{EIA}` and `CAPC_{EIA}`, in place of the invented `CHIP_{EIA}` — a second, narrow supersession: the one thing that tells the two chip classes apart is the body's height, and a name that cannot carry a class cannot carry a body.

## Coherence matrix row

| Concepts | Grammar | Oracle | Diagnostics | Netlist | Compat | Trust |
|---|---|---|---|---|---|---|
| Low | Low | Low | Med | Low | Low | Med |

- **Grammar (Low):** one new clause inside a body that already has keywords, built from an existing string literal and the existing `at`/`rotate` shapes. No reserved word added anywhere else.
- **Oracle (Low):** the compiler cannot tell whether the model is the right part, the right way up, or the right size; a human sees that in a viewer. That is a presentation oracle, not a correctness one — this is the lowest-oracle construct in the RFC set, and it is why the rest of the design keeps the surface small.
- **Diagnostics (Med):** two new codes, one structural (`check`), one existential (`build`/`publish`).
- **Netlist (Low):** no `.net`, BOM or CPL byte changes. The two KiCad artefacts gain a clause only for footprints that carry a model; the manifest appears only when one is used.
- **Trust (Med):** a vendored binary is trusted content, hash-verified inside a version-locked package, with its licence recorded — the same trust shape as a datasheet.

## Gradeability

| Fact | Checked by | Stage |
|---|---|---|
| clause parses; arity and unit kinds correct | parser/checker | `check` |
| extension in the closed set; path package-relative; single clause; no redundant defaults | checker (E816) | `check` |
| file exists, is a regular file, lies inside the package | build (E817) | `build`, `publish` |
| model bytes copied byte-identically | hash-compare test | `build` |
| `.kicad_mod` clause exact, `${KIPRJMOD}` path, canonical transform | golden test | `build` |
| `.kicad_pcb` clause matches the `.kicad_mod` derivation | golden test | `build` |
| `-models.json` schema, hash and transform | golden + schema test | `build` |
| footprints without a model keep every existing byte | byte-equality test | `build` |
| package archive contains the file; package hash covers it | publish test | `publish` |

## AI-generatability

A `model` clause is one line, and an agent writes it only when it has the file: an invented path fails E817 at build, which is the desired behaviour and the reason the existence check sits at build rather than in a warning. The **choice** of model is not generatable — it is vendoring, a licence check and a visual confirmation, all human acts, all recorded.

## Alternatives

**A. Bind the model per part (an AVL entry item) instead of per footprint.** Rejected on measurement, 2026-12-02: the library's 3,298 part declarations name 282 footprints, and `LQFP_100_14X14MM_P0_5MM` alone serves 357 parts whose body is identical — per-part models would mean 3,298 files instead of 282, and, decisively, `.kicad_mod` is emitted per footprint (`emit_kicad_mods` walks the world's footprints, not its parts), so a per-part model could never reach the footprint library a KiCad user opens. Where per-part truth genuinely differs — two vendors' bodies on one honestly-named land, a USB-C shell depth — an entry-level override rides on this syntax additively (open question 3). Where a whole *class* differs, the land was the defect, and §5 fixes it.

**B. Reference KiCad's own model directories.** Rejected in §2: it defeats reproducibility and no consumer but KiCad-on-the-same-machine can resolve it.

**C. Infer the model from the MPN or the footprint name.** Rejected: there is no oracle, and a silently wrong model is worse than a missing one.

**D. Support scale, multiple models, and both `.wrl` and `.step` per land in v1.** Deferred: each adds a way to be wrong that the source cannot express, and none is needed by the first real boards.

**E. `#[model("…")]` as an attribute rather than a clause.** Rejected: attributes in this language are opaque metadata with guaranteed zero impact (RFC-012/013); a model must be validated, emitted and copied, so it is a real clause with real consequences.

**F. Emit converted glTF for browsers.** Deferred to the product: conversion belongs to cohdl.ai, with a version, a cache and a failure mode of its own. The language hands over the STEP and its transform.

## Compatibility

Purely additive, and provably so: a footprint with no `model` clause renders the exact bytes it renders today, no new directory appears, and no existing source becomes invalid. The two KiCad artefacts change only where a model exists; `-models.json` is a new file. `cohdl fmt` gains one canonical clause form and reformats nothing else.

## Tooling & operations

- **`cohdl fmt`:** one line, `model "<path>"`, then `at`, then `rotate`; defaults omitted; idempotent like every other canonical form.
- **Build:** `out/3d/` joins the existing artefact manifest, so a model removed from source is swept from the output like any stale artefact.
- **Publish:** the archive gains binary content; `.step` files run from tens of kilobytes to a few megabytes. Package-size and per-file registry limits are recorded as an open question, not settled here.
- **KiCad:** `${KIPRJMOD}` resolves to the project root, so opening `out/` as a project shows the models with no path setup.
- **cohdl.ai:** consumes `-models.json` plus the copied files, and needs no CoHDL-specific knowledge beyond the schema version.
- **Library, from acceptance:** the chip-land split (§5) is a breaking `passive` release — `src/check/ipc7351.rs` gains the two family templates and their E808 sub-cases, `tools/gen_passive.py` writes the class-specific footprint reference, and `lib/passive/docs/README.md`, `lib/passive/src/pads.cohdl`'s consumers, `tests/rfc034_map.rs` and any example naming `CHIP_*` follow. Every other package is untouched, and a design pinned to the old `passive` version keeps its bytes (RFC-029).

## Teaching cost

One sentence, learned once: *a footprint may carry one 3D model — a file inside the package, plus where its origin sits and which way it faces; the compiler carries it and never reads it.* Everything else about the model is settled where a human can see it.

## Failure modes

- **Model missing or renamed** → E817 at build/publish, naming the path and the package root. Loud, early, in the library's CI rather than in a customer's review.
- **Model present, oriented or sized wrong** → visible in KiCad/cohdl.ai; the author fixes the transform. Not automatically detectable, by design.
- **Right model, wrong part** (an 0603 body on an 0402 land) → not detectable; the same trust boundary pad geometry already carries.
- **A package redistributing a model it may not** → a policy failure, caught by library review and the recorded licence, not by the compiler.
- **Archive bloat** → bounded by the 1 MB per-file cap (open question 5, resolved) and by generating any larger body.
- **Vendored but untracked file** (a wrong `.gitignore`) → E817, which is exactly how the mistake should surface.

## Open questions

1. `scale`: never, or a documented escape hatch with a mandatory `#[intent(...)]`?
2. Multiple models per footprint (connector body + separate shield), and how a second clause would be distinguished.
3. Per-part override on the AVL entry, for the residual case of two vendors' bodies on one honestly-named land (a USB-C receptacle shell, a connector shroud). Not needed while §5's one-land-one-body rule holds.
4. A deprecation timeline for `.wrl`.
5. Registry per-file and per-package size limits for vendored STEP files. **Resolved 2026-12-02 (owner ruling): 1 MB per model file.** A body above the cap is measured but never vendored; the land ships a generated body (rung 4 of the library waterfall) whose record names the manufacturer file, its commit, its sha256 and its extents, with the sentence "manufacturer model exists and permits redistribution; not vendored because it exceeds the package size policy" where that is the case. `tools/check_models.py` fails any model file over the cap, naming the policy, so an oversized body is caught in library CI rather than by a failed publish. The forcing measurement: Espressif's own module models, which their licence permits redistributing, total 253 MB for the 30 that match `@espressif/esp32`'s lands (median 7.6 MB, largest 19.9 MB), and the registry's publish path reads the whole package into a Worker (about 128 MB of heap) behind a 100 MB request cap. Compressed STEP (`.stpz`) does not change that: even a fivefold reduction leaves about 50 MB of models in one package, still past the heap any single publish can afford once the archive is buffered and parsed, and it would widen this RFC's closed extension set for no publishable result.
6. Whether `check --strict` should also run the E817 existence pass, for library CI that wants it without a full build.

## Migration path

None required. Library packages adopt the clause one vendored model at a time, each a version bump of that package; designs pick the new version up through `cohdl update` exactly as they do for any other library change. No source rewrite, no artefact format version bump.

## Decision

**Accepted, 2026-12-02** — the owner's decision, recorded as DR-040. Scope is deliberately one construct wide: a footprint-level, package-relative, single-model binding with STEP first-class, validated structurally at `check` (E816) and existentially at `build`/`publish` (E817), emitted into both KiCad artefacts and into a neutral JSON manifest, with no scale, no multiple models, no external paths, and no geometry knowledge in the compiler. Acceptance commits the project to DR-040, to the RFC number and the E816/E817 pair as allocated, and to synchronized amendment of note 10, note 2's footprint row, and RFC-015/017/018/022's non-goals — done in the same pass as this decision. Implementation follows: the language surface and both diagnostics (done, `feat/rfc-035-model` `ab5fc86`), then emission, then the breaking `passive` release that gives the chip lands one body each.

Implementation status, 2026-12-02 (branch `feat/rfc-035-model`; split for review on 2026-12-04 into `feat/rfc-035-stage12`, stages 1 and 2, and `feat/rfc-035-stage3` stacked on it, with no commit rewritten): stage 1 — the clause, `fmt`, E816 and E817 — is `ab5fc86`; stage 2 — emission into `.kicad_mod`, `.kicad_pcb`, `out/3d/` and `out/<design>-models.json` from one shared derivation — is `4dcd4d7`. 1,125 tests green, and the three example builds are byte-identical to the pre-RFC compiler in every output file. Two implementation notes belong with the spec: the emitted clause is pcbnew's own shape, `(offset (xyz …)) (scale (xyz 1 1 1)) (rotate (xyz …))`, where the identity `scale` is KiCad's own "no scale" field rather than the scale feature this RFC excludes; and the manifest names a footprint by the compiler's module path (`boards::R0402`), the form a source file can actually write. One open check for a human: a non-zero transform on a footprint placed on the **bottom** side has not been confirmed in pcbnew, because no reference board carries one. Stage 3, the breaking `passive` release, waits on the `RESC_0402`/`CAPC_0402` pad and courtyard numbers.

Stage 3 rulings, 2026-12-02: fabrication and placement tolerances are F = P = 0.1 mm; lands are the envelope over every part that can mount, alternates included; the imperial EIA code names both families; the 0402 resistor and capacitor lands are accepted as differing, through the MLCC ±0.20 dimension code; and `CAPC_0201` is held until each 0201 MLCC part is resolved to its Yageo dimension code. The arithmetic, its evidence and the per-size lands are in the note "Stage 3 land proposal — RESC_* / CAPC_*".

Rulings taken during review, 2026-12-02, both the owner's: the binding site stays the **footprint**, not the part (Alternatives A), and the chip-passive lands **split into a resistor family and a capacitor family** so that one land carries one body (§5, Conceptual impact). Neither ruling changes the clause, the diagnostics or the emission contract; the second one lands as a breaking `passive` release in the library phase, after acceptance.
