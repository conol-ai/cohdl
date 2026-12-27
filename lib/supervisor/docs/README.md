# supervisor source manifest

## Candidate evidence received 2026-12-26 UTC

The linked records identify the local reading copies, publisher links,
editions, applicable pages, hashes and land decisions. PDF redistribution
rights have not been established, so only the records are included.

- [Historical LTC1728ES5-3.3 and LTC1728ES5-2.5](ltc1728.evidence.md) · 17278fa Rev A pp. 2, 15 · DigiKey copy <https://media.digikey.com/PDF/Data%20Sheets/Linear%20Technology%20PDFs/LTC1727%2C%20LTC1728.pdf> SHA-256 `82b76ae17f12fa8acb508ef31d811c0a99b4ce078f8d9ac85119e16d6aca50ba`
- [TPS3700DDCR](ti-tps3700.evidence.md)

## Mechanical reference

- DDC0006A outline, land and stencil only (4214841/E, 08/2024). The copy in `lib/dcdc/docs/ti-tps563201.pdf` comes from the [TI TPS563201 and TPS563208 regulator datasheet](https://www.ti.com/lit/ds/symlink/tps563201.pdf), SLVSD90B, pp. 25-27.

## Independent orders reviewed from the 2026-12-24 UTC reading copies

Each record gives the physical pages and local source within
`inputs/phase4/doc/`. The links and hashes refer to those PDF inputs.
Redistribution rights remain unverified. No PDF or external CAD ships.
The status in a dated table is historical and gives no purchasing advice.

- [adi-adm6316.evidence.md](adi-adm6316.evidence.md) ADM6316BX46ARJZ-R7, Rev. H December 2015, DigiKey copy <https://media.digikey.com/pdf/Data%20Sheets/Analog%20Devices%20PDFs/ADM6316-22_RevH.pdf> SHA-256 `0d5ff0ec2532d86cc665d7b779673af93b998d35ab74e71491cb3667ee023662`
- [ti-tps3702.evidence.md](ti-tps3702.evidence.md) TPS3702CX18DDCT, TPS3702CX33DDCT, SBVS251A February 2024 <https://www.ti.com/lit/ds/symlink/tps3702.pdf> SHA-256 `3f1fb9255cfa9b220938447e903cc6d72eae2abe228393bcb8f1afcb4adb52c8`
- [ti-tps3808.evidence.md](ti-tps3808.evidence.md) TPS3808G01DBVT, TPS3808G12DBVT, TPS3808G18DBVT, TPS3808G33DBVT, TPS3808G50DBVT, SBVS050N August 2026 <https://www.ti.com/lit/ds/symlink/tps3808.pdf> SHA-256 `b25476cfb25be6ec75733b5a468123cc01a57996e4d75981cef11523876b0c83`
- [ti-tps3828.evidence.md](ti-tps3828.evidence.md) TPS3828-50DBVR, SLVS165O March 2025 <https://www.ti.com/lit/ds/symlink/tps3828.pdf> SHA-256 `178af015417c5e7beb7c6d3b824cead3910cd17c46cdac666660019cdf2ff575`
- [ti-lm3724.evidence.md](ti-lm3724.evidence.md) LM3724IM5-2.32/NOPB, LM3724IM5-3.08/NOPB, SNVS154E March 2013 <https://www.ti.com/lit/ds/symlink/lm3724.pdf> SHA-256 `f937964400fa9b9d0aa19274c92317a41b2bb53e7ec983e9390ffe2df8e1f558`

### Shared five-lead land

The TI DBV0005A drawing in each of the LM3724 and TPS3828 records
shows 2.60 mm row centres and 0.95 pitch. The logic land follows
the top view with pin 1 upper left, 1..3 down, 4..5 up the right,
positive y down. Its rectangular 1.10 by 0.60 pads retain square
corners where TI illustrates typical R0.05. Paste follows copper.
The mask has no explicit expansion. Confirm registration and
stencil release before assembly. The example uses 0.125 mm foil.
The 4.20 by 3.40 courtyard clears the copper by at least 0.25 mm.
The 1.45 mm model represents the upper envelope. The logic generator
keeps individual heights unknown. See the separate ADI_RJ_5 model and fit
check in the ADM6316 record. None of these outlines has a drill or EP.

Open drains use the output role. Check pull-ups and sink currents
separately. CoHDL can report D004 for wired outputs even when the
electrical connection is valid. The voltage rating checks the supply
ceiling and cannot enforce pin-specific, relative or timing limits.
