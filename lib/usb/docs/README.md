# USB source manifest

Retrieved and revalidated on 2026-07-30.

| Local file | Covered exact MPN | Document version/date | Official source | SHA-256 |
|---|---|---|---|---|
| `molex-1050170001-sales-drawing.pdf` | Molex `105017-0001` | Drawing `SD-105017-001`, Rev F (EC SH2013-0168), approved 2012-12-10 | [Molex](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/105/105017/1050170001_sd.pdf) | `4e9804b927788782b90d4ef38ad6bf72bf0ff4ffee361ebba1abd67083c22304` |
| `hro-type-c-31-m-12-family-drawing.pdf` | HRO `TYPE-C-31-M-12` (exact part on sheet 4; related `-12A/-12B/-12C` variants on the other sheets) | Unversioned family drawing; exact-MPN sheet dated 2020-12-08; newest included sheet dated 2026-03-09 | [HRO product page](https://en.krhro.com/Product-Details/726.html) and its [official attachment](https://omo-oss-file110.thefastfile.com/portal-saas/new2023011311465136174/cms/file/type-c-31-m-12&12a&12b&12c.pdf) | `c5a4131fb0432bfc24dae4597173d9a3d242c8c778506e2b3032181c75aaedd4` |
| `infineon-ez-pd-ccg6df-ccg6sf-datasheet.pdf` | Infineon `CYPD6227-96BZXI` | Document `002-27161` Rev `*K`, 2023-08-30 | [Infineon](https://www.infineon.com/assets/row/public/documents/24/49/infineon-ez-pd-ccg6df-ccg6sf-usb-type-c-port-controller-datasheet-en.pdf?fileId=8ac78c8c7d0d8da4017d0ee8e2c571be) | `9c3e7291e38d663c356b5107705f39254d95574720006f59fbf9f2b5a2c0d9ff` |

## Footprint and pin audit

- For the Micro-B revision, read the **REV** cell under the change log
  on both sheets of [SD-105017-001](molex-1050170001-sales-drawing.pdf).
  It shows F. The `Rev. G` at the lower left belongs to the drawing frame.
- `FP_USB_Micro_B_SMD` follows Molex's recommended PCB pattern: five
  0.40 x 1.35 mm signal lands on 0.65 mm pitch, four SMD shell lands, two
  0.60 x 1.30 mm plated shell slots, and two 0.85 mm plated shell holes.
  The official [Molex product page](https://www.molex.com/en-us/products/part-detail/1050170001)
  is the part-status reference. The CoHDL pad model cannot independently
  suppress paste on selected shell-only SMD lands, so paste treatment for
  those lands remains a fabrication-review item.
- `FP_USB_C_Receptacle_HRO_TYPE_C_31_M_12` uses HRO sheet 4's
  component-side land pattern, including its 1.64 mm contact-land length,
  0.60 mm locating holes, and four plated slots. A/B contact designators and
  the four commoned shell lands were checked against the official pin table.
- `BGA96C50P11X11_600X600X100N` contains exactly the 96 populated balls in
  Infineon Figure 4, including six DNU balls and no pads at the 25 depopulated
  grid positions. It implements Figures 8 and 9: 10 mil round corner pads,
  10 x 14 mil oval non-corner perimeter pads, and 14 mil round inner pads.
  Figure 8 is the manufacturer's recommended medium-density-interconnect
  footprint. Escape vias, solder-mask-defined versus non-solder-mask-defined
  processing, and the Figure 9 warning to leave D8 unused when using large
  8/16 or 10/16 vias remain PCB-layout decisions rather than footprint
  primitives.


## Type-C model dimensions

The HRO TYPE-C-31-M-12 and GCT USB4105-GF-A models show the receptacle
mouth, tongue, contacts, shell supports and solder tails above the board.
Both face +Y in the footprint frame. Their origins are different.

| Dimension in mm | HRO sheet 4 | GCT sheet 1 |
|---|---:|---:|
| Front face Y | +3.65 | 0.00 |
| Recommended PCB edge Y | +3.19 | 0.00 |
| Rear face Y / end of tails Y | −3.70 / −4.10 | −7.35 / −7.73 |
| Centre height / overall height | 1.68 / 3.26 | 1.73 / 3.31 |
| Separate solder tails / copper areas | 16 / 12 | 12 / 12 |

See [the maker drawings and derivations](drawn-outline.evidence.md).
The 8.34 × 2.56 opening uses round ends. The outside width of 8.94
gives a 0.30 wall. The section is faceted at intervals of at most 5°.
The four tabs follow the SH lands to the seating plane. The model omits
the stakes and locating bosses below that plane.

For the visible insert we used the [USB Type-C Cable and Connector
Specification, Release 2.0, August 2019](https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019_0.pdf#page=42),
Figure 3-1, pp. 42–44, and Figure 3-3, p. 47. Read from the rendered pages,
SHA-256 `a95f23cf9943f4a13ef24b76b32b7cda9fb33888e5072cd4cbebf56ba8a482df`.
No document pages or third-party CAD are shipped from this source.

- From interface datum A, the tongue extends 4.45. It is 6.69 wide with
  0.30 × 0.75 corner cuts and 0.25 side relief between 1.70 and 3.20.
  The root is 1.20 thick. Beyond it, 0.60 of plastic and 0.05 per contact
  face give 0.70 across the contacts, also shown in HRO section A-A.
- Each face populates positions 1, 4–9 and 12 on a 0.50 pitch. Contacts
  are 0.25 wide. The signal ends reach 3.50 from A, power and ground 4.00.
  These are the visible contact surfaces, independent of the solder tails.
- HRO section A-A puts the shoulder 4.85 behind the opening. For GCT the
  mating view gives only a minimum 1.85 gap. Its illustrated stop at 4.80
  uses a nominal 6.65 plug nose less that gap. This is a visual reference.
  It cannot establish the actual GCT insertion depth or its tolerance.

The colours, flush shell markings, rear seating strip and internal steps are
simplified. The models do not define latch motion, routing clearances under
the board, insertion fit or an enclosure cutout. Use the exact part and
assembly drawings for those checks.

## FUSB302B MLP family — added 2026-10-16

Four address-specific MPX parts use the manufacturer case 510BR land.
Read [the application contract](fusb302b-application.md) for exact pins,
operating limits, register/reset constraints and unresolved sniffer concerns.
Source: [onsemi](https://www.onsemi.com/pdf/datasheet/fusb302b-d.pdf),
`onsemi-fusb302b-d.pdf`, Rev. 5, August 2021; SHA-256 `712b6db97692f283b450b1f15d9018da0a3f83af35b1bdff792c0ef4ca81812f`.
The PDF was retrieved unchanged on 2026-10-16; pin and land drawings were
visually checked on pages 5 and 31. This does not qualify a complete board.

## Additional USB PD controllers (usb 0.1.3)

- `ptn5110-application.md` and `nxp-ptn5110.pdf`: six exact NXP TCPC order codes, startup differences, host/supply requirements and the explicitly unreleased SOT1883-1 source land drawing.
- `stusb1602-application.md` and `st-stusb1602-rev5.pdf`: STUSB1602AQTR BMC transceiver, chip-relative SPI directions, required external MCU, power/termination limitations.
- `stusb4500-application.md` and `st-stusb4500-rev7.pdf`: STUSB4500QTR autonomous sink. The note records the newer Rev. 8 I2C power-loss warning and the bundled Rev. 7 provenance.

These are controller definitions, not passive-sniffer reference designs. Searchable part intents distinguish roles. Each note cites the manufacturer document and exact captured PDF hash; mirrored PDFs retain the original manufacturer content. PDF copyrights remain with their manufacturers.

## More USB PD controllers (usb 0.1.5)

| Family | Exact order codes added | Application information |
|---|---|---|
| TI TUSB422 | TUSB422IYFPR, TUSB422IYFPT | [Host-controlled TCPC, supply/clockless interface, startup and PD-message limitations](tusb422-application.md) |
| onsemi FUSB307B | FUSB307BMPX, FUSB307BVMPX | [Legacy/discontinued TCPC, address straps, LDO/dead-battery behavior and automatic replies](fusb307b-application.md) |

Each part, device and footprint links its application note and unmodified manufacturer PDF through `#[doc]`. The notes record exact source URLs, versions, hashes and page references. New definitions were checked against both pin tables and rendered land drawings. TUSB422's YFP land has nine 0.23 mm copper circles at 0.4 mm pitch; FUSB307B uses the 510BS land and a grounded exposed pad. These are controller models, not qualified passive-sniffer circuits. FUSB307B is explicitly marked for legacy use because its current manufacturer document is discontinued.

## LCSC binding (usb 0.1.6)

`USB_C_HRO_TYPE_C_31_M_12` binds its primary to LCSC C165948 with a map: `supplier lcsc "C165948" at (0mm, -1.55mm)`. The supplier's model origin sits about 1.5 mm from ours along the mating axis. That is an RFC-034 `3.1 origin difference, not a misplaced land, so the land stays where it is and the binding carries the offset.
- **Evidence.** The frame row `usbc-origin-c165948` cites the USB-C origin preview (`tools/sourcing_data/jlc_previews/2026-10-30-usbc-origin/`). With this map applied, every peg sat within 0.2 mm of our holes on all four copies.
- **Map.** The part number is in `tools/sourcing_data/lcsc_map.json` since the B2 full run.
- **What changes in output.** No land changed from 0.1.5. A plain `build` writes the same BOM and CPL. `--supplier lcsc` writes the offset into the LCSC CPL.

The `usb` frame row now names 0.1.6.

## Datasheet digests

A digest indexes one document by page (schema `pdf-digest/1`, `docs/pdf-digest.md` in the CoHDL repository). A draft has not been checked against its document by a person and is never served as a source of values. These drafts were converted from part notes on 2026-12-04.

| Digest | Document | Status |
|---|---|---|
| `hro-type-c-31-m-12-family-drawing.digest.md` | `hro-type-c-31-m-12-family-drawing.pdf` | draft |
| `infineon-ez-pd-ccg6df-ccg6sf-datasheet.digest.md` | `infineon-ez-pd-ccg6df-ccg6sf-datasheet.pdf` | draft |
| `nxp-ptn5110.digest.md` | `nxp-ptn5110.pdf` | draft |
| `onsemi-fusb302b-d.digest.md` | `onsemi-fusb302b-d.pdf` | draft |
| `onsemi-fusb307b-d.digest.md` | `onsemi-fusb307b-d.pdf` | draft |
| `st-stusb1602-rev5.digest.md` | `st-stusb1602-rev5.pdf` | draft |
| `st-stusb4500-rev7.digest.md` | `st-stusb4500-rev7.pdf` | draft |
| `ti-tusb422.digest.md` | `ti-tusb422.pdf` | draft |

## Additional Type-C receptacles

Use the exact order code when selecting the mounting style. These entries
have no supplier binding. The connector DC rating in `spec` does not
establish a power contract or an assembly capability.

| Part below `usb::connectors` | Interface | Mounting and placement origin |
|---|---|---|
| `gct_usb4120::USB_C_GCT_USB4120_03_C` | Vertical USB 2.0, 16 contacts | 4 plated slots, round and slotted pegs, mouth centred on the origin and facing +Z |
| `gct_usb4135::USB_C_GCT_USB4135_GF_A` | Power only | 4 SMT tabs, centre of the mating face at y = 0, opens towards +Y |
| `same_sky_ujc_p6::USB_C_UJC_H_G_SMT_2_P6_TR` | Power only | 4 plated slots, centre of the connector edge at y = 0, opens towards +Y |

All dimensions and pin assignments were checked against the manufacturer
documents below on 2026-12-16. The GCT drawings carry copying restrictions.
The Same Sky PDF ships unchanged. See each record for datum calculations,
cable access, assembly details and the exact scope of the ratings.

| Local record | Exact order code(s) | Source revision | Manufacturer | SHA-256 |
|---|---|---|---|---|
| [gct-usb4120.evidence.md](gct-usb4120.evidence.md) | `USB4120-03-C` | Drawing B, 2026-10-27 | [GCT](https://gct.co/files/drawings/usb4120.pdf) | `05017528a133c03aa4f983b1f2e053093f5de93a85243ba894f3610212dd7020` |
| [gct-usb4120.evidence.md](gct-usb4120.evidence.md) | `USB4120-03-C` | Specification A2, 2024-07-15 | [GCT](https://gct.co/files/specs/usb4120-spec.pdf) | `816ea8c0b1db0e025343318a2e447caff37fa1c3947fe58917e8a406b4905e6c` |
| [gct-usb4135.evidence.md](gct-usb4135.evidence.md) | `USB4135-GF-A` | Drawing A2, 2024-09-13 | [GCT](https://gct.co/files/drawings/usb4135.pdf) | `96941ffad52b3ee61a6388db4229b02cba07e2a47bb2bf9f94a3d751dfc20ac4` |
| [gct-usb4135.evidence.md](gct-usb4135.evidence.md) | `USB4135-GF-A` | Specification A3, 2024-12-20 | [GCT](https://gct.co/files/specs/usb4135-spec.pdf) | `adeaf1f264b8999c4b40bfd7fd202543201a60246297be6906a83e08a59259a2` |
| [same-sky-ujc-h-g-smt-2-p6-tr.pdf](same-sky-ujc-h-g-smt-2-p6-tr.pdf) | `UJC-H-G-SMT-2-P6-TR` | Data sheet 1.01, 2024-09-12 | [Same Sky](https://www.sameskydevices.com/product/resource/ujc-h-g-smt-2-p6-tr.pdf) | `397d90bf662ab6a32b125e17b04c8aad3bf2677c1941925b2c4251eacaead0fb` |

The [Same Sky placement notes](same-sky-ujc-p6.md) distinguish the component
edge from a PCB cut line. The horizontal models show the nominal interface
and omit metal below the seating plane. For enclosure clearance, check the
height ranges in [the drawing record](drawn-outline.evidence.md), including
the front and side height callouts on USB4135. The vertical model shows
the upper height limit without its pickup cap. The interface details use
the USB-IF reference cited above.

## The connector drawings checked on 2026-12-17

Use the public path in the second column. Check each part's orientation,
mating clearance, copper and stencil in its record before routing.
Neither a supplier part number nor a placement correction is implied.

| Exact ordering code | Public part | Drawing and revision | Evidence |
|---|---|---|---|
| `10132328-10011LF` | `usb::connectors::afci_10132328_10011lf::USB_C_AFCI_10132328_10011LF` | [Amphenol FCI][product-connectors-afci_10132328_10011lf], 10132328 Rev B, 2020-07-28 | [amphenol-fci-10132328.evidence.md](amphenol-fci-10132328.evidence.md) |
| `MUSBRM5C1M0` | `usb::connectors::amphenol_musbrm5c1m0::USB_C_AMPHENOL_MUSBRM5C1M0` | [Amphenol][product-connectors-amphenol_musbrm5c1m0], PCN-C1409, P-MUSBR-M5C1-XX G, 2019-02-21 | [amphenol-musbr-m5c1.evidence.md](amphenol-musbr-m5c1.evidence.md) |
| `1054500101` | `usb::connectors::molex_1054500101::USB_C_MOLEX_1054500101` | [Molex][product-connectors-molex_1054500101], SD-105450-001 A7, 2019-03-01 | [molex-105450-201267.evidence.md](molex-105450-201267.evidence.md) |
| `2012670005` | `usb::connectors::molex_2012670005::USB_C_MOLEX_2012670005` | [Molex][product-connectors-molex_2012670005], 2012670005 PSD 000 C, 2018-10-17 | [molex-105450-201267.evidence.md](molex-105450-201267.evidence.md) |
| `216989-0001` | `usb::connectors::molex_216989_0001::USB_C_MOLEX_216989_0001` | [Molex][product-connectors-molex_216989_0001], 2169890001 PSD 000 B, 2021-11-19 | [molex-216989-0001.evidence.md](molex-216989-0001.evidence.md) |
| `632723100011` | `usb::connectors::we_632723::USB_C_WE_632723100011` | [Wurth Elektronik][product-connectors-we_632723_1mm], 632 723 x00 011 Rev E, 2018-05-14 | [wurth-632723.evidence.md](wurth-632723.evidence.md) |
| `632723300011` | `usb::connectors::we_632723::USB_C_WE_632723300011` | [Wurth Elektronik][product-connectors-we_632723_16mm], 632723300011 Rev 002.000, 2023-07-14 | [wurth-632723.evidence.md](wurth-632723.evidence.md) |

### PDF handling

Keep the seven additional USB drawings as linked evidence under
LIBRARY.md section 2, condition 3. The package with these PDFs would
exceed 27,288,503 bytes. Run tools/datasheet_ship.py on lib/usb
with all seven candidate files together to reproduce the decision.
Keep previously shipped PDF files unchanged.


### Copies read

The publisher links above may serve newer revisions. Where the
manufacturer download was unavailable, the checked PDF is the
manufacturer's drawing from a distributor. Its revision, order table,
layout and dimensions are recorded separately. The SHA-256 belongs
only to the copy in its own row. Check the individual evidence for
the PDF shipping decision under LIBRARY.md section 2.

| Local record | Exact ordering code | PDF and page | SHA-256 of this copy |
|---|---|---|---|
| `amphenol-fci-10132328.evidence.md` | `10132328-10011LF` | [PDF p. 2][copy-product-connectors-afci_10132328_10011lf] | `e189c5cf08be0e8ba316b1003fab1180871edaf190ca76ac3f6766e57a45d25f` |
| `amphenol-musbr-m5c1.evidence.md` | `MUSBRM5C1M0` | [PDF p. 5][copy-product-connectors-amphenol_musbrm5c1m0] | `9d1cdb2d41ab261ed6651e3114bd755f0eefe9c9589a810c9a9616c60deffeed` |
| `molex-105450-201267.evidence.md` | `1054500101` | [PDF p. 2][copy-product-connectors-molex_1054500101] | `d10fdb486be9db5e444cbbb38aff68dbc16c3511d423ad2429b41aa23c9baa2f` |
| `molex-105450-201267.evidence.md` | `2012670005` | [PDF p. 2][copy-product-connectors-molex_2012670005] | `7d0677c9ef856d6c9f4e57fca61d1bd782613893503fea946708b9014c0ef896` |
| `molex-216989-0001.evidence.md` | `216989-0001` | [PDF p. 2][copy-product-connectors-molex_216989_0001] | `21f7c81866854a84d7f38389e366997d51707f791b4e139cf564c4df352bad7c` |
| `wurth-632723.evidence.md` | `632723100011` | [PDF p. 2][copy-product-connectors-we_632723_1mm] | `7450e4aa10f671a53de961039893848d49fb6362a47d2bb8b8127472075cb7bf` |
| `wurth-632723.evidence.md` | `632723300011` | [PDF p. 1][copy-product-connectors-we_632723_16mm] | `4952e5276f64ca0943cdd1b0a062e71c76cae46b964d376cee6eea68a7d80549` |

[product-connectors-afci_10132328_10011lf]: https://www.amphenol-cs.com/product/1013232810011lf.html
[copy-product-connectors-afci_10132328_10011lf]: https://datasheet.lcsc.com/datasheet/pdf/737af2ec9386ba229a6f621cfc030a80.pdf?productCode=C2986930
[product-connectors-amphenol_musbrm5c1m0]: https://www.amphenol-cs.com/product/musbrm5c1m0.html
[copy-product-connectors-amphenol_musbrm5c1m0]: https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/321/PCN-C1409_MUSBR-M_Tail_Length.pdf
[product-connectors-molex_1054500101]: https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/105/105450/1054500101_sd.pdf
[copy-product-connectors-molex_1054500101]: https://www.ic-components.com/files/9e/1054500101.pdf
[product-connectors-molex_2012670005]: https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/201/201267/2012670005_sd.pdf
[copy-product-connectors-molex_2012670005]: https://www.rxelectronics.kr/datasheet/b9/2012670005.pdf
[product-connectors-molex_216989_0001]: https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/216/216989/2169890001_sd.pdf
[copy-product-connectors-molex_216989_0001]: https://www.ic-components.com/files/41/2169890001.pdf
[product-connectors-we_632723_1mm]: https://www.we-online.com/components/products/datasheet/632723100011.pdf
[copy-product-connectors-we_632723_1mm]: https://asset.conrad.com/media10/add/160267/c1/-/en/001898825DS01/tehnicni-podatki-1898825-vgradni-zenski-konektor-vodoraven-smt-632723300011-wuerth-elektronik.pdf
[product-connectors-we_632723_16mm]: https://www.we-online.com/components/products/datasheet/632723300011.pdf
[copy-product-connectors-we_632723_16mm]: https://static.mercateo.com/b5/46120173547f4560a0f07fe7c8fbf31a/pdf/632723300011.pdf?v=181

## Kycon flag receptacle

[Assembly notes and 3D registration](kycon-kusbx-sl-cs1n14-b.evidence.md)
for `usb::connectors::kycon_kusbx_sl_cs1n14_b::USB_C_KYCON_KUSBX_SL_CS1N14_B`. Both files
were checked on 2026-12-18. The public drawing fits the size caps.
This change proposes linked evidence only under LIBRARY.md section 2
because the manufacturer provides the drawing for download without
an identified grant to redistribute it in a registry package.
No third-party CAD, tessellation or extracted geometry ships.

| Order code | File and revision | Source | SHA-256 |
|---|---|---|---|
| `KUSBX-SL-CS1N14-B` | `kycon-kusbx-sl-cs1n14-b.evidence.md`, KUSBX-SL-CS1N14-B A3, ECO 20-018, 2020-07-08, p. 1 | [drawing](https://www.kycon.com/Pub_Eng_Draw/KUSBX-SL-CS1N14-B.pdf) | `947a824618aa4df4e07eacb662696de27509a9fb4786aea1f95f13ec6ffa2806` |
| `KUSBX-SL-CS1N14-B` | KUSBX-SL-CS1N14-B_A.STEP, internal timestamp 2019-10-22, measurements only | [STEP](https://cloud.kycon.com/3D/KUSBX-SL-CS1N14-B_A.STEP) | `a0706bed8ebcc6db841ab7ea76a4c5aeb1bf76f01d9cc7b9ea64543328e7b57e` |

## Charging and hybrid receptacles

Read on 2026-12-18. Both drawings have two sheets. See the linked
records for pin maps, finishing, land tolerances and insertion checks.
The drawings remain external under LIBRARY.md section 2 condition 1.
See [TE copyright](https://www.te.com/en/policies-agreements/copyright.html) and [Amphenol terms](https://www.amphenol-cs.com/terms-conditions).
The new models are original, simplified clearance bodies.

| Order number | File and revision | Source | Drawing SHA-256 |
|---|---|---|---|
| `2479774-1` | `te-2479774-1.evidence.md`, TE Connectivity C-2479774 A, 2024-03-19, sheet 1 | [Drawing](https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocFormat=pdf&DocLang=English&DocNm=2479774&DocType=Customer+Drawing&PartCntxt=2479774-1) | `c2f564e6072113ae1cb817a3c6aee1e20dd68c9e1560f1d3654a54c2914b9780` |
| `10133476-10001LF` | `afci-10133476-10001lf.evidence.md`, Amphenol FCI 10133476 B, 2017-06-13, sheets 1–2 | [Drawing](https://cdn.amphenol-cs.com/media/wysiwyg/files/drawing/10133476.pdf) | `e796c8783bec67ce83688c811322bd675f34672676037163c82b5a5d5904fdfb` |

- [USB charging, nominal 0.80 mm board](te-2479774-1.evidence.md) – `usb::connectors::te_2479774_1::USB_C_TE_2479774_1`.
- [Hybrid, 0.80 or 1.00 mm](afci-10133476-10001lf.evidence.md) – `usb::connectors::afci_10133476_10001lf::USB_C_AFCI_10133476_10001LF`. [Product specification](https://cdn.amphenol-cs.com/media/wysiwyg/files/documentation/gs-12-1351.pdf) p. 1 gives the operating rating.

## Board-edge receptacles

Read 2026-12-18. All three models and land patterns are original
constructions from dimensioned drawings. Check the board and case
together. The through-hole Amphenol needs room in front of the
board. The two mid-mount parts need routed recesses. Use a fixed
placement and a closed board outline in the project's layout.
The two mid-mount parts also require explicit `board_thickness`.

| Order number | Local record | Manufacturer and revision | Drawing SHA-256 |
|---|---|---|---|
| `MUSBRM1C1M0` | [amphenol-musbr-m1c1.evidence.md](amphenol-musbr-m1c1.evidence.md) | [P-MUSBR-M1C1-XX F (EAR 14747), 2019-07-31](https://cdn.amphenol-cs.com/media/wysiwyg/files/drawing/p-musbr-m1c1-xx.pdf) · [distributor file](https://4donline.ihs.com/images/VipMasterIC/IC/AFCI/AFCI-S-A0012930467/AFCI-S-A0013328624-1.pdf) | `61ecb73c01ee1fd32917618eb40fd873bb7d7471d466e481496acd518747474b` |
| `1054550101` | [molex-1054550101.evidence.md](molex-1054550101.evidence.md) | [SD-105455-001 Rev A2, 2018-07-25](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/105/105455/1054550101_sd.pdf) · [distributor file](https://asset.conrad.com/media10/add/160267/c1/-/en/002446901CD00/schakelschema-3035844-molex-1054550101-usb-type-c-bus-1-stuks.pdf) | `d313aba4ccdf1ac6f974a0a5bafb7cfffe1402f9382aa863372ae04425a49959` |
| `UJ31-CH-3-MSMT-TR-67` | [samesky-uj31.evidence.md](samesky-uj31.evidence.md) | [UJ31-CH-3-MSMT-TR-67 Rev 1.07, 2024-09-12](https://www.sameskydevices.com/product/resource/uj31-ch-3-msmt-tr-67.pdf) | `58043f36e9c2a9ca2e43a83b314e593257cef4d424edc5874a0603b6c4e94d0c` |

The manufacturer PDF endpoints for Amphenol and Molex were
unavailable to direct download. Read distributor-hosted copies
of the manufacturer's drawings from 4D Online and Conrad.
The 4D document path is recorded without the distributor's query
key. Use the manufacturer's link if the distributor asks for a
session. The hashes cover the copies read, including the original
PDF linearization in the Amphenol file. Compare both sheets and
the title blocks, in particular the M1C1 routing changes in F
and the two tab options of SD-105455-001. The drawings cover
two sheets each. See the Same Sky record for the six-page data
sheet and the pages used.

Keep Amphenol's drawing external under LIBRARY.md section 2
condition 1, per its title block and the [manufacturer terms](https://www.amphenol-cs.com/terms-conditions).
The two remaining PDF files total 973,254 bytes. The package
before adding them already exceeds the 27,288,503 byte reference
in condition 3. None of the three imports a vendor model.
The mounting tab axes define the span of the illustrated rigid
bodies for the mid-mount parts. Leave room beyond those axes
for bends and joints.

## Amphenol 12402076E512A

Read on 2026-12-18 for [12402076E512A](https://www.amphenol-cs.com/product/12402076e512a.html).
The local [drawing and seating record](amphenol-12402076.evidence.md)
documents the registered locator row, shell reservation and 20 V limit.
The [manufacturer's terms](https://www.amphenol-cs.com/terms-conditions)
restrict reuse. Keep the following originals outside the package.

| Source | Revision and use | SHA-256 |
|---|---|---|
| [Customer drawing](https://cdn.amphenol-cs.com/media/wysiwyg/files/drawing/c12402076.pdf) | 12402076 rev 1, 2021-03-07, sheets 1–2, body, contacts, PCB and suffix | `682903fa6ed81188832e4590340a7a247471184e57c2a1d6c8e07e066f832399` |
| [Product specification](https://cdn.amphenol-cs.com/media/wysiwyg/files/documentation/susb013.pdf) | SUSB013 C, HK11682, 2023-06-13, p. 3 section 3.3 | `60dd77cbc227c3b99fa58a682e1dbc1e93174584d21437dbf4c65e7437614188` |
| [CAD archive](https://cdn.amphenol-cs.com/media/wysiwyg/files/3d/sc12402076.zip) | Retrieved 2026-12-18, post and contact registration only | `0b582eae827ba31cf761f5ac09a80272eebdf507ae94205be9fbb07f64c54bb9` |
| `C12402076_1.stp` | Member of the same archive, dated 2021-02-26 | `84f5399400c769a01a57e1bcdb4b468d6e4a0f373f835d6252f7d8309c3e66fe` |

## TE Connectivity 2345986-1

[Product page](https://www.te.com/en/product-2345986-1.html).
Checked on 2026-12-18. Keep the originals outside the package under
[TE copyright](https://www.te.com/en/policies-agreements/copyright.html).
See [contact mapping, continuous plated routes and limits](te-2345986-1.evidence.md).

| Source | Revision and use | SHA-256 |
|---|---|---|
| [TE customer drawing](https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocFormat=pdf&DocLang=English&DocNm=2345986&DocType=Customer+Drawing&PartCntxt=2345986-1) · [copy read](https://datasheet.lcsc.com/datasheet/pdf/c53668a789e0372e3cf62e57e98ad62b.pdf?productCode=C5382687) | C-2345986 rev C, 2022-08-19, sheet 1 package and PCB, sheet 2 packaging. Hash of the copy read 2026-12-17 | `101ad3fe26834d44d59b01b4017eafcfd4c06b211f76ea3b53cfe4d9d9361b5d` |
| [Product specification](https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocFormat=pdf&DocLang=English&DocNm=108-115153&DocType=Specification+Or+Standard&PartCntxt=2345986-1) | 108-115153 rev C, 2022-06-29, section 3.3 and product list, retrieved 2026-12-18 | `c9032e7fccfb4e2732f3dea4160d05de31521d27605c79790cb3921ec6ddb941` |
| [TE customer view archive](https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocFormat=3d_stp.zip&DocLang=English&DocNm=CVM_2345986-1&DocType=Customer+View+Model&PartCntxt=2345986-1) | CVM 2345986-1, retrieved 2026-12-18. Nominal interface measurements only | `be2c817296e28f70d8b32a89c4b28803821a2106386c530f71bc04015662012e` |
| STEP in that archive | Customer view for the exact SKU | `5063abf1acb20aca4acf8198cee33f78c64c2dcbaf2d13943019eb3fecf16d0e` |
