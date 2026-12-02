# Chip makers' QFN package outlines — evidence record

Source of the generated QFN bodies named below (RFC-035 library sweep), from `tools/model_data/chip_qfn_lib.json`. Values are [min, typ, max] in mm, null where the drawing prints none, from each chip maker's own package outline in the datasheet vendored in the land's own package (SHA-256 recorded); every value was read by a transcriber and then confirmed by CoHDL against the rendered page. A typ-only value is basic (or untoleranced) and is written NOM; A3 is the terminal thickness (TI's '(0.2) TYP' side-view dimension, a reference value).

## Documents

- STMicroelectronics: DS12484 Rev 8; vendored as `lib/@contrib/nfc/docs/st25r3916.pdf`, SHA-256 `1170f4d74ff501917262ae42bf81c60c38c11d121e2ea2af6b1e845433befef1`. Read from the PDF's text layer and placed view by view on the rendered page; confirmed by CoHDL against the page.

## Facts used (mm, [min, typ, max]; null = not printed)

- `QFN32N50P500X500_1EP345X345` (STMicroelectronics p. 153, Figure 38. UFQFPN32 outline (A0B8_UFQFPN32_ME_V4, p152) + Table 135. UFQFPN32 mechanical data (p153)): A [0.5, 0.55, 0.6], A1 [0.0, 0.02, 0.05], A3 A3 - 0.152 -, D [4.9, 5.0, 5.1], E [4.9, 5.0, 5.1], D2 [3.4, 3.5, 3.6], E2 [3.4, 3.5, 3.6], b [0.18, None, 0.3], L [0.3, 0.4, 0.5], e 0.5. Views (transcribed, then confirmed by CoHDL against the rendered page): All values from Table 135 (UFQFPN32 mechanical data, p153, millimetre columns). A, A1, D, E, D2, E2, L: toleranced min/typ/max. b: min 0.180 / max 0.300 with typ printed '-' (inch column shows 0.0091 typ but mm typ is not printed, so null). A3: single untoleranced typ 0.152 (no REF marking). e: untoleranced typ 0.500. D1/E1 (3.400/3.500/3.600) in the table are the terminal-row span on Figure 38's bottom view, not the EP; D2/E2 are the exposed pad (page 152 D on top view horizontal). Part ST25R3916-AQET = 'QE = 32-pin UFQFPN (5 x 5 mm)' per section 7 ordering (p156), so the UFQFPN32 table (not VFQFPN32 Table 134) applies. Problems noted: Table 135 prints no typ for b (only min 0.180 / max 0.300). D and E exclude mold protrusion (note 2, not to exceed 0.15 mm).
