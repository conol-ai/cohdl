---
name: kicad-to-cohdl
description: Reconstruct a CoHDL project from a KiCad schematic, using published CoHDL library parts wherever they match, and prove it equivalent with `cohdl check-schematic`. Use when asked to import or convert a KiCad schematic (.kicad_sch, flat or hierarchical) into a CoHDL project, to recreate lost CoHDL source from a schematic, to round-trip a schematic back to CoHDL, or to verify such an import.
---

# Reconstruct a CoHDL project from a KiCad schematic

The result is a CoHDL project (manifest and sources) that builds, and that `cohdl check-schematic` reports as EQUIVALENT to the schematic: the same designators, the same physical pins joined into nets, the same values.

**Library parts first.** Look for every component in the CoHDL registry before writing a local device. A library part brings a checked pin table, a real footprint and MPN, and often a supplier binding. A local placeholder has none of these: it is the last resort, and the report names each one.

This is a workflow, not a compiler feature. `docs/schematic_equiv.md` in the `conol-ai/cohdl` repository is the contract for the check. Where this skill and that document differ, the document wins. The reverse direction is the `draw-schematic` skill.

## Before you start

- **Tools.** `cohdl` with the `check-schematic` and `inventory` commands, `kicad-cli` (validated with 10.0.9) and Python 3. If one is missing, say so. Do not report a check you could not run.
- **Which `cohdl`.** Normally the installed binary. If `cohdl --help` does not list both commands, run `cohdl self-update`. Only inside a checkout of `conol-ai/cohdl` can you build one instead (`cargo build`, then `target/debug/cohdl`), and only there does `lib/` exist. Do not look for either in a user's project.
- **The schematic is the source of truth.** Never edit it to make the check pass. If it looks wrong, report it.
- **Work on a copy of the KiCad project.** `kicad-cli` can rewrite the `.kicad_prl` file beside the schematic. Copy the top sheet, its child sheets and the `.kicad_pro`.
- **Output location.** Use a scratch directory, or the one the user names. Do not put generated projects in the CoHDL repository.
- **Hierarchy.** The default is one flat `design`. Rebuild sheets as `subdesign`s only if the user asks, and start from a flat import that already passes.
- **Network.** `cohdl search`, `add` and `install` read registry.cohdl.org and need no login. Search queries (MPNs, values) leave the machine; if the schematic is confidential, ask first. If the registry is unreachable (E1204), say so: "not searched" is not "no match".
- For more than a few parts, write a script that generates the project from the netlist, so that every fix is a rerun.

## What is not recovered

Tell the user this before and after:

- Sheets are flattened. Any original `fn`, `trait`, `subdesign`, array or layout structure is lost.
- A library part brings its own footprint, MPN, ratings and supplier data. These come from the library, not from the schematic, and **no tool compares them with the schematic**: `check-schematic` ignores footprints, MPNs, pin names and pin types. Compare the package yourself (step 2).
- A local placeholder has no footprint, rating or supplier data. Keep the KiCad footprint name as a comment.
- Net voltages and `[gnd]` are not in the netlist. Do not invent them. Without them the DRC rules for voltage and polarity have nothing to check.
- A value survives only as the compared quantity: `5k1` becomes `5.1kohm`.

## Steps

### 1. Read the schematic

```sh
kicad-cli sch export netlist --format kicadsexpr -o ref.net top.kicad_sch
kicad-cli sch erc --severity-error -o erc.txt top.kicad_sch
```

Always export from the top file; it covers every sheet. Export again after every schematic edit. ERC errors belong in the report. They do not stop the import. Parse `ref.net` as S-expressions:

| Data | Where |
|---|---|
| Reference, value, footprint, fields such as `MPN` | `components` / `comp` |
| **Complete pin list**: number, name, type | `libparts` / `libpart`, found by the component's `libsource` (`lib` and `part`) |
| Nets and their physical pins | `nets` / `net` / `node` |
| No-connect markers | a node whose `pintype` ends in `+no_connect` |

- Take pins from `libparts`, not from the nets: a net list can omit unconnected pins.
- A plain `no_connect` type is not a marker. Leave that pin unwired and do not write `nc` for it.
- Expand stacked pin numbers: `[1,3-5]` is the four pins 1, 3, 4 and 5.

**Check first that CoHDL can spell everything:**

- A reference must be uppercase letters, then a number with no leading zero. `R1` and `TP12` work; `R1A`, `SW_1`, `PmodF2`, `R0` and `R01` are E804.
- A pin number must be digits, or uppercase letters and digits starting with a letter. `1`, `A3` and `EP` work; `a1`, `1A` and `S-1` do not.

