# Component library authoring pattern

This playbook records the pattern established while completing
[`@espressif/esp32`](lib/@espressif/esp32/) and extracting its reusable QFN56
land pattern into [`qfn`](lib/qfn/). Apply the same process when adding or
revising an official component library.

The goal is a library whose part inventory, primary-source documents, pin
models, package ownership, dependency locks, and emitted footprints can all be
audited without relying on undocumented assumptions.

## Reference outcome

| Concern | ESP32 implementation | Reusable rule |
|---|---|---|
| Manufacturer devices and parts | [`lib/@espressif/esp32/src/`](lib/@espressif/esp32/src/) | Keep manufacturer-specific component models in `lib/@manufacturer/family`. |
| Manufacturer-specific module land pattern | `FP_ESP32_S3_WROOM_1` in [`footprints.cohdl`](lib/@espressif/esp32/src/footprints.cohdl) | Keep module, connector, and other vendor-specific geometry with the component library. |
| Reusable package land pattern | `qfn::ESPRESSIF_QFN56_0P4_7B` in [`lib/qfn`](lib/qfn/) | Put reusable QFN, DFN, and SON geometry in a dedicated package library and reference it by a qualified name. |
| Primary-source documents | [`lib/@espressif/esp32/docs/`](lib/@espressif/esp32/docs/) | Save every applicable official datasheet locally and record provenance and checksums. |
| Cross-library dependency | `qfn = "0.2.0"` in the ESP32 manifest | Pin exact versions and commit generated `cohdl.lock` files. |
| Shipped-library validation | [`tests/library.rs`](tests/library.rs) | Load every dependency declared by the package before checking part/footprint consistency. |

The reference structure is:

```text
lib/
  @manufacturer/family/
    cohdl.toml
    cohdl.lock
    docs/
      README.md
      official-datasheet.pdf
    src/
      chips/
      modules/
      footprints.cohdl
  qfn/
    cohdl.toml
    cohdl.lock
    src/
      footprints.cohdl
```

Only create directories that the library actually needs. A simple component
family can keep all declarations directly under `src/`.

## 1. Define inventory and ownership first

The manifest's `[package] name` must match its `lib/` path, use an exact
`X.Y.Z` version, and include the standard license, description, repository,
and exact `std` dependency metadata. Files directly under `src/` export at the
package root; nested directories add module-path segments.

List every `pub part` and `alt` that the library will ship before downloading
documents or creating footprints. For each purchasable MPN, identify:

- the device and exact pin map;
- the official datasheet that covers it;
- the package or module land pattern it uses;
- whether it is truly interchangeable with another MPN.

An `alt` is valid only when the pin map, electrical connection obligations,
and footprint are compatible. Do not group variants merely because their
marketing names are similar. For ESP32-S3, the base bare SoC was added as its
own part; integrated-memory variants were not declared as alternates because
they reserve different pins, change supply behavior, or use different exposed
pad geometry.

Ownership follows the geometry:

- reusable standardized package geometry belongs in a focused package library
  such as `qfn`;
- manufacturer-specific modules and unusual packages remain with the
  manufacturer library;
- a footprint has one owner and consumers reference it instead of copying it.

### Package tier: category bare-lib first

Where a new part lives is decided in three tiers, in this order:

1. **Category bare library** (`lib/<category>`, e.g. `ldo`, `osc`, `dcdc`,
   `esim`, `load-switch`, `cellular`): functionally grouped, multiple
   manufacturers may share one package. A single-part, single-manufacturer
   item still goes into a category bare lib — `lib/flash` (Winbond W25Q
   parts only) is the precedent. Later parts of the same category join the
   same package (an eSIM package can later host G+D / Kigen parts, a dcdc
   package can later host TPS / RT6150B parts).
2. **Manufacturer namespace** (`@espressif`, `@ti`, `@richtek`, ...):
   reserved for a manufacturer's *complete product family* (TI multiphase
   controllers, Richtek buck-boost series). A single part is not enough to
   justify a manufacturer namespace — it is a category question.
3. **`@contrib`**: community-submission tier. Merging there is not the final
   destination; the main repo hosts system libraries, so @contrib content
   either moves to a category bare lib or to its own repository.

