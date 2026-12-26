# Texas Instruments TPS6293x evidence

- Manufacturer: Texas Instruments.
- Exact order codes: `TPS62932DRLR`, `TPS62933DRLR`, `TPS62933FDRLR`,
  `TPS62933ODRLR`, `TPS62933PDRLR`.
- Manufacturer datasheet: "TPS6293x 3.8-V to 30-V, 2-A, 3-A Synchronous Buck
  Converters in a SOT583 Package", SLUSEA4D, June 2021, revised August 2022,
  51 pages, downloaded 2026-12-26 from TI's own literature server:
  <https://www.ti.com/lit/ds/symlink/tps62933.pdf>
- Datasheet SHA-256:
  `16ec2eac43c7374eb9e7edd7df7bdb24de6862f695e1582c68716ced4820e5f6`,
  4,034,940 bytes, redistributed beside this record as `ti-tps6293x.pdf`
  (`tools/datasheet_ship.py lib/dcdc` reports `ships`, 1.2x).
- Function: synchronous step-down converter with integrated MOSFETs, 3.8 to
  30 V input, 0.8 to 22 V output, 2 A (TPS62932) or 3 A (the other four),
  0.5 mm-pitch leads, in the 8-pin SOT583 (DRL) package (p1 Features).
- Datasheet facts:
  - p3, "Device Comparison Table": TPS62932 2 A, PFM, SS pin; TPS62933 3 A,
    PFM, SS; TPS62933F 3 A, FCCM, SS; TPS62933P 3 A, PFM, PG; TPS62933O 3 A,
    OOA, PG. The same page's description gives the SOT583 outline as
    1.6 x 2.1 mm with 0.5 mm pin pitch.
  - pp3-4, Table 7-1, "Pin Functions": 1 RT (analog, frequency programming:
    float for 500 kHz, tie to GND for 1.2 MHz, or an RT timing resistor),
    2 EN (analog, high or floating enables, also an adjustable VIN UVLO
    divider point), 3 VIN (power), 4 GND (ground, also the low-side FET's
    source), 5 SW (power, switch node to the inductor), 6 BST (power, 100 nF
    to SW), 7 SS on the TPS62932/62933/62933F (analog soft-start capacitor,
    6.8 nF minimum, do not float) or PG on the TPS62933P/TPS62933O (analog,
    open-drain power-good, asserted low when out of threshold, in
    overvoltage, thermal shutdown, EN shutdown or soft start), 8 FB (analog,
    feedback divider tap). The pin row keeps the datasheet's single name
    "SS/PG" for pin 7; the two devices split it.
  - p5, "Recommended Operating Conditions": VIN 3.8 to 30 V; VOUT 0.8 to
    22 V; EN, FB, PG and RT to 5.5 V maximum; SW 30 V DC (32 V transient);
    BST-SW 5.5 V maximum; output current 0 to 2 A on the TPS62932 and 0 to
    3 A on the others; junction temperature -40 to 150 C. p5, "Absolute
    Maximum Ratings": VIN and SW -0.3 to 32 V, BST-SW -0.3 to 6 V.
  - p3, Table 7-1 notes and pin descriptions are the obligations: RT may
    float (500 kHz) and EN may float (enabled), so both are optional; the
    SS pin says "Do not float", so it is required; PG is an open-drain
    output and optional on the two parts that carry it; VIN, GND, SW, BST
    and FB are required.
  - p44, "Package Option Addendum" (31-Oct-2025): the five DRLR codes above,
    4000, LARGE T&R, SOT-5X3 (DRL) 8 pins, all Active. The addendum also
    lists each code with a ".A" suffix (`TPS62932DRLR.A` and so on; the
    same 4000 large-reel pack, marking 2932 and so on, lead finish Sn
    against the base code's "Call TI | Sn"), which is not declared here.
- Family: `dcdc::TPS6293X_SS` carries the TPS62932, TPS62933 and TPS62933F;
  `dcdc::TPS6293X_PG` carries the TPS62933P and TPS62933O. Five parts, all on
  the one land `dcdc::FP_TI_DRL0008A`. None is an alternate of another: the
  output current, the light-load mode and pin 7 are what a design picks
  between.
- Land: TI's "EXAMPLE BOARD LAYOUT" on p49 (drawing 4224486/G, 11/2024):
  8X 0.67 x 0.3 mm lands on a 0.5 mm pitch (6X 0.5), the two columns
  (1.48) mm apart, with (R0.05) typical corners. The land-pattern example is
  non-solder-mask-defined (preferred), 0.05 mm maximum around the exposed
  metal, and the stencil design on p50 repeats the 0.67 x 0.3 mm opening
  (8X) on 0.5 mm. A 600 dpi render of p49 measures one land at 0.669 x
  0.300 mm, the pitch at 0.503 mm and the column centres at 1.485 mm; the
  printed numbers are used. The drawing's top view puts pin 1 at the top of
  the left column (1-4 down the left, 5-8 up the right), so in the board's
  +y-up frame pin 1 is at (-0.74, 0.75) and the numbering runs
  counter-clockwise.
- Pad and courtyard: the 0.67 x 0.30 mm land is the drawing's own. The
  courtyard 2.55 x 2.20 mm is 0.20 mm beyond the 2.15 x 1.80 mm copper ring
  in x (1.48 plus one 0.67 land) and equal to the 2.2 mm body-length
  maximum in y (p48: 2.2 / 2.0, datum length).
- No 3D body: the outline drawing fixes the envelope (p48: body 2.0 to 2.2 mm
  by 1.5 to 1.7 mm, 0.6 mm maximum height, 0.00 to 0.05 mm standoff, 8X
  0.17 to 0.27 mm leads), but TI publishes no redistributable body model
  (`docs/design/rfc-035-licences.md`) and `tools/model_data/chip_leaded.json`
  holds no SOT-583 entry, so `dcdc::FP_TI_DRL0008A` carries a no-body record
  (`../models/FP_TI_DRL0008A.no-body.md`).
- Not written: the digest for `ti-tps6293x.pdf` is not written yet.

The manufacturer datasheet is redistributed beside this record as
`ti-tps6293x.pdf`, which `tools/datasheet_ship.py` reports as within the
package's size limits (1.2x).
