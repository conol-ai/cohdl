# Contract clauses in CoHDL source: the rev-b wedge

`rev-b/` is a copy of the OpenWalkieTalkie Rev B main-board source with
contract clauses added. It exercises the compiler prototype of the RFC-036
draft ("Contracts in CoHDL source"). The draft is not an RFC and the syntax
is provisional.

## Provenance

The copy comes from `openwalkietalkie` commit `f207a2f`, directory
`hardware/rev-b/source/main`. It includes `src/`, `mechanical/`,
`cohdl.toml`, `cohdl.lock`, `design.lock` and `assembly.json`. `docs/` was
left out because nothing in the source references it. The original
repository was only read.

Before the clauses were added, the copy built byte-identically with the
pre-prototype compiler (`29f25470`) and with the prototype. That covered
`.net`, BOM, CPL, layout.json, Quilter CSVs, `.kicad_pcb`, IPC-2581, `.enet`,
footprints and `design.lock`, built with
`--emit kicad_pcb --emit ipc2581 --emit easyeda`.

## What was added (round 2: 11 clauses, 3 files; round 3: see below)

| File | Declaration | Clauses |
|---|---|---|
| `src/revb_bindings.cohdl` | `device BQ24073RGTR` | `quantity I_CHG`, `requires iset_range`, `ensures charge_current`, `ensures ts_bias` (both carry `#[source]`, citing TI SLUS810N) |
| `src/power.cohdl` | `subdesign Power` | `requires usb_supply`, `ensures iset_from_r_iset`, `ensures charger_iset_range`, `ensures charge_rate` |
| `src/main.cohdl` | `design OpenMicroDialRevB` | `requires usb_vbus`, `theorem charge_current_0_5C` (cites `power.charge_rate`), `theorem io_3v3_abs_max` |

The constants are the ones `formal/lean/CohdlVerify/Contracts/BQ24073.lean`
already transcribed from TI SLUS810N. No new numbers were introduced.

Round 3 (quantifiers, parameterised quantities, `sequence`):

* **Rewritten.** `quantity I_CHG(k: Voltage): Current = k / resistance_between(ISET, VSS)` (K_ISET in
  A·Ω = V). `R_ISET_MIN` and `R_ISET_MAX` apply
  `resistor_tolerance_between(ISET, VSS)` to the nominal value. Both
  ends must satisfy the datasheet resistance range. The charging-mode
  assumption uses `I_CHG_MAX(k) = k / R_ISET_MIN` and states
  `ensures charge_current: exists k in 797V .. 975V: -BAT.current in 0A .. I_CHG_MAX(k)`.
  Positive current enters U6. Both BAT and TS source current in this scenario.
  Applying the programmed ceiling in USB500 mode is an explicit assumption.
  The nominal check remains
  `ensures charge_rate: charger.I_CHG(890V) <= 250mA`.
* **Added to Power.**
  * `ensures charge_rate_robust: forall k in 797V .. 975V: charger.I_CHG(k) <= 250mA`
    (T1r).
  * `ensures charge_current_bound: -charger.BAT.current <= 275mA`.
    Lean checks that a 300 mA output violates both this bound and the
    device assumption.
* **Added to the design.** `theorem charge_rate_robust` and
  `theorem charge_current_limit`, citing those two clauses.
* **`sequence power_up` in `main.cohdl`.** The PowerSeq model:
  * 2 inputs, `SYSTEM_SUPPLY`, the IO / panel rails, controller `mcu` driving
    `PANEL_ENABLE` / `PANEL_VCI_ENABLE` / `TOUCH_RESET`;
  * two firmware `assume`s;
  * 8 invariants covering T7 and T7s.

The stabilization fixture also adds a cited feedback guarantee to the local
`DISPLAY_RAIL_RT6150B_ADJ` part in `src/display_parts.cohdl`. It uses the
existing registry device unchanged. Both U7 and U8 select this part.
`Power` adds `io_divider`, `io_parts` and `io_upper`. The design adds `regulated` and
uses the U7 guarantee to prove its 3.6 V upper limit under this assumption.
The divider reads the resistances and tolerances of R42 and R43 and
checks both physical paths to the feedback pin. The third path binds
R37 to the charger's ISET and VSS pins.
There are 26 source clauses, 27 instances and one sequence. The
[report](../results/report.md) lists 16 proofs, 5 counterexamples and
6 trusted inputs. Two claims specialize the 250 mA limit at 975 A·Ω
with the nominal 3.6 kΩ. `charge_corner` and `charge_hw006` use the
fitted minimum of 3564 Ω. The maximum programmed current of 273.57 mA
exceeds both 250 mA and 225 mA. The [substitution test](../test-charge.sh)
checks three 1% alternatives and a 3.6 kΩ 5% alternative. The last
one admits a generated 65/228 A observation and an independent 280 mA
point. Both violate the 275 mA bound. The fifth baseline counterexample
concerns the display. At nominal feedback the divider admits 5941/1782 V,
above its recommended 3.3 V limit.

## Run it

```sh
cargo build
compiler="$PWD/target/debug/cohdl"
work=$(mktemp -d)
cp -R formal/poc/rev-b "$work/project"
"$compiler" install "$work/project"   # once, if the packages are absent
"$compiler" check "$work/project"
"$compiler" fmt "$work/project" --check
"$compiler" build "$work/project"
```

Adding the clauses changes no netlist, BOM, designator, layout or board
bytes. The build differs from the clause-free build in only two places: the
new `-contracts.json`, and its line in `out/.cohdl-manifest`, the ownership
list that records every file a build wrote.

`cargo test --test contracts` checks that this copy stays in `fmt`-canonical
form and keeps its 26 clauses. It also runs `cohdl check` and `cohdl build --json` on a
temporary copy, asserting the contracts path, every clause and the 8 invariants. That
test needs the registry dependencies cached in `~/.cohdl/registry` (about 40 MB of
content-hashed packages, which cannot be vendored or trimmed without breaking
`cohdl.lock`). Without the cache it prints `SKIP` and passes.
