# Texas Instruments BQ2407x evidence

- Manufacturer: Texas Instruments.
- Exact order codes: `BQ24072RGTR`, `BQ24073RGTR`, `BQ24074RGTR`,
  `BQ24075RGTR`, `BQ24079RGTR`.
- Manufacturer datasheet: "BQ2407x Standalone 1-Cell 1.5-A Linear Battery
  Chargers with Power Path", SLUS810N, September 2008, revised October 2021,
  55 pages, downloaded 2026-12-25 from TI's own literature server:
  <https://www.ti.com/lit/ds/symlink/bq24073.pdf>
- Datasheet SHA-256:
  `4fe4e4f9855501f83b400c6932e3098439e51c50539e40dc45b44a8d509e8db1`,
  3,739,103 bytes, vendored beside this record as `ti-bq2407x.pdf`. The PDF
  metadata records a 2026-09-19 re-render; the printed revision is still
  SLUS810N (October 2021).
- Function: standalone single-cell Li-Ion linear charger with power path,
  1.5 A charge current and USB-compliant input current limit, in the 16-pin
  3 x 3 mm VQFN.
- Datasheet facts:
  - p6, Table 6-1, "Device Comparison Table": the ten table rows (five of
    them T-suffixed variants) and, for the five parts here: VOVP 6.6 V on
    BQ24072, BQ24073, BQ24075 and BQ24079 and 10.5 V on BQ24074; VBAT(REG)
    4.2 V on BQ24072/73/74/75 and 4.1 V on BQ24079; VOUT(REG) VBAT + 225 mV
    on BQ24072, 4.4 V on BQ24073 and BQ24074, 5.5 V on BQ24075 and BQ24079;
    the optional function on pin 15 is TD on BQ24072/BQ24073, ITERM on
    BQ24074 and SYSOFF on BQ24075/BQ24079. The same column shows the part
    titles as "RGT0016C" while Figures 7-1 to 7-3 (p7) still name
    "RGT0016B" for BQ24072, BQ24073, BQ24074 and BQ24079; the mechanical
    section contains the RGT0016C drawing only (p52, drawing 4222419/E,
    revised 07/2025), so this package's land follows RGT0016C.
  - pp8-9, Table 7-1, "Pin Functions": 1 TS, 2-3 BAT, 4 CE, 5 EN2, 6 EN1,
    7 PGOOD, 8 VSS, 9 CHG, 10-11 OUT, 12 ILIM, 13 IN, 14 TMR, 15 TD or
    ITERM or SYSOFF, 16 ISET, plus the exposed thermal pad (row "Thermal
    Pad", no pin number; numbered 17 here after the last numbered pin).
    Every pin the table warns not to leave unconnected is declared
    `required`; CHG and PGOOD are open-drain status outputs and TMR may be
    left open for the default timers (p9), so those three are `optional`.
  - p9, Table 7-2, "EN1/EN2 Settings": 00 is 100 mA (USB100), 01 is 500 mA
    (USB500), 10 sets the limit with the resistor from ILIM to VSS, 11 is
    standby (USB suspend).
  - p10, 8.1 "Absolute Maximum Ratings": IN -0.3 to 28 V, BAT -0.3 to 5 V,
    the other signal pins -0.3 to 7 V, IN 1.6 A, OUT and BAT discharge 5 A
    continuous, BAT charging 1.5 A, CHG and PGOOD sink current 15 mA.
  - p10, 8.3 "Recommended Operating Conditions": IN voltage range 4.35 to
    26 V, IN operating voltage range 4.35 to 6.4 V (BQ24072, BQ24073,
    BQ24075, BQ24079) and 4.35 to 10.2 V (BQ24074); IIN 1.5 A; IOUT and IBAT
    discharge 4.5 A; ICHG 1.5 A; RILIM 1100 to 8000 ohm; RISET 590 to 8900
    ohm; RITERM 0 to 15 kohm; RTMR 18 to 72 kohm; TJ -40 to 125 C.
  - p11, 8.4 "Thermal Information": RthetaJA 44.5 C/W, RthetaJC(bot)
    3.8 C/W for the RGT 16-pin package.
  - p27, 9.3.5.5 "Battery Disconnect (SYSOFF Input, BQ24075, BQ24079)":
    SYSOFF high turns FET Q2 off; /CHG stays low while SYSOFF is high;
    SYSOFF is pulled to VBAT through about 5 Mohm (p8).
  - pp44-45, "PACKAGING INFORMATION": BQ24072RGTR, BQ24073RGTR,
    BQ24074RGTR, BQ24075RGTR and BQ24079RGTR are Active, Production, VQFN
    (RGT) 16 pins, 3000 per large reel; the RGTT small-reel codes and the
    RGTRG4 codes are listed beside them. Only the RGTR order codes are
    declared here, the large-reel one for each device. A 16-pin VQFN
    RGT0016C is 3.00 mm x 3.00 mm nominal (title page, Device Information).
  - p52, "PACKAGE OUTLINE" RGT0016C (drawing 4222419/E 07/2025): body 2.9
    to 3.1 mm square, 0.8 to 1.0 mm high, 16 leads on a 0.5 mm pitch, lead
    width 0.18 to 0.30 mm, lead length 0.3 to 0.5 mm, exposed pad 1.68 +/-
    0.07 mm square, thermal pad soldering note 3.
  - p53, "EXAMPLE BOARD LAYOUT" RGT0016C: 16X 0.6 x 0.24 mm lands on 12X
    0.5 mm pitch with their centres on a (2.8) mm square, over a (1.68) mm
    square exposed pad, pad corners R0.05, vias diameter 0.2 mm; the
    solder-mask detail gives 0.07 mm maximum all around for the
    non-solder-mask-defined pad and marks it preferred.
  - p54, "EXAMPLE STENCIL DESIGN" RGT0016C: exposed pad 17 is a (1.55) mm
    square opening, printed solder coverage 85% by area, for a 0.125 mm
    stencil.
- Geometry cross-check: a 600 dpi render of p53 measures the exposed pad
  outline at 1.689 mm across and 1.691 mm high, the pad-centre square at
  2.800 mm, the pad pitch at 0.499 mm and one land at 0.61 x 0.25 mm (the
  page's 20X scale applied). Those match the page's call-outs (1.68, 2.8,
  0.5, 0.6 x 0.24). The drawing number and revision are the same as the one
  `dcdc::FP_TI_RGT0016C` was drawn from, so the land here takes the same
  geometry; it is repeated in this package because `dcdc`'s own sources name
  a further package's footprints, which a dependent package's declaration
  check cannot resolve.
- Note on the family: the five codes share one pin table except pin 15,
  which is a different signal on each of three groups, so the package
  declares three devices (`BQ2407X_TD`, `BQ2407X_ITERM`, `BQ2407X_SYSOFF`)
  and five parts. None is an alternate of another; the differing VOUT(REG)
  and VOVP rows are what a design picks between.
- Note on the order codes: `tools/datasheet_links.py`'s packaging suffix
  list may shorten an MPN only where it names the manufacturer, and none is
  needed here because the RGTR code is the whole orderable part number.

The manufacturer datasheet is redistributed beside this record as
`ti-bq2407x.pdf`, which `tools/datasheet_ship.py` reports as within the
package's size limits (3.4x).
