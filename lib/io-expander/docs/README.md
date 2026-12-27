# I/O expander source manifest

[ti-tca6416a.evidence.md](ti-tca6416a.evidence.md) | Texas Instruments TCA6416APWR | SCPS194F (2023-01), addendum 2026-07-29 | <https://www.ti.com/lit/ds/symlink/tca6416a.pdf> | SHA-256 a7deab846f35a9f1377c260b3e517fbac90683416bab1aa28028b45e53fc292b

[ti-tca9535.evidence.md](ti-tca9535.evidence.md) | Texas Instruments TCA9535PWR | SCPS201F (2026-09), addendum 2026-10-23 | <https://www.ti.com/lit/ds/symlink/tca9535.pdf> | SHA-256 f98f7289df3edb710c102e28510861539006fe75f3cf3d417b2b1edf809f5009

[ti-tca9539.evidence.md](ti-tca9539.evidence.md) | Texas Instruments TCA9539PWR | SCPS202C (2016-05), addendum 2025-11-10 | <https://www.ti.com/lit/ds/symlink/tca9539.pdf> | SHA-256 fec29f61c247a467417a4c35ff616ee16379ac4ce95a6c1c8a6d6fe97ef010b9

These records use offline copies and their supplied URL metadata dated
2026-12-24. No independent retrieval or current availability check.
TI restricts reproduction on each final page (LIBRARY.md section 2,
condition 1). Redistribution rights are unestablished. No PDF or CAD
is included. Only the exact PWR rows are modeled, with no aliases.

## Shared PW0024A review

Each record identifies its own 4220208/A drawing set. In millimetres,
map the centred top view (right, down) to (down, -right) on
`soic::TSSOP24P65_TI_PW0024A`. Pins 1 through 12 run from x = -3.575
to +3.575 at y = +2.9, then 13 through 24 run back at y = -2.9.
The TI example uses 1.50 by 0.45 lands at pitch 0.65, row spacing 5.80,
no exposed pad or hole. The library uses rectangular corners in place
of typical R0.05, copper-sized paste, a pin-one dot and an 8.4 by 7.8
courtyard (0.20 adjacent copper gap, at least 0.25 courtyard excess).
Review mask expansion (TI prefers NSMD) and stencil release against
the process. TI illustrates a 0.125 thick stencil.

The existing generated STEP uses a 7.80 by 4.40 moulding within
7.70–7.90 by 4.30–4.50. A = 1.20 at the stated maximum, A1 = 0.10
within 0.05–0.15. Solid thickness 1.10 follows by subtraction.
There is no independent A2 tolerance in these drawings. Allow the full
height and span (6.20–6.60 versus model 6.40) plus manufacturing and
assembly tolerances. The generated ledger counts individual heights
as unknown.

Each simplified metal bar spans 2.20–3.20 from centre, 0.245 wide
(0.19–0.30), 0.15 thick (reference), seated at z = 0 within its pad
(2.15–3.65 radial). This 1.00 projection includes the bend region.
Detail A's 0.50–0.75 foot dimension at the gauge plane and 0–8 degree
lead angle cannot be measured on these flat bars. Use the drawing for
joint design. The STEP is a clearance envelope with simplified leads,
unsuitable for contact-area, solder-fillet or under-lead clearance checks.

## Connection policy

Account explicitly for all pins. Check pull-ups, defined port bias,
address straps, rise time, sink current and thermal budgets manually.
An explicit nc can bypass a required connection. Open-drain INT is an
output, so D004 can reject a shared interrupt. Bidirectional GPIO
does not detect push-pull contention. D001 applies one ceiling to
annotated nets and cannot enforce rail sequencing, thresholds, minimum
voltage, temperature or order qualification.
