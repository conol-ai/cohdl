# Mornsun B_S-2WR3 isolated DC/DC modules evidence

- Manufacturer: MORNSUN Guangzhou Science & Technology.
- Exact order codes: `B2403S-2WR3`, `B2405S-2WR3`, `B1205S-2WR3`, `B0505S-2WR3`.
- Manufacturer datasheet: "A_S-2WR3 & B_S-2WR3 series", revision `2026.09.01-A/8`,
  6 pages, downloaded 2026-12-13 from the maker's own site:
  <https://www.mornsun-power.com/public/uploads/pdf/B_S-2WR3.pdf>
- Datasheet SHA-256:
  `7625af36757476a5e0398ceb761d7950215d660f45d0fcde4e7f940a6a2bdeba`,
  1,276,742 bytes. It is not redistributed here: the `dcdc` package packs a
  few kilobytes, so one 1.2 MB sheet would take it past Rule B condition 4
  (`tools/datasheet_ship.py lib/dcdc`).
- Function: fixed-input, unregulated, isolated single-output DC/DC converter
  module; 1.5 kVDC input-to-output isolation test voltage (page 1,
  "Features"), continuous short-circuit protection, -40 to +105 C ambient.
- Datasheet facts:
  - page 1, "Features": "2W isolated DC-DC converter", "Fixed input voltage,
    unregulated dual/single output", "No-load input current as low as 8mA",
    "I/O isolation test voltage 1.5k VDC", "Industry standard pin-out".
  - page 1, "Selection Guide", the four rows carried here: `B2403S-2WR3`
    24 VDC nominal (21.6-26.4) to 3.3 VDC at 400 mA full load / 40 mA minimum,
    70/76 % efficiency at those two loads, 2400 uF maximum capacitive load;
    `B2405S-2WR3` 24 VDC (21.6-26.4) to 5 VDC, same currents, 74/80 %, 2400 uF;
    `B1205S-2WR3` 12 VDC (10.8-13.2) to 5 VDC, 78/82 %, 2400 uF;
    `B0505S-2WR3` 5 VDC (4.5-5.5) to 5 VDC, 80/84 %, 2400 uF.
  - page 3, "Dimensions": 19.65 x 7.05 x 10.16 mm, 2.4 g typical, black
    UL94V-0 case, free-air convection cooling.
  - page 5, "Dimensions and Recommended Layout", bottom view: five leads in
    one row at 2.54 mm pitch numbered 1, 2, 4, 5, 6, lead 1 set
    2.21 +/-0.50 mm in from the left face, the row 0.90 mm in from the front
    face, and 10.16 mm dimensioned from lead 2 to lead 6.
  - page 5, "Top View (PCB Layout)": holes on a 2.54 x 2.54 mm grid marked
    dia 1.00 [0.039]; the single-output layout shows holes at 1, 2, 4 and 6.
  - page 5, "Pin-Out": single-output models are 1 = Vin, 2 = GND, 4 = 0V,
    5 = "No Pin", 6 = +Vo; dual-output models are 1 = Vin, 2 = GND, 4 = -Vo,
    5 = 0V, 6 = +Vo.
- Geometry cross-check, and where the printed figures do not close: a 600 dpi
  render of page 5 measures lead 1 to lead 6 at 12.70 mm (five pitches) with
  lead 1 2.21 mm from the left face and 4.74 mm left over to the right face,
  which sums to the printed 19.65 mm body length. Reading the printed 10.16 mm
  as the whole row would need five pitches in four, so it is the lead 2 to
  lead 6 span the drawing dimensions, and this package builds the row at
  12.70 mm. The maker publishes no recommended pad diameter, only the hole:
  the 1.8 mm pad on a 1.0 mm drill is this library's, matching the 0.4 mm
  annulus of the through-hole DIP land.
- Qualification boundary: unregulated output - the sheet asks for an input
  stable to +/-10 % or better and tolerates loose regulation, so these modules
  suit rails feeding a regulator or a tolerant load, not a rail that must hold
  a setpoint. The 400 mA figure is the full-load current at the lowest output
  voltage of the family, so a 3.3 V model delivers 1.32 W of the 2 W the name
  suggests.

The manufacturer datasheet is not redistributed by this repository.