There is no workaround that keeps the check green. Stop and tell the user which ones to rename in KiCad; do not rename them silently.

### 2. Find library parts

Group the components by identity: MPN field, Value, KiCad footprint and physical pin numbers. Then, for each group:

**Search.**

```sh
cohdl search RC0402FR-0710KL --json   # the exact MPN first
cohdl search RT6150                   # then the base part number
grep -rnF 'RC0402FR-0710KL' ~/.cohdl/registry --include='*.cohdl'
```

- The registry cache is `$COHDL_HOME/registry` if that variable is set, else `~/.cohdl/registry`. It holds only packages that were downloaded before, perhaps in old versions, and works offline.
- Inside a compiler checkout, search `lib/` the same way.

- A query needs 3 characters or more. It matches package names, part and device names, MPNs (primary and alternate) and arguments such as `10kohm`. If `has_more` is true, make the query narrower.
- `--supplier lcsc` keeps parts with that binding; `--class` (`basic`, `preferred` or `extended`; needs `--supplier`) is the supplier's catalog class, not a kind of part.
- No hit does not prove a gap: only the newest version of a package is indexed, and a package can be missing from the part index. Also search the likely package by name, `add` it, and search the cache again.

**Get the candidate.** Create the project with an empty design (step 4), then:

```sh
cohdl add passive <project>                       # newest; NAME@X.Y.Z for an exact version
cp -r ~/.cohdl/registry/passive/<version> <scratch>/passive
cohdl docs <scratch>/passive --out passive.json   # devices, pins and parts as JSON
```

`add` writes the exact version to `[dependencies]` and `cohdl.lock`, and downloads the package and its dependencies to `~/.cohdl/registry` (or `$COHDL_HOME/registry`). In the JSON, a part has `device`, `args`, `variant` and `primary`; its device has `pins` with `numbers`. Use `cohdl install <project>` on another machine.

**Accept it only if all of these hold:**

1. **MPN.** If the schematic has one, it is the part's `primary` MPN, exactly. `RT6150B-33GQW` is not `RT6150BGQW`. If it is only an `alt`, the BOM would name the primary instead: use the part only if the user accepts that.
2. **Pin numbers.** The device's physical pin numbers, for the part's variant, are the same set as in `libparts`. Pin names and types may differ.
3. **Grouped pins.** Where one library pin has several numbers (`GND: A1, B12`), the schematic has all of them on one net, or all unconnected.
4. **Value.** The value `check-schematic` will use (step 3, "Value") equals the schematic's: the spec quantity, or else the device name or the `primary` MPN. If the Value is neither (`100nF/16V`), an exact MPN field is enough, and the value goes on the list in step 6.
5. **Package.** The KiCad footprint, if there is one, is the same package as the part's footprint (`R_0402` is not `RESC_0603`).

**No MPN in the schematic.** Search by quantity or device name, and apply rules 2 to 5. Several parts usually fit, and they differ in package, tolerance, voltage rating and maker. The schematic does not decide that, so ask the user for defaults, once for each group. If you cannot ask, choose one that contradicts nothing in the schematic, and list it in the report as **your** choice.

**In a checkout's `lib/` but not in the registry.** `lib/` can be newer than the published packages. A project pinned to an unpublished version builds only with a `cohdl` that finds that `lib/`, and copying the package into `<project>/deps/` also needs its dependencies. Treat it as a gap unless the user accepts this, and report the version that has the part.

**Use it** by its full path, with the pin names of its device:

```cohdl
#[designator("R1")]
inst r1: passive::R_10K_F_0402
```

- A quoted name becomes an underscore path: `@richtek/dcdc` is `richtek_dcdc::…`.
- Library pins are often `required`. If KiCad leaves one open without a marker, write it in `nc` and report it.
- You cannot change a library pin's role. If two library drivers share a net (D004), report the net. Do not hide it with a local copy of the part.

Keep a table of every group: accepted (package, version, part), rejected (candidate and reason) or no match.

### 3. Local fallback

Only for a component with no accepted part. Write one `device` per distinct pin set and value kind, one `part` per distinct purchase, one `inst` per component.

**Value.** The checker takes the design's value from the device's `capacitance`, `resistance`, `inductance` or `frequency` spec, and otherwise from the **device name**. So:

- A Value that is one quantity (`4k7`, `0.1uF`, `12MHz`) becomes a generic device with that spec, and the literal goes in the part. If the Value has no unit, choose it from the reference prefix (R, C, L).
- A frequency without its unit does not match: a crystal with Value `12M` reads as 12 Mohm. Give the device `frequency: 12MHz` and see step 6.
- Write literals in CoHDL's units: `4k7` is `4.7kohm`, `0R` is `0ohm`. `mF` is not allowed; write `1000uF`.
- Any other Value is the device name, exactly: `LM358`, or `Crystal_4pad` for a crystal whose Value is that text.
- **A part number that is not an identifier** matches through the MPN: `1N4148`, `74LS244`, `RP2040-Zero`, `NCP1117-3.3`. Name the device with the nearest identifier (`X1N4148`), give it no quantity spec, and set the part's `primary` `mpn` to the Value, character for character. If the schematic's MPN field says something else, keep that as the `mpn`: the Value then cannot match, see step 6.
- **Any other Value cannot match**: `100nF/16V`, `10k 1%`, `DNP`. Use the quantity in it or the nearest identifier, and see step 6. Never put such text in `mpn`.
- Two components can share a Value and have different pin sets. Declare each device in its own module, `src/devices/d0.cohdl` and `src/devices/d1.cohdl`, and refer to it by full path, also in `impl` lines: `my_board::devices::d1::LED`. The value uses only the last segment. The file must be in a subdirectory: files directly in `src/` share the root module.

**Pins.**

- Declare every pin `optional`. An `optional` pin may stay unwired; a `required` pin in neither `net` nor `nc` is E701.
- Pin names are free, but must be identifiers and unique in the device. Clean up KiCad's names (`~{CS}`, `+`) and number the duplicates (`GND`, `GND_2`).
- Every pin needs a role. Map KiCad's `input`, `output`, `bidirectional`, `power_in` and `power_out` directly, and everything else to `passive`.
- Two `output` or `power_out` pins on one net are D004, an error. KiCad reports it only in ERC. Make those pins `passive` and list them in the report.

**Parts.**

- `build` and `check-schematic` need every instance bound to a part with an `mpn` and a `footprint`.
- Use the schematic's MPN field. If there is none and the Value is a part number (above), use the Value, and list it in the report: a base number such as `NCP1117-3.3` is often not an orderable MPN. Otherwise write an obvious placeholder, `UNSPECIFIED-<part name>`. It must differ for each part: one MPN on two different parts is E802. Never guess an MPN. If two devices with different pin sets share such a Value, only one part can have it as `mpn`; the other cannot match (step 6).
- One empty `pub footprint Unassigned {}` serves all local parts.
- A local part with the same `mfr` and `mpn` as a part of any package in the project is E802. This happens when a match was rejected. Use an `UNSPECIFIED-…` MPN and keep the real one in a comment.

### 4. Write the project

`cohdl.toml`. Leave `[dependencies]` empty and run `cohdl add std <project>`: it writes the newest `std` version, shown here only as an example. Offline, use the version in the registry cache (`std/<version>/cohdl.toml`).

```toml
[package]
name = "my-board"
version = "0.1.0"

[design]
top = "MyBoard"

[dependencies]
std = "0.3.0"
```

`cohdl add` adds the other dependencies. Sources, with one library part and one local fallback (shown together in `src/main.cohdl`):

```cohdl
pub footprint Unassigned {}

pub trait PrefixU {
    designator_prefix: "U"
}

// No library match for LM358. KiCad footprint: Package_SO:SOIC-8
pub device LM358 {
    pins {
        optional OUT1: 1 [output]
        optional INN1: 2 [input]
        optional INP1: 3 [input]
        optional VNEG: 4 [power_in]
        optional INP2: 5 [input]
        optional INN2: 6 [input]
        optional OUT2: 7 [output]
        optional VPOS: 8 [power_in]
    }
}
impl PrefixU for LM358 {}

pub part Part_LM358: LM358 {
    primary { mpn: "UNSPECIFIED-Part_LM358", footprint: Unassigned }
}

design MyBoard {
    #[designator("R7")]
    inst r7: passive::R_10K_F_0402
    #[designator("U1")]
    inst u1: Part_LM358

    net FB: r7.A, u1.INN1
    net OUT: r7.B, u1.OUT1
    nc: u1.OUT2
}
```

- **`#[designator("R7")]` on every `inst`.** References are the join key. Without it the allocator numbers the parts itself. Name the instance after the reference, so that its path is stable.
- The prefix trait on a local device only matters for parts added later: without one they are numbered `U…`.
- Write one `net` for each KiCad net with two or more pins, listing every pin.
- **Net names must be unique after cleanup.** Two `net` statements with the same name are one net, with no diagnostic. `/A/CLK` and `/B/CLK` both shorten to `CLK`: number the second.
- A net with one pin joins nothing. Skip `unconnected-(…)` and `Net-(…)`. Keep a named one if the name is useful, but not on a driver pin (D003).
- Put the pins with a marker in `nc: …`, except a pin that is also connected: a pin in both `net` and `nc` is E702. Report it.