"merged" does not mean "official" and does not mean "correctly categorized":
23 @contrib packages currently sit at tier 3. The correct promotion target
from @contrib is the category bare lib (`@contrib/dcdc` → `lib/dcdc`,
`@contrib/esim` → `lib/esim`, `@contrib/load-switch` → `lib/load-switch`,
`@contrib/cellular` → `lib/cellular` are all real promotions).

Before modeling a part, check whether the category bare lib already exists:
`git ls-tree origin/main lib/`. If `lib/ldo`, `lib/osc`, `lib/connectors`,
`lib/mic`, `lib/flash` already exist, put the new part there instead of
@contrib. When the official bare lib already ships a real-MPN part (e.g.
`lib/osc` has Hosonic 48 MHz and Abracon 32 kHz for SF32), delete any local
generic model and reference the official part.

#### Promoting from @contrib to a bare lib

Copy the package to `lib/<pkg>` and finish these steps:

- manifest: `name = "<pkg>"` (drop the `@contrib/` prefix), description drops
  "community-contributed";
- README header drops "@contrib/..." and "Community-contributed";
- source and README drop CJK text (manufacturer names in English: the Luat
  brand is written "Luat (Hezhou)" instead of the CJK name);
- delete duplicate PDFs (two files with identical SHA-256 keep one; drop the
  CJK-named copy);
- `tests/library.rs` contrib allowlist: remove the package's entries — bare-lib
  parts are not contrib parts and do not use that allowlist;
- `lib/README.md`: move the row from the @contrib table to the bare-lib table.

## 2. Preserve official primary sources

Use the manufacturer datasheet and manufacturer CAD as the authority. Prefer
the official DXF, PADS/ASC, or equivalent land-pattern file over a third-party
footprint. Use the package drawing in the datasheet as an independent
cross-check. Reject arbitrary mirrors and HTML/error responses masquerading
as document or CAD downloads. If a manufacturer endpoint blocks automated
binary retrieval, a manufacturer-authored document served by an authorized
distributor or manufacturer-branded mirror is an acceptable fallback only
when `docs/README.md` records both URLs, explains the exception, and verifies
the document identity, revision, page content, and checksum after download.

**PDFs.** Ship each datasheet PDF unmodified in the manufacturer library's
`docs/` directory unless a condition in the table below holds; then keep only
`docs/<basename>.evidence.md` with the URL, revision, SHA-256, page count,
pages used and the condition met. Condition 1 applies only if the record names
where the vendor prohibits it. Thresholds 3 and 4 are provisional
(`docs/pdf-digest.md` sections 6.3 and 10.5).

| # | The PDF stays out when | Threshold |
|---|---|---|
| 1 | The vendor explicitly prohibits redistribution | The prohibition is named in the record |
| 2 | The PDF is too large | More than 8 MiB (8,388,608 B) |
| 3 | The package's files would exceed the largest package shipped today | More than 27,288,503 B (`passive`, measured 2026-11-26) |
| 4 | The package's files would grow too much | With the candidate PDFs ÷ without them > 50 |

Condition 4 governs small packages only: above about 545,770 B without the
candidates, condition 3 binds first.

`python3 -I tools/datasheet_ship.py lib/<pkg> PDF…` applies conditions 2 to 4
to the PDFs a change adds. A PDF already committed stays committed: the table
applies when a PDF is added.

The table is the default, not a mandate. The package's maintainer decides
which documents their package ships; a choice that differs from the table is
stated, with its reason, in the package's `docs/README.md`.

Create `docs/README.md` containing, for every file:

- local filename;
- exact parts or variants it covers;
- official download URL;
- document version and release date;
- SHA-256 checksum;
- official CAD URLs used for footprint geometry;
- the CAD retrieval date and checksum when the vendor does not publish a
  versioned CAD artifact.

Separately from the table, for a catalog-scale generated package where
duplicating hundreds of official PDFs would make the immutable registry archive
operationally unusable, one deterministic local source-index document may
replace the duplicate binaries.
This exception does not weaken the evidence requirements: every exact part row
must still record its official manufacturer document URL, exact device/pinout,
concrete footprint, upstream artifact commits and licenses, retrieval date, and
the hash of each frozen input. The importer must fail closed on ambiguous joins
and prove the complete footprint pad-number set equals the manufacturer pin
source. Keep a local PDF for any hand-audited override whose page geometry is
the primary footprint authority. Document the exception and archive-size reason
in the package's `docs/README.md`.

