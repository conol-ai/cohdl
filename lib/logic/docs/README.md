# Logic source manifest

Audited on 2026-08-07. The PDF is stored byte-for-byte as downloaded; it was
not regenerated or optimized.

| Local file | Exact library coverage | Manufacturer document | Official source | SHA-256 |
| --- | --- | --- | --- | --- |
| `sn74ahct1g125.pdf` | `SN74AHCT1G125` / `BUFFER_SN74AHCT1G125` | Texas Instruments SN74AHCT1G125 datasheet, Rev. P (March 2024) | <https://www.ti.com/lit/ds/symlink/sn74ahct1g125.pdf> | `dbaf49b3af33690fc7f7356afe387e7815a56b8bb73fe1e88bf794f4fb8e0d2f` |

SHA-256 checksums:

```text
dbaf49b3af33690fc7f7356afe387e7815a56b8bb73fe1e88bf794f4fb8e0d2f  sn74ahct1g125.pdf
```

The `SOT5P95X300X145N` footprint follows TI DBV0005A board-layout drawing
4214839/K (August 2024): 1.10 x 0.60 mm lands, 0.95 mm lead pitch, and a
2.60 mm center-to-center span across the package.

## Datasheet digests

A digest indexes one document by page (schema `pdf-digest/1`, `docs/pdf-digest.md` in the CoHDL repository). A draft has not been checked against its document by a person and is never served as a source of values. These drafts were converted from part notes on 2026-12-04.

| Digest | Document | Status |
|---|---|---|
| `sn74ahct1g125.digest.md` | `sn74ahct1g125.pdf` | draft |

## ADG3301 source checked 2026-12-17

| Evidence | Ordering codes | Edition and pages | Document | SHA-256 |
|---|---|---|---|---|
| [adi-adg3301.evidence.md](adi-adg3301.evidence.md) | `ADG3301BKSZ-REEL`, `ADG3301BKSZ-REEL7` | Current publisher link | [Analog Devices](https://www.analog.com/media/en/technical-documentation/data-sheets/ADG3301.pdf) | Revision may change |
| [adi-adg3301.evidence.md](adi-adg3301.evidence.md) | `ADG3301BKSZ-REEL`, `ADG3301BKSZ-REEL7` | Rev. 0, December 2005, 20 pages | [LCSC](https://datasheet.lcsc.com/datasheet/pdf/23c516545d42d48bc7f8715fcfc4023c.pdf?productCode=C143926) | `69a23acf68f27e7527cafd561c9444654ec9d244effe00029f6c1b72d8a92684` |

Direct manufacturer PDF retrieval failed. The technical source is
the Analog Devices ADG3301 data sheet distributed by LCSC. Its title,
revision, pin table, package drawing and ordering rows were checked.
The [ADI terms, section 2.3(a)](https://www.analog.com/en/who-we-are/legal-and-risk-oversight.html) restrict redistribution.
LIBRARY.md section 2 condition 1 applies. No third-party CAD is used.

## Private reading copies from 2026-12-24 UTC

- [ons-nc02.evidence.md](ons-nc02.evidence.md) | NC7SZ02M5X | R11807 (FAIRCHILD SEMICONDUCTOR) | ons-nc02.pdf.pdf | NC7SZ02/D Rev. 5, August 2024 | 12 pages | <https://www.onsemi.com/download/data-sheet/pdf/nc7sz02-d.pdf> | SHA-256 `cfa078e68212d2bdca1bd2cdbff13518818719576189d19844c26ae08a6296ce`

- [ons-nc08.evidence.md](ons-nc08.evidence.md) | NC7SZ08M5X | R11808 (FAIRCHILD SEMICONDUCTOR) | ons-nc08.pdf.pdf | NC7SZ08/D Rev. 8, August 2024 | 13 pages | <https://www.onsemi.com/pdf/datasheet/nc7sz08-d.pdf> | SHA-256 `936fb8d36bd8a700252d899cfa134edbd991f56035af897bb69a3f8d57753ca1`

- [ons-nc08.evidence.md](ons-nc08.evidence.md) | NC7SZ08P5X | R12033 (ON SEMICONDUCTOR) | ons-nc08.pdf.pdf | NC7SZ08/D Rev. 8, August 2024 | 13 pages | <https://www.onsemi.com/pdf/datasheet/nc7sz08-d.pdf> | SHA-256 `936fb8d36bd8a700252d899cfa134edbd991f56035af897bb69a3f8d57753ca1`

- [ons-nc32.evidence.md](ons-nc32.evidence.md) | NC7SZ32M5X | R12034 (ON SEMICONDUCTOR) | ons-nc32.pdf.pdf | NC7SZ32/D Rev. 8, August 2024 | 12 pages | <https://www.onsemi.com/download/data-sheet/pdf/nc7sz32-d.pdf> | SHA-256 `53261fe239f433a8acc259f33af1d2a8cca150c07c3080d4ad588171bdb6a116`

PDF redistribution permission is unestablished. Only evidence records
are included. No external CAD or supplier mapping is included.

## Single LVC gates, checked offline 2026-12-27

- [ti-sn74lvc1g240.evidence.md](ti-sn74lvc1g240.evidence.md) SN74LVC1G240DBVT, ti-sn74lvc1g240.pdf, SCES305M, August 2026, 42 pages, <https://www.ti.com/lit/ds/symlink/sn74lvc1g240.pdf> SHA-256 `44c6414940caef3c115fa8fb1b7705cb2d5e39695f478f771221f798864cdcba`
- [ti-sn74lvc1g32.evidence.md](ti-sn74lvc1g32.evidence.md) SN74LVC1G32DBVR and SN74LVC1G32DRLR, ti-sn74lvc1g32.pdf, SCES219W, August 2026, 51 pages, <https://www.ti.com/lit/ds/symlink/sn74lvc1g32.pdf> SHA-256 `58f445df950a01435493e62963d07d8d80813180c6da5b8ca5c853df364ebf93`

The adjacent .pdf.source.json files record these TI URLs and the
2026-12-24 captures. Hashes identify the supplied copies only. No
external CAD. Both PDFs pass the size tests but stay private under
section 2 condition 1. See the reproduction and display restrictions
on pp. 42 and 51 respectively. No separate permission established.
