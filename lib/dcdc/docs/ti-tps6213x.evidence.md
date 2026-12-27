# Texas Instruments TPS6213x evidence

- Manufacturer: Texas Instruments.
- Exact order codes: `TPS62130`, `TPS62130A`, `TPS62131`, `TPS62132`, `TPS62133`.
- Manufacturer datasheet: "TPS6213x 3-V to 17-V, 3-A Step-Down Converter In
  3-mm x 3-mm QFN Package", SLVSAG7F, November 2011, revised November 2021,
  43 pages, downloaded 2026-12-15 from TI's own literature server:
  <https://www.ti.com/lit/ds/symlink/tps62130.pdf>
- Datasheet SHA-256:
  `f9b1af285622c0cf1a5991f9641a6e64c5e6d899e52cc0b1632808742019579f`,
  2,536,822 bytes, vendored beside this record as `ti-tps62130.pdf`.
- Function: synchronous step-down converter, 3A output, integrated switches,
  in the 16-pin 3 x 3 mm QFN TI calls RGT0016C.
- Datasheet facts:
  - p3, Table 5, "Device Comparison Table": `TPS62130` adjustable with power
    good high impedance when EN is low; `TPS62130A` adjustable with power good
    low in the same state; `TPS62131` 1.8 V, `TPS62132` 3.3 V and `TPS62133`
    5.0 V, all with high-impedance power good.
  - p3, Table 6-1, "Pin Functions": 1-3 SW, 4 PG, 5 FB, 6 AGND, 7 FSW, 8 DEF,
    9 SS/TR, 10 AVIN, 11-12 PVIN, 13 EN, 14 VOS, 15-16 PGND, 17 the exposed
    pad. FB reads a divider on the adjustable codes; on the fixed ones the
    sheet recommends strapping FB to AGND for thermal performance, and VOS
    is the output sense in every code.
  - p4, "Recommended Operating Conditions": supply 3 V to 17 V at AVIN and
    PVIN, junction temperature -40 to 125 C. Absolute maximum on AVIN and
    PVIN is 20 V (p4).
  - p4, "Thermal Information", RGT 16 pins: R(theta)JA 45 C/W,
    R(theta)JC(top) 53 C/W.
  - p4, undervoltage lockout falls between 2.6 V and 2.8 V with 200 mV of
    hysteresis.
  - p40, "Package Outline" RGT0016C, drawing 4222419/E, 07/2025: VQFN, 1 mm
    maximum height, body 3.10 x 2.90 mm and the reverse, lead width 0.30 to
    0.18 mm, 0.5 mm pitch, 0.05 mm seating.
  - p41, "Example Board Layout", the same drawing number: 16X 0.6 x 0.24 mm
    lands on a 0.5 mm pitch with their centres on a (2.8) mm square, over a
    (1.68) mm square exposed pad, and a 0.07 mm maximum solder-mask margin
    around each land with the non-mask-defined version marked preferred.
- Geometry cross-check: a 600 dpi render of p41 measures the exposed pad at
  1.689 mm across and the pad-centre square at 2.798 mm, against the callouts'
  1.68 and 2.8 - the same page, the same scale, so the land in this package
  takes TI's numbers rather than rounding them to the generic QFN land's
  2.875 mm square and 1.7 mm pad.
- Note on the family: the five codes share one pin table and one body, so the
  package declares one device and five parts. None is an alternate of another;
  the fixed voltages are the ones a design picks for its rail.

The manufacturer datasheet is redistributed beside this record as
`ti-tps62130.pdf`, which `tools/datasheet_ship.py` reports as within the
package's size limits (1.2x).