One family datasheet may cover several parts, but the mapping must be explicit.
Attach the local document to both the device and part declarations:

```cohdl
#[doc("docs/vendor-family-datasheet.pdf")]
pub device DEVICE_NAME {
    // ...
}

#[doc("docs/vendor-family-datasheet.pdf")]
pub part PART_NAME: DEVICE_NAME {
    // ...
}
```

Prefer the current manufacturer revision and compare it with any legacy sheet
already used by the library. A stable family name does not guarantee stable
pin numbering or ordering suffixes. If a revision changes either, update the
device pin map, footprint pad numbers, exact purchasable MPN, provenance
manifest, and downstream locks together; record the superseded mapping in the
manifest so the change is auditable.

Validate each downloaded PDF before treating it as source material. `pdfinfo`
and `pdftotext` come with poppler (`brew install poppler`,
`apt-get install poppler-utils`); CI does not install it:

```sh
file lib/@manufacturer/family/docs/*.pdf
pdfinfo lib/@manufacturer/family/docs/example.pdf
pdftotext lib/@manufacturer/family/docs/example.pdf -
shasum -a 256 lib/@manufacturer/family/docs/*.pdf
```

Render and visually inspect the pin-table, package-drawing, and recommended
land-pattern pages. Text extraction alone will not reveal mirrored geometry,
diagram orientation, or drawing-layer mistakes.

## 3. Model devices and purchasable parts

Transcribe the complete official pin table, including exposed pads. Preserve
the manufacturer's primary pin names and put useful aliases in comments.

Use `required` and `optional` to express connection obligations, not whether a
feature is interesting to a particular design. Record configurable or unusual
power-pin behavior explicitly. The ESP32-S3 model, for example, documents
`VDD_SPI` as a configurable supply whose default behavior is a 3.3 V output.

Every purchasable part must have:

- manufacturer;
- exact MPN;
- a resolvable footprint symbol;
- a local `#[doc(...)]` reference.

Use a fully qualified footprint for another package:

```cohdl
pub part PART_NAME: DEVICE_NAME {
    primary {
        mfr: "Manufacturer",
        mpn: "Exact-MPN",
        footprint: qfn::ESPRESSIF_QFN56_0P4_7B
    }
}
```

Cross-check pin tables in both directions: source-to-model and model-to-source.
This caught the previously swapped WROOM `RXD0` and `TXD0` pins.

### Two conventions a pin-table check will meet

These are library conventions, not transcriptions. A verifier comparing a
device with its datasheet should not report either as a defect.

**Unnumbered thermal pads take the next number.** Many datasheets name the
exposed pad ("Thermal Pad 1", "PowerPAD", "PAD") and give it an electrical
function without printing a pin number. TPS25982's table lists `IN` as
"1, 2, 3, 16, Pad 1" and `GND` as "4, 5, 14, Pad 2". A land binding needs
an identifier, so such a pad is numbered after the last numbered pin: 7 on
a six-pin part, 9 on an eight-pin part, 25 and 26 for TPS25982's two pads,
in the datasheet's own order. The number is ours, not the datasheet's. The
pad's function is the datasheet's: list the number with the pin it is
internally joined to (`GND: 5, 7`), or as a pin of its own when the sheet
gives it one (a `PAD` that may float). This is the tab rule of section 4
applied to exposed pads.

**`passive` ends and `output` begins at the driver DRC.** A role is not a
transcription of the datasheet's "type" column. `docs/provisional-syntax.md`
says: "Driver-type pins = `output` and `power_out`. Only the two driver DRC
rules (D003/D004) consume roles." So `output` means one thing: this pin
drives its net, and a second driver on that net is an error. A pin whose
job is to carry a programming resistor or capacitor is `passive`, even
when the datasheet types it "Analog Output". TPS25982 shows both on
adjacent pins, each typed "Analog Output" by TI: `ILIM` takes a resistor
to GND that sets the current limit, so it is `passive`; `IMON` sources a
current proportional to the load current, so it is `output`.

### Ratings a DRC reads

