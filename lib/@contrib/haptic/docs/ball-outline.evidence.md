# Chip makers' ball-grid package outlines — evidence record

Source of the generated ball-grid bodies named below (RFC-035 library sweep), from `tools/model_data/chip_ball.json`. Values are [min, typ, max] in mm, null where the drawing prints none, from each chip maker's own package outline in the datasheet vendored beside the land (SHA-256 recorded). A typ-only value is basic (BSC) and is written NOM in the record. The balls are the land's own pads; the generator checks their count, pitch and centring against the drawing.

## Documents

- Texas Instruments: DRV2605 data sheet SLOS825E (December 2012, revised April 2018); package outline YZF0009, drawing 4219558/A 10/2018; vendored as `lib/@contrib/haptic/docs/drv2605.pdf`, SHA-256 `1207dc57a2b216298944cfa2df28b866fa1c9affd1f0cd5c6deb448ec5c49dc3`. Read from the PDF's text layer and confirmed by CoHDL against the page rendered at 110 dpi (millimetres); TI prints each stacked toleranced pair as max over min.

## Facts used (mm, [min, typ, max]; null = not printed)

- `BGA9C50P3X3_145X145X50N` (Texas Instruments p. 62, PACKAGE OUTLINE YZF0009 (drawing 4219558/A 10/2018; top, side and bottom views)): D [1.41, None, 1.47], E [1.41, None, 1.47], A [None, None, 0.625], A1 [0.15, None, 0.35], b [0.25, None, 0.35], e 0.5, 9 of 3 x 3 positions. Views: D and E 1.41..1.47 from the drawing's own 'D: Max = 1.47 mm, Min = 1.41 mm' / 'E: ...' box (square, so either axis); 0.625 MAX from the side view; the side view's stacked ball stand-off 0.35 over 0.15 is taken as max 0.35, min 0.15 (TI prints max over min, and a 0.35 mm minimum stand-off could not sit under balls of at most 0.35 mm); 9X ball diameter 0.35 over 0.25 likewise 0.25..0.35; 0.5 TYP pitch; text layer read and confirmed by CoHDL against the page rendered at 110 dpi.
