# Fuse source manifest

Created 2026-11-25 (fuse 0.1.0). Entries ending in `.evidence.md` are
repository-authored evidence records; their SHA-256 values identify
manufacturer PDFs that are not redistributed here.

| Local file | Covered exact MPN | Document version/date | Source | SHA-256 |
|---|---|---|---|---|
| `littelfuse-451.evidence.md` | Littelfuse `0451.500MRL`, `0451001.MRL`, `0451002.MRL`, `0451003.MRL`, `0451004.MRL` | NANO2 451/453 Series, revised 09/10/15, 4 pages | Littelfuse (PDF served by LCSC for C3099, see the record) | `ade583d66dc303591035fa92a9f3874828f567f59a3cb4f5d24984c3de96ea87` |
| `bourns_sf0603f.evidence.md` | Bourns `SF-0603F050-2`, `SF-0603F100-2`, `SF-0603F250-2`, `SF-0603F300-2` | REV. L 04/21 (p. 4), 5 pages | [Bourns SF-0603F Series](https://www.bourns.com/docs/product-datasheets/sf0603f.pdf), retrieved 2026-12-28 | `e3e35aa49dc424601df3946fecb6c3372227787b72e8e1978d874713162263f5` |

## Inventory in `fuse` 0.2.4

This candidate adds four Bourns SF-0603F fast-acting thin-film fuses. The five
Littelfuse 451 parts and fourteen 154 assemblies retain their devices,
ratings and footprints. The package now has **23 devices, 23 exact
parts and three footprints**.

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
