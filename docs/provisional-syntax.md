# Provisional constructs (MVP-pragmatic, pre-RFC)

The Language Specification (`docs/design/10-language-specification.md`) lists
constructs that are load-bearing for any real design but have **no Accepted
RFC yet** (its "Not yet specified" section). The MVP demo cannot run without
some of them, so this document pins down the smallest honest version of each.
Everything here is **provisional**: an Accepted RFC on the conol.ai design
repository supersedes this file, and each choice is written to be replaceable
without disturbing the accepted mechanisms (RFC-001…007).

Design discipline applied throughout: no string heuristics, no magic defaults,
nothing the type checker can't inspect (Constitution hard constraints). Where
v1 (branch `legacy`) had a convention-hack, v2 makes the fact explicit syntax.

## 1. Projects, files, and scope

- A **project** is a directory with a `cohdl.toml` manifest:

  ```toml
  [package]
  name = "demo-board"          # output file base name

  [design]
  top = "Board"                # the `design` to compile
  ```

- Source files are all `*.cohdl` under the project's `src/`, plus every exact
  package pinned in `[dependencies]` and `cohdl.lock`. `std` is an ordinary
  pinned package whose public traits form the implicit prelude; `--std <dir>`
  overrides that one package for development, and `--no-std` omits it.
- **Scope — graduated to RFC-016 (2026-07-14).** The original provisional
  choice here ("one flat global scope, no `module`/`use`, `pub` recorded but
  not enforced") is superseded by the Accepted module system: a package's
  module tree mirrors its file tree under `src/`, `use path::Name;` imports
  one name, `pub` is enforced across package boundaries, and same-name
  declarations collide per module path (`E201`) rather than globally.
  Single-package ergonomics are unchanged by design (every name in the
  package stays visible unqualified, and pub `std` items remain implicitly
  in scope as the standard prelude). See `docs/design/rfc-016-modules.md`
  and the RFC-016 section of `docs/compliance-report.md`.
- `cohdl check <dir>` / `cohdl build <dir>` also accept a single `.cohdl` file
  (treated as a one-file project named after the file, std included).

## 2. `part` — MPN binding (Conceptual Model's Part concept)

Carried forward from v1's real shape, adapted to v2's positional generics:

```cohdl
pub part MLCC_100nF_16V: MLCC<100nF, 16V, 10%> {
    primary { mfr: "Samsung", mpn: "CL05B104KO5NNNC", footprint: CAPC_0402 }
    alt     { mfr: "Murata",  mpn: "GRM155R71C104KA88D" }
}
```

- A `part` binds a **fully-concrete device instantiation** (every generic
  argument a literal — no generic parameters may remain open) to an AVL.
- Exactly one `primary`, zero or more `alt`. `primary` **must** carry `mpn`
  and `footprint` (checked the moment the `part` is declared — the Conceptual
  Model's "MPN binding is non-optional at declaration" promise). `alt` must
  carry `mpn`. `mfr` is optional metadata. `footprint` — **graduated to
  RFC-017 (2026-07-14)** — is a SYMBOL reference to a `footprint`
  declaration (never a string), resolved via RFC-016's module rules; the
  original verbatim-KiCad-string form is now a targeted parse error.
- Either entry may also carry `supplier ID "PART_NUMBER" [at (X, Y)]
  [rotate N]` items — **graduated to RFC-034 (2026-10-30)** — binding the
  entry to one supplier's part number and to that supplier's footprint frame.
  The rules, the mapping and the CPL outputs are in note 10, "Supplier
  bindings and placement files"; E813 owns the clause's errors.
- An instance binds to a part in one of two ways:
  1. **By name:** `inst c1: MLCC_100nF_16V` — the part is used as the type.
  2. **By exact match:** `inst c1: MLCC<100nF, 16V, 10%>` — after
     monomorphization, if a part exists whose device and resolved spec values
     match exactly, the instance binds to it. If several match, the
     lexicographically-smallest part name wins (the SHORT name since
     RFC-016, fq path as tiebreaker — module layout never changes the BOM;
     deterministic; noted in the
     build output).
- `cohdl build` (emitting netlist + BOM) **requires every instance to be
  part-bound** (`E801` otherwise) — this is what makes "the BOM lies"
  structurally impossible. `cohdl check` does not require part binding.

## 3. Pin roles — superseded by RFC-008 (now Accepted, no longer provisional)

This section originally made the role annotation optional with a documented
`passive` default. **RFC-008 (Accepted 2026-07-13) retired that default**:
every device pin now carries an explicit role annotation from the closed
six-value set, and an unannotated pin is a compile error (`E901`). Package
variants (`variants {}`, `pins[VARIANT]`, `spec[VARIANT]`, `[VARIANT]`
selectors) are likewise RFC-008-governed. See
`docs/design/rfc-008-pattern-matching.md` and the Language Specification's
"Structural variants" section — those are normative; nothing here overrides
them.

```cohdl
pub device AP2112K_3V3 {
    pins {
        required VIN:  1 [power_in]
        required GND:  2 [power_in]
        required EN:   3 [input]
        optional NC:   4 [passive]     // explicit — no unannotated pins
        required VOUT: 5 [power_out]
    }
}
```

- Role vocabulary (closed): `input`, `output`, `bidirectional`, `passive`,
  `power_in`, `power_out`. Trait pins stay abstract (`required A: pin`) and
  take no role annotation.
- **Driver-type pins** = `output` and `power_out`. Only the two driver DRC
  rules (D003/D004) consume roles.

## 4. Net annotations (needed by voltage-exceed / polarity DRC)

v1 inferred net voltage and "is GND" from net-name string parsing, which
failed on real designs. v2 annotates explicitly, in brackets after the name:

```cohdl
net VDD_3V3 [3.3V]: ldo.VOUT, mcu.VDD, c1.A
net GND     [gnd]:  usb.GND, mcu.GND, c1.B
net USB_DM:         usb.DM, mcu.USB_DM        // un-annotated is fine
```

- At most one annotation per `net` declaration: a `Voltage` literal (the net's
  nominal voltage) or the marker `gnd`. A non-Voltage unit literal here is a
  unit-type error (RFC-001's comparison discipline).
- When nets merge (below), conflicting voltage annotations (different values)
  are a compile error; `gnd` + a voltage annotation on the same merged net is
  likewise contradictory. Merging identical annotations is fine.
- DRC reads **only** these annotations — never net names.

## 5. Net semantics and merging

- `net NAME: member, member, …` — members are instance-pin references
  (`inst.PIN`), fn-parameter pins, or trait-role pins on generic-typed
  parameters (`target.A`, resolved through the impl mapping at
  monomorphization, per RFC-003/007).
- The same pin appearing in two `net` declarations merges them into one
  electrical net (union-find, as in v1) — this is also how a `fn`'s internal
  nets join the caller's nets through pin arguments.
- The merged net's emitted name is the lexicographically-smallest
  design-body-level name among its declarations; if none (all from expanded
  `fn` bodies), the smallest call-chain-qualified name. Deterministic.
- `net _: …` — anonymous; gets its call-chain name (RFC-006). Anonymous nets
  are the normal form inside `fn` bodies.
- A `net` declaration must name at least one member (grammar) and, after
  expansion, at least one instance pin (`E601` — RFC-004's W002
  reclassification: floating net is a compile-time structural error).
- `nc: pin, pin, …` — allowed in `design` **and** `fn` bodies (RFC-002 defines
  it as syntactically parallel to `net`; allowing it where `net` is allowed is
  the reading that lets a sub-circuit `fn` resolve its own instances' unused
  pins). The exhaustiveness check itself still runs once, at final design
  assembly, per RFC-002.

## 6. `designator_prefix` on traits (RFC-005's prefix mapping)

Carried forward from v1 verbatim (RFC-001's example already shows it):

```cohdl
pub trait Capacitor: TwoTerminal {
    designator_prefix: "C"
    spec { capacitance: Capacitance, voltage_rating: Voltage, tolerance: Tolerance }
}
```

- Only traits carry `designator_prefix`. A device's prefix = the prefix of the
  lexicographically-smallest trait name (SHORT name since RFC-016, fq path
  as tiebreaker) among its implemented traits that
  declares one; default `"U"` when none does (v1-compatible).
- `#[designator("U7")]` on an `inst` statement overrides the full designator
  (prefix + number), resolved before fresh assignment per RFC-005.

## 7. Residual-DRC rule concretions (RFC-004's four rules)

| Code | Rule | Fires when |
|---|---|---|
| `D001` | voltage-exceed (error) | an instance has a `voltage_rating` spec (that exact field name, `Voltage`-typed) and is connected to a net whose voltage annotation exceeds it |
| `D002` | polarity-mismatch (error) | a `[gnd]` net connects to the pin mapped to `Anode` by a `Polarized` impl, or to `Cathode` for an explicitly reverse-biased shunt |
| `D003` | single-driver (warning) | a net whose only connected pin is a driver (`output`/`power_out`) — the driver drives nothing; likely unfinished wiring (role-aware per RFC-004/008) |
| `D004` | multi-driver (error) | a net has two or more driver-type pins (`output`/`power_out`) |

Nothing beyond these four — a fifth "structural" rule request means re-running
the type-system-first test (RFC-004 Tooling & operations).

### D002 and reverse-biased shunts

For a unidirectional TVS across a positive supply, connect the anode to
`[gnd]` and the cathode to the protected rail. Declare the empty marker
once and implement it explicitly on each device intended for this use.
Keep the physical pin roles in the `Polarized` impl.

```cohdl
pub trait ReverseBiased: Polarized {}

pub device Clamp {
    pins { Return: 1 [passive], Line: 2 [passive] }
}
impl Polarized for Clamp { pins { Anode: Return, Cathode: Line } }
impl ReverseBiased for Clamp {}
```

D002 checks each fully qualified `Polarized` impl independently. For the
reverse check, `ReverseBiased` must have exactly one direct parent, that
specific `Polarized` trait, and declare no pins, specs or designator prefix.
Both roles must resolve on the same device. Indirect inheritance, multiple
direct parents and unrelated namesakes leave the forward check in place.

The marker trait may come from another package. Write its `impl` in the
package that defines the device, in any file or submodule. This opts in
**every instance** of that device. An impl in a board or dependency that
does not define the device still participates in normal trait checking
(RFC-003). D002 compares the original package names of the device and
the marker impl. For example, `lamp-io`, `lamp_io` and `@lamp/io` all use
the module root `lamp_io`, but each can opt in only its own devices.
The forward check remains in effect if either source has ambiguous or
unknown ownership, including when a dependency named `src` shares the
project's `src/` prefix.

Only `[gnd]` triggers D002. Net names, `[0V]` and `#[ground(primary)]`
do not identify ground for this rule. D002 does not infer bias from a
part number or verify the voltage on the other pin. D001 still checks
`voltage_rating` independently.

## 8. fn parameters and call arguments (completing RFC-006/007's surface)

- Parameter types: `Pin` (a pin reference), a generic type parameter name
  (`target: D`), or `impl Trait` (desugared per RFC-007).
- Call arguments: a pin reference (`mcu.VDD`, `ferrite.OUT`, or a `Pin`
  parameter being passed through) for `Pin` parameters; an instance name for
  generic/`impl Trait` parameters.
- Calls: `name::<generic-args>(args)` (turbofish, per RFC-006's examples) or
  `name(args)` when the fn has no generic parameters. Generic args are
  positional, as everywhere in v2.

## 9. Slot drills on pads (`drill: (w, l)`)

RFC-018 gave `pad` a scalar `drill:`, so every hole CoHDL could describe was
round. Real connectors disagree: a USB Type-C receptacle's shield legs seat in
**plated slots**, and the openmicro board had been carrying a written-down
compromise — a 0.6mm round hole standing in for a 0.6 x 1.7mm slot. The
connector and its corrected padstacks now live together in
`lib/usb/src/connectors/type_c.cohdl`. A footprint that lies about its own
holes is not a footprint.

Provisional, pending an RFC on conol.ai:

```cohdl
pub pad P_USBC_Shield_T {
    shape: oval
    size: (1mm, 2.1mm)
    layer: through_all
    plating: plated_through_hole
    drill: (0.6mm, 1.7mm)   // slot: width, length
}
```

`drill: D` (a scalar) stays exactly what it was — a round hole. `drill: (w, l)`
is an obround slot. This is deliberately the SAME scalar-or-tuple split
RFC-023 gave `mount_hole` (`diameter D` for a circle, `size: (w, h)` for a
rect/oval), so the language has one convention for "this hole is elongated"
rather than two spellings of it.

Checked at declaration, all E805 (the existing pad-validity code — a slot is
not a new kind of mistake, so it does not get a new code):

- each dimension is a positive, projectable `Length`, exactly as the scalar
  form is checked;
- a slot is exactly `(width, length)` — other arities are rejected;
- a `circle` pad may not carry a slot (the hole would break out of its own
  annular ring); the help names `shape: oval` as the fix;
- the slot must fit inside the pad's own size per axis, and the diagnostic
  names the offending axis rather than reporting a bare "too big".

KiCad gets `(drill oval w l)`, as for RFC-023's non-circular mount holes.
IPC-2581 B1 preserves unequal axes as a `SlotCavity` on a through-board
`ROUT` layer, independent of the copper land. Equal axes give a round
`Hole`. See [IPC-2581](ipc2581.md) for reader compatibility.

## 10. Bounded fabrication controls on SMD pads

Manufacturer land patterns sometimes require details that cannot be left to a
board-wide default: one 45-degree orientation chamfer, a four-corner radius, a
stated solder-mask frame, or a reduced/omitted stencil aperture. The bounded
forms below are provisional, pending an RFC on conol.ai:

```cohdl
pub pad P_ManufacturerLand {
    shape: rect
    size: (0.675mm, 0.275mm)
    layer: top_copper
    plating: smd
    chamfer: (bottom_right, 0.201mm)
    mask_expansion: 0.05mm
    paste: (0.4mm, 0.15mm)
}

pub pad P_RoundedLand {
    shape: rect
    size: (0.8mm, 0.8mm)
    layer: top_copper
    plating: smd
    corner_radius: 0.2mm
}
```

- `chamfer: (corner, cut)` accepts exactly one of `top_left`, `top_right`,
  `bottom_left`, or `bottom_right` and a positive `Length` smaller than both
  rectangular pad dimensions. It is valid only for rectangular SMD pads.
- `corner_radius: radius` rounds all four corners of a rectangular SMD pad. It
  is a positive `Length` no greater than half the smaller pad dimension and is
  mutually exclusive with `chamfer`.
- `mask_expansion: margin` is a nonnegative `Length` applied around the exact
  copper outline (including its chamfer).
- `paste: none` suppresses the pad's paste aperture. `paste: (width, height)`
  replaces the historical copper-sized aperture with one centered rectangular
  aperture no larger than the copper envelope. `paste: circle(diameter)`
  creates one centered circular aperture independently sized from the copper
  shape: its diameter may be smaller or larger than the copper envelope
  (negative or positive paste margin). Omitting `paste` preserves the
  historical behaviour: paste follows copper.

For a rectangular SMD land, `paste: inset(left, top, right, bottom)`
specifies four nonnegative distances from the copper edges. The order is
in the unrotated pad's local frame, with positive Y down. A one-corner
chamfer keeps its corner and absolute cut length on the smaller opening.
The mask, pad number, electrical connection and placement origin stay fixed.

```cohdl
pub pad P_Contact {
    shape: rect
    size: (0.30mm, 0.80mm)
    layer: top_copper
    plating: smd
    paste: inset(0.025mm, 0mm, 0.025mm, 0.15mm)
}
```

The example produces a 0.25 × 0.65 mm opening flush with the top edge,
centred 0.075 mm above the copper centre. Pad rotation and component flip
carry the offset with the land. E805 rejects other shapes, a corner radius,
overprint, an empty opening, a chamfer reaching the opposite edge, or a
centre finer than the internal 10⁻¹⁵ mm grid. The existing `(width, height)`
override keeps its centred, square-cornered behaviour.

An annular SMD land uses `shape: annulus` with
`size: (outer_diameter, inner_diameter)`. Its optional
`paste: segmented_annulus(outer, inner, gap)` is exactly four cardinal sectors
separated by orthogonal slots. Annulus is pad-only, copper-face/SMD-only, and
bounded to 100 mm outer diameter, 512 full-circle segments, and 520 total
paste vertices; checked mask expansion grows the outer and shrinks the inner
diameter without collapsing the opening.

These are intentionally not arbitrary polygons or a general stencil language.
They cover checked manufacturer requirements losslessly in both KiCad and
IPC-2581 (`roundrect` / `RectRound`) while keeping declaration-time validation
finite and testable.

One electrical pad number may be placed more than once in a footprint. This is
the standard exposed-pad construction: a top copper land, smaller overlapping
lands used to segment its paste, repeated plated thermal vias, and a back
copper land can all be `pad 69: ...`. E807 compares the *set of distinct pad
numbers* with the device's physical pin-number set. Exporters retain every
physical placement; IPC-2581's logical `Package/Pin` list contains one `Pin`
per distinct number.

## 11. Board cutouts on footprints (`window { … }`)

A reverse-mount LED faces the BOARD: its light leaves through an aperture in
the PCB. RFC-018 gave footprints pads, a courtyard and a silkscreen anchor, and
RFC-022/023 gave them drilled holes — none of which can say "route a hole
through the board here". The openmicro per-key LEDs were therefore describing a
part shining into copper and laminate.

Provisional, pending an RFC on conol.ai:

```cohdl
pub footprint FP_LED_SK6812MINI_E {
    pad 1: P_SK6812_Pad at (-2.725mm, 0.75mm)
    // … the four lands sit outside the aperture …
    window { shape: rect, at: (0mm, 0mm), size: (3.4mm, 3mm) }
    courtyard { shape: rect, at: (0mm, 0mm), size: (3.6mm, 3.2mm) }
}
```

The block is deliberately the same `shape`/`at`/`size` triple as `courtyard`,
with the same closed shape vocabulary — one spelling for "a shape on a layer",
not two. At most one `window` per footprint, same as `courtyard`, and its
dimensions are checked identically (Length, positive, arity matching the shape);
all E806, since a malformed window is an invalid footprint body and not a new
kind of mistake.

**Why not `mount_hole`.** RFC-022's holes are DRILLED; a window is ROUTED board
edge. Reusing `mount_hole` would have emitted a 3.4mm "drill" where a fabricator
needs a milled aperture, and would have changed the meaning of the Choc switch's
existing oblong leg hole, which really is a drilled slot. Two different
manufacturing operations, two constructs.

Projection: KiCad gets a closed outline on **Edge.Cuts** — the same layer and
shape its own reverse-mount LED footprints use for their light aperture. Corners
stay square: the router bit's radius is the fabricator's to choose, not ours to
invent. A window is not a hole, so nothing gains a drill because of it (asserted
in `tests/footprint.rs`).

**Known gap:** the window is NOT yet represented in the IPC-2581 document. A
per-component cutout would have to be transformed into board coordinates and
subtracted from the `Profile`, which is a larger change than the KiCad
projection and wants the RFC first. The layout artifact is unaffected.

## 12. Antenna keepouts on footprints (2026-10-28)

User-directed provisional extension for ESP32 module antenna exclusions:

```cohdl
pub footprint AntennaModule {
    keepout { shape: rect, at: (0mm, -9.75mm), size: (18mm, 6mm) }
}
```

`keepout` is repeatable. Its required fields are `shape: rect`, a two-coordinate
`at`, and two positive `size` extents, all in-range `Length` literals. Unknown,
duplicate, missing, non-rectangular, or invalid geometry fields are E806,
including in unused declarations. A keepout-only body is not a placeholder.
Formatting preserves region order and uses the courtyard block's canonical
field order. This is not an Accepted RFC or a new residual DRC rule.

Every region prohibits tracks, vias, pads, copper pours, and other footprints
on **all copper layers**. There are no optional layer/restriction flags or
arbitrary polygons in this scoped extension. `.kicad_mod` and `.kicad_pcb`
share one zone writer. Embedded board zone vertices are absolute coordinates:
mirror local x for bottom placement, rotate using deterministic fixed-point
geometry, then translate. `*.Cu` also covers inner layers added in KiCad.

IPC-2581 export rejects instantiated footprints with keepouts because its
current projection cannot preserve the full exclusion contract, including
components. Use `--emit kicad_pcb`. API docs carry structured keepout geometry
and restrictions. Compiler v0.8.1 does not support this syntax; packages using
it require a compiler built with this extension.

Footprint antenna regions do not replace the module datasheet's board-edge,
cutout, housing, or additional RF clearance requirements.

### Routing on the mounting side

A footprint may reserve an area under its shell for surface routing
clearance. Use `routing_keepout` only when its scope matches the drawing.

```cohdl
pub footprint ShieldedPort {
    routing_keepout { shape: rect, at: (0mm, 1mm), size: (7.8mm, 3mm) }
}
```

The same rectangle syntax and checks apply. Each rectangle prohibits
tracks, intersecting vias and copper pours on the **mounting face**.
A library footprint starts on F.Cu. Placing it on the bottom selects
B.Cu. Tracks on the opposite face and inner layers remain available.
Pads, including the footprint's own holes, and component placement
remain allowed by this rule. Use a courtyard for placement and check
exposed metal and assembly separately.

A footprint can mix these regions with `keepout`. Existing all-layer
exclusions retain their full restrictions. API docs list both forms in
source order under `keepouts`. The new form sets `layers` to
`mounting_side` and lists the three prohibited object classes. IPC-2581
rejects both forms. Use a compiler that supports this provisional
extension and run KiCad DRC after routing.

## Finished board thickness

A design can choose the nominal two-layer board thickness in one `layout`
block. This provisional extension is independent of component sourcing and
assembly. For a 0.60 mm board use the following declaration.

```cohdl
design ThinBoard {
    layout {
        board_thickness: 0.6mm
    }
}
```

Use a `Length` expression, including layout constants. Functions, subdesigns
and placement loops cannot change the stack. The default remains 1.6 mm.
Without an explicit value the existing output files stay byte-identical.
An explicit value adds the number `board_thickness_mm` to the layout JSON,
even when there are no placements or outline.

The thickness includes two 0.010 mm mask layers and two 0.035 mm copper
layers. The dielectric takes the difference. In this nominal stack a total
of 0.6 mm gives a 0.51 mm core. The total must exceed 0.09 mm and fit
KiCad's positive signed 32-bit nanometre field exactly (E1010). The field
limit describes file representation only. Check the fabricator's stackup,
tolerances and material availability separately.

The native board `general/thickness`, IPC-2581 `Stackup`, `StackupGroup` and
core layer derive from the same declared value. Check this nominal stack
against the actual fabrication specification before ordering. KiCad 10.0.7
rounds the corresponding numbers in a Gerber job to four decimal places in mm.

## Footprint checks against the board

`board_fit` is provisional. Use it for a connector whose footprint depends
on a particular stack or an opening in the outside profile. The board still
owns its outline and thickness. A footprint never edits either one.

```cohdl
pub footprint EdgeSocket {
    pad 1: Contact at (0mm, 0mm)
    board_fit thickness_range: (0.6mm, 0.8mm)
    board_fit inside: (-4mm, -2mm, 4mm, 1mm)
    board_fit outside: (-3mm, 1mm, 3mm, 6mm)
}
```

* Declare at most one thickness rule. `thickness_range` accepts both
  endpoints and everything between. Use `board_fit thickness: (0.6mm, 0.8mm)`
  for exactly those two choices, or `board_fit thickness: (0.6mm)` for one.
  Values must be increasing, representable board thicknesses. A constrained
  project must set `board_thickness` explicitly.
* Each `inside` or `outside` names an open local rectangle
  `(x_min, y_min, x_max, y_max)`. Both spans must be positive. The entire
  interior must be inside or outside the exterior DXF profile, respectively.
  Touching its boundary is allowed. Use several rectangles to describe a
  tongue and both shoulders. Specify clearance in the rectangle if needed.
* These rules require a locked `place` and a resolved `board_outline` with
  one closed polyline on `Edge.Cuts`. Local x reflects for bottom mounting
  before placement rotation. Checks include straight edges, notches and
  bulge arcs. Rule coordinates must be exact nanometres. Coordinates,
  placements and arc centres must lie within ±2147.483647 mm. A numerical
  allowance of 0.0000001 mm per rectangle face covers seven-decimal DXF
  roundoff after rotation. Use a separate engineering margin for fabrication.

`check` validates declarations, including unused footprints (E806).
Physical `build` evaluates every fitted primary and alternate before writing
boards, modules or IPC-2581. `build --logical-only` remains available without
mechanical data. `docs` reports the declared constraints in `board_fit` on
the footprint, in source order. Upgrading the footprint requires rechecking
the profile if those constraints change.

This is an export-time check of the project's nominal outer profile. It
assumes a valid simple contour and does not inspect drills, `window` cutouts,
router radius, adjacent components, panel or seal geometry, stack tolerances
or changes in a downstream editor. Keep the normal fabrication and assembly
checks. The generated files do not carry a live constraint.

## 13. What the MVP deliberately leaves out (beyond the MVP cut list)

No `module`/`use`, no `type` aliases, no inline AVL on `inst`, no
`footprint_alias`/`footprint_override`/`no_footprint`, no `rule` blocks in
source (the four DRC rules are engine-builtin; in-language `rule` syntax
returns with a future RFC), no bare `Ident` external net endpoints (v1's
"external" nets — every net member must be a real pin). Package/footprint
variants, formerly on this list, landed via RFC-008.


## Parameterized circuit construction (RFC-033)

**Named loop nets (PR-43 review revision, part of the accepted text):** a directly authored named `net NAME: …` inside a circuit `for` body is rejected (E1406) — declare the named net outside the loop and join it inside with an anonymous `net _` through the shared pins/ports. Named nets inside helper fns called from loops keep ordinary per-frame privacy.

The implementation follows Candidate A in
`docs/design/rfc-033-parameterized-circuit.md`, Accepted 2026-12-01. The RFC
number and the E140x block remain provisional pending central allocation.

The generated `docs/design/10-language-specification.md` snapshot must contain
only the upstream Accepted specification. Update the design source and the
extractor's page registry before synchronizing a new Accepted section; local
compiler changes or passing tests cannot promote a proposal.

## Continuous plated right-angle slots

A footprint may group two placements of a single electrical pin into
one finished plated cavity. The declaration applies only to this pin
inside this footprint. For instance, these centre lines share (1, 2) mm.

```cohdl
pub pad LongLeg {
    shape: oval
    size: (1.1mm, 2.1mm)
    layer: through_all
    plating: plated_through_hole
    drill: (0.6mm, 1.6mm)
}
pub pad ShortLeg {
    shape: oval
    size: (1.7mm, 1.1mm)
    layer: through_all
    plating: plated_through_hole
    drill: (1.2mm, 0.6mm)
}
pub footprint Elbow {
    pad SH1: LongLeg at (1mm, 1.5mm)
    pad SH1: ShortLeg at (1.3mm, 2mm)
    plated_elbow SH1
}
```

After pad rotation, the two through-all oval lands must have orthogonal
slots of identical width, equal positive uniform rings and an exact
shared centreline endpoint. Each centreline must exceed the end radius
so the two inner walls meet. Other geometries, ambiguous pad counts and
duplicate declarations fail declaration checks with E806. Pin numbering
by itself has no routing effect. `cohdl docs` includes an optional
`plated_elbows` array of pad numbers. Changes require drilling review and
a fresh geometry proof.

`build --emit ipc2581` emits a single plated cavity with its component
and net, plus both copper and mask lands. The [KiCad review mode](kicad_pcb.md#continuous-plated-slots)
is deliberately separate. A default physical build rejects such a design
before writing artifacts. Logical designs can still use `--logical-only`.