**`voltage_rating` is the maximum recommended operating voltage, never the
absolute maximum.** D001 fires when an instance's rating is lower than the
voltage annotated on its net, so the field must carry the highest voltage at
which the manufacturer still guarantees operation. The absolute-maximum
table usually sits a few rows away with a slightly larger number, and taking
that number silences the rule through the whole band where the part is
already out of specification. TLV755P is the example that caught this: the
recommended operating maximum of VIN is 5.5 V (section 5.3) and 6.0 V is the
absolute maximum (section 5.1), so 6.0 V would have passed a 5.8 V rail.
LP5912 is the same shape at a smaller margin, 6.5 V recommended against 7.0 V
absolute. Record the margin in a comment at the `spec` block, so the next
reader does not "correct" the value back to the bigger number.

**A rating that varies across a family forces one device per rating.** Specs
live on the device; a part carries a device, an MPN and a footprint, and no
spec of its own. Two members that share a pin table but differ in a rating
are therefore separate devices over one footprint, which is the same rule
that separates members by enable polarity or threshold. The SMBJ TVS pair is
the worked case: two devices, one polarity each, both at 30 V standoff, with
the 30 V in the device and the maker in the parts.

**Leaving `spec` out is a hole, not a neutral choice.** D001 has nothing to
compare, so an unrated device never raises a voltage-exceed diagnostic. These
devices in the demand batch carry no rating and are blind to D001 until one
is written from their sheets: `TPS25982`, `TPS259827O`, `TPS26620`,
`TPS26630`, `TPS26631`, `TPS26632`, `TPS22918`, `TPS2552`, `TPS2553`,
`TPS2552_DRV`, `TPS2553_DRV`. Do not fill any of them by guessing a voltage
that "looks like" the family's; take it from the recommended operating
conditions table and cite the page.

## 4. Build footprints from checked geometry

Never ship an empty or nominal placeholder for a referenced footprint. For
each real land pattern, verify:

- pad count and pad numbers exactly match the device;
- pad sizes, pitch, centres, shapes, rotations, and plating;
- exposed-pad number and envelope;
- top-view numbering and pin-1 location;
- silkscreen pin-1 marker;
- courtyard and reference-text placement;
- any antenna, component, or copper keepout.

State the coordinate conversion in the source. Manufacturer CAD commonly uses
Cartesian `+Y` upward, while CoHDL/KiCad board coordinates use `+Y` downward.
Negate the CAD Y coordinates deliberately and then check numbering chirality.
This review caught vertically mirrored first drafts of both ESP32 footprints.

When transcribing a PADS decal, do not assume the meaning of `SIZE` and
`FINLENGTH`. In a PADS stack line

```text
-2 <SIZE> RF <FINORI> <FINLENGTH> ...
```

`SIZE` is the pad width along the package edge and `FINLENGTH` is the radial
length away from the edge. Getting the direction wrong puts the long dimension
along the pitch and overlaps the neighbours: the Air780E 109-pin LGA once
placed its 1.3 mm radial dimension along a 1.1 mm pitch, overlapping every
perimeter pad by 0.2 mm. The conformance test
(`every_shipped_component_library_has_consistent_part_footprints`) reports
this as `pads N and M have overlapping copper bounds on a shared layer`.

Keep the official CAD URL and the exact source dimensions beside the footprint.
Use the IPC-style identifier when one is available, such as
`QFN60N40P700X700_1EP340X340`. Prefix source-specific or irregular geometry
whose source name begins with a closed IPC family token, such as
`ESPRESSIF_QFN56_0P4_7B`, so it is not mistaken for an IPC-7351 declaration.

Number package tabs by one rule: **a tab that is one piece of metal with a
lead takes that lead's number; an isolated tab takes the next number.** A tab
joined to a lead is a second placement of that lead's pad number, so a device
cannot give it a different net. An isolated tab is its own pad number, so
every device that uses the land must map it (E807 rejects a device that
omits it). Decide which case applies from the package's bottom view or
lead-frame drawing, not from a vendor's pin table, and record that evidence
beside the land. The two shipped cases:

- SOT-89-3 (`sot::SOT3P150X450X250N`): the tab is one piece with the centre
  lead on the Diodes SOT89 bottom view, so it is a second placement of pad 2.
- SOT-223 (`sot::SOT4P230X651X351N`): the tab is a separate fourth terminal,
  so it is pad 4; AMS1117 binds it as `VOUT: 2, 4`.

New tabbed lands (DPAK / TO-252, SOT-89-5 and the like) follow the same rule;
`contrib_ldo::FP_ETA_SOT89_5` already numbers its merged centre land `2`.
For RFC-021's checked families the rule is guarded only through the footprint
name: E809 compares the name's pin count with the distinct pad numbers, so a
tab numbered against the rule fails only while the name states the right pin
count (`tests/library/package_families.rs` pins the SOT-89 and SOT-223
cases). Choose the name's pin count from the rule, not from the copper.

