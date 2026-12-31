# Digital power monitor source documents

This package provides Texas Instruments `INA226AIDGSR` and `INA228AIDGSR` on a
land of its own, `FP_TI_DGS0010A`, built from the package drawing TI prints in
both sheets.

- [Retained INA226 datasheet](ti-ina226-sbos547c.pdf): SBOS547C, June 2011,
  revised August 2026, 41 pages; pin table (Table 4-1) and the DGS top view on
  PDF page 3; the DGS0010A outline on PDF page 38 and its land pattern on
  PDF page 39.
- [Retained INA228 datasheet](ti-ina228-slys021a.pdf): SLYS021A, January 2021,
  revised May 2022, 48 pages; pin table (Table 5-1) and the DGS top view on
  PDF page 3; the DGS0010A outline on PDF page 45 and its land pattern on
  PDF page 46.

The original sources are <https://www.ti.com/lit/ds/symlink/ina226.pdf>
(1,516,957 bytes) and <https://www.ti.com/lit/ds/symlink/ina228.pdf>
(2,473,545 bytes), both retrieved 2026-12-06. The unmodified manufacturer PDFs
retain Texas Instruments copyright; the package's MIT license applies to the
authored declarations and notes.

SHA-256:

```text
d47ac326aebaaa45c5502c2a1000c8441e37808e8d3a0c961f8349827e705dcb  ti-ina226-sbos547c.pdf
6dd06c522c1ea8847ca6c7486b35fc59fc9571a7129f4f3b26e15bdd453abaf9  ti-ina228-slys021a.pdf
```

## Both parts (0.1.0)

- **Pins read.** INA226 page 3, Table 4-1: A1 1, A0 2, ALERT 3, SDA 4, SCL 5,
  VS 6, GND 7, VBUS 8, IN− 9, IN+ 10. INA228 page 3, Table 5-1 numbers the same
  names onto the same pins, so one device declaration serves both and the two
  devices here differ only in what they measure and how much of it they keep.
- **IN− and IN+ are renamed.** The tables print `IN–` with an en dash; the
  names here are `IN_N` and `IN_P`, which is the ASCII form the compiler folds
  the same way (`rs485` and the comparators take the same liberty). Their
  polarity is the shunt's: `IN_P` is the supply side and `IN_N` the load side
  for a high-side shunt, and the INA228's table spells out that the roles swap
  for a low-side shunt. Neither is a power pin; both are inputs to the sense
  amplifier and neither may float.
- **ALERT is optional and open-drain.** Both tables say so, and both datasheets
  make its polarity a configuration bit, so the name carries no `_N`: it is
  the pin's function, not its level, that is fixed. A design that does not
  read it still has to leave it unconnected rather than tie it low, because a
  low would assert the alert.
- **Address pins are required.** A0 and A1 are not optional straps with an
  internal default in the sense a `strap` role would claim: the tables name
  four legal connections and leave the rest of the address space unused, so
  each pin's level is part of the design and the parts here declare them
  `required` inputs.
- **VBUS is a separate pin.** On both parts bus voltage is measured on its own
  input, not across the shunt, so `VBUS` is `required` even when the design
  only wants current. Its ceiling is what separates the two parts: 36 V on the
  INA226 and 85 V on the INA228.
- **Not interchangeable by register map.** The land and pin numbers are
  identical, and both talk I²C, but the register maps differ (the INA228 adds
  energy and charge accumulators and a different conversion-time encoding).
  Swapping one for the other is a driver change, not a drop-in.

## Land

`FP_TI_DGS0010A` is TI's own DGS0010A, drawing `4221984/A` (05/2015), JEDEC
MO-187 variation BA: body 2.9–3.1 mm square, lead span 4.75–5.05 mm, height
1.1 mm maximum, ten leads 0.17–0.27 mm wide on a 0.50 mm pitch. The example
board layout on INA228 page 46 (and INA226 page 39) prints the copper the
footprint carries: 10X 1.45 x 0.30 mm pads, 4.40 mm between row centres.

`@contrib/analog-switch` publishes the same drawing as its own
`FP_TI_DGS0010A`. Its copper and lead span match this one value for value; its
courtyard is 7.85 mm wide where this package's is 6.35 mm, which clears the
5.85 mm copper span by 0.25 mm a side. The difference is recorded here rather
than inherited: one of the two courtyards is wider than the repo's own rule
asks for, and which one should stand is a decision for the land package, not
for a nightly sweep to make silently.

## Datasheet digests

A digest indexes one document by page (schema `pdf-digest/1`, `docs/pdf-digest.md` in the CoHDL repository). A draft has not been checked against its document by a person and is never served as a source of values. This one is a draft created on 2026-12-08, when the document first shipped without one.

| Digest | Document | Status |
|---|---|---|
| `ti-ina226-sbos547c.digest.md` | `ti-ina226-sbos547c.pdf` | draft |
| `ti-ina228-slys021a.digest.md` | `ti-ina228-slys021a.pdf` | draft |
