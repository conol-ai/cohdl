# FocDrive

Single-axis STM32G431 motor controller with a routed KiCad 10 prototype and Lean 4 verification.
Rev B measures 124 × 82 mm and places all seven power tabs along the north edge.
Open [the working board](pcb/bldc-foc.kicad_pcb) with the adjacent project
and rule files. See [layout, DRC and fabrication constraints](docs/layout.md)
before ordering hardware. F1 requires local heavy copper. The revised
gate drivers require 750 ns commanded blanking and a shared enable/fault
interface. The TVS land changes require assembly qualification.
Start with the [requirements, evidence and integration limits](docs/spec.md).
The [verification report](formal/results/report.md) includes per-device and
per-requirement coverage. See [proof scope](formal/README.md) before using it.

Build the compiler on this branch with `cargo build --release` at the
repository root. The board needs shared design quantities (commit
`3a7717b0`). From this directory run

```sh
../../target/release/cohdl check .
../../target/release/cohdl build . --emit kicad_pcb
python3 pcb/check.py
python3 pcb/test_spacing.py
formal/check.sh
formal/test-registry.sh
formal/test-wiring.sh
formal/test-limits.sh
```

The build writes the KiCad netlist, BOM, footprints and schema-2 contracts
and a placement-only board under `out/`. All 123 circuit instances, six
mounting holes and ten test contacts are placed. There are 69 nets.
The filled six-layer PCB is tracked separately under `pcb/`. The PCB check
uses KiCad 10 CLI and its Python bindings. Firmware remains out of scope.

**131 propositions are proved conditional on the cited datasheet inputs
and design assumptions.** Four device guarantees and one regulated-mode
assumption supply the hypotheses. None are refuted or unknown. The [trusted inputs](formal/results/report.md#trusted-inputs)
table groups the transcriptions by declaration and selected part.
The gate counts 79 quantity definitions and two proved startup invariants
separately.

All 22 semiconductor instances have a rating proof. The
[regulated supply path](formal/results/report.md#regulated-supply-path)
links U4 feedback, the VDRV divider, all three drivers, U5, the MCU,
all three current amplifiers, the encoder and the CAN transceiver.
Each of the 51 fitted capacitors has a grade check. An independent
[voltage screen](formal/results/report.md#capacitor-ratings) uses the
budget for the pair of nets on its pads. The ARM checks cover PB1
leakage, three high input loads and two fault cases at the selected
resistor tolerances.
The [netlist resistance reads](formal/results/report.md#netlist-resistance-reads)
cover the R10 grading network and monitor divider, gate resistors, shunts,
RON, feedback, termination and pulls. Separate wiring proofs check selected
part numbers and pad connections.

**Installation requirements** include external precharge, a brake chopper
and one shared custom forced-air cooler. Its design target is ≤0.24 K/W from
the hottest mounting site to inlet air under the combined load. The reverse diode can dissipate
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