### 5. Build

```sh
cohdl fmt <project>
cohdl check <project>
cohdl build <project>
cohdl inventory <project> > inventory.json
```

Aim for zero diagnostics. `inventory.json` is the rebuilt design with library parts resolved: each component's `ref`, `value`, `part`, `mpn` and `footprint`, and every physical pin with its `net` and `nc` (`docs/inventory.md`). Check in it that each library part has the expected designator, value and MPN; step 6 compares the pins. If a package is not cached (E1102), run `cohdl install <project>`; it downloads from the registry.

### 6. Check equivalence

```sh
cohdl check-schematic <project> top.kicad_sch               # the schematic itself, with every child sheet
cohdl check-schematic <project> ref.net --format kicad-net  # cross-check through KiCad's netlist
```

Run both, for flat and hierarchical schematics alike. The direct read takes the top file, reads its child sheets with it, and gives warnings with sheet and position. It refuses a few constructs, such as buses (exit 2, and the message names the place). The netlist route is then the result; say so in the report.

- Repeat until exit 0 with zero differences, fixing the project and not the schematic. Read the warnings even on exit 0.
- **If only Values that cannot match remain**, exit 0 is not possible. Confirm that every remaining difference is a `value_mismatch` you predicted in steps 2 and 3, then run again with `--ignore-values` to prove the connectivity. Report both results and list the values. Do not call the project equivalent without that qualification.
- With `--json`, compare `no_connects` on the two sides. The netlist route cannot warn about a marker on a connected pin.

Then test the result without trusting your own parser:

- Compare `ref.net` with `inventory.json` in a separate short script, for library and local parts alike:
  - the designators, and the pins partitioned into nets of two or more;
  - each component's pin numbers with its `libparts` list. A missing pin that is unconnected is not a difference to the checker;
  - the `nc` pins with the `+no_connect` nodes. Every pin in only one of the two must be one you report: a `required` library pin that KiCad leaves open, or a marker on a connected pin.
- On a copy of the project, change a value, drop a pin from a net and swap two pins. The check must fail each time.

### 7. Report

- Counts: components, nets, `nc` pins, library parts, local fallbacks.
- **Library parts used**: package, version, part and references. Mark each one that you chose without an MPN in the schematic.
- **Gaps**: every component on a local placeholder, with its reference, Value, MPN and KiCad footprint, so that it can be added to the library. The `lcsc-library` skill adds real parts.
- **MPNs taken from a Value**, with the reference: they are the schematic's text, not checked orderable numbers.
- **Rejected candidates**, each with the reason: MPN, pin set, value or package.
- Each command with its exit code, differences and warnings, and which route was used.
- What is not recovered (above), pins written `nc`, pins changed to `passive`, values that cannot match, and ERC errors.

## Pitfalls

- **A passing check does not prove the right part was bought.** A 0603 part for a 0402 one, or a wrong MPN with the same value and pins, is EQUIVALENT. Only the rules in step 2 catch it.
- Libraries change between versions. Pin exact versions, and repeat steps 2 and 6 after `cohdl update`.
- Two packages can need different versions of a third (E1108). Pin that one in the project.
- **Stale `design.lock`.** After references change, an override can collide with a kept entry (E803). For a fresh import, delete the generated `design.lock` and build again. Keep the lock once people work on the project.
- `cohdl build`'s own `.net` has no `libparts`, no pin types and no `nc` pins. Do not import from it, and do not check pins against it: use `cohdl inventory`.
- Exit 1 also means the project did not compile. With `--json`, a real comparison has an `equivalent` key.
- An import with zero components also passes. Compare the counts with the schematic.

## Files

All of these are in the `conol-ai/cohdl` repository.

- `docs/schematic_equiv.md`: the contract, the report and the exit codes.
- `docs/inventory.md`: the JSON from `cohdl inventory`.
- `lib/README.md`: the library packages and what each one holds. `docs/apidocs.md`: the search index and the JSON from `cohdl docs`.
- `docs/provisional-syntax.md`: parts, nets, designator overrides. `docs/error-codes.md`: every code named here.
- `tests/fixtures/schematic/`: small schematics with KiCad's netlists, and a sample project that matches `amp.kicad_sch`.
- `.claude/skills/draw-schematic/SKILL.md`: the forward direction, from CoHDL to a schematic.
