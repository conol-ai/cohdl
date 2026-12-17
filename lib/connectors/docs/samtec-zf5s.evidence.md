# Samtec ZF5S horizontal bottom-contact sockets

## Evidence read on 2026-12-16

The tube-pack order codes are `ZF5S-10-01-T-WT`, `ZF5S-20-01-T-WT`,
`ZF5S-40-01-T-WT`, `ZF5S-50-01-T-WT`. The order key on assembly sheet 1 gives lead style 01,
matte tin T and weld tabs WT. Blank packaging selects tubes. These four parts
have no pickup pad. The catalogue confirms bottom contact for -01.

- `ZF5S-10-01-T-WT`, `ZF5S-20-01-T-WT`, `ZF5S-40-01-T-WT`, `ZF5S-50-01-T-WT` [Assembly AA, sheets 1 and 4, original drawing date 2011-01-20, revision date not printed](https://suddendocs.samtec.com/prints/zf5s-xx-xx-x-wt-x-xx-mkt.pdf) (SHA-256 `d93cba08f5dcb2f04ff9b41c63a7440cad29055f8eb0bba76e4cb36b1b59d14e`).
- `ZF5S-10-01-T-WT`, `ZF5S-20-01-T-WT`, `ZF5S-40-01-T-WT`, `ZF5S-50-01-T-WT` [PCB and stencil layout E, 2023-04-27, ECN-454789](https://suddendocs.samtec.com/prints/zf5s-xx-xx-xx-wt-xx-footprint.pdf) (SHA-256 `3ef3ea3fdbcb8ec552f3d63bfc1d84a66424ff44da8f05b3f548995a73401da4`).
- `ZF5S-10-01-T-WT`, `ZF5S-20-01-T-WT`, `ZF5S-40-01-T-WT`, `ZF5S-50-01-T-WT` [FJH/ZF5S catalogue F-226, no release date printed](https://suddendocs.samtec.com/catalog_english/fjh.pdf) (SHA-256 `38672a0aec750aca1106ae9d84ebd466d5c9f69d72f5413030c7638419b3d80d`).
- `ZF5S-10-01-T-WT`, `ZF5S-20-01-T-WT`, `ZF5S-40-01-T-WT`, `ZF5S-50-01-T-WT` [ZF5S/FJH product specification E, 2021-11-03](https://suddendocs.samtec.com/productspecs/zf5s.pdf) (SHA-256 `865c7db9dc15f9cb61cc059477ace394f7ae50e25a0bca1669e9f4e67f41f05a`).

Both drawings require prior written consent for reproduction under
their proprietary notices (LIBRARY.md section 2, condition 1). The
catalogue and specification would exceed the 27,288,503-byte package
budget for adding PDFs (condition 3). Their SHA-256 digests identify
the documents checked.

## Electrical and assembly scope

Assembly Fig. 1 identifies contact 01 at the left of the top view.
P1 through PN address the cable. The two independent WT lands retain
the housing. Do not assume continuity between them or use them for data.
The slot faces +Y. Leave clearance for the flex, its bend and the open
cam beyond the closed outline. Use the 0.30 mm stiffened flex end in
layout E p. 3 with the conductive side down.

Specification E p. 2 gives 1.8 A with **one contact powered**. Do not
apply that number simultaneously across the row. The specification
states -55 to +80 °C. Catalogue F-226 lists +105 °C for the socket.
Confirm service conditions above +80 °C for the intended assembly.
No system working-voltage or safety classification is inferred.

## Drawing checks

All dimensions in mm. The PCB pattern is layout E p. 1 Fig. 1. Origin
at the midpoint of the weld tabs. The two pads measure 2.24 × 3.12 and
are separated by 0.50N + 2.794 from centre to centre. Each contact
measures 0.30 × 1.60 at y = -1.98 on 0.50 pitch.

| N | First / last contact X | Weld-tab X | Cam width B REF | Coplanarity limit |
|---:|---|---|---:|---:|
| 10 | -2.25 / +2.25 | ±3.897 | 10.65 | 0.10 |
| 20 | -4.75 / +4.75 | ±6.397 | 15.65 | 0.10 |
| 40 | -9.75 / +9.75 | ±11.397 | 25.65 | 0.15 |
| 50 | -12.25 / +12.25 | ±13.897 | 30.65 | 0.15 |

Sheet 4 Table 2 explicitly lists -10 with A = 4.50 and -50 with
A = 24.50. Only the row of N contacts carries signals. Both weld tabs
stay separate on all four sockets. The 10-way socket has ten contacts
plus two tabs. The 50-way socket has fifty contacts plus two tabs.

The closed cam ends at y = 3.25. Layout E note 3 applies its PCB-edge
instruction to style 02 only. The assembly drawing gives a 5.67 reference
depth from the 4.82 body and 0.85 tails. Layout E gives a 5.66 outline.
The courtyard covers both plus the contacts and pin-one marker.

Fig. 3 on layout E p. 2 matches the copper aperture sizes and calls for
a 0.15 stencil. The general product specification E p. 8 section 6.3
mentions 0.13. Check the intended stencil with the assembler, especially
for the 40- and 50-way parts. Neither thickness is encoded in the footprint.
