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

**46 propositions are proved conditional on the cited datasheet inputs
and design assumptions.** Four more propositions supply observation
hypotheses. None are refuted or unknown. The [trusted inputs](formal/results/report.md#trusted-inputs)
table groups the transcriptions into 27 rows including those four hypotheses.
The gate counts 76 quantity definitions and two proved startup invariants
separately.

All 22 semiconductor instances have a rating proof comparing a shared
design limit with a cited rating. No device voltage rating is checked
against a net voltage. The [netlist resistance reads](formal/results/report.md#netlist-resistance-reads)
cover the R10 grading network and monitor divider, gate resistors, shunts,
RON, feedback, termination and pulls. Separate wiring proofs check selected
part numbers and pad connections.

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
