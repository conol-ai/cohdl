# ESD source manifest

Retrieved and revalidated on 2026-07-30; `h5vl10b.evidence.md` added 2026-09-04; the three Hongjiacheng TVS records added 2026-11-11 (esd 0.1.3).

Entries ending in `.evidence.md` are repository-authored evidence records.
Their SHA-256 values identify upstream manufacturer PDFs. Those of the records
in this table are not redistributed here; the PDFs of `sot23.evidence.md` are
in this directory since 0.1.6 ("Datasheet PDFs of the generated parts" below).

| Local file | Covered exact MPN | Document version/date | Official source | SHA-256 |
|---|---|---|---|---|
| `st-usblc6-2-datasheet.pdf` | STMicroelectronics `USBLC6-2SC6` | `DS4260` Rev 7, 2021-12-24 | [STMicroelectronics](https://www.st.com/resource/en/datasheet/usblc6-2.pdf) | `bc30154f310cd631043214ed52571daefe04270587ec55072d49a23bd18b9068` |
| `tpd1e05u06.evidence.md` | Texas Instruments `TPD1E05U06DPYR` | `SLVSBO7O`, revised 2024-08 | [Texas Instruments](https://www.ti.com/lit/ds/symlink/tpd1e05u06.pdf) | `c167cf1e72a5473a4d2c59b6a3c0251498701da05b7785919b9ceaae3b3e02c6` |
| `tpd1e1b04.evidence.md` | Texas Instruments `TPD1E1B04DPYR` | `SLVSDL0A`, revised 2016-07 | [Texas Instruments](https://www.ti.com/lit/ds/symlink/tpd1e1b04.pdf) | `f32ea1cd8859cb177c75b6eed470012971a1abd6fbc93907fd12820012ec5d29` |
| `esd122.evidence.md` | Texas Instruments `ESD122DMYR` | `SLVSDP5A`, revised 2018-08 | [Texas Instruments](https://www.ti.com/lit/ds/symlink/esd122.pdf) | `16ba54c64476aa5abbadc84ce72e60cee6baf710c958be0aad90cf363393f3ab` |
| `h5vl10b.evidence.md` | Zhuhai Hongjiacheng `H5VL10B` | `Rev 2.0`, 3 pages | Zhuhai Hongjiacheng Technology Co., Ltd (retrieved via LCSC C7420372) | `0d0aaef1b2af0c641cfc5b2135b7242b346aa0a792611d7dcd0fbefd8bf58048` |
| `hongjiacheng-smbj6v0ca.evidence.md` | Zhuhai Hongjiacheng `SMBJ6.0CA` | SMBJ series, `Rev 1.1`, 5 pages | Zhuhai Hongjiacheng Technology Co., Ltd (PDF served by [LCSC C19077561](https://www.lcsc.com/product-detail/C19077561.html)) | `3a3b185ee9f21932d5b2c70f5eb21f5f680c3bef1c2e5d2741a7b849bf1d2e39` |
| `hongjiacheng-smcj36ca.evidence.md` | Zhuhai Hongjiacheng `SMCJ36CA` | SMCJ series, `Rev 2.2`, 5 pages | Zhuhai Hongjiacheng Technology Co., Ltd (PDF served by [LCSC C19077609](https://www.lcsc.com/product-detail/C19077609.html)) | `5cbe7c34174b49058f9e13aa94ae9d17b521feea2d4537cc46876c764fc3cefe` |
| `hongjiacheng-smf15ca.evidence.md` | Zhuhai Hongjiacheng `SMF15CA` | SMF series, `Rev 2.2`, 5 pages | Zhuhai Hongjiacheng Technology Co., Ltd (PDF served by [LCSC C19077510](https://www.lcsc.com/product-detail/C19077510.html)) | `c8f137df222c1c36b0356096e10d601434b420c2f65407c222229dbd725df74a` |

## Footprint and pin audit

- The top-view pin map is 1/6 = I/O1, 3/4 = I/O2, 2 = GND, and 5 = VBUS;
  the device model matches it in both directions.
- `FP_SOT_23_6` is rotated 90 degrees from Figure 19 without reflection. It
  uses ST's 0.60 x 1.20 mm lands, 0.95 mm lead pitch, and 2.30 mm row-center
  spacing. Pin 1 remains the upper-left lead in top view.
- ST also publishes CAD models from the
  [USBLC6-2 product page](https://www.st.com/en/protections-and-emi-filters/usblc6-2.html);
  the datasheet's dimensioned Figure 19 is the geometry authority used here.
- `FP_X1SON_DPY_2` follows TI drawing DPY0002A: 0.30 x 0.50 mm lands on
  0.70 mm pitch. It is shared by the two exact DPYR parts above.
- `FP_X2SON_DMY_3` follows TI drawing DMY0003A: three 0.20 mm circular lands,
  with 0.25 mm horizontal and 1.00 mm vertical center spacing.
- The pin models preserve TI's top-view numbering: TPD1E05U06 pin 2 is GND;
  TPD1E1B04 has two equivalent I/O terminals; ESD122 pin 1 is GND and pins
  2/3 are IO1/IO2.
- `FP_Hongjiacheng_DFN1006_2L` follows the H5VL10B Rev 2.0 suggested pad
  layout (p3): lands J 0.50-0.60mm long x M 0.55-0.65mm wide with a K
  0.25-0.35mm gap, nominal 0.55 x 0.60mm lands centred 0.85mm apart, inside
  the DFN1006-2L body outline (A 0.95-1.05 x B 0.55-0.65mm). H5VL10B is a
  symmetric bidirectional protector, so pins 1/2 are interchangeable
  electrically; the datasheet function diagram (1 PB 2) fixes the numbering.

## H5VL10B retrieval notes

- The manufacturer document (footer: Zhuhai Hongjiacheng Technology co., Ltd)
  was retrieved from the LCSC listing C7420372, whose `productModel` is the
  exact string `H5VL10B` with package DFN1006-2L. LCSC shows the distributor
  brand string `R+O` on that listing; the datasheet footer is the
  manufacturer identity used for the part.
- TDSEMIC's `H5VL10B-TD` (LCSC C51901858) is a different order code from a
  different vendor and is NOT this part; the accepted exact identity is the
  exact string `H5VL10B`.

## LCSC binding (esd 0.1.2)

`ESD_H5VL10B` binds its primary to LCSC C7420372 with a zero map: `supplier lcsc "C7420372"`. The part number is in `tools/sourcing_data/lcsc_map.json` since the B2 full run, and its frame row `c2b1-dfn1006-c7420372` cites C2 frame board 1 (`tools/sourcing_data/jlc_previews/2026-10-30-c2-board-1/`), where all four copies sat centred on their pads. That preview shows no polarity mark for this part. The H5VL10B is symmetric and bidirectional (`h5vl10b.evidence.md`), so the two pads are interchangeable and a half turn would not matter. No land changed from 0.1.1. Both `esd` frame rows now name 0.1.2. C85364's row keeps its per-part `rotate 180`, but no `esd` part lists that part number, so it binds nothing.

## Hongjiacheng TVS parts (esd 0.1.3)

Three Zhuhai Hongjiacheng bidirectional TVS diodes, each on a land of the
`do214` or `sod` package (`do214` 0.1.2, `sod` 0.1.3). This package gains those two
dependencies; no land of its own changes, and `ESD_H5VL10B` keeps its binding.
Both `esd` frame rows now name 0.1.3.

| Part | MPN | Land | Ratings used (datasheet page), 10/1000 us pulse |
|---|---|---|---|
| `TVS_SMBJ6V0CA` | `SMBJ6.0CA` | `do214::DIOM5336X265N` (SMB) | PPPM 600 W (p1); VRWM 6.0 V, VBR 6.67-7.37 V at 10 mA, VC 10.3 V at 58.25 A, IR 800 uA, doubled to 1600 uA for a bidirectional part of 10 V and under (p2, p3 note 3) |
| `TVS_SMCJ36CA` | `SMCJ36CA` | `do214::DIOM7959X261N` (SMC) | PPPM 1500 W (p1); VRWM 36 V, VBR 40-44.2 V at 1 mA, VC 58.1 V at 25.9 A, IR 1 uA (p3) |
| `TVS_SMF15CA` | `SMF15CA` | `sod::SODFL3818X120N` (SOD-123FL) | PPPM 200 W (p1); VRWM 15 V, VBR 16.7-18.5 V at 1 mA, VC 24.4 V at 8.2 A, IR 1 uA (p2) |

- **Why here.** These are board-level transient suppressors, which is what
  `ESD_Protector` covers; they are surge-rated (10/1000 us) parts, larger
  than the signal-line protectors above. They are not in `diode` because a
  bidirectional TVS is not `Polarized`.
- **Pins.** A bidirectional ("CA") device has no polarity and no cathode
  band (SMCJ and SMF outline notes; the SMBJ sheet labels the band "for
  uni-directional products only"). The two terminals are interchangeable, so
  each device follows `H5VL10B` and `TPD1E1B04`: `IO1` on pad 1 and `IO2` on
  pad 2. The lands' cathode silk bar at pad 1 has no meaning for these parts.
- **Sources.** The same three manufacturer PDFs that the lands' outlines
  were taken from (`lib/do214/docs/` and `lib/sod/docs/` hold the land
  records), manufacturer documents served by LCSC. The PDFs are not
  redistributed; each `.evidence.md` here records the SHA-256 and the page
  of every value. The values were read on 2026-11-11 from the copies
  retrieved on 2026-11-07, after checking each SHA-256; nothing was fetched.
- **Lands.** The SMCJ and SMF sheets give an outline and no land, so
  `do214::DIOM7959X261N` and `sod::SODFL3818X120N` take their land from the
  Diodes package files; the fit on the Hongjiacheng outlines is in the
  lands' records.

### LCSC bindings

Each part binds its primary with no rotation and no offset: `supplier lcsc
"C19077561"` (SMBJ6.0CA), `"C19077609"` (SMCJ36CA) and `"C19077510"`
(SMF15CA).

- **Map rows.** The three part numbers are in
  `tools/sourcing_data/lcsc_map.json` from the backfill run of 2026-11-11
  (`tools/sourcing_data/lcsc_backfill/2026-11-11-hongjiacheng/`),
  which read every candidate page for each MPN (112, 52 and 46 pages). Each
  page names the manufacturer "hongjiacheng", matched through the reviewed
  alias; the catalog class is Preferred.
- **Placement evidence, and its limits**, under the bidirectional-TVS rule
  (`docs/library-supplier-plan.md`, W3): on the 2026-11-08 probe preview,
  built with zero correction, the drawn body of each part number lay along
  the pad axis within 1.0 degree and centred within 0.045 mm on all four
  copies (top and bottom, 0 and 37 degrees). That is a reading of body
  alignment and centring only. The preview draws a plain rectangle with no
  band, mark or text, so it shows neither identity nor direction; the
  orientation is known mod 180, which is enough only because the part is
  symmetric. It is not a polarity or pin 1 reading. The SMCJ36CA reading
  carries a caveat: it was made with a window 0.8 mm wider than the stock
  body script, which clips that body's corners and gives no long axis for a
  body only 1.18 times as long as wide.
- **Frame rows.** `w4d-diom5336x265n-c19077561`,
  `w4d-diom7959x261n-c19077609` and `w4d-sodfl3818x120n-c19077510` in
  `tools/sourcing_data/jlc_frames.json` are copies of the rows archived in
  `tools/sourcing_data/jlc_previews/2026-11-08-probe/frames.json`, keyed to
  `do214` 0.1.2 and `sod` 0.1.3. The readings were made on the 0.1.0 lands;
  no pad has changed since.

## LCSC binding for USBLC6 (esd 0.1.4)

`ESD_USBLC6` binds its primary to LCSC C7519 with a quarter-turn map: `supplier lcsc "C7519" rotate 270`. The part number is in `tools/sourcing_data/lcsc_map.json` (exact rule, 2026-11-07). This version is `esd` 0.1.3 plus this binding and this section; no land changes.

- **Why a map.** Preview board 4 placed C7519 with no mapping (`tools/sourcing_data/jlc_previews/2026-11-11-board-4/`): on all four copies the assembler's model lay a quarter turn from `FP_SOT_23_6`, pin 1 at 100.1° and 100.8° (top, 0° and 37°) and 259.7° and 259.9° (bottom) counter-clockwise from our pad 1. The land follows ST's Figure 19 and stays where it is; the binding carries the turn.
- **Evidence.** The frame row `pb5-fpsot236-c7519` cites preview board 5 (`tools/sourcing_data/jlc_previews/2026-11-14-board-5/`), which placed the part with `rotate 270` applied. Its pin 1 mark read 10.6° and 10.0° (top) and 349.4° and 349.2° (bottom), 0.53–0.56 mm from pad 1. The mark sits outside the body beside the pad 1 lead, which is where the 10° comes from (board 4 read the same 10° past the quarter turn). By eye, on all four copies the model's six leads lie on our pads, three a side, with its pin 1 dimple at the pad 1 corner.
- **Per part number, not per land.** Other part numbers on SOT-23-6 lands read differently on C2 frame board 1: C85364 on this land needs 180 (its row `c2b1-sot236_esd-c85364` still binds nothing here), and C12044 on `load-switch::FP_TI_DBV0006A` needs 270. A rotation proved for C7519 says nothing about another part number on `FP_SOT_23_6`.
- **Frame rows.** All three `esd` rows now name 0.1.4.
- **What changes in output.** A plain `build` writes the same BOM and CPL; the netlist gains the part's `LCSC` field. `--supplier lcsc` writes the turn into the LCSC CPL.

## SOT-23 parts (`esd` 0.1.5)

`src/sot23.cohdl` holds 13 SOT-23 two-line TVS arrays (`TVS2*_SOT23`), generated by `tools/gen_sot23_tvs.py` from the manufacturers' sheets (evidence in `docs/sot23.evidence.md`). Every part sits on `sot::SOT3P190X290X130N`; the device's pins follow the sheet's numbered SOT-23 diagram.

### LCSC bindings (13 of the 13)

A polarized part binds only with its own preview reading: the assembler's model, with the binding's mapping, must put its pin 1 mark at our pad 1 on four copies (top and bottom, 0 and 37 degrees). The readings are preview board 17 (`tools/sourcing_data/jlc_previews/2026-11-23-board-*`); each binding's frame row (`tools/frame_boards/sot23_frames.py`) cites its record, and its part number is the map row of the 2026-11-23 and 2026-11-24 backfills (`tools/sourcing_data/lcsc_backfill/2026-11-23-sot23/`, `2026-11-24-sot23-2/`). 13 parts are bound: 13 with no mapping.

## Datasheet PDFs of the generated parts (`esd` 0.1.6)

Added 2026-11-29. Until 0.1.5 the sheets of the generated parts were recorded by SHA-256 only. Their 13 PDFs now ship in `docs/`, unmodified, and each part attaches its own sheet with `#[doc]`. No device, part, pin, rating, footprint or binding changes.

- **The files.** `docs/sot23.evidence.md` ("PDF files") list every file with the exact MPNs it covers, its page count, the PDF's creation time, the document's own revision and release date (read 2026-11-30 on the page the record names), every mark a search of its text found, its byte count and its SHA-256. The source URL of each is in the same record. The generator refuses to run unless each named file is present with that byte count and SHA-256. The table at the end of this section repeats file, MPNs, source and SHA-256, as `LIBRARY.md` section 2 asks of this file.
- **Frame rows.** The three `esd` rows of `tools/sourcing_data/jlc_frames.json` now name 0.1.6; nothing they describe moved.
- **Source.** Every one is the manufacturer's document as LCSC serves it, fetched through the part's own LCSC datasheet link. The manufacturers' sites were not the source. A distributor's copy ships under the owner's position of 2026-11-27 (`docs/pdf-digest.md` section 6.5); the manufacturer's original is re-acquired on a takedown notice or a quality problem.
- **Rule B** (`LIBRARY.md` section 2, `python3 -I tools/datasheet_ship.py`): the package's files were 623,623 B; the 13 documents add 3,125,667 B, 6.0 times the package together; no file is over 8 MiB. All ship.

| Local file | Covered exact MPN | Document version/date | Source (LCSC-served copy) | SHA-256 |
|---|---|---|---|---|
| `protek-psm712-lf-t7.pdf` | ProTek `PSM712-LF-T7` | 05094.R8, released 10/12; 7 pages; PDF created 2013-10-22T09:05:38-07 | <https://datasheet.lcsc.com/datasheet/pdf/c2ed56a8cad54293a14003751ad8d348.pdf?productCode=C32677> (retrieved 2026-11-23) | `a3a92d04a81e2da531b9b41e0cccef41b9e3797f970d1869f2db96148f4ab233` |
| `hongjiacheng-h12vnt2b.pdf` | Zhuhai Hongjiacheng Technology `H12VNT2B` | Rev:2.1, release date not printed; 3 pages; PDF created 2026-05-19T16:37:44+08 | <https://datasheet.lcsc.com/datasheet/pdf/782530295b8aea43a20bc50e8a7d5c85.pdf?productCode=C20617927> (retrieved 2026-11-23) | `c7ab0d4e9f016734c13d1b2345e9fe23e5727875b70c3b2992e24ec7ac8c4ee8` |
| `hongjiacheng-h15vnt2b.pdf` | Zhuhai Hongjiacheng Technology `H15VNT2B` | Rev:2.0, release date not printed; 3 pages; PDF created 2025-04-22T14:56:13+08 | <https://datasheet.lcsc.com/datasheet/pdf/cd6ff7859e1cee0c1d47851a9f9429a0.pdf?productCode=C20617928> (retrieved 2026-11-23) | `80be47b068766868f54bb8b99f3bbcd0c5a7ab975c0c1eb1016c22f68ce248d5` |
| `hongjiacheng-h24vnt2b.pdf` | Zhuhai Hongjiacheng Technology `H24VNT2B` | Rev:2.0, release date not printed; 3 pages; PDF created 2025-05-07T10:07:02+08 | <https://datasheet.lcsc.com/datasheet/pdf/8dfe30427c3f67b179a02f49cd4e7561.pdf?productCode=C20615827> (retrieved 2026-11-23) | `465fa0611b3ed01236fd754c7ebe81dc0c39fd12786e7136b9ff7ee9a9f685c5` |
| `hongjiacheng-h36vlt2b.pdf` | Zhuhai Hongjiacheng Technology `H36VLT2B` | Rev:2.0, release date not printed; 3 pages; PDF created 2025-05-06T17:58:22+08 | <https://datasheet.lcsc.com/datasheet/pdf/d453d744662062e939cf74ab27b237bb.pdf?productCode=C20615828> (retrieved 2026-11-23) | `05b1ad0068c2b3345556f82c284428467aa7d700fa23713f9f729e4b2fcfd58a` |
| `hongjiacheng-h3v3ht2b.pdf` | Zhuhai Hongjiacheng Technology `H3V3HT2B` | Rev:2.0, release date not printed; 3 pages; PDF created 2025-04-22T14:50:55+08 | <https://datasheet.lcsc.com/datasheet/pdf/ab267ac817b9933a457ae58c56c6e72f.pdf?productCode=C20617923> (retrieved 2026-11-23) | `8f715bf95f56b46894bc74454749e1165eab535e662b36a89489e31418619e39` |
| `hongjiacheng-h5vht2b.pdf` | Zhuhai Hongjiacheng Technology `H5VHT2B` | Rev:2.0, release date not printed; 3 pages; PDF created 2025-04-22T14:29:58+08 | <https://datasheet.lcsc.com/datasheet/pdf/bb8119aba78404f64e7cb402e5a4c781.pdf?productCode=C20617926> (retrieved 2026-11-23) | `4adc8b71e6e9ca043793c48911d4eae66f5e021f7ac18fab529a43c83e304882` |
| `hongjiacheng-h5vnt2b.pdf` | Zhuhai Hongjiacheng Technology `H5VNT2B` | Rev:2.0, release date not printed; 3 pages; PDF created 2025-04-22T14:26:32+08 | <https://datasheet.lcsc.com/datasheet/pdf/37d2a9d848541e87687d0514d00112dd.pdf?productCode=C20617925> (retrieved 2026-11-23) | `85217be9e069d2ec8c5bb83c5e15cf2ffb208f0b78a49734a22bade87ec1a8cb` |
| `hongjiacheng-h8vnt2b.pdf` | Zhuhai Hongjiacheng Technology `H8VNT2B` | Rev:2.0, release date not printed; 3 pages; PDF created 2025-05-06T17:53:38+08 | <https://datasheet.lcsc.com/datasheet/pdf/b8ba50525290946008791386fce02992.pdf?productCode=C20615825> (retrieved 2026-11-23) | `a7c454c2b8e5ec7173ac2511d4206b6cfd60b98d1b878b9bb5f06527f372ee4d` |
| `hongjiacheng-h5vut2u.pdf` | Zhuhai Hongjiacheng Technology `H5VUT2U` | Rev:2.0, release date not printed; 3 pages; PDF created 2025-05-07T13:50:11+08 | <https://datasheet.lcsc.com/datasheet/pdf/aabad0bed5223b3b65d680a4f1cee20e.pdf?productCode=C20615824> (retrieved 2026-11-23) | `744d1c9d557a322c41f342445da1b3eaab7e01bdea2765dc2c62711e1d43f43b` |
| `hongjiacheng-h12vnt2u.pdf` | Zhuhai Hongjiacheng Technology `H12VNT2U` | Rev:2.1, release date not printed; 3 pages; PDF created 2025-11-07T16:14:44+08 | <https://datasheet.lcsc.com/datasheet/pdf/1f28b8e305d16e2766352980af97739c.pdf?productCode=C20615826> (retrieved 2026-11-23) | `c6eca093486c25314da16f4643da96e6c0f8195099004fa187380364cda8128b` |
| `hongjiacheng-h3v3ht2u.pdf` | Zhuhai Hongjiacheng Technology `H3V3HT2U` | Rev:2.0, release date not printed; 3 pages; PDF created 2025-04-22T14:46:47+08 | <https://datasheet.lcsc.com/datasheet/pdf/ae8f664bee6824227de9cf75fcf8c0dd.pdf?productCode=C20617924> (retrieved 2026-11-23) | `4855137488d28fb451e6bedf6d103bb760cf56b3037c12a993fc5599e210af6c` |
| `hongjiacheng-h5vht2u.pdf` | Zhuhai Hongjiacheng Technology `H5VHT2U` | Rev:2.0, release date not printed; 3 pages; PDF created 2025-05-06T17:41:12+08 | <https://datasheet.lcsc.com/datasheet/pdf/606181626551cdc1ecb671e8fff24e2d.pdf?productCode=C20615823> (retrieved 2026-11-23) | `4ae3e814732e53af13884ecbe35bf46017cf336c96581122f498a1c7646bd3e0` |

## Datasheet digests

A digest indexes one document by page (schema `pdf-digest/1`, `docs/pdf-digest.md` in the CoHDL repository). A draft has not been checked against its document by a person and is never served as a source of values. These drafts were converted from part notes on 2026-12-04.

| Digest | Document | Status |
|---|---|---|
| `st-usblc6-2-datasheet.digest.md` | `st-usblc6-2-datasheet.pdf` | draft |

## SOT-666 candidate

[st-usblc6-2p6.evidence.md](st-usblc6-2p6.evidence.md) USBLC6-2P6 · DS4260 Rev 7 · <https://www.st.com/resource/en/datasheet/usblc6-2.pdf> · bc30154f310cd631043214ed52571daefe04270587ec55072d49a23bd18b9068

The P6 uses the existing local PDF, dedicated copper and two required
through nets. Verify copper continuity across each pair after routing.
