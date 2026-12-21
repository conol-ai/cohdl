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

## What was added (11 clauses, 3 files)

| File | Declaration | Clauses |
|---|---|---|
| `src/revb_bindings.cohdl` | `device BQ24073RGTR` | `quantity I_CHG`, `requires iset_range`, `ensures charge_current`, `ensures ts_bias` (both carry `#[source]`, citing TI SLUS810N) |
| `src/power.cohdl` | `subdesign Power` | `requires usb_supply`, `ensures iset_from_r_iset`, `ensures charger_iset_range`, `ensures charge_rate` |
| `src/main.cohdl` | `design OpenMicroDialRevB` | `requires usb_vbus`, `theorem charge_current_0_5C` (cites `power.charge_rate`), `theorem io_3v3_abs_max` |

The constants are the ones `formal/lean/CohdlVerify/Contracts/BQ24073.lean`
already transcribed from TI SLUS810N. No new numbers were introduced.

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
form and keeps its 11 clauses. Checking and building it needs the registry
dependencies, so those steps are manual.
