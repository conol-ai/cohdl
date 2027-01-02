# Fuse source manifest

Created 2026-11-25 (fuse 0.1.0). Entries ending in `.evidence.md` are
repository-authored evidence records; their SHA-256 values identify
manufacturer PDFs that are not redistributed here.

| Local file | Covered exact MPN | Document version/date | Source | SHA-256 |
|---|---|---|---|---|
| `littelfuse-451.evidence.md` | Littelfuse `0451.500MRL`, `0451001.MRL`, `0451002.MRL`, `0451003.MRL`, `0451004.MRL` | NANO2 451/453 Series, revised 09/10/15, 4 pages | Littelfuse (PDF served by LCSC for C3099, see the record) | `ade583d66dc303591035fa92a9f3874828f567f59a3cb4f5d24984c3de96ea87` |
| `bourns_sf0603f.evidence.md` | Bourns `SF-0603F050-2`, `SF-0603F100-2`, `SF-0603F250-2`, `SF-0603F300-2` | REV. L 04/21 (p. 4), 5 pages | [Bourns SF-0603F Series](https://www.bourns.com/docs/product-datasheets/sf0603f.pdf), retrieved 2026-12-28 | `e3e35aa49dc424601df3946fecb6c3372227787b72e8e1978d874713162263f5` |
| `littelfuse-466.evidence.md` | Littelfuse `0466.125NRHF`, `0466.375NRHF`, `0466.750NRHF`, `0466004.NRHF` | GD 06/21/23, 3 pages | [Littelfuse 466](https://www.littelfuse.com/assetdocs/fuse-466-datasheet?assetguid=DBE9BCD7-6072-4ADF-BF5B-D33E52A6B90F), read 2027-01-02 | Online reference |
| `littelfuse-466.evidence.md` | `0466.125NRHF`, `0466.375NRHF`, `0466.750NRHF`, `0466004.NRHF` | GD 06/21/23 | [Reading copy](https://cdn.promelec.ru/upload/items/2023/07/24/466-Series_LittelFuse_.pdf) | `4b8dde921b95ab5ee2a7ac81e609c97c0fda5c7e710724bafa07839ee96993da` |
| `littelfuse-468.evidence.md` | Littelfuse `0468.500NRHF`, `0468001.NRHF`, `0468003.NRHF` | GD 11/24/22, 3 pages | [Littelfuse 468](https://www.littelfuse.com/assetdocs/fuse-468-datasheet?assetguid=6b7857dc-f79c-4aae-8bcc-a9ef11ddef09), read 2027-01-02 | Online reference |
| `littelfuse-468.evidence.md` | `0468.500NRHF`, `0468001.NRHF`, `0468003.NRHF` | 12/13/18, geometry comparison | [Reading copy](https://datasheet.octopart.com/0468001.NR-Littelfuse-datasheet-138896686.pdf) | `54b098b7d1e922e4d80a5d3729fe6f5957c2d13bef691b63639ef3771b5e82fb` |
| `littelfuse-1206l.evidence.md` | Littelfuse `1206L005/60WR`, `1206L020/30YR`, `1206L035/30WR` | GD 02/26/24, 5 pages | [Littelfuse 1206L](https://www.littelfuse.com/assetdocs/resettable-ptcs-1206l-datasheet?assetguid=2b6a1515-d4ee-4c83-8bd4-152b4901b8f5), read 2027-01-02 | Online reference |
| `littelfuse-1206l.evidence.md` | `1206L005/60WR`, `1206L020/30YR`, `1206L035/30WR` | GD 02/26/24 | [Reading copy](https://static.chipdip.ru/lib/544/DOC053544626.pdf) | `eb86adcfd0e198637502741e31214d87a806d4d5a61bf50f59c2ff69ad1291f1` |

## Inventory in `fuse` 0.2.5

This candidate has **33 devices, 33 primary parts and six footprints**.
The 23 existing parts retain their ratings and lands. The ten additions
have no supplier bindings. Each new checksum above is
for the linked evidence record's reading copy, never an inferred checksum
of a later edition.

### Littelfuse 1206 chip protection

| Service | Allowed selection | Reading notes |
|---|---|---|
| Fast acting | Four explicit NRHF orders with 125, 63 or 32 V limits | [466 ratings and forming the reflow land](littelfuse-466.evidence.md) |
| Time delay | Three explicit NRHF orders at 63 or 32 V | [468 opening times and infrared pattern](littelfuse-468.evidence.md) |
| Resettable PPTC | 50, 200 or 350 mA hold at 20 °C in still air | [1206L temperature, fault and packaging limits](littelfuse-1206l.evidence.md) |

Select the full order code. Never infer a packing suffix from a base
code or change NR to NRHF on an existing order. Keep the 466 and 468
part designations distinct even though their reflow copper is alike.
Each uses a 1.14 mm terminal land and a 1.52 mm gap. That makes a
3.80 mm span. Review the 0.01 mm difference from the separate 3.81 mm
dimension before fabrication. The 1206L uses a different reflow pattern.

The 466 and 468 implement `Fuse` and carry `current_rating`. Only the
1206L implements `ResettablePptc`. Its `hold_current` and `trip_current`
describe two different conditions. D001 checks `voltage_rating`. It does
not determine operating current, fault interruption, clearing time, PPTC
temperature rise or circuit suitability.

### Bourns SF-0603F

The [SF-0603F evidence record](bourns_sf0603f.evidence.md) maps each
order to the electrical table on p. 1. The 50 VDC group ends at F050.
The 32 VDC group starts at F063. Page 3 identifies the fast-acting
code `F` and the `-2` packing suffix (5,000 per 7-inch reel). Each order
has its own device and primary part, with no alternate or supplier binding.

| Part in `fuse` | Bourns order | Rated current | Rated voltage | Interrupting rating |
|---|---|---:|---:|---|
| `FUSE_BOURNS_SF_0603F050_2` | `SF-0603F050-2` | 0.50 A | 50 VDC | 50 A at 50 VDC |
| `FUSE_BOURNS_SF_0603F100_2` | `SF-0603F100-2` | 1.00 A | 32 VDC | 50 A at 32 VDC |
| `FUSE_BOURNS_SF_0603F250_2` | `SF-0603F250-2` | 2.50 A | 32 VDC | 50 A at 32 VDC |
| `FUSE_BOURNS_SF_0603F300_2` | `SF-0603F300-2` | 3.00 A | 32 VDC | 50 A at 32 VDC |

At 25 °C the fuse carries its rated current for at least four hours
and clears within 60 seconds at twice that current (pp. 1, 4).
`current_rating` holds the rated current. D001 compares an annotated
net voltage with `voltage_rating` and cannot distinguish AC from DC.
The sheet gives no AC rating. Check prospective fault current against
the interrupting rating at the stated DC voltage. Assess pulse energy,
clearing time and thermal derating separately (pp. 2–3).

All four orders use `FP_BOURNS_SF0603F`. The recommended layout on
p. 2 gives a nominal 2.10 mm span and 0.80 mm gap. The two rectangular
0.65 × 0.90 mm lands sit at x = ±0.725 mm, y = 0. The ends are
interchangeable. In top view the library assigns A to pad 1 on the
left and B to pad 2 on the right. The body mark indicates current.

### Bourns document review

The SF-0603F PDF is represented by an evidence record. The size check in
LIBRARY.md §2 reports `ships` for the 270,000-byte PDF under conditions
2–4. Redistribution permission remains unconfirmed. The disclaimer on
p. 5 does not establish an explicit prohibition under condition 1.
Before release, the package maintainer must resolve redistribution
and decide whether to include the PDF or document an exception here.
No exception has been approved.

## 451 family

Every 451 fuse has the same two terminals on the same land. Each rating
has a separate device with its own `current_rating`. A fuse of one rating
is never an alternate of another.

| Device | Rating | Member included (part: MPN, LCSC candidate, snapshot stock) |
|---|---|---|
| `Fuse_451_0A5` | 0.5 A, 125 V | `FUSE_451_0A5`: `0451.500MRL`, C142836, 15,355 |
| `Fuse_451_1A` | 1 A, 125 V | `FUSE_451_1A`: `0451001.MRL`, C3099, 8,019 (11,642 on the part page, 2026-11-25) |
| `Fuse_451_2A` | 2 A, 125 V | `FUSE_451_2A`: `0451002.MRL`, C99547, 23,916 |
| `Fuse_451_3A` | 3 A, 125 V | `FUSE_451_3A`: `0451003.MRL`, C13982, 38,916 |
| `Fuse_451_4A` | 4 A, 125 V | `FUSE_451_4A`: `0451004.MRL`, C27515, 20,383 |

- **Pins.** The sheet numbers no terminal and marks no polarity. The
  devices name the terminals `A` (pad 1) and `B` (pad 2), implement std's
  `TwoTerminal`, and take the designator "F" from this package's `Fuse`
  trait.
- **Values.** The ratings table is in the evidence record, with pages.
- **Left out.** The other ratings of the series. Many are well stocked
  (5 A C48467, 8 A C142876, 10 A C44479, 15 A C44480, 20 A C178980, and
  0.25 A C151116, in the snapshot); they were not requested, and the
  rows above 4 A have not been read. The 453 series (silver-plated caps)
  is not modelled.
- **Adding a rating.** Read its row on page 2 (voltage and interrupting
  rating change above 8 A in the snapshot's descriptions, so read them,
  do not copy 125 V), build the MPN from the amp code, and add one
  device with its `current_rating` and `voltage_rating` and one part. The
  land does not change.

### Land

`FP_LITTELFUSE_NANO2`: the sheet's "Recommended pad layout" (page 4), two
1.96 x 3.15 mm lands.

- **One rounding choice.** The drawing gives 1.96 mm lands, 2.95 mm
  between them and 6.86 mm overall, which do not add up (6.87). The land
  keeps the land size and the overall dimension: centres at +/-2.45 mm, a
  2.94 mm gap.
- **Coordinates.** The part lies along x. It is symmetric, so there is no
  mirroring question and no pin 1 or polarity mark.
- **Courtyard.** 7.4 x 3.7 mm: 0.27 mm beyond the 6.86 mm copper in x and
  0.275 mm beyond the 3.15 mm copper in y; it contains the 6.30 x 2.94 mm
  maximum body.

### LCSC part numbers (not bound)

No part here carries a `supplier lcsc` clause: a binding needs a row in
`tools/sourcing_data/lcsc_map.json` and a frame row with reviewed evidence
in `tools/sourcing_data/jlc_frames.json`, and neither exists. The candidate
numbers and stock are from the local jlcparts snapshot of 2026-11-25, which
has no manufacturer field; the part pages were not read, except C3099, read for its datasheet link. The preview
board input and build for these candidates is
`tools/frame_boards/demand-batch-2/`; it has not been previewed.

## 154 OMNI-BLOK

The [154 record](littelfuse-154.evidence.md) gives fourteen protected
assembly orders, each with its installed element series, current code
and catalogue cross-check. It links the manufacturer documents and both
older layout copies. Compare p. 2 of the two older prints with the
dimensions in GD.11/24/23. The nominal gap follows the outer span and
pad length. The body height and service clearance remain under review.

The manufacturer PDF endpoints returned HTTP 403 to direct binary
retrieval on 2026-12-28. Manufacturer pages were read through their
online PDF text. The record names each separate manufacturer's sheet
as served by LCSC, with file size, page count and SHA-256. Those
files were checked for identity and revision and the relevant pages
rendered for dimensional review. No hash is attributed to the online
text. The reading copies support this candidate. Confirm the current
controlled drawings or an authorized source before publication.

Keep just the local records. [Littelfuse Website Terms of Use](https://www.littelfuse.com/en/legal/website-terms-of-use)
restrict public distribution without prior written consent
(LIBRARY.md §2, condition 1). No manufacturer PDF or CAD file is
included. The written tables record engineering checks on these orders.
