# FocDrive

Single-axis STM32G431 motor controller schematic and Lean 4 verification.
Start with the [requirements, evidence and integration limits](docs/spec.md).
The [verification report](formal/results/report.md) includes per-device and
per-requirement coverage. See [proof scope](formal/README.md) before using it.

From this directory with the prototype compiler at repository revision 99e79566
or this branch, run

```sh
../../target/release/cohdl check .
../../target/release/cohdl build .
formal/check.sh
formal/test-wiring.sh
```

The build writes the KiCad netlist, BOM, footprints and schema-2 contracts
under `out/`. The board has no placement, routing or firmware.

| Connector | Use |
|---|---|
| J8, J4 | Positive DC input and return |
| J2, J3 | Protected link and return for an external brake chopper |
| J5, J6, J7 | Motor U, V, W |
| J1 | CAN FD end node, pins 1 H, 2 L, 3 and 4 ground |
| J9 | Debug, pins 1 target VDD, 2 ground, 3 SWCLK, 4 SWDIO, 5 NRST, 6 BOOT |

**Do not energize a build from this schematic without power-stage,
protection and layout review.** There is no isolation from the DC link.
