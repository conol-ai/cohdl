---
name: draw-schematic
description: Draw or edit a human-style KiCad schematic for a CoHDL project and prove it equivalent to the design with `cohdl check-schematic`. Use when asked to convert a CoHDL project or board into a KiCad schematic, to draw or redraw a schematic, to update a schematic after a design change, or to verify a drawn schematic against the CoHDL design.
---

# Draw a schematic from a CoHDL project

The result is a KiCad schematic that a person would accept as hand-drawn, and that `cohdl check-schematic` reports as EQUIVALENT. Both are required: a page of labelled pins can be equivalent and still be unreadable, and a good-looking page can have an open wire.

`docs/schematic_equiv.md` in the `conol-ai/cohdl` repository is the contract: what equivalence means, KiCad's connection rules, the report and the exit codes. Where this skill and that document differ, the document wins.

## Before you start

- **Tools.** `cohdl` with the `check-schematic` command, `kicad-cli` (validated with 10.0.9), and any PDF rasteriser (`pdftoppm`, `mutool draw`, `magick`). If one is missing, say so. Do not report a check you could not run.
- **Which `cohdl`.** Normally the installed binary. If `cohdl --help` does not list `check-schematic`, run `cohdl self-update`. Only inside a checkout of `conol-ai/cohdl` can you build one instead (`cargo build`, then `target/debug/cohdl`). Steps marked "checkout only" need that repository; do not look for it in a user's project.
- **The design is the source of truth.** Fix the drawing to match it. If the design looks wrong, report it; do not edit the `.cohdl` source to make the check pass.
- **An existing schematic** may hold a person's work. Read it first, edit it in place, and keep the layout of the parts the change does not touch.
- **How to draw.** For more than a few parts, write a script that generates the `.kicad_sch` files from hand-chosen positions and wires, so that every fix is a redraw. Keep the script and its output out of the CoHDL repository unless asked.

## Steps

### 1. Build first

```sh
cohdl build <project>
```

- This writes `design.lock`, which holds the designator allocation. Without an entry there, a designator may still change, and `check-schematic` warns about it. Do not draw from unlocked designators.
- `<project>/out/<name>.net` gives the designators, values, physical pin numbers and nets. Take them from this file, not from memory or a datasheet.
- **The `.net` file omits unconnected and `nc` pins.** Get the complete pin list in one of two ways:
  - With the installed `cohdl`: run `cohdl docs` on a scratch copy of the project, and of each dependency package (cached in `$COHDL_HOME/registry` or `~/.cohdl/registry`). It works on copies because it may write `cohdl.lock`.
    ```sh
    cp -r ~/.cohdl/registry/<package>/<version> <scratch>/<package>
    cohdl docs <scratch>/<package> --out <package>.json
    ```
    In `items`, a `part` names its `device` and `variant`, and a `device` has `pins` with `name`, `numbers` and `role`. The JSON does not say which pins a design leaves open: read the `nc:` lines in the project's `.cohdl` sources, including those inside each `fn` and `subdesign`. A pin in neither the `.net` file nor an `nc:` line is unconnected and undeclared.
  - Checkout only: the explorer's model has it all in one file. Each instance's `pins` have `logical`, `numbers`, `role`, `connected` and `nc`:
    ```sh
    cargo run --manifest-path explorer/extractor/Cargo.toml -- <project> -o model.json
    ```
  Step 4 then checks the list: `check-schematic` warns `the symbol for U1 lacks pins: …`.
- **Unfitted parts (DNP).** If the project root has an `assembly.json`, read its `dnp` map: every designator in it is not fitted. If there is no such file, ask the user for the DNP list. Do not infer it from device names: on the validation board only `L6` had a name that said "unfitted", and `R44`, `C52`, `C53` and `C58` were drawn as fitted by mistake.
- Every symbol needs its final designator. The checker refuses `R?`, and two symbols with the same reference and unit (exit 2).

### 2. Plan the pages

