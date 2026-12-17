# `opto` — photocouplers

Two devices and two parts so far: Sharp's `PC817X1NSZ1B` on
`dip::DIP4P254X762X460N`, and Everlight's `EL357N-G` on the package's own
`SOP4P254X700X200N`.

## The family model

A four-pin transistor-output photocoupler is one outline and one pin map: 1
anode, 2 cathode, 3 emitter, 4 collector (Sharp `PC817XxNSZ1B` page 2,
"Internal Connection Diagram"; Everlight `EL357N-G` page 1, "Pin
Configuration"). The device carries that map and nothing about the maker, so a
second maker's part joins the device that matches its ratings and differs only
in its footprint and its ordering code.

- **One device per output type and per barrier rating, not per grade.** A
  Darlington, a TRIAC or a photovoltaic gate driver is a different device. So
  is the same phototransistor at a different isolation voltage: the DIP part
  here is 5kV rms, the SOP part 3750V rms, and they are `Optocoupler_NPN_5KV`
  and `Optocoupler_NPN_3750V` rather than one device with one of the two
  numbers. Gain ranks are *not* devices: the ordering table (Sharp page 5,
  Everlight page 3) is one part number per current transfer ratio band, and a
  design that has not been shown to accept a lower band does not get it as an
  alternate.
- **The package is the orientation.** There is no body band: pin 1 is marked
  (a dimple on the Everlight outline, page 7), and the four-pad land is
  180°-symmetric, so the mark carries orientation rather than a keyed fit.
  That is why the devices name their pins Anode, Cathode, Emitter and
  Collector rather than leaving them as 1 to 4.
- **Two ratings, two meanings.** `isolation_voltage` is the barrier's rating
  (5kV rms for one minute at 40-60% RH, Sharp page 4; 3750V rms, Everlight page
  2) and `collector_emitter_voltage` is 80V on both. Neither is a supply rail.

## What is in it

| Part | MPN | Device | Land |
|---|---|---|---|
| `OPTO_SHARP_PC817X1NSZ1B` | `PC817X1NSZ1B` | `Optocoupler_NPN_5KV` | `dip::DIP4P254X762X460N` |
| `OPTO_EVERLIGHT_EL357N_G` | `EL357N-G` | `Optocoupler_NPN_3750V` | `SOP4P254X700X200N` |

No `supplier lcsc` clause on either: the 2026-10-30 catalogue snapshot has no
entry for these ordering codes, and a binding needs a frame-board row plus an
orientation reading, not an inference from a similar part.

The evidence records for both sheets, their hashes and their page numbers are
`sharp-pc817x.evidence.md` and `el357n-g.evidence.md`, beside the vendored PDFs
of the same names. The `dip` package draws its DIP-4 land from page 2 of the
Sharp document; the SOP-4 land is Everlight's own recommended layout from page
7 and lives in this package (`src/footprints.cohdl`), because no land package
in the library covers that lead form and the vendor's copper is specific to
this part. Both cite the document by URL and hash rather than keeping a second
copy.

| Document | MPN | Source | Link | SHA-256 |
|---|---|---|---|---|
| `sharp-pc817x.pdf` | `PC817X1NSZ1B` | Sharp "Photocoupler PC817XxNSZ1B Series", sheet OP18002EN, 14 pages; PDF created 2018-02-07, modified 2025-08-18 | <https://global.sharp/products/device/lineup/data/pdf/datasheet/PC817XxNSZ1B_e.pdf> (retrieved 2026-12-01) | `04c5dfe12e1140687ec47236af43378758d2b84e2195cdf498cba06646b672f2` |
| `el357n-g.pdf` | `EL357N-G` | Everlight "4 PIN SOP PHOTOTRANSISTOR PHOTOCOUPLER, EL357N-G Series", DPC-0000014 Rev. 6, 11 pages; PDF created 2014-06-05 | <https://www.everlight.com/wp-content/plugins/ItemRelationship/product_files/pdf/EL357N-G.pdf> (retrieved 2026-12-02) | `8c2802c40fbe95b1a2da3c773ea7c4710ef5b8a018f74e67b0e8057dddb302e1` |

**Where `el357n-g.pdf` comes from, and what it is not.** The vendored file is
Everlight Electronics' own current download, unmodified. On 2026-12-17 the
manufacturer's URL above answered `HTTP 200` with 556,428 bytes whose SHA-256 is
`8c2802c40fbe95b1a2da3c773ea7c4710ef5b8a018f74e67b0e8057dddb302e1`, identical
to the copy in this directory, so anyone can check the copy's provenance by
downloading it again. The publisher marks every page "Copyright © 2010,
Everlight All Rights Reserved. Release Date : June 5, 2014. Issue No:
DPC-0000014 Rev. 6", and the footer reads "Lifecycle Phase: Preliminary". Page
1 also carries a CONFIDENTIAL watermark. It is a vector graphic rather than
text, so a text extraction such as `pdftotext` does not return the word; look
at the rendered page. The document is publicly downloadable from the
manufacturer, but it is not public-domain and not under an open licence: the
manufacturer marks it confidential and preliminary. This package redistributes
it unmodified, for part identification only, and that grants no right in it.

## The next part

Take the same steps as any other family: read the maker's own sheet, check that
its pin map is one of these devices' (a different output is a different device,
and so is a different barrier rating), and give it its own footprint if the
lead form differs.

The two lead forms covered here are the through-hole DIP (`dip`) and the
low-profile SOP with 2.54mm pitch and a 7.00mm span (this package). Sharp's gullwing
ordering code (`…IP1B`) is *not* covered: its sheet recommends 2.2 x 1.7mm pads
across an 8.2mm span, which is wider copper than the SOP-4 land and a
different drawing from Everlight's, so it needs its own footprint rather than a
borrowed one. The pads are close enough in pitch and span to look
interchangeable, which is exactly why the difference is worth writing down.

## Datasheet digests

A digest indexes one document by page (schema `pdf-digest/1`, `docs/pdf-digest.md` in the CoHDL repository). A draft has not been checked against its document by a person and is never served as a source of values. This one is a draft created on 2026-12-08, when the document first shipped without one.

| Digest | Document | Status |
|---|---|---|
| `el357n-g.digest.md` | `el357n-g.pdf` | draft |
| `sharp-pc817x.digest.md` | `sharp-pc817x.pdf` | draft |
