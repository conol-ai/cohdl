# Chip makers' QFN package outlines — evidence record

Source of the generated QFN bodies named below (RFC-035 library sweep), from `tools/model_data/chip_qfn_lib.json`. Values are [min, typ, max] in mm, null where the drawing prints none, from each chip maker's own package outline in the datasheet vendored in the land's own package (SHA-256 recorded); every value was read by a transcriber and then confirmed by CoHDL against the rendered page. A typ-only value is basic (or untoleranced) and is written NOM; A3 is the terminal thickness (TI's '(0.2) TYP' side-view dimension, a reference value).

## Documents

- Raspberry Pi: RP2350 Datasheet d126e9e-clean (2025-07-29), section 14.2; vendored as `lib/@raspberrypi/mcu/docs/rp2350-datasheet.pdf`, SHA-256 `2877d0f270fb6d6a57943bee58aaad536aa027bea1e5b1c4ce2541a3230d4be8`. Dimension table read from a 400 dpi crop of PDF p. 1330 (printed p. 1329) and checked against the top, bottom and side views.

## Facts used (mm, [min, typ, max]; null = not printed)

- `RP235X_QFN80_0P4_10_EP340` (Raspberry Pi p. 1330, Figure 145, QFN-80 dimension table): A [0.8, 0.85, 0.9], A1 [0.0, None, 0.05], A3 0.203 REF (reference only), D [None, 10.0, None], E [None, 10.0, None], D2 [3.35, 3.4, 3.45], E2 [3.35, 3.4, 3.45], b [0.15, 0.2, 0.25], L [0.35, 0.4, 0.45], e 0.4. RP2350B and RP2354B share this outline per section 14.3. Figure 145 gives D, E and e as basic dimensions and A3 as reference only. The rectangular envelope omits identification marks and corner detail. Figure 146 defines the separate PCB land. Identity placement.
