# STMicroelectronics UFBGA package tables evidence record

Source of the generated bodies in `../models/` (RFC-035 library sweep). Read from the hash-audited DS9826 vendored in the STM32 component package (`../README.md` records the same identity). Every millimetre cell used is restated by its inch cell.

## Facts used (mm, [min, typ, max]; null = dash)

- `BGA100C50P12X12_700X700X60N` (DS9826 Rev 6 Table 71 UFBGA100, p. 100, 101): A [None, None, 0.6], A1 [None, None, 0.11], b [0.24, 0.29, 0.34], D [6.85, 7.0, 7.15], E [6.85, 7.0, 7.15], e [None, 0.5, None]. A and A1 are stated as maxima only; the body is sized at them (maximum envelope). The table's A3 row contradicts itself (its inch cells carry a maximum its millimetre cells do not); A3 is not used.
- `BGA64C50P8X8_500X500X60N` (DS9826 Rev 6 Table 74 UFBGA64, p. 106, 107): A [0.46, 0.53, 0.6], A1 [0.05, 0.08, 0.11], b [0.17, 0.28, 0.33], D [4.85, 5.0, 5.15], E [4.85, 5.0, 5.15], e [None, 0.5, None].
