# FocDrive

Single-axis STM32G431 motor controller schematic and Lean 4 verification.
Start with the [requirements, evidence and integration limits](docs/spec.md).
The [verification report](formal/results/report.md) includes per-device and
per-requirement coverage. See [proof scope](formal/README.md) before using it.

Build the compiler on this branch with `cargo build --release` at the
repository root. The board needs shared design quantities (commit
`3a7717b0`). From this directory run

```sh
../../target/release/cohdl check .
../../target/release/cohdl build .
formal/check.sh
formal/test-wiring.sh
formal/test-limits.sh
```

The build writes the KiCad netlist, BOM, footprints and schema-2 contracts
under `out/`. The board has 122 instances and 68 nets. It has no placement,
routing or firmware.

The Lean gate checks 50 propositions (46 proved, four trusted, none
refuted or unknown), plus two startup invariants. All 22 semiconductor
instances have a proved rating check tied to a shared design limit.
The 75 instantiated quantities are definitions. Neither the definitions nor
the proof counts establish physical performance.

**Installation requirements** include external precharge, a brake chopper
and two independently cooled heatsinks. The reverse diode can dissipate
36.3 W. The series clamp calculation requires pulse testing at actual bias,
temperature and wiring inductance. See [R10 and R11](docs/spec.md).

| Connector | Use |
|---|---|
| J8, J4 | Positive DC input and return |
| J2, J3 | Protected link and return for an external brake chopper |
| J5, J6, J7 | Motor U, V, W |
| J1 | CAN FD end node, pins 1 H, 2 L, 3 and 4 ground |
| J9 | Debug, pins 1 target VDD, 2 ground, 3 SWCLK, 4 SWDIO, 5 NRST, 6 BOOT |

**Do not energize a build from this schematic without power-stage,
protection and layout review.** There is no isolation from the DC link.
