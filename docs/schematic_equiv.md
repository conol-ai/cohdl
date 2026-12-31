# Schematic equivalence: `cohdl check-schematic`

`cohdl check-schematic PATH SCHEMATIC` answers one question: does this EDA
schematic describe the same circuit as this CoHDL design? It is the oracle for
an agent (or person) who draws a CoHDL project in an EDA tool, or edits either
side afterwards: draw, run, fix what it lists, repeat until it exits 0.

```sh
cohdl check-schematic hardware/amp amp.kicad_sch
cohdl check-schematic hardware/amp amp.kicad_sch --json
cohdl check-schematic hardware/amp exported.net --format kicad-net
```

| Argument | Meaning |
|---|---|
| `PATH` | project directory or single `.cohdl` file, as for `check` and `build` |
| `SCHEMATIC` | the EDA file |
| `--format FORMAT` | `kicad`, `kicad-net`, or `auto` (default): choose by extension |
| `--ignore-values` | do not compare component values |
| `--json` | one JSON document on stdout |
| `--design`, `--std`, `--no-std` | as for `check` |

The design is compiled and prepared exactly as `cohdl build` does it (pad
consistency, designators, part binding), and its physical pins come from the
same projection the `.net` emitter uses. The board outline and 3D model files
are not read, because they cannot affect connectivity.

The command is read-only: it writes no artifact, no `design.lock` and no
`cohdl.lock`. Dependencies are resolved offline, as for `check`, and packages
recorded in `cohdl.lock` are verified against it. A package with no row there
is used as found on disk, and the row is left for `check` or `build` to record.

Designators are the join key, so run `cohdl build` once before drawing. Without
a `design.lock` entry a designator is assigned as a build would assign it, and
a warning says it may still change.

[`cohdl inventory`](inventory.md) prints the design side as JSON: each
component, each physical pin with its net or `nc`, and the unconnected pins
that the `.net` file leaves out.

## What equivalence means

The two sides are equivalent when all of these hold:

1. **Components.** The sets of reference designators are equal.
2. **Connectivity.** Both sides partition the physical pins,
   `(designator, pin number)`, into the same nets.
3. **Values.** Each component has the same value (unless `--ignore-values`).

A net counts as a connection when it joins at least two pins. A pin alone on a
named net is therefore the same as an unconnected pin. A pin connected on one
side and unconnected on the other is always a difference.

**Net names are not compared.** They appear in reports to help find things.

**Values.** The design's value is the one its netlist and BOM show: the
capacitance, resistance, inductance or frequency when the device has one, else
the device name. The schematic's is the symbol's Value. Spaces around either
are ignored. They match when one of these holds:

- The text is equal.
- Both are the same quantity: `10k`, `10K`, `10 kΩ` and `0.01M` all match
  `10kohm`; `4k7` and `4.7kR` match `4.7kohm`; `0.1uF` and `100n` match `100nF`.
- The design's value is a device name, and the schematic's is exactly the MPN
  of the part's `primary` entry: `1N4148` matches device `X1N4148` bound to MPN
  `1N4148`. Case counts, and an `alt` MPN does not match. This never applies
  when the design's value is a quantity, so an MPN cannot excuse a wrong one.

For quantities, the number must be exactly equal, and extra text (`100nF/16V`)
does not match.

- Prefixes are case-sensitive: `m` is milli and `M` is mega. The exceptions are
  `K` for kilo and SPICE's `MEG`, in any case, for mega.
- Units are not: `4.7uh` is 4.7 µH. `48mhz` is therefore 48 millihertz, not
  48 MHz. `R` also means ohm: `100R`, `4R7`, `10mR`. A lone `f` after the
  number is the prefix femto, not farad.
- A unit may be left out only where convention supplies it, which depends on
  the prefix: none, `k`, `M` or `G` means ohm; `m` means ohm, farad or henry;
  `u`, `n`, `p` or `f` means farad or henry. Hertz must be written: `12M` is a
  resistance and does not match `12MHz`. Farad and henry are not told apart
  here, because `10u` is the usual way to write both and the symbol shows which
  one it is.

Values are compared by default because a wrong value is a wrong circuit.

**No-connects.** The design's `nc` and the schematic's no-connect marker state
intent. They do not decide equivalence, but these produce a warning:

- the design says `nc` and the unconnected schematic pin has no marker;
- the schematic has a marker and the design does not say `nc`;
- a schematic pin has a marker and is connected.

