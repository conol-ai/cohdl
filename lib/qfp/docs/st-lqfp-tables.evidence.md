# STMicroelectronics LQFP package tables evidence record

Source of the generated LQFP bodies in `../models/` (RFC-035 library sweep). Each table is read with a strict parser (`tools/st_package_table.py`): every row must be the symbol, three millimetre cells and three inch cells, with each inch value restating its millimetre value; a row that contradicts itself is not used. The PDFs other than DS9826 are not redistributed; download them from the official source and verify the recorded SHA-256.

## Documents

- DS10668 Rev 6 (March 2018): <https://www.st.com/resource/en/datasheet/stm32l031k6.pdf>, served SHA-256 `9726c48418e03f62aa3f094138a49d51338fc32fce2c4daa31a031d322853b60`.
- DS10916 Rev 5 (July 2025): <https://www.st.com/resource/en/datasheet/stm32f746be.pdf>, served SHA-256 `23a9ec5dfd13ea2ec9d776f75a03e32d25a7bf49ef2d5438a36157e6d97c23fa`.
- DS12983 Rev 5 (March 2023): <https://www.st.com/resource/en/datasheet/stm32g484qe.pdf>, served SHA-256 `a9547f4c5c0310738c7985616547cef5131ff00b46d13d7d1528cba5e408d884`.
- DS13122 Rev 4 (April 2024): <https://www.st.com/resource/en/datasheet/stm32g491me.pdf>, served SHA-256 `978130a7363b37d3149770dc21631ef1f17e2208b2153d67377e7ef35f669056`.
- DS13737 Rev 10 (July 2024): <https://www.st.com/resource/en/datasheet/stm32u575zg.pdf>, served SHA-256 `f3de0b5e62ad45ed46bdaf8dbebec358edae1fd3305c558c5835589085454345`.
- DS9826 Rev 6 (September 2019): <https://www.st.com/resource/en/datasheet/stm32f072cb.pdf>, served SHA-256 `b01391f094699aeb6a4d952b587c06d13a81a0d300161342efa0534f6695ef08`; audited SHA-256 `660bc16b5cf99b649da4ebcd2d1bb8d232edd3fb1dc275977b3c6389a85d2453`, vendored as `lib/@st/stm32/docs/stm32f072cb-datasheet.pdf`. The vendored audited copy and the copy ST serves today differ in bytes but print the same revision; their LQFP48, LQFP64 and LQFP100 tables were extracted from both and are identical. The audited (vendored) copy is used.

## Facts used (mm, [min, typ, max])

- `KICAD_LQFP_100_14X14MM_P0_5MM` (DS9826 Rev 6, p. 103, 104): A [None, None, 1.6], A1 [0.05, None, 0.15], lead span [15.8, 16.0, 16.2], body [13.8, 14.0, 14.2], b [0.17, 0.22, 0.27], c [0.09, None, 0.2], L [0.45, 0.6, 0.75], e [None, 0.5, None].
- `KICAD_LQFP_128_14X14MM_P0_4MM` (DS12983 Rev 5, p. 220): A [None, None, 1.6], A1 [0.05, None, 0.15], lead span [None, 16.0, None], body [None, 14.0, None], b [0.13, 0.18, 0.23], c [0.09, None, 0.2], L [0.45, 0.6, 0.75], e [None, 0.4, None].
- `KICAD_LQFP_144_20X20MM_P0_5MM` (DS13737 Rev 10, p. 329): A [None, None, 1.6], A1 [0.05, None, 0.15], lead span [None, 22.0, None], body [None, 20.0, None], b [0.17, 0.22, 0.27], c [0.09, None, 0.2], L [0.45, 0.6, 0.75], e [None, 0.5, None].
- `KICAD_LQFP_176_24X24MM_P0_5MM` (DS10916 Rev 5, p. 214, 215): **not used** — no c values are printed in the LQFP176 table (label only); A2 also prints 1.350-1.450 mm against 0.0531-0.0060 in.
- `KICAD_LQFP_208_28X28MM_P0_5MM` (DS10916 Rev 5, p. 217, 218): A [None, None, 1.6], A1 [0.05, None, 0.15], lead span [29.8, 30.0, 30.2], body [27.8, 28.0, 28.2], b [0.17, 0.22, 0.27], c [0.09, None, 0.2], L [0.45, 0.6, 0.75], e [None, 0.5, None].
- `KICAD_LQFP_32_7X7MM_P0_8MM` (DS10668 Rev 6, p. 105): A [None, None, 1.6], A1 [0.05, None, 0.15], lead span [8.8, 9.0, 9.2], body [6.8, 7.0, 7.2], b [0.3, 0.37, 0.45], c [0.09, None, 0.2], L [0.45, 0.6, 0.75], e [None, 0.8, None].
- `KICAD_LQFP_48_7X7MM_P0_5MM` (DS9826 Rev 6, p. 116): A [None, None, 1.6], A1 [0.05, None, 0.15], lead span [8.8, 9.0, 9.2], body [6.8, 7.0, 7.2], b [0.17, 0.22, 0.27], c [0.09, None, 0.2], L [0.45, 0.6, 0.75], e [None, 0.5, None].
- `KICAD_LQFP_64_10X10MM_P0_5MM` (DS9826 Rev 6, p. 109, 110): A [None, None, 1.6], A1 [0.05, None, 0.15], lead span [None, 12.0, None], body [None, 10.0, None], b [0.17, 0.22, 0.27], c [0.09, None, 0.2], L [0.45, 0.6, 0.75], e [None, 0.5, None].
- `KICAD_LQFP_80_12X12MM_P0_5MM` (DS13122 Rev 4, p. 181): **not used** — the c row (lead thickness) prints 0.09-0.20 mm against 0.0038-0.0067 in (0.17 mm): the table contradicts itself.
- `KICAD_LQFP_80_14X14MM_P0_65MM` (DS13122 Rev 4, p. 184): A [None, None, 1.6], A1 [0.05, None, 0.15], lead span [None, 16.0, None], body [None, 14.0, None], b [0.22, 0.32, 0.38], c [0.09, None, 0.2], L [0.45, 0.6, 0.75], e [None, 0.65, None].
- `QFP50P1200X1200X160_64N` (DS9826 Rev 6, p. 109, 110): A [None, None, 1.6], A1 [0.05, None, 0.15], lead span [None, 12.0, None], body [None, 10.0, None], b [0.17, 0.22, 0.27], c [0.09, None, 0.2], L [0.45, 0.6, 0.75], e [None, 0.5, None].
- `QFP50P1600X1600X160_100N` (DS9826 Rev 6, p. 103, 104): A [None, None, 1.6], A1 [0.05, None, 0.15], lead span [15.8, 16.0, 16.2], body [13.8, 14.0, 14.2], b [0.17, 0.22, 0.27], c [0.09, None, 0.2], L [0.45, 0.6, 0.75], e [None, 0.5, None].
- `QFP50P900X900X160_48N` (DS9826 Rev 6, p. 116): A [None, None, 1.6], A1 [0.05, None, 0.15], lead span [8.8, 9.0, 9.2], body [6.8, 7.0, 7.2], b [0.17, 0.22, 0.27], c [0.09, None, 0.2], L [0.45, 0.6, 0.75], e [None, 0.5, None].

## Not used

- STM32H7B3 (DS13139 Rev 8) and STM32H743 (DS12110 Rev 11) LQFP176/LQFP208 tables print inch values that contradict their millimetre values (e.g. E 26.000 mm / 0.0197 in, D1 28.00 mm BSC / 1.0945 in); not used. STM32F429 could not be read as text.
