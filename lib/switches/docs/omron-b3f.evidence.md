# Omron B3F 6 x 6 mm tactile switch evidence

- Manufacturer: Omron.
- Exact order codes: `B3F-1000`, `B3F-1002`, `B3F-1005`, `B3F-1006`.
- Manufacturer datasheet: "Tactile Switch B3F", document `A070-E1-08`,
  9 pages, downloaded 2026-12-13. Official source:
  <https://omronfs.omron.com/en_US/ecb/products/pdf/en-b3f.pdf>
- Datasheet SHA-256:
  `be9cf69e5f43fb7689448a2097c19858e5643c0e2e49cd77d018881543e27a1f`,
  711,882 bytes. It is not redistributed here: the `switches` package packs
  8,580 bytes, so adding the sheet would take it 84 times over its own size,
  past Rule B condition 4 (`tools/datasheet_ship.py lib/switches`).
- Function: through-hole, straight-actuated, momentary SPST normally-open
  tactile switch, 6 x 6 mm body.
- Datasheet facts:
  - page 1, "List of Models": the four codes are one family differing only in
    operating force and plunger colour, 0.98 N ivory (`B3F-1000`), 1.47 N
    yellow (`B3F-1002`), 2.55 N orange (`B3F-1005`) and 4.9 N red
    (`B3F-1006`); height 4.3 mm for all four, and the sheet's note gives
    5.0 mm for the `B3F-102x` column, which is why those are not carried here.
  - page 2, "Ratings/Characteristics": resistive load 1 to 50 mA at 3 to
    24 VDC, minimum applicable load 10 uA at 1 VDC, ambient -25 to +70 C at
    60 %RH max., contact form SPST-NO, and 1 x 10^6 operations for the 6 x 6 mm
    type. The sheet also states the switches are not washable (IP00).
  - page 4, "Dimensions", 6 x 6 mm models: body 6 +/-0.2 mm square, height
    4.3 +/-0.2 mm above the terminals' shoulder, moulded body 3.4 mm, lead
    length 3.5 mm, terminal thickness 0.3 mm, plunger 3.5 mm diameter, and
    "PCB Processing Dimensions (Reference Only) (Top View) (PCB thickness,
    t=1.6)": four holes of 1 +/-0.1 mm diameter on a 6.5 +/-0.1 mm by
    4.5 +/-0.1 mm pattern, four holes again for the grounded-terminal column.
  - page 4, "Terminal Arrangement/Internal Connections (Top View)": pins 4 and
    3 share one rail and pins 2 and 1 the other, with the contact between them.
    The same page's header note explains that the terminal numbers are drawn in
    a bottom view, so a top view mirrors them left to right.
- Geometry cross-check: KiCad's manufacturer-specific
  `SW_TH_Tactile_Omron_B3F-100x.kicad_mod` (Button_Switch_THT, footprint format
  20260206, generator 10.0), sha256
  `36862b8b3c700f3002c35b9ffc1cd32902f2330236a1c1974acba16a83d75d03`. It
  records the 6.5 x 4.5 mm pattern with 1.7 mm pads on 1.0 mm drills and an
  8.7 x 6.7 mm courtyard, and its own description names the same Omron URL.
- Qualification boundary: these are momentary switches. They cannot replace a
  maintained slide switch, and their 50 mA contact rating sizes them for logic
  inputs, not for switching a load.

The manufacturer datasheet is not redistributed by this repository.