A marker applies to the pin it sits on, or to the only pin on the wire or net
it closes off, never to the rest of a connected net. A marker on a wire between several
pins marks none of them and gives a warning with its position.

A symbol pin of electrical type `no_connect` is not a marker. It gives none of
these warnings by itself and is not in the JSON `no_connects` count; a marker
placed on it counts as usual. A KiCad netlist does not record a marker on such
a pin, so format `kicad-net` cannot report it.

**Not compared:** footprints and library names (a CoHDL footprint symbol and a
KiCad library footprint are different namespaces), pin names, pin electrical
types, other fields, DNP and BOM flags, and graphics.

## Reading the report

| Kind | Meaning |
|---|---|
| `missing_component` | in the design, not in the schematic; lists its value, part and the net of each pin |
| `extra_component` | in the schematic, not in the design |
| `value_mismatch` | both values; the text report adds the MPN that would also match |
| `net_split` | a design net whose pins are not all on one schematic net |
| `net_short` | a schematic net joining pins that the design keeps apart |

A component on one side only is reported once. Its pins are then left out of
the net comparison, so it does not appear again on every net it touches.

Each net difference is seen from the net that is wrong. It lists where the
pins are on the other side (`fragments`), names the best-matching net there
(the one sharing most pins), and gives the pins that are not on it as
`missing_pins` or `extra_pins`. A wire ending on the wrong net gives one split
and one short naming the same pin. A pin's place can be a net, `unconnected`,
or `absent` when the symbol has no pin with that number.

The text report lists at most 16 pins in one place, then says how many more
there are; JSON always lists all of them. It also separates out a pin that is
`alone on` a named net: when a two-pin net is cut, that is the end that still
has its label.

```text
value of R2: design `4.7kohm`, schematic `47k`
short: schematic net `SIG` joins pins the design keeps apart; extra beyond design net `SIG`: U1.6, U1.7
    on design net `SIG`: J1.3, U1.3
    on design net `OUT`: U1.6, U1.7
design: 5 components, 6 nets joining 18 pins
schematic: 5 components, 5 nets joining 18 pins
`Amp` and `amp.kicad_sch` (kicad): NOT EQUIVALENT: 2 differences
```

The report goes to stdout; compiler warnings and notes go to stderr. The order
is fixed: components, values, splits, shorts, then warnings, each in natural
designator order. The same inputs give the same bytes.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | equivalent (there may be warnings) |
| 1 | differences found, **or** the CoHDL project has errors and nothing was compared |
| 2 | wrong usage, an unreadable or malformed schematic (any of its files), or an unsupported construct such as a bus |

A project that does not compile exits 1 because that is what `check` and
`build` do. To tell the two apart, use `--json`: a comparison has an
`equivalent` key, and a failed compile is the RFC-010 document with
`"verdict": "fail"` (or its package-failure form). On exit 2, stdout is empty
and stderr has the message, also with `--json`.

## JSON

`schema_version` changes only when the shape does.

```json
{
  "schema_version": 1,
  "equivalent": false,
  "values_compared": true,
  "design": { "name": "Amp", "components": 5, "nets": 6, "connected_pins": 18, "no_connects": 1 },
  "schematic": { "path": "amp.kicad_sch", "format": "kicad", "components": 5, "nets": 6, "connected_pins": 17, "no_connects": 1 },
  "counts": { "missing_component": 0, "extra_component": 0, "value_mismatch": 0, "net_split": 1, "net_short": 0 },
  "differences": [
    { "kind": "net_split", "design_net": "STAGE", "schematic_net": "Net-(R1.2)", "missing_pins": [{ "ref": "U1", "pin": "1" }], "fragments": [{ "status": "net", "net": "Net-(R1.2)", "pins": [{ "ref": "R1", "pin": "2" }, { "ref": "U1", "pin": "5" }] }, { "status": "unconnected", "net": null, "pins": [{ "ref": "U1", "pin": "1" }] }] }
  ],
  "warnings": []
}
```

- `nets` counts nets joining at least two pins; `connected_pins` counts the
  pins on them.
- `counts` always has all five kinds.
- `missing_component` and `extra_component`: `ref`, `value`, `attributes`
  (object of strings), `connections` (`[{pin, net}]`).
- `value_mismatch`: `ref`, `design_value`, `schematic_value`.
- `net_split`: `design_net`, `schematic_net` (best match or `null`),
  `missing_pins`, `fragments`.
- `net_short`: `schematic_net`, `design_net` (best match or `null`),
  `extra_pins`, `fragments`.
- A fragment's `status` is `net`, `unconnected` or `absent`; `net` is `null`
  except for `net`.
