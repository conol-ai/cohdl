# `cohdl check-schematic` on a real board: OpenWalkieTalkie Rev B

Test-only record for task cohdl#3, 2026-12-30. It tests the command from
PR #202 (`task/cohdl-2` at `57285719`); `docs/schematic_equiv.md` on that branch
is its contract. No compiler code changed for this test.

**Result: EQUIVALENT, exit 0, no differences, no warnings**, both from the
`.kicad_sch` directly and from the netlist KiCad 10.0.9 exports from it. One bug
was found. It affects a warning and a count, not the verdict.

## Board and schematic

`OpenMicroDialRevB`, from `hardware/rev-b/source/main` of openwalkietalkie at
`f207a2f`, built from a copy. The build left `design.lock` and `cohdl.lock`
unchanged.

| | Design | Schematic | KiCad export |
|---|---|---|---|
| Components | 142 | 142 | 142 |
| Nets joining two or more pins | 105 | 105 | 105 |
| Pins on those nets | 430 | 430 | 430 |
| `nc` pins / markers | 36 | 36 | 36 |

A Python generator drew one flat sheet: 24 box or R/C/L symbols, 312 placed
symbols (170 of them power symbols), 430 wire stubs, 260 local labels and 36
no-connect markers. Each pin has its own stub, so no two stubs meet. Values
were spelled as people draw them (`5k1`, `0.1uF`, `0R`), so 73 of 142 differ
from the design as text, and all matched. Module prefixes were dropped from net
names (`audio::AC_N` became `AC_N`).

Connectivity and values came from the `.net`. The `.net` lists neither `nc` nor
other unconnected pins, so pin lists, pin names and `nc` came from
`cohdl-explorer` JSON.

The schematic is generated from the design, so this pass shows that the readers
and the comparison are right on a board of this size. It is not an independent
review of the board.

## Checks

| Check | Outcome |
|---|---|
| Native `.kicad_sch`, text and `--json` | exit 0, `"equivalent": true` |
| `kicad-cli` export, `--format kicad-net` | exit 0, equivalent |
| KiCad export against the CoHDL `.net`, by a separate parser without `cohdl` | same references, same pin partition |
| The file re-saved by `kicad-cli sch upgrade` (version 20260306) | equivalent on both routes |
| Three redraws: random 180° turns and mirrors, local/global/hierarchical labels, stacked pins such as `[A1,A12,B1,B12]` | equivalent on both routes |
| 59 injected faults and edge cases | all as expected |
| `schematic_cli` and `schematic_kicad` test suites | 14 passed |

The 59 cases are 19 named ones (wrong values, swapped, cut and shorted nets,
missing, extra and swapped components, a nudged symbol, no-connect edits,
refused constructs) and 40 random single-pin cuts or moves. Every connectivity
or value fault exited 1 and named the pin or component. Except for the three
refused files (exit 2), the native reader and the KiCad export gave the same
count of each difference kind.

## Bug: a marker on a connected pin is reported for its whole net

If one pin of a net carries a no-connect marker, the native reader treats every
pin of that net as marked, including pins joined only by name. The contract
says the warning is for "a schematic pin [that] has a marker and is connected".
Marking one pin that is also labelled `GND` on Rev B produced a warning naming
115 pins, 114 of them unmarked.

The verdict and exit code are right. The warning is misleading, and
`schematic.no_connects` in the JSON is too high.

Repro (`three.cohdl`, run with `--no-std`):

```cohdl
pub trait Res {
    designator_prefix: "R"
}
pub footprint Land {}
pub device Two {
    pins {
        required A: 1 [passive]
        optional B: 2 [passive]
    }
}
impl Res for Two {}
pub part TWO: Two {
    primary { mfr: "X", mpn: "Y", footprint: Land }
}
design Three {
    inst r1: TWO
    inst r2: TWO
    inst r3: TWO
    net GND: r1.A, r2.A, r3.A
    nc: r1.B, r2.B, r3.B
}
```

Draw R1 to R3 apart, each with a `GND` label directly on pin 1 and a marker on
pin 2. Then put one extra marker on R1 pin 1:

```text
(label "GND" (at 50.8 25.4 180) …)     ; R1.1
(label "GND" (at 50.8 50.8 180) …)     ; R2.1
(label "GND" (at 50.8 76.2 180) …)     ; R3.1
(no_connect (at 50.8 25.4) …)          ; the extra marker, on R1.1 only
```

| | Warning | JSON `schematic.no_connects` |
|---|---|---|
| Expected | `connected in the schematic but also marked no-connect there: R1.1` | 4 |
| Actual | `…: R1.1, R2.1, R3.1` | 6 |

KiCad's export tags none of the three `GND` pins `no_connect`. The cause is in
`Sheet::finish` in `src/schematic/kicad_sch.rs`: it looks up markers by
connectivity group after names have been merged, and extends `no_connects` with
the whole group. The existing test covers only a marker on an unnamed single
pin.

## Reports that could be clearer

None of these is wrong.

1. **Large nets are listed in full.** One GND pin moved prints over 100 pins on
   one line, once per split and once per short. Capping the unaffected fragment
   in the text report would help; JSON can keep everything.
2. **A cut on a two-pin net names both ends equally.** The pin that still has
   its label is also called `unconnected`, because a pin alone on a net is not
   a connection. A loose label gives a helpful warning with its position.
3. **A nudged symbol gives no positional hint.** Moving U4 by 1.27 mm gave eight
   splits and no warning, though eight wire ends had lost their pin. "Wire end
   at (x, y) touches nothing" would point at the cause.
4. **Value means the device name for parts without a principal quantity.** The
   crystal must read `Crystal_4pad`, not `48MHz`, and the flash `W25Q128JV`, not
   its MPN `W25Q128JVSIQ`. This is documented, but an existing schematic will
   usually hit it. Accepting the MPN, or naming it in the message, would help.

Limits met as documented, each with a clear message: hierarchical sheets, bus
labels and `R?` references are refused. The warning for a pin on the middle of
a wire gives the position and the fix.

Outside the command: the explorer could not find `std` and `@contrib/display`
until they were copied into the package cache, although `cohdl` found them in
the repository's `lib/`.

## Is the workflow workable?

Yes. The first schematic passed on the first run, so fixing from the report was
exercised only through the injected faults. There the messages were enough to
find each one, with the exceptions above. A debug build takes 2.5 s per run on
this board, of which 2.3 s is compiling the design. The agent's one real
difficulty was input: a build artifact that lists every pin with its name and
`nc` state would remove the need for a second tool.

Not covered: multi-unit symbols, dense wiring with junctions, or a schematic
drawn by a person on a real board. The feature's own tests cover the first two
on small drawings.
