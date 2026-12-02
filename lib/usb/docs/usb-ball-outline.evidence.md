# Chip makers' ball-grid package outlines — evidence record

Source of the generated ball-grid bodies named below (RFC-035 library sweep), from `tools/model_data/chip_ball.json`. Values are [min, typ, max] in mm, null where the drawing prints none, from each chip maker's own package outline in the datasheet vendored beside the land (SHA-256 recorded). A typ-only value is basic (BSC) and is written NOM in the record. The balls are the land's own pads; the generator checks their count, pitch and centring against the drawing.

## Documents

- Infineon: EZ-PD CCG6DF/CCG6SF datasheet 002-27161 Rev. *K (2023-08-30); package outline 002-10631 Rev. *B; vendored as `lib/usb/docs/infineon-ez-pd-ccg6df-ccg6sf-datasheet.pdf`, SHA-256 `9c3e7291e38d663c356b5107705f39254d95574720006f59fbf9f2b5a2c0d9ff`. Read from the PDF's text layer (the outline's dimension table; millimetres).
- Texas Instruments: TUSB422 data sheet SLLSEW6C (November 2016, revised June 2018); package outline YFP0009-C01, drawing 4223654/A 04/2017; vendored as `lib/usb/docs/ti-tusb422.pdf`, SHA-256 `36c16474811dad1036722e164b7b4647aba669acc966fb342693ac41abc9c677`. Read from the PDF's text layer and placed view by view on the page rendered at 130 dpi (millimetres).

## Facts used (mm, [min, typ, max]; null = not printed)

- `BGA96C50P11X11_600X600X100N` (Infineon p. 64, Figure 30, 96-ball VFBGA (6.0 x 6.0 x 1.0 mm) package outline (PG-VFBGA-96-800)): D [None, 6.0, None], E [None, 6.0, None], A [None, None, 1.0], A1 [0.16, None, None], b [0.25, 0.3, 0.35], e 0.5, 96 of 11 x 11 positions. Views: all from the outline's dimension table: A max 1.00, A1 min 0.16 (the only bound printed, so the balls stand 0.16 mm), D = E 6.00 BSC, MD = ME 11, N 96, b 0.25/0.30/0.35, eD = eE 0.50 BSC, SD = SE 0.
- `DSBGA9_YFP0009_C01` (Texas Instruments p. 68, PACKAGE OUTLINE YFP0009-C01 (top, side and bottom views)): D [1.35, None, 1.41], E [1.305, None, 1.365], A [None, None, 0.5], A1 [0.13, None, 0.19], b [0.21, None, 0.25], e 0.4, 9 of 3 x 3 positions. Views: D 1.35..1.41 along the ball columns 1-3 (x) and E 1.305..1.365 along rows A-C (y) from the top view, matching the data sheet's 1.380 x 1.335 mm nominal body; 0.5 MAX and the 0.13..0.19 ball stand-off from the side view; 9X ball 0.21..0.25 and the 0.4 pitch from the bottom view.