- `warnings` is a list of sentences for people. Their wording may change.

Compiler warnings are not part of this document; get them from `check --json`.

## Format `kicad`: `.kicad_sch`

Read natively, with no KiCad installation. Files from KiCad 6 to KiCad 10
(versions 20211123 to 20260306) are accepted; older and newer ones are refused.

`SCHEMATIC` is the top sheet. Its child sheets are read with it, to any depth.

Supported: hierarchical sheets, embedded library symbols, rotation and mirroring, multi-unit
symbols, alternate body styles, alternate pin functions, stacked pin numbers
(`[1,3-5]`), jumper pins, wires, junctions, local, global and hierarchical
labels, global and local power symbols, hidden power pins, no-connect markers,
and references from instance data. `#PWR`, `#FLG` and other `#` references and
symbols excluded from the board are not components.

### Connection rules

These are KiCad's own, observed from `kicad-cli` 10.0.9. Some are narrower than
the drawing suggests:

- Items connect where their points coincide exactly: wire ends, pins, labels,
  markers and junctions.
- **A pin or wire end on the middle of another wire does not connect** without
  a junction or a wire end there. The editor adds that junction when a person
  draws; a program writing the file has to do it itself. Each such spot gives a
  warning with its position.
- A wire end that touches nothing gives a warning with its position and net,
  unless the wire still has both a pin and a name (a labelled stub). After a
  symbol is moved, these show where its wires came loose.
- Crossing wires connect only at a junction or under a label. Overlapping
  parallel wires connect only where ends meet.
- A label on the middle of a wire connects to it. But if the label also sits on
  a pin or marker there, and only that one wire passes, KiCad connects the
  label to the pin and not to the wire.
- Labels, power symbols (by Value) and hidden `power_in` pins (by pin name)
  with the same name are one net, whatever their kind. Names are
  case-sensitive.
- Pins of electrical type `no_connect` never connect.

### Several sheets

The top file and every file it uses, directly or through another sheet, form
one design. It is compared as a whole.

