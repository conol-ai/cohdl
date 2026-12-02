# Chip makers' ball-grid package outlines — evidence record

Source of the generated ball-grid bodies named below (RFC-035 library sweep), from `tools/model_data/chip_ball.json`. Values are [min, typ, max] in mm, null where the drawing prints none, from each chip maker's own package outline in the datasheet vendored beside the land (SHA-256 recorded). A typ-only value is basic (BSC) and is written NOM in the record. The balls are the land's own pads; the generator checks their count, pitch and centring against the drawing.

## Documents

- SG Micro: SGM6029 data sheet REV. A.1 (November 2022); package outline WLCSP-0.74x1.09-6B (TX00255.002); vendored as `lib/dcdc/docs/sgm6029.pdf`, SHA-256 `79d7e25abc3acfd18ab9c394e082663e07dc169151b4bfe0314c13510ced63e0`. Read from the PDF's text layer: a symbol-labelled MIN/MOD/MAX table (millimetres), every value carrying its own symbol.

## Facts used (mm, [min, typ, max]; null = not printed)

- `BGA6C35P2X3_75X110X44N` (SG Micro p. 22, PACKAGE OUTLINE DIMENSIONS WLCSP-0.74x1.09-6B, dimension table): D [0.715, 0.745, 0.775], E [1.065, 1.095, 1.125], A [0.362, 0.4, 0.438], A1 [0.131, 0.151, 0.171], b [0.187, 0.217, 0.247], e 0.35, 6 of 2 x 3 positions. Views: all from the outline's symbol-labelled table (MIN/MOD/MAX): A 0.362/0.400/0.438, A1 0.131/0.151/0.171, D 0.715/0.745/0.775 across the two ball columns (the land's x, as its name 75X110 says), E 1.065/1.095/1.125 along the three rows, ball d 0.187/0.217/0.247, e 0.350 BSC.
