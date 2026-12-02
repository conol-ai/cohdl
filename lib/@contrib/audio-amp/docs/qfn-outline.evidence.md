# Chip makers' QFN package outlines — evidence record

Source of the generated QFN bodies named below (RFC-035 library sweep), from `tools/model_data/chip_qfn_lib.json`. Values are [min, typ, max] in mm, null where the drawing prints none, from each chip maker's own package outline in the datasheet vendored in the land's own package (SHA-256 recorded); every value was read by a transcriber and then confirmed by CoHDL against the rendered page. A typ-only value is basic (or untoleranced) and is written NOM; A3 is the terminal thickness (TI's '(0.2) TYP' side-view dimension, a reference value).

## Documents

- Analog Devices: 19-6779; Rev 16; 2/26; vendored as `lib/@contrib/audio-amp/docs/max98357a.pdf`, SHA-256 `dea228ad619901d34c2f5f106243bdb9b9e95e38989d4d66fd6c6c489bfa6f1c`. The outline is an image with no text layer: transcribed from the rendered page, then confirmed by CoHDL against the page.

## Facts used (mm, [min, typ, max]; null = not printed)

- `QFN16N50P300X300_1EP123X123` (Analog Devices p. 37, PACKAGE OUTLINE, 8, 12, 16L THIN QFN, 3x3x0.75mm, document control no. 21-0136 rev O (sheet 1/2 drawing on PDF p36, sheet 2/2 dimension tables on p37); package code T1633+4 (p35 table)): A [0.7, 0.75, 0.8], A1 [0, 0.02, 0.05], A3 A2 0.20 REF (printed under symbol A2, the leadframe-thickness position in the side view; no A3 symbol printed), D [2.9, 3.0, 3.1], E [2.9, 3.0, 3.1], D2 [0.95, 1.1, 1.25], E2 [0.95, 1.1, 1.25], b [0.2, 0.25, 0.3], L [0.3, 0.4, 0.5], e 0.5. Views (transcribed, then confirmed by CoHDL against the rendered page): All values from the image-only tables on p37 (text layer empty). A, A1, b, D, E, L: '16L 3x3' column of the common-dimension table, toleranced MIN/NOM/MAX. e: '0.50 BSC.' basic. A2: '0.20 REF'. N=16, ND=NE=4. D2/E2: 'EXPOSED PAD VARIATIONS' row T1633-4, toleranced MIN/NOM/MAX (pin ID 0.35 x 45 deg, JEDEC WEED-2). T1633-4 is NOT in the second custom-L table (T1233-4, T1633-5, T1633-5C), so L comes from the main table. Views on p36 (top/bottom/side,  Problems noted: Dimensions exist only as images (no text layer). No symbol 'A3' printed; the 0.20 REF leadframe thickness is printed as 'A2' and is reported in the A3 slot.