- **Files.** The `Sheetfile` of a sheet symbol is a path relative to the
  directory of the file that holds the symbol, as in KiCad, or an absolute
  path. No other directory is searched. A `\` in it, from Windows, is read as
  `/`.
- **Instances.** Each sheet symbol is one instance of its file, so a file used
  by two symbols counts twice. An instance has the path
  `/<top file uuid>/<sheet symbol uuid>/…`, with one uuid for each level. A
  symbol's reference and unit are those its `(instances …)` lists for that
  path. KiCad 6 files have them in the top file's `(symbol_instances …)`.
- **Names on one sheet.** The rules above apply to each instance by itself. A
  local label, a hierarchical label and a local power symbol reach only their
  own instance. The same label text on two sheets, or in two uses of one file,
  is two nets.
- **Global names.** Global labels, power symbols and hidden `power_in` pins
  reach every sheet.
- **Sheet pins.** A hierarchical label joins the pins of the same name on its
  own sheet symbol, and nothing else outside. A sheet pin connects at its
  position in the parent's drawing. Unlike a symbol pin, it also connects to a
  wire that passes under it. Its name is not a label there.
- A sheet pin with no such label inside, or a label with no such pin, gives a
  warning.
- A sheet excluded from the board (`on_board no`) has no components, nor have
  the sheets below it.

Net names in reports follow KiCad: `GND` for a global name, `/left/FB` for the
label `FB` on sheet `left`, `/FB` for one on the top sheet. In a design of one
sheet, a label's net is just `FB`.

Warnings from a design with several sheets start with the sheet and its file.
The sheet name tells apart the uses of one file, and the positions are those in
the file:

```text
warning: sheet `/left/` (channel.kicad_sch): a wire end at (152.4, 106.68) touches nothing; its wire is on net `/left/FB`
warning: sheet `/right/` (channel.kicad_sch): a wire end at (152.4, 106.68) touches nothing; its wire is on net `/right/FB`
```

A pin drawn twice (a power pin common to several units) is one physical pin. If
only some copies are connected, it counts as connected, with a warning. If the
copies are on different nets, that is an error.

### Refused

These exit 2 with the line number and a way forward, rather than risk a wrong
answer: buses, bus entries and bus labels (`D[0..7]`,
`USB{DP DM}`), `${VARIABLE}` in a net name, unannotated references (`R?`), two
symbols with the same reference and unit, a symbol missing from
`lib_symbols`, and a symbol whose instance data is ambiguous. A line break
inside a quoted string is refused in both KiCad formats, because KiCad cannot
open such a file; `\n` is the way to write one.

On any sheet of a hierarchy, the message names the sheet and its file. These
also exit 2:

- a child file that is missing, unreadable or malformed. KiCad itself reads it
  as an empty sheet;
- a sheet that contains itself, directly or through others;
- a symbol on a child sheet with no reference for that sheet's path. KiCad
  takes the reference of another sheet;
- two sheet symbols on one page with the same name. KiCad gives their local
  nets the same names and joins them;
- a sheet pin that is not on the edge its angle names. KiCad moves it;
- more than 1,000 sheet instances.

In three more cases KiCad's netlist depends on an internal order or on naming
details, so the drawing has to be made clear:

- a sheet pin on several wires that do not connect there: KiCad joins it to one
  of them. Add a junction;
- two different global names that meet only through a sheet pin, when one of
  them is also used elsewhere: KiCad keeps one name for that net and can leave
  the other name's nets apart. Use one name. Names that are also drawn on one
  wire of some sheet, such as `+3V3` and `MCU_VDD` tied on the top sheet, are
  one net everywhere and are accepted;
- a sheet pin on a net with no name of its own, when another net on that page
  has the pin's name beside a second one: KiCad can join the two. Label the
  pin's net.

For a design with buses, export a netlist with KiCad and compare that. The same
route is a useful cross-check for any schematic:

```sh
kicad-cli sch export netlist --format kicadsexpr -o board.net board.kicad_sch
cohdl check-schematic hardware/board board.net
```

Unknown elements that carry no known connectivity are skipped with a warning.
Text variables in a component's Value are compared as written.

## Format `kicad-net`: `.net`

KiCad's S-expression netlist, version D or E, from `kicad-cli sch export
netlist` or `cohdl build`.

The nets do not list every unconnected pin. A symbol's full pin list comes from
the `(libparts …)` section, which KiCad writes and `cohdl build` does not. With
it, the `absent` status and the warnings about symbol pins and missing markers
work as in format `kicad`, with these differences:

- `libparts` has the pins of every unit, so a unit that was not placed gives no
  warning about lacking pins.
- KiCad does not export a marker on a pin that is connected or on a named net,
  so such a marker cannot be reported.
- Nothing has a position, so there are no warnings about loose wire ends or
  pins on the middle of a wire.

A component whose symbol has no pin list, or one that does not fit its nets, is
compared by its nets alone, without these warnings.

## Adding an EDA

Everything after reading works on the neutral model in `src/schematic/mod.rs`:
components by designator, nets as sets of `(designator, pin number)`, and
no-connect pins, all ordered. A backend implements one trait:

```rust
pub trait SchematicFormat: Sync {
    fn id(&self) -> &'static str;                    // the --format spelling
    fn description(&self) -> &'static str;           // for error messages
    fn extensions(&self) -> &'static [&'static str]; // for --format auto
    fn read(&self, path: &Path) -> Result<SchematicNetlist, SchematicError>;
}
```

1. Add a module under `src/schematic/` that implements it. Build the result
   with `SchematicNetlist::assemble`, which enforces one net per pin.
2. Add it to `FORMATS`. Selection, detection and error messages follow.
3. Add a section here, name it in `--help`, and add fixtures whose expected
   netlists come from the EDA itself.

The contract: return the connectivity the EDA itself would netlist, or an error
naming the construct that is not supported. Put suspicious but readable input
in `warnings`. Never guess. No new crate dependencies.

## Verification

- `tests/fixtures/schematic/*.net` were exported by `kicad-cli` 10.0.9 from the
  schematics beside them, then stripped of path and date. CI checks the reader
  against them without KiCad. `rules.kicad_sch` has one probe per connection
  rule and all twelve symbol orientations, `hier-rules.kicad_sch` has the
  rules for several sheets, and `globals.kicad_sch` has global names that are
  tied on one sheet and meet at a sheet pin.
- When `kicad-cli` is installed, `tests/schematic_kicad.rs` also exports every
  fixture afresh, and compares 1,600 random small drawings with KiCad's result.
  Four random hierarchies follow, each with three files, three levels and eight
  sheet instances that share label names.
- `tests/schematic_cli.rs` covers the command: exit codes, JSON, and one test
  per kind of difference, on the project in `tests/fixtures/schematic/project`.
  `stereo-project` with `stereo.kicad_sch` is the example with several sheets.

To record a fixture, export it as above, then remove the `source` directory and
the `date` from the `(design …)` section.