When CoHDL cannot express a manufacturing detail, preserve electrical
correctness and document the required layout action prominently. Current
examples are:

- repeated same-number exposed-pad copper islands;
- independent segmented paste apertures;
- thermal-via arrays;
- footprint-level antenna keepouts.

The ESP32 importer preserves repeated-number exposed-pad copper and thermal
vias as distinct physical placements sharing the electrical pad number. PADS
top/bottom solder-mask artwork that cannot be represented by CoHDL's centered
mask-expansion field remains explicit unprojected evidence in the snapshot;
it is not mislabeled as paste. Module antenna keepout polygons are retained as
silkscreen guides because the language cannot yet enforce copper keepouts; the
board must still enforce the official RF clearance and review the production
stencil/mask rules.

### Give every land a 3D body, or a reason

A land is finished when it has a body (RFC-035: `model "models/<land>.step"` as
the last line of the footprint) or a recorded reason it has none. There is no
third state: `tools/check_models.py` resolves every footprint in `lib/` to
exactly one of a `model` clause, a `models/<land>.no-body.md` record with a
`- Reason:` line, or a line in `tools/models_pending.txt`. **A land added
without a model and without a tagged pending entry fails the guard, and CI runs
the guard over the whole library**, so the omission surfaces in CI, not in
review. Use `no-body` only where no body is meaningful: a mounting hole, a
test point, a land no part sits on.

**Adjustable round panel connectors.** Name the installation height in
the part and footprint when the panel sets the mating axis and the maker
specifies only a minimum tail reach. Use `panel_axis_mm` for the axis
above the mounting face. Record the installed dimensions separately.
The face diameter sets the width, and the top sits at the axis plus
half that diameter. State the longitudinal datums, panel stack, tail
reach and fixture assumptions. Keep the per-MPN height unknown. Use
this option only for a generated body with no placement transform.

