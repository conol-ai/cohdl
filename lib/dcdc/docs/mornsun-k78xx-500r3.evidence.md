# Mornsun K78xx-500R3 non-isolated DC/DC modules evidence

- Manufacturer: MORNSUN Guangzhou Science & Technology.
- Exact order codes: `K7803-500R3`, `K7805-500R3`, `K7809-500R3`,
  `K7812-500R3`, `K7815-500R3`.
- Manufacturer datasheet: "K78xx-500R3 Series", revision `2024.09.11-A/8`,
  5 pages, downloaded 2026-12-17 from the maker's own site:
  <https://www.mornsun-power.com/public/uploads/pdf/K78xx-500R3.pdf>
- Datasheet SHA-256:
  `777c3c1739c033647f8ca11527a9dbb3703a13f4c286b3ba33f5f9694f89b0a4`,
  1,998,215 bytes, vendored beside this record as `mornsun-k78xx-500r3.pdf`.
- Function: non-isolated switching regulator module, a three-terminal
  drop-in replacement for an LM78xx linear regulator (page 1, "Features":
  "Pin-out compatible with LM78XX linear regulators", "Support the negative
  output", "Output short-circuit protection").
- Datasheet facts:
  - page 1, "Selection Guide", the five rows carried here at the positive
    output: `K7803-500R3` 24 VDC nominal (4.75-36) to 3.3 VDC at 500 mA,
    86/80 % efficiency, 680 uF maximum capacitive load; `K7805-500R3`
    24 VDC (6.5-36) to 5.0 VDC at 500 mA, 90/84 %, 680 uF; `K7809-500R3`
    24 VDC (12-36) to 9 VDC at 500 mA, 93/90 %, 680 uF; `K7812-500R3`
    24 VDC (15-36) to 12 VDC at 500 mA, 94/91 %, 680 uF; `K7815-500R3`
    24 VDC (19-36) to 15 VDC at 500 mA, 95/93 %, 680 uF. The footnote asks
    for a 22 uF/50 V input capacitor above 30 VDC input.
  - page 1, the same table gives a negative-output row for three of the
    codes: `K7805-500R3` 12 VDC (7-31) to -5.0 VDC at -300 mA (80/81 %,
    330 uF), `K7812-500R3` 12 VDC (8-24) to -12 VDC at -150 mA (84/85 %,
    330 uF) and `K7815-500R3` 12 VDC (8-21) to -15 VDC at -150 mA (85/87 %,
    330 uF).
  - page 1, "Output Specifications": voltage accuracy +/-2 % typ, +/-4 % max
    for K7803 and +/-3 % max for the others; load regulation +/-0.6 % for the
    3.3 V and 5 V outputs and +/-0.3 % for the others; ripple and noise
    20 mVp-p typ, 75 mVp-p max at 20 MHz bandwidth.
  - page 2, "General Specifications": operating ambient -40 to +85 C,
    storage -55 to +125 C, pin soldering +260 C for 10 s at a spot 1.5 mm
    from the case, switching frequency 550-850 kHz, MTBF 2000 k hours.
  - page 2, "Mechanical Specifications": 11.60 x 7.55 x 10.16 mm, 1.8 g
    typical, black plastic UL94 V-0 case, free air convection.
  - page 3, "Fig. 2 Typical application circuit": the positive-output
    circuit wires pin 1 to +Vin, pin 2 to GND and pin 3 to +Vout; the
    negative-output circuit wires pin 1 to +Vin, pin 2 to -Vout and pin 3 to
    GND. The same part number serves both wirings, so the two are never
    alternates of each other and are not interchangeable on one land.
  - page 3, "Table 1": the input capacitor C1/C3 is 10 uF/50 V for all five
    codes; the output capacitor C2/C4 is 22 uF/10 V for K7803 and K7805,
    22 uF/16 V for K7809, and 22 uF/25 V for K7812 and K7815.
  - page 4, "Dimensions and Recommended Layout" (third angle projection):
    the "Top View (PCB Layout)" places three dia 1.00 mm holes in one row on
    a 2.54 x 2.54 mm grid; the "Pin-Out" table lists pin 1 Vin in both
    columns, pin 2 GND (positive) / -Vo (negative) and pin 3 +Vo (positive) /
    GND (negative).
  - page 4, "Bottom View": the three pins sit in one row 2.15 mm in from one
    long face of the 11.60 x 7.55 mm footprint, at 2.54 mm pitch (5.08 mm
    from pin 1 to pin 3), pin 2 on the body's lengthwise centreline.
  - page 4, "Front View": body 10.16 mm tall; the pins are 4.10 mm long
    below the seating plane; the pin section is printed 0.50 mm wide in the
    front view and 0.30 mm deep in the bottom view, with a +/-0.10 mm
    section tolerance and +/-0.25 mm general tolerance.
- Geometry cross-check: a 600 dpi render of page 4 measures the body at
  700 px wide and 455 px deep (11.60 x 7.55 mm at 60.34 px/mm), the pin
  centres 153 px apart (2.536 mm against the printed 2.54 mm pitch), each
  pin 33 px wide by 18 px deep (0.55 x 0.30 mm against the printed 0.50 x
  0.30 mm section), and the pin row 130 px from the near face (2.154 mm
  against the printed 2.15 mm).
- Hole and ring: the sheet prints the hole (dia 1.00 mm) and the 2.54 mm
  pitch and no pad diameter, so the 1.8 mm pad is this library's, the same
  0.4 mm annulus as the through-hole SIP land in this package.
- The manufacturer datasheet is redistributed beside this record as
  `mornsun-k78xx-500r3.pdf`, which `tools/datasheet_ship.py` reports as
  within the package's size limits (1.1x).
