# Chip makers' ball-grid package outlines — evidence record

Source of the generated ball-grid bodies named below (RFC-035 library sweep), from `tools/model_data/chip_ball.json`. Values are [min, typ, max] in mm, null where the drawing prints none, from each chip maker's own package outline in the datasheet vendored beside the land (SHA-256 recorded). A typ-only value is basic (BSC) and is written NOM in the record. The balls are the land's own pads; the generator checks their count, pitch and centring against the drawing.

## Documents

- SG Micro: SGM41562A/SGM41562B data sheet REV. A.1 (January 2022); package outline WLCSP-1.52x1.52-9B (TX00207.000); vendored as `lib/@contrib/charger/docs/sgm41562a-sgm41562b.pdf`, SHA-256 `e3fcb1f1662400261dfe60b6376fcc269c49ca0839f4d64a0cebb596835008fe`. Read from the PDF's text layer: a symbol-labelled MIN/MOD/MAX table (millimetres), every value carrying its own symbol.

## Facts used (mm, [min, typ, max]; null = not printed)

- `BGA9C50P3X3_152X152X60N` (SG Micro p. 32, PACKAGE OUTLINE DIMENSIONS WLCSP-1.52x1.52-9B, dimension table): D [1.5, 1.525, 1.55], E [1.5, 1.525, 1.55], A [0.562, 0.6, 0.638], A1 [0.211, 0.231, 0.251], b [0.296, 0.316, 0.336], e 0.5, 9 of 3 x 3 positions. Views: all from the outline's symbol-labelled table (MIN/MOD/MAX): A 0.562/0.600/0.638, A1 0.211/0.231/0.251, D = E 1.500/1.525/1.550 (square, so either axis), ball d 0.296/0.316/0.336, e 0.500 BSC.
