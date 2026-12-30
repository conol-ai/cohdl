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
are not read, because they cannot affect connectivity. The command writes no artifact and never touches
`design.lock`. Like `check`, it may record first-resolution rows in
`cohdl.lock`.

Designators are the join key, so run `cohdl build` once before drawing. Without
a `design.lock` entry a designator is assigned as a build would assign it, and
a warning says it may still change.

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
the device name. The schematic's is the symbol's Value. They match when the
text is equal or when both are the same quantity: `10k`, `10K`, `10 kΩ` and
`0.01M` all match `10kohm`; `4k7` matches `4.7kohm`; `0.1uF` and `100n` match
`100nF`. The number must be exactly equal. The unit may be left out but not
changed. Extra text (`100nF/16V`) does not match. Values are compared by
default because a wrong value is a wrong circuit.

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
| `value_mismatch` | both values |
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
| 2 | wrong usage, unreadable or malformed schematic, or an unsupported construct |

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

Supported: embedded library symbols, rotation and mirroring, multi-unit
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

A pin drawn twice (a power pin common to several units) is one physical pin. If
only some copies are connected, it counts as connected, with a warning. If the
copies are on different nets, that is an error.

### Refused

These exit 2 with the line number and a way forward, rather than risk a wrong
answer: hierarchical sheets, buses, bus entries and bus labels (`D[0..7]`,
`USB{DP DM}`), `${VARIABLE}` in a net name, unannotated references (`R?`), two
symbols with the same reference and unit, a symbol missing from
`lib_symbols`, and a symbol whose instance data is ambiguous. A line break
inside a quoted string is refused in both KiCad formats, because KiCad cannot
open such a file; `\n` is the way to write one. For hierarchical
or bused designs, export a netlist with KiCad and compare that:

```sh
kicad-cli sch export netlist --format kicadsexpr -o board.net board.kicad_sch
cohdl check-schematic hardware/board board.net
```

Unknown elements that carry no known connectivity are skipped with a warning.
Text variables in a component's Value are compared as written.

## Format `kicad-net`: `.net`

KiCad's S-expression netlist, version D or E, from `kicad-cli sch export
netlist` or `cohdl build`. The format does not list every unconnected pin, so
the `absent` status and symbol-pin warnings are not available.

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
  rule and all twelve symbol orientations.
- When `kicad-cli` is installed, `tests/schematic_kicad.rs` also exports every
  fixture afresh, and compares 1,600 random small drawings with KiCad's result.
- `tests/schematic_cli.rs` covers the command: exit codes, JSON, and one test
  per kind of difference, on the project in `tests/fixtures/schematic/project`.

To record a fixture, export it as above, then remove the `source` directory and
the `date` from the `(design …)` section.