- **A4 landscape is the default.** Never enlarge to A2 or A1 to make something fit. Split into KiCad hierarchical sheets, one A4 page each. A design that fits on one page stays a flat single sheet.
- Group by topic (power, MCU and flash, display, controls, audio and RF), about 15 to 35 parts per page.
- Judge by area as well as by part count. In grid units of 2.54 mm, with text at 1.27 mm:

  | Item | Size |
  |---|---|
  | A4 usable area | 107 × 73, less 43 × 13 for the title block |
  | IC with its passives | 50 × 25 |
  | One button channel | 30 × 13 |
  | One-line chain, such as an antenna match | 60 × 10 |

- **Do not over-split.** Merge neighbouring topics while pages would look mostly empty, and split only when readability suffers. The validation board (142 components) was too fragmented on 13 pages and right on 6.
- Split a large IC into a multi-unit symbol, with units by function, each only as wide as its pin names need. Keep the units on one page if they fit.
- Keep text at 1.27 mm. If a page is too tight, move a block to another page; do not shrink the text.

### 3. Draw

**Style**

- Draw real wires between pins, with junction dots at T and 4-way joins.
- Use power symbols for rails and ground: ground points down, rails point up.
- Use net labels only where a person would, for long signals between blocks. Never put a label on every pin instead of wiring it.
- Put a no-connect marker (X) on every unconnected pin. If the design does not declare that pin `nc`, the checker warns: report it, so that the design can be fixed.
- Use proper symbol shapes: standard resistor, capacitor, inductor and diode symbols, and blocks for ICs with pins grouped by function. Rotate and mirror to keep wires short.
- Set `(dnp yes)` on every symbol in the DNP list, on each unit of a multi-unit part, and `(dnp no)` on the others. KiCad then draws the red cross.
- Keep the reference and value readable beside each part. No overlapping text, no wire through a symbol or text, nothing off the page or in the title block.

**KiCad connection rules**

- Items connect where their points coincide exactly. Keep every pin and wire end on the grid.
- **A pin or wire end on the middle of another wire does not connect** without a junction. The KiCad editor adds that junction for a person; a script must write it.
- Crossing wires connect only at a junction or a label. A label on the middle of a wire connects to it.
- Labels and power symbols with the same name are one net, whatever their kind. Local labels reach only their own page; power symbols and global labels reach all pages. Names are case-sensitive.
- **Same-named local labels on one page merge into one net, even in different blocks.** KiCad ERC does not report this; `check-schematic` does. Never use one name for two signals, and check again after merging pages.
- A pin of electrical type `no_connect` never connects. Do not give that type to a pin that has a net.

**Several pages**

- The top A4 sheet holds one sheet symbol per page, joined with real wires. Each child `.kicad_sch` is one page.
- A net that crosses pages goes through a hierarchical label on the child page and a sheet pin of the same name, wired on the top sheet. Power rails cross by global power symbols and need no sheet pins.
- Keep sheet names short, with no `/`: KiCad uses `/` to separate sheet names in net names.
- In a generated file, each symbol's `(instances …)` path is `/<top sheet file UUID>/<sheet symbol UUID>`. A wrong path loses the designator.

**Values**

- Values are compared as quantities: `10k` matches `10kohm`, `4k7` matches `4.7kohm`, `100n` matches `0.1uF`. Extra text fails: `100nF/16V` does not match `100nF`. Put ratings in another field.
- Write the unit of a frequency: `12M` is 12 Mohm and does not match `12MHz`. Prefixes are case-sensitive.
- A part with no primary quantity uses its device name as Value, as in the `.net` file, or exactly the MPN of its part's `primary` entry. Prefer the MPN where the device name tells a reader little (`Crystal_4pad`, `PicoBlade3Pin`). A crystal's frequency does not match either; put it in another field and show it.
- A DNP part keeps its design value as Value, because that is what is compared. Do not write `DNP` or `NF` there, even if `assembly.json` has such a label.
- `check-schematic` compares neither DNP nor BOM flags. They are for the person reading the sheet, so check them against the list yourself (step 5).
- Two-pin parts are compared by physical pin number. A resistor drawn end for end is a difference, so check which end is pin 1 before you wire it.

### 4. Check equivalence

Repeat this step until it exits 0 with zero differences. Read the warnings even on exit 0.

**One flat sheet:**

```sh
cohdl check-schematic <project> board.kicad_sch
```

**Several pages.** The direct read refuses hierarchical sheets (exit 2), so check the netlist KiCad exports from the top file:

