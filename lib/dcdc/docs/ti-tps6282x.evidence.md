# Texas Instruments TPS6282x evidence

- Manufacturer: Texas Instruments.
- Exact order codes: `TPS62821DLCR`, `TPS62822DLCR`, `TPS62823DLCR`.
- Manufacturer datasheet: "TPS6282x 5.5-V, 1-A, 2-A, 3-A Step-Down Converter
  Family with 1% Accuracy", SLVSDV6C, November 2017, revised November 2019,
  32 pages, downloaded 2026-12-27 from TI's own literature server:
  <https://www.ti.com/lit/ds/symlink/tps62822.pdf>
- Datasheet SHA-256:
  `47217a4e3b559423e2962d2a5c51b62e4d47de22c3bb04184c2ceff8c03b2b60`,
  3,214,997 bytes, redistributed beside this record as `ti-tps6282x.pdf`
  (`tools/datasheet_ship.py lib/dcdc` reports no Rule B candidate).
- Function: synchronous step-down converter with integrated MOSFETs, 2.4 to
  5.5 V input, 0.6 to 4 V output, 1 A (TPS62821), 2 A (TPS62822) or 3 A
  (TPS62823), 0.5 mm-pitch leads, in the 8-pin VSON-HR (DLC) package (p1
  Features, p4 Recommended Operating Conditions).
- Datasheet facts:
  - p3, "Device Comparison Table": TPS62821DLC 1 A, TPS62822DLC 2 A,
    TPS62823DLC 3 A, all three "Adjustable" output; footnote (1) points
    fixed-output versions to TI sales, so none is listed. The same page's
    pin configuration is the DLC package, 8 pin (VQFN), top view, with a
    pin-1 index dot beside pad 1.
  - p3, "Pin Functions": 1 EN (enable, high enabled, low disabled, "Do not
    leave floating"), 2 FB (output voltage feedback, resistive voltage
    divider), 3 AGND (signal ground, internally connected to PGND, "Can be
    left floating"), 4 NC (internally not connected, may be tied to VOUT,
    GND or left floating), 5 PGND (power ground), 6 SW (power, switch node
    to the internal MOSFETs), 7 VIN (power, supply voltage), 8 PG (output,
    power good: unused pins float or go to GND).
  - p4, "Absolute Maximum Ratings": VIN, FB, EN, PG and NC -0.3 to 6 V; SW
    DC -0.3 V to VIN + 0.3 V; SW (DC, in current limit) -1.0 V; SW (AC,
    less than 10 ns) -2.5 to 10 V; PG sink current 1 mA; junction
    temperature -40 to 150 C.
  - p4, "Recommended Operating Conditions": VIN 2.4 to 5.5 V; VOUT 0.6 to
    4 V; output current up to 1 A (TPS62821), 2 A (TPS62822) or 3 A
    (TPS62823); junction temperature -40 to 125 C.
  - p1 Features and p5 Electrical Characteristics: DCS-Control topology,
    4 uA typical operating quiescent current, 2.2 MHz typical switching
    frequency, 1% feedback voltage accuracy over temperature, 0.6 V
    feedback reference.
  - p8, section 8.3.3 "Power Good (PG)": the PG pin is an open-drain output
    that needs a pull-up resistor.
  - p24, "Packaging Information" (Package Option Addendum): the three DLCR
    codes above,
    3000 pieces, large T&R, VSON-HR (DLC) 8 pins, all Active. The same table
    also lists the DLCT small-reel codes (250 pieces) and a ".A" variant of
    each code (SN lead finish against "Call TI | Sn"), neither of which is
    declared; this package names TI parts by one reel orderable (see
    TPS563201DDCR, TPS54360BDDAR).
- Family: `dcdc::TPS6282X` carries all three codes as three parts on the one
  land `dcdc::FP_TI_DLC0008B`. None is an alternate of another: output
  current is what a design picks between, and the three share one eight-pin
  table and one land.
- Land: TI's "EXAMPLE BOARD LAYOUT" on p30 (drawing 4224310/A, 05/2018):
  8X 0.6 x 0.25 mm lands on a (0.5) mm pitch (6X 0.5), the two columns
  (1.3) mm apart, with (R0.05) typical corners. The land-pattern example is
  non-solder-mask-defined (preferred), 0.05 mm maximum around the exposed
  metal; the stencil design on p31 repeats the 0.6 x 0.25 mm opening (8X)
  on 0.5 mm. A 600 dpi render of p30 measures one land at 0.611 x 0.263 mm,
  the pitch at 0.500 mm and the column centres at 1.300 mm; the printed
  numbers are used. The drawing's top view puts pin 1 at the top of the
  left column (1-4 down the left, 5-8 up the right), so in the board's
  +y-up frame pin 1 is at (-0.65, 0.75) and the numbering runs
  counter-clockwise.
- Pad and courtyard: the 0.6 x 0.25 mm land is the drawing's own. The
  copper ring is 1.90 mm wide (1.3 plus one 0.6 land) by 1.75 mm tall
  (1.5 pin span plus one 0.25 land); the courtyard 2.30 x 2.15 mm is
  0.20 mm beyond it on both axes. The body envelope is 1.4 to 1.6 mm by
  1.9 to 2.1 mm (p29), inside the courtyard on both axes.
- No 3D body: the outline drawing fixes the envelope (p29: body 1.4 to
  1.6 mm by 1.9 to 2.1 mm, 1 mm maximum height, 0.00 to 0.05 mm standoff,
  8X 0.2 to 0.3 mm wide by 0.3 to 0.5 mm long leads on a 0.5 mm pitch,
  pin span 2X 1.5 mm), but TI publishes no redistributable body model
  (`docs/design/rfc-035-licences.md`) and `tools/model_data/chip_leaded.json`
  holds no VSON-HR (DLC) entry, so `dcdc::FP_TI_DLC0008B` carries a no-body
  record (`../models/FP_TI_DLC0008B.no-body.md`).
- Not written: the digest for `ti-tps6282x.pdf` is not written yet.

The manufacturer datasheet is redistributed beside this record as
`ti-tps6282x.pdf`, which `tools/datasheet_ship.py` reports as within the
package's size limits.
