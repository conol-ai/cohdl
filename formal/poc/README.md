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

* **Rewritten.** `quantity I_CHG(k: Voltage): Current = k / ISET.resistance` (K_ISET in
  A·Ω = V); `ensures charge_current: exists k in 797V .. 975V: BAT.current <= I_CHG(k)`;
  `ensures charge_rate: charger.I_CHG(890V) <= 250mA`.
* **Added to Power.**
  * `ensures charge_rate_robust: forall k in 797V .. 975V: charger.I_CHG(k) <= 250mA`
    (T1r).
  * `ensures charge_current_bound: charger.BAT.current <= 275mA`.
* **Added to the design.** `theorem charge_rate_robust` and
  `theorem charge_current_limit`, citing those two clauses.
* **`sequence power_up` in `main.cohdl`.** The PowerSeq model:
  * 2 inputs, `SYSTEM_SUPPLY`, the IO / panel rails, controller `mcu` driving
    `PANEL_ENABLE` / `PANEL_VCI_ENABLE` / `TOUCH_RESET`;
  * two firmware `assume`s;
  * 8 invariants covering T7 and T7s.

15 clauses + 1 sequence in total. Verdicts are in `formal/results/report.md`.

## Run it

```sh
cargo build                       # the prototype compiler, from the repo root
cp -r formal/poc/rev-b /tmp/revb && cd /tmp/revb   # build writes out/ and design.lock
cohdl install .                   # once: fetches the registry deps into ~/.cohdl
cohdl check .                     # resolves + type-checks every clause; proves nothing
cohdl fmt --check .               # clauses are in canonical order
cohdl build .                     # also writes out/openmicrodial-rev-b-contracts.json
```

Adding the clauses changes no netlist, BOM, designator, layout or board
bytes. The build differs from the clause-free build in only two places: the
new `-contracts.json`, and its line in `out/.cohdl-manifest`, the ownership
list that records every file a build wrote.

`cargo test --test contracts` checks that this copy stays in `fmt`-canonical
form and keeps its 15 clauses. It also runs `cohdl check` and `cohdl build --json` on a
temporary copy, asserting the contracts path, every clause and the 8 invariants. That
test needs the registry dependencies cached in `~/.cohdl/registry` (about 40 MB of
content-hashed packages, which cannot be vendored or trimmed without breaking
`cohdl.lock`). Without the cache it prints `SKIP` and passes.