```sh
kicad-cli sch export netlist --format kicadsexpr -o out.net board.kicad_sch
cohdl check-schematic <project> out.net --format kicad-net
```

Export again after every edit; a stale `out.net` checks the old drawing.

- `--json` gives machine-readable output. `--format` is `kicad`, `kicad-net` or `auto` (the default, by extension).
- `--ignore-values` is only for a schematic whose values are deliberately not modelled. Say so in the report if you use it.
- **The netlist route has no positions.** It reports missing pins and missing no-connect markers by designator, but not loose wire ends, a pin on the middle of a wire, or a marker on a connected pin. To cover that, run `check-schematic` on each child page and read only its warnings. It exits 1 and lists the rest of the board as missing; that is expected.
- **This works only for a child sheet used once.** If several sheet symbols use the same file, its symbols have several instance paths with different references, and the direct read exits 2 ("several instance references"). Then check a scratch copy of that file in which every `(instances …)` block keeps only the `(path …)` of one sheet symbol, the same one throughout. One copy is enough for these warnings, because the drawing is the same for all; the netlist check covers the connections of each instance.

### 5. Cross-check

1. **Compare without `cohdl check-schematic`.** Write a short script that reads the netlist from `kicad-cli sch export netlist` and `<project>/out/<name>.net`, and compares the designators and the partition of pins into nets. Ignore net names and nets with one pin.
2. **Run ERC.** It must show 0 errors:
   ```sh
   kicad-cli sch erc --severity-error --exit-code-violations -o erc.txt board.kicad_sch
   ```
   Then run it once with `--severity-all` and read the warnings. `footprint_link_issues` is expected when the symbols name CoHDL footprints. Explain any other kind in the report.
3. **Compare the DNP list.** The references of symbols with `(dnp yes)` must be exactly the list from step 1. No other check sees this.
4. **Inject faults.** On a copy, make one change at a time and confirm that the check reports each one: remove a wire, swap two sheet pins, change a value, add a stray local label with a name already used on that page. A check that has never failed proves little.

### 6. Look at every page

This step is mandatory: no check above sees a crowded or ugly page.

```sh
kicad-cli sch export pdf -o board.pdf board.kicad_sch
pdftoppm -r 150 -png board.pdf page      # or any other PDF rasteriser
```

- Open every page image at full size (about 150 dpi), then in crops at a higher resolution (about 220 dpi).
- Look for overlapping text, crowding, wires through symbols, stray junctions, unreadable values, and pages that are mostly empty.
- Add a layout lint to the script for what can be computed: text over text, a wire through a symbol or text, overlapping parallel wires, geometry off the page or in the title block. The lint does not replace looking.
- After any fix, redraw and repeat steps 4 and 5 (the fault injection only if the script's connection logic changed).

### 7. Report

- Page inventory: each page, its topics and its number of parts.
- Each check route that ran, with its exit code, differences and warnings. For several pages, say that the direct read refuses the top file and the result comes from the netlist.
- The DNP parts and where the list came from (`assembly.json` or the user).
- The cross-check, the ERC result (errors, and warnings by kind) and the injected faults.
- Anything left: unexplained warnings, checks not run, doubts about the design.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | equivalent; there may be warnings |
| 1 | differences, or the CoHDL project has errors and nothing was compared |
| 2 | wrong usage, an unreadable schematic, or an unsupported construct such as a hierarchical sheet or a bus |

To tell the two kinds of exit 1 apart, use `--json`: a comparison has an `equivalent` key.

## Pitfalls

- A pin on the middle of a wire is open without a junction.
- The `.net` file omits `nc` pins, so a symbol built from it alone lacks them.
- A part with no primary quantity needs its device name or its primary MPN as Value.
- No check notices a missing DNP mark.
- Duplicate local labels on one page merge two nets, and ERC stays silent.
- ERC also misses two swapped sheet pins; `check-schematic` reports them.
- Warnings from a `kicad-net` check carry no sheet positions. Find the place by designator and pin.
- A single child page, checked alone, lists the whole rest of the board as missing.

## Files

Both are in the `conol-ai/cohdl` repository.

- `docs/schematic_equiv.md`: the contract for `cohdl check-schematic`.
- `explorer/README.md`: the explorer and its extractor, the source of the full pin list.