**Provisional board-edge seats.** A generated receptacle extending below
the board at its edge must declare `- Mounting: board edge, cleared by board_fit outside`
and use an identity model placement. The guard reproduces the STEP file and
checks the complete plan bounds of each prism with negative z against a
single `board_fit outside` rectangle. At least one flat rectangular seat at
z = 0 must sit within a `board_fit inside` rectangle. Only straight prisms
from the supported generator are eligible. A reverse window cannot supply
this proof. Keep the total envelope separate from the height above the
seating plane. Give the single-land review board a matching `edge_coupon`
in its review spec. See [profile checks](docs/provisional-syntax.md#footprint-checks-against-the-board).
Use an independent mating and tolerance check for the actual enclosure.

**Where the body comes from.** Try the sources in this order, and record which
one decided:

1. the manufacturer's own model;
2. KiCad's 3D library (`kicad-packages3D`, pinned to a commit);
3. EasyEDA/LCSC, as a measurement only;
4. a body CoHDL generates from the datasheet's package table.

Rung 1 is usually a measurement, not a file. Almost no vendor permits
redistributing its CAD. Of the sources read so far, only KiCad (CC-BY-SA-4.0
with the library exception) and Espressif (the same terms) permit it. Every
Espressif file exceeds the size cap below, so the ESP32 bodies are measured
from Espressif's models and then generated. The verdict for each vendor is in
[`docs/design/rfc-035-licences.md`](docs/design/rfc-035-licences.md); add a
row there before relying on a new source. Rung 3 is never shipped, since LCSC
grants no redistribution. It is not a reliable measurement either: of five
EasyEDA WLCSP models checked against ST's tables, one agreed
(`tools/model_data/easyeda_wlcsp_pilot.json`).

**A body must sit inside the datasheet's own min..max in every dimension.** A
bare nominal allows ±0.02 mm. The rule exists to catch two traps:

- *A body shorter than the part.* KiCad's 3225 crystal is 0.64 mm tall against
  the ABM8's 0.80 mm maximum. It looks right and passes "≤ max", but a board
  checked against it is checked against the wrong part.
- *A maximum-only dimension.* When the datasheet states only a maximum (ST
  states package height `A` this way), that number can size a body CoHDL
  generates, at the maximum, recorded as "maximum envelope; the datasheet
  states a maximum only". It can never validate somebody else's body, since
  anything shorter passes. Such a land gets a generated body.
- *A reference dimension.* A drawing's REF (or parenthesised) dimension is the
  drawing's best statement of the part, not a validated range. It is written
  `REF n` in the record's `- Datasheet range` line, and the same rule applies:
  it can size a body CoHDL generates, exactly at `n`, recorded as "reference
  value; the drawing states a reference dimension only", and it can never
  validate somebody else's body. A bare nominal on a line that mixes kinds is
  written `NOM n` (±0.02 mm). Name the page and the drawing view (front, top,
  side, table) each number came from: a REF read off a side view is a weaker
  claim than a toleranced value in a table, and the reviewer must see which.

**Size cap.** A model file may not exceed 1 MB, because every package ships
inside the registry archive. A larger source routes to generation (rung 4);
the record states the original file's size and that it was not shipped. A
generated body over the cap is not shipped either: the land stays pending,
tagged `refused:` with its byte count.

**Generate; do not hand-make.** A generated body is the output of
`tools/gen_models.py` for the `- Generator spec:` line in its record, and the
guard rebuilds every such file from that line. Each family has a generator that
writes the bodies, records, height evidence and `model` clauses from checked
data: `gen_passive.py`, `gen_esp32_models.py`, `gen_qfp_models.py`,
`gen_ball_models.py` (from the ledger `tools/st_ball_ledger.py` writes),
`gen_connector_models.py` (connector bodies from the maker's vendored drawing,
each solid derived view by view) and `vendor_kicad_models.py` for KiCad files. Each has a `--check` that CI runs. A
model edited by hand fails both checks. Where the footprint source is itself
generated (`// GENERATED`), its generator writes the `model` clause.

**The record.** Every body has `models/<land>.step.md` beside it. The bullets
marked (checked) are read by the guard; change them only with the file. A
record names:

- the source: upstream path, pinned commit and the file's last change; or the
  generator, its version and the table it read (document, revision, page,
  served SHA-256);
- the file's sha256;
- the licence and attribution, or "generated by this package";
- the modification and transform: "none", or the exact `at`/`rotate` and why;
- the measured body and the datasheet body, its min..max range and the
  deviation from nominal (`- Datasheet range`, `- Deviation from nominal`);
- the land's max part height and how it was established
  (`<land>.step.heights.json`, one row per primary and alternate entry, with
  unknown entries counted rather than passed);
- the reviewer line, `Reviewed: … TO BE FILLED`. A person signs it after
  looking at the seated render. `check_models.py --release`, the manual
  pre-publish gate that is not in CI, fails while any review is unsigned.

**What the guard proves and what it cannot.** It proves:

- the file is the recorded one;
- it is in millimetres;
- it sits on the board;
- it lies inside the datasheet range;
- it is no shorter than the tallest known part;
- it stays inside the courtyard and reaches every pad;
- it is under the size cap.

It cannot judge whether the body's shape is right for the land, whether a
licence permits shipping it, or whether the provenance is true. Those are the
review, and the review is a seated render: the body on a built board, rendered
by KiCad itself. A bare model render is not a review; it hides a body floating
above the board, rotated, or seated on the wrong pads. Write a board spec
naming the lands (and any refused land, in its own marked row), then:

```sh
docker pull kicad/kicad:10.0
python3 -I tools/gen_review_board.py review.json /tmp/review   # builds, then kicad-cli pcb render
```

**Pending is a tagged state, not a gap.** Every line in
`tools/models_pending.txt` ends with exactly one of `evidence missing:` (no
usable source yet, or a table that contradicts itself), `unresolvable:` (the
sources cannot be matched to the land) or `refused:` (a source exists and was
rejected: licence, size, fit). The guard rejects an untagged line and a line
naming no land, so the list only shrinks.

**A model is a package change.** Adding or changing a body changes the
package's content hash, so its version moves (`tools/bump_packages.py
PKG=X.Y.Z` carries the pin and lock ripple). Supplier-frame evidence
(`tools/sourcing_data/jlc_frames.json`) is measured against one version. The
supplier audit accepts a frame row only when it is *measured at the shipped
version, or carried there by a recorded hop*: run `tools/frame_carry.py
--update`, which records a hop only when the land's canonical geometry is
byte-equal across the bump (a `model` clause never changes it). CI re-proves
every hop with `--check`. A land whose copper moved loses its binding and must
be re-measured.

## 5. Extract reusable package footprints

When a land pattern is reusable, finish the dedicated dependency before
locking the consumer:

1. Create `lib/<package-family>/cohdl.toml` with an exact version and a pinned
   `std` dependency.
2. Move the pad and footprint declarations together with their CAD provenance.
3. Finalize and format the dependency, run `cohdl update` for it, and then
   check it so its own `cohdl.lock` is current.
4. Add the exact dependency version to the manufacturer manifest.
5. Replace the local symbol with a qualified reference.
6. Run `cohdl update` for the manufacturer package and then check it, updating
   the consumer's lock entry through the CLI.
7. Remove the old declaration completely; do not leave two owners.
8. Let the manufacturer package carry the package-family dependency into the
   transitive compile closure. A design may also pin that dependency directly
   when it needs to choose the authoritative version for the full closure, but
   it does not repeat the pin merely to make the qualified footprint resolve.

For the ESP32 extraction:

```toml
[dependencies]
qfn = "0.2.0"
std = "0.3.0"
```

```cohdl
footprint: qfn::ESPRESSIF_QFN56_0P4_7B
```

A board that instantiates this part declares `"@espressif/esp32" = "0.2.0"`;
the manufacturer's `qfn` pin joins the transitive compile closure. The board
declares `qfn` itself only when it intentionally exercises RFC-029's root-pin
authority to select that dependency's version.

Do not hand-edit `cohdl.lock`. A dependency's content hash covers its package
files, so finish the dependency before recording it in a consumer. Once a
version is released, changed content requires a new version rather than
silently replacing the locked geometry. An ordinary `check` creates missing
first-resolution rows, but it deliberately fails on a stale hash with E1103;
use `update` to refresh pre-release authoring locks explicitly.

Add every new shipped package to [`lib/README.md`](lib/README.md), including a
representative qualified symbol and a precise ownership description.

## 6. Validate the complete result

Run canonical formatting and package diagnostics independently for the shared
footprint library and every consumer:

```sh
cargo run --quiet -- fmt lib/qfn
cargo run --quiet -- update lib/qfn
cargo run --quiet -- fmt lib/qfn --check
cargo run --quiet -- check lib/qfn --json

cargo run --quiet -- fmt lib/@manufacturer/family
cargo run --quiet -- update lib/@manufacturer/family --dep qfn
cargo run --quiet -- fmt lib/@manufacturer/family --check
cargo run --quiet -- check lib/@manufacturer/family --json
```

For each new or changed footprint, also build a small consuming design and
inspect the emitted KiCad footprint. Confirm the emitted pad count, numbering,
pin-1 position, coordinates, sizes, rotations, exposed pad, courtyard, and
silkscreen rather than assuming successful parsing proves correct geometry.
Use a separate temporary consumer; do not rename the real package manifest to
make a QA build emit artifacts. Ensure each reusable footprint is bound by at
least one real consumer or test fixture so pad consistency cannot pass
vacuously.

For upgrades, the [offline comparison prototype](docs/upgrade-check.md)
compares two local revisions and can list affected designators in a consuming
project. Use it to focus the physical review of an existing layout.

### Geometry self-check

`check` validates syntax, types, and connectivity, not physical geometry. The
following defects all occurred in real reviews and must be checked explicitly:

- **Pad overlap**: for any two pads sharing a layer, the pad dimension along
  the pitch must be smaller than the pitch. The conformance test
  `every_shipped_component_library_has_consistent_part_footprints` reports
  `pads N and M have overlapping copper bounds on a shared layer`.
- **Courtyard escape**: the courtyard half-extent must cover every pad edge
  plus 0.25 mm. Farthest corner =
  `max(|pad_x| + pad_w/2, |pad_y| + pad_h/2)`. The same conformance test
  reports `pad N escapes its courtyard`.
- **Contrib allowlist**: `tests/library.rs` keeps a hand-maintained contrib
  part allowlist with hash fingerprints. Any new or changed public part in an
  `@contrib` package must be added there (copy the new `left`-set entry from
  the failing test output); bare-lib parts do not use this allowlist.
- **Datasheet parameter cross-check**: every electrical parameter (VIH,
  capacitance, voltage, current) in source and comments must match the local
  PDF. Verify with `pdftotext <pdf> - | grep <parameter>` and record the page.
  A comment saying 1 nF while the datasheet requires 22 nF (RT9193 BP) is a
  real failure that `check` cannot see.
- **Pin-table cross-check both directions**: source-to-model and
  model-to-source (this caught the swapped WROOM `RXD0`/`TXD0` pins).

Remove temporary QA designs and rendered files afterward. Finish with a scoped
artifact sweep: no temporary source, `out/`, `tmp/`, `obj/`, rendered PDF
pages, or QA-only `design.lock` should remain. Keep `design.lock` only when the
package intentionally ships a real `design`.

Finish with repository validation:

```sh
cargo fmt --all --check
cargo test --quiet every_shipped_component_library_has_consistent_part_footprints -- --exact
cargo test --quiet
python3 -I tools/check_models.py      # every land: a fitting body, no-body record or tagged pending line
python3 -I tools/frame_carry.py --check
cargo build
sh tools/examples_golden.sh
```

CI runs the last command on a temporary copy of each tracked example. It
compares the default build byte for byte with the tracked files under `out/`,
including `.cohdl-manifest`, and checks both lock files. The check leaves
the checkout untouched. Untracked KiCad exports are outside the comparison,
but `--emit` also changes the tracked manifest and the check reports that.

For an intentional refresh, run `target/debug/cohdl build examples/<name>`
without `--emit` in a clean worktree. Review the diff, stage any new default
files and rerun the check. A default build can remove earlier exports listed
in the manifest. [Keep routed boards outside `out/`](docs/kicad_pcb.md).

The shipped-library consistency test must resolve the dependencies declared by
each manifest. Passing a manufacturer package with only `std` loaded can hide
or falsely report cross-library footprint references.

## Acceptance checklist

- [ ] Every shipped MPN appears in the inventory and maps to an official
      datasheet.
- [ ] Each official PDF is readable, versioned in `docs/README.md` and
      checksum-recorded; it ships in `docs/`, or its `.evidence.md` record names
      the condition of section 2's table that keeps it out (for condition 1,
      where the vendor prohibits redistribution).
- [ ] Official CAD provenance includes its URL and enough retrieval identity
      to detect vendor-side replacement.
- [ ] Devices and parts carry valid local `#[doc(...)]` references.
- [ ] Pin numbers, names, directions, aliases, and connection obligations match
      the primary source.
- [ ] Alternates are genuinely pin-, obligation-, and footprint-compatible.
- [ ] Every referenced footprint exists and has complete, source-backed
      geometry.
- [ ] Reusable footprints have one owner in a focused package library.
- [ ] Every standalone footprint is exercised by a real consumer or test
      fixture.
- [ ] Manufacturer-specific footprints remain with the manufacturer package.
- [ ] CAD coordinate orientation and top-view numbering were checked visually.
- [ ] Exposed-pad, paste, via, and keepout limitations are explicit.
- [ ] Manifests use exact dependency versions and generated locks are current.
- [ ] The package is listed in `lib/README.md`.
- [ ] Temporary designs, emitted outputs, renders, and QA-only locks have been
      removed.
- [ ] Formatter, package checks, emitted-footprint inspection, the
      shipped-library test, and the full test suite pass.
- [ ] The part is placed in the category bare lib when one exists, not in
      @contrib; single-part categories still get a bare lib (`lib/flash`
      precedent).
- [ ] No CJK text in source comments, `docs/README.md`, or commit messages.
- [ ] No duplicate PDFs (identical SHA-256 kept once); no local generic model
      when the bare lib already ships a real MPN.
- [ ] Pad dimension along the pitch is smaller than the pitch; courtyard
      covers every pad edge plus 0.25 mm.
- [ ] Every new or changed land has a body from the source waterfall, with its
      record, inside the datasheet's min..max and under 1 MB, seen seated on a
      KiCad-rendered review board; or a `no-body` record; or a pending line
      tagged `evidence missing:`, `unresolvable:` or `refused:`. Frame evidence
      across the version bump is carried by `tools/frame_carry.py --update` or
      re-measured.
- [ ] New/changed @contrib public parts are reflected in the `tests/library.rs`
      allowlist; bare-lib parts are not.
- [ ] Electrical parameters in source and comments match the local PDF,
      verified with `pdftotext` and page-recorded.
