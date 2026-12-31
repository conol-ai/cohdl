# Trimmer sources

## Full-track voltage on RV orders

Use the `RV_*` names for the checked catalog values. In this unpublished
0.1.0 candidate the Bourns orders bind to fixed style and resistance
combinations. The device name in a netlist or API query therefore changes
even where the working voltage stays the same. The original one-argument
Bourns generics remain available for source compatibility. **They bypass
the power-derived limit.** Their rating is the family ceiling even for
very small resistance arguments. No catalog order uses that path.

The following are manufacturer values for the selected styles. Bourns
page 1 gives tolerance and Power Rating, including the element ceiling.
The last column locates the resistance codes. For Vishay use the linear
law on pp. 2–3, including both per-row limits on p. 3.

| Series | Standard tolerance | Rated mW at °C | Zero at °C | Element V | Resistance table page |
|---|---:|---:|---:|---:|---:|
| 3006P | ±10% | 750 at 70 | 125 | 400 | 2 |
| 3059Y | ±10% | 1000 at 70 | 150 | 400 | 1 |
| 3223W | ±20% | 125 at 70 | 150 | 200 | 2 |
| 3224G/J/W/X | ±10% | 250 at 85 | 150 | 300 | 2 |
| 3266P/W | ±10% | 250 at 70 | 125 | 300 | 2 |
| 3296P/W/X/Y/Z | ±10% | 500 at 70 | 125 | 300 | 1 |
| 3314G | ±20% | 250 at 70 | 125 | 300 | 6 |
| TSM4YL | ±10% | 250 at 85 | 150 | 300 | 3 |

For these orders, `element_voltage_limit` preserves the printed ceiling.
The library derives `voltage_rating` for an unloaded track between 1 and 3
at the rated temperature. Take the minimum of the ceiling and
√(rated watts × nominal ohms). For TSM4YL also include
`max_working_voltage` and `max_element_current` × nominal ohms.
Round down once to whole mV. No full-track current is specified in the
selected Bourns tables. For example, 3223W at 100 ohms gives
√12.5 V ≈ 3.535534 V, hence 3535 mV. These are derived screening values.

D001 compares **each annotated net** on any contact to this single value.
It does no subtraction. With one end grounded it flags an annotated
positive rail above the limit. Two ends at 5 V on that 3223W can both
trigger despite zero track drop. Floating or unannotated ends, divider
segments, loaded taps and wiper current require independent analysis.
Check V²/R and V/R at minimum actual resistance, including tolerance and
drift. Apply temperature derating, check local I²R over the travel and
allow margin for faults. A pass cannot establish safe operation.

### Offline recheck

The private copies checked here are under `inputs/trackguard/doc/`,
`bournsNNNN.pdf` by series and `vishay-tsm4.pdf`. All eight SHA-256
values match the source rows below and `inputs/trackguard-docs.sha256`.
Seven adjacent `.pdf.source.json` records give the capture URLs. The
3314 attribution comes from the existing evidence and matching digest.
These copies were read locally without fresh authentication. Redistribution
rights remain unestablished. The original capture paths below are retained
for provenance.

## 3314G

[bourns3314.evidence.md](bourns3314.evidence.md) covers Bourns
3314G-1-101E, 3314G-1-102E, 3314G-1-103E, 3314G-1-201E, 3314G-1-502E
and 3314G-2-501E. See its inventory for the slot, land and resistance.

The supplied copy of [Bourns 3314](https://www.bourns.com/data/global/pdfs/3314.pdf)
is Rev. 07/24 (July 2024, day unspecified), seven pages, 348094 bytes,
SHA-256 `dbc1069b1f0b3adf3a45fa3cefede304ab7898b223724f6190234b5ec142d59b`.
The source record dates the capture to 2026-12-24. The offline source
policy for this addition excludes external PDFs from the repository,
a LIBRARY.md section 2 exception by project direction. No vendor
redistribution ruling is inferred. Only drawing dimensions were used.
No external CAD was supplied or retrieved.

## Multiturn additions

The following inventories map every order string to its source and land.
Both supplied copies have three pages. Page 1 gives ratings, the circuit
and the style drawings. Page 2 gives the revision, order key, resistance
codes and packing. Page 3 is a disclaimer. Revision days are unspecified.

| Local evidence | Manufacturer URL from capture | Revision | Bytes | SHA-256 of supplied PDF |
|---|---|---|---:|---|
| [3223W](bourns3223.evidence.md) | [3223](https://www.bourns.com/docs/product-datasheets/3223.pdf) | 06/24 | 154527 | 84c0b269d26e0f4954b253c79bce9ab0142f1f4085ef2643a3cd8822a3cfc72a |
| [3224G, J, W, X](bourns3224.evidence.md) | [3224](https://bourns.com/docs/product-datasheets/3224.pdf) | 10/26 | 579144 | db9857638bb6b03425845240eae443275aefa8ee758e77ace54ed96aa464f931 |

Offline inputs were `inputs/phase2/doc/bourns3223.pdf` and
`inputs/phase2/doc/bourns3224.pdf`. The adjacent `.pdf.source.json`
records report capture on 2026-12-24 UTC. File sizes, hashes, document
titles, pages and drawings were checked locally. The URLs are recorded
provenance only. No fresh retrieval or authentication of originals was
performed. Under the project exception to LIBRARY.md section 2, the PDFs
remain private because redistribution permission is unestablished.
No external CAD was used. Inventory IDs come from the trimchip rows of
`inputs/phase2/phase2.json` (SHA-256
`bf33e8ce4eee9d32b3fea75cdfc00fce88608f50cb358ea47e49611867da9618`).
They identify demand only. No supplier, stock or interchangeability claim
is implied. The unpublished 0.1.0 candidate retains all six 3314G orders.

### Using the 3223 and 3224 ratings

The three passive contacts require an explicit connection or nc. Viewed
from the driver, clockwise rotation moves wiper 2 toward CW end 3, away
from CCW end 1 (both circuit symbols, p. 1). The wiper idles at the stop.
Both sheets list a 50% (actual total resistance) ±10% wiper setting.
Check the full allowed travel, including start-up and end stops.

D001 uses the nominal limit above. At the quoted power temperature,
check an unloaded divider using differential voltage squared divided by
the lowest total resistance. For a loaded divider, calculate each segment
current at every setting and check each I²R loss, total dissipation and
wiper current. For a rheostat at fixed voltage, reducing the active
resistance increases dissipation. The sheet's absolute minimum resistance
specifies an upper bound on residual resistance at the stop. It supplies
no safe lower bound for this calculation. Obtain segment, wiper and
temperature limits for the application. No linear derating law, universal
5 V suitability or extra margin from insulation test voltages is assumed.

### Assembly conventions

The lands follow p. 1 metric dimensions. Origin is halfway between copper
columns on the wiper centreline, +X right and +Y down in the numbered
top view. Back placement applies the board mirror once. All pads are
rectangular surface lands with default board mask and paste, no drill.
Dot at pin 1, reference above the courtyard, clearances and envelope
simplifications are library choices. Check solder fillets, stencil, mask,
thermal profile, seating, maximum installed height including solder,
driver access and enclosure separately. No tool keepout is enforced.
The STEP solids show plan at nominal and height at the upper limit,
omitting inscriptions, screw, slot, detailed bends and solder. Colour
is illustrative. Never locate a driver from these envelopes.

## Through-hole multiturn trimmers

[3266P/W](bourns3266.evidence.md) and
[3296P/W/X/Y/Z](bourns3296.evidence.md) list the 46 tube orders added
to the unpublished 0.1.0 candidate. Their CERN IDs and exact MPNs come
from the trimtht rows of the same phase2.json identified above. The
order keys establish catalog combinations only. Check availability
with the factory. There are no supplier bindings.

Both three-page offline copies were captured on 2026-12-24 UTC according
to the adjacent .pdf.source.json records. The file sizes, hashes, titles,
revisions, tables, circuit symbols and drawings were checked locally.
Page 3 in each is a disclaimer. URLs identify the recorded endpoints.
No live check or authentication of an original was possible. Under the
project exception to LIBRARY.md section 2, both PDFs remain private
because redistribution rights are unestablished. No CAD or model from
the first three source tiers was supplied. The drawings leave dimensions
open for tier four. See [model status](RELEASE-STATUS.md).

### Circuit and power

Both p. 1 diagrams show three passive terminals. Facing the screw,
clockwise rotation moves wiper 2 toward CW end 3 and away from CCW
end 1. Account for all three even in rheostat use. Both sheets list
a 50% (actual total resistance) ±10% wiper setting and an idling wiper
at the stop. At 70 °C for an unloaded track, check the differential
voltage against both 300 V and sqrt(rated watts × 0.90 × nominal ohms)
before further temperature and application margins. D001 uses nominal
resistance. Insulation and dielectric tests give no operating margin.
Apply the segment, end-stop and wiper checks above. In particular,
the greater of 1% and 2 ohms is an upper limit on residual resistance,
never a guaranteed resistance in series with a load.

### Hole and tolerance budget

Page 1 of each sheet dimensions leads, without specifying a PCB land.
The following dimensions in mm are process choices. Treat drill 1.40
as the requested finished plated bore, ±0.05 after plating. Confirm
compensation with the fabricator. The maximum round sections are
0.46 + 0.03 = 0.49 and 0.51 + 0.03 = 0.54. At minimum bore the radial
clearances are 0.430 and 0.405. With the wiper as datum, allow ±0.25
in each of X and Y for staggered end leads (radial 0.354 rounded up)
plus 0.04 relative hole-pattern error radially. The 0.394 budget also
covers the in-line pitch error, conditional on the leads being straight
and the row aligned. Verify forming, true position, solder fill,
plating, mask, board thickness, tail length and sample insertion before
fabrication. No guarantee for bent leads or additional runout.

Use a square 1 and round 2/3, 2.05 across, through all copper with
both mask openings and no paste. Nominal ring 0.325, 0.30 at maximum
bore before registration and etch loss. Minimum nominal copper gap
along a row is 0.49. The reference above the courtyard and the dot
at the pin 1 end are library marks. Coordinates and driver directions
are local to the component side, X right and Y down. Mirror X before
rotation for bottom placement. The centred rectangular courtyards
reserve space around the pin patterns using the bounds below each
drawing discussion. They do not enforce access, assembly float or
enclosure clearance. Verify all three including the opposite board face.

## Series links by order

Each row names the relevant evidence, covered orders and the recorded
PDF digest. Earlier SMD captures retain their existing provenance.

| Evidence | MPNs | Source | PDF SHA-256 |
|---|---|---|---|
| [bourns3223.evidence.md](bourns3223.evidence.md) | 3223W-1-101E, 3223W-1-102E, 3223W-1-103E, 3223W-1-104E, 3223W-1-105E | <https://www.bourns.com/docs/product-datasheets/3223.pdf> | 84c0b269d26e0f4954b253c79bce9ab0142f1f4085ef2643a3cd8822a3cfc72a |
| [bourns3223.evidence.md](bourns3223.evidence.md) | 3223W-1-201E, 3223W-1-202E, 3223W-1-203E, 3223W-1-204E, 3223W-1-205E | <https://www.bourns.com/docs/product-datasheets/3223.pdf> | 84c0b269d26e0f4954b253c79bce9ab0142f1f4085ef2643a3cd8822a3cfc72a |
| [bourns3223.evidence.md](bourns3223.evidence.md) | 3223W-1-500E, 3223W-1-501E, 3223W-1-502E, 3223W-1-503E, 3223W-1-504E | <https://www.bourns.com/docs/product-datasheets/3223.pdf> | 84c0b269d26e0f4954b253c79bce9ab0142f1f4085ef2643a3cd8822a3cfc72a |
| [bourns3224.evidence.md](bourns3224.evidence.md) | 3224G-1-102E, 3224G-1-103E, 3224G-1-104E, 3224G-1-202E, 3224G-1-203E | <https://bourns.com/docs/product-datasheets/3224.pdf> | db9857638bb6b03425845240eae443275aefa8ee758e77ace54ed96aa464f931 |
| [bourns3224.evidence.md](bourns3224.evidence.md) | 3224G-1-204E, 3224G-1-502E, 3224G-1-503E, 3224J-1-100E, 3224J-1-104E | <https://bourns.com/docs/product-datasheets/3224.pdf> | db9857638bb6b03425845240eae443275aefa8ee758e77ace54ed96aa464f931 |
| [bourns3224.evidence.md](bourns3224.evidence.md) | 3224W-1-101E, 3224W-1-102E, 3224W-1-103E, 3224W-1-104E, 3224W-1-105E | <https://bourns.com/docs/product-datasheets/3224.pdf> | db9857638bb6b03425845240eae443275aefa8ee758e77ace54ed96aa464f931 |
| [bourns3224.evidence.md](bourns3224.evidence.md) | 3224W-1-201E, 3224W-1-202E, 3224W-1-203E, 3224W-1-500E, 3224W-1-501E | <https://bourns.com/docs/product-datasheets/3224.pdf> | db9857638bb6b03425845240eae443275aefa8ee758e77ace54ed96aa464f931 |
| [bourns3224.evidence.md](bourns3224.evidence.md) | 3224W-1-502E, 3224W-1-503E, 3224X-1-101E, 3224X-1-102E, 3224X-1-103E | <https://bourns.com/docs/product-datasheets/3224.pdf> | db9857638bb6b03425845240eae443275aefa8ee758e77ace54ed96aa464f931 |
| [bourns3224.evidence.md](bourns3224.evidence.md) | 3224X-1-104E, 3224X-1-200E, 3224X-1-201E, 3224X-1-202E, 3224X-1-203E | <https://bourns.com/docs/product-datasheets/3224.pdf> | db9857638bb6b03425845240eae443275aefa8ee758e77ace54ed96aa464f931 |
| [bourns3224.evidence.md](bourns3224.evidence.md) | 3224X-1-501E, 3224X-1-502E, 3224X-1-503E | <https://bourns.com/docs/product-datasheets/3224.pdf> | db9857638bb6b03425845240eae443275aefa8ee758e77ace54ed96aa464f931 |
| [bourns3266.evidence.md](bourns3266.evidence.md) | 3266P-1-101LF, 3266P-1-104LF, 3266W-1-100LF, 3266W-1-101LF, 3266W-1-102LF | <https://www.bourns.com/data/global/PDFs/3266.pdf> | 67f55d64639f7ed4f3a321a583c45bfe6fd62a1074eb050fb60a79254d27631e |
| [bourns3266.evidence.md](bourns3266.evidence.md) | 3266W-1-103LF, 3266W-1-104LF, 3266W-1-105LF, 3266W-1-201LF, 3266W-1-202LF | <https://www.bourns.com/data/global/PDFs/3266.pdf> | 67f55d64639f7ed4f3a321a583c45bfe6fd62a1074eb050fb60a79254d27631e |
| [bourns3266.evidence.md](bourns3266.evidence.md) | 3266W-1-203LF, 3266W-1-204LF, 3266W-1-501LF, 3266W-1-502LF, 3266W-1-503LF | <https://www.bourns.com/data/global/PDFs/3266.pdf> | 67f55d64639f7ed4f3a321a583c45bfe6fd62a1074eb050fb60a79254d27631e |
| [bourns3266.evidence.md](bourns3266.evidence.md) | 3266W-1-504LF | <https://www.bourns.com/data/global/PDFs/3266.pdf> | 67f55d64639f7ed4f3a321a583c45bfe6fd62a1074eb050fb60a79254d27631e |
| [bourns3296.evidence.md](bourns3296.evidence.md) | 3296P-1-203LF, 3296W-1-103LF, 3296X-1-503LF, 3296Y-1-100LF, 3296Y-1-101LF | <https://www.bourns.com/PDFs/3296.pdf> | bf6040c7a149986640a90cf501c71d30274d3458294794a74216d714bd9d4ed7 |
| [bourns3296.evidence.md](bourns3296.evidence.md) | 3296Y-1-102LF, 3296Y-1-103LF, 3296Y-1-104LF, 3296Y-1-105LF, 3296Y-1-201LF | <https://www.bourns.com/PDFs/3296.pdf> | bf6040c7a149986640a90cf501c71d30274d3458294794a74216d714bd9d4ed7 |
| [bourns3296.evidence.md](bourns3296.evidence.md) | 3296Y-1-202LF, 3296Y-1-203LF, 3296Y-1-204LF, 3296Y-1-501LF, 3296Y-1-502LF | <https://www.bourns.com/PDFs/3296.pdf> | bf6040c7a149986640a90cf501c71d30274d3458294794a74216d714bd9d4ed7 |
| [bourns3296.evidence.md](bourns3296.evidence.md) | 3296Y-1-503LF, 3296Y-1-504LF, 3296Z-1-101LF, 3296Z-1-102LF, 3296Z-1-103LF | <https://www.bourns.com/PDFs/3296.pdf> | bf6040c7a149986640a90cf501c71d30274d3458294794a74216d714bd9d4ed7 |
| [bourns3296.evidence.md](bourns3296.evidence.md) | 3296Z-1-104LF, 3296Z-1-105LF, 3296Z-1-201LF, 3296Z-1-202LF, 3296Z-1-203LF | <https://www.bourns.com/PDFs/3296.pdf> | bf6040c7a149986640a90cf501c71d30274d3458294794a74216d714bd9d4ed7 |
| [bourns3296.evidence.md](bourns3296.evidence.md) | 3296Z-1-204LF, 3296Z-1-501LF, 3296Z-1-502LF, 3296Z-1-503LF, 3296Z-1-504LF | <https://www.bourns.com/PDFs/3296.pdf> | bf6040c7a149986640a90cf501c71d30274d3458294794a74216d714bd9d4ed7 |
| [bourns3314.evidence.md](bourns3314.evidence.md) | 3314G-1-101E, 3314G-1-102E, 3314G-1-103E, 3314G-1-201E, 3314G-1-502E | <https://www.bourns.com/data/global/pdfs/3314.pdf> | dbc1069b1f0b3adf3a45fa3cefede304ab7898b223724f6190234b5ec142d59b |
| [bourns3314.evidence.md](bourns3314.evidence.md) | 3314G-2-501E | <https://www.bourns.com/data/global/pdfs/3314.pdf> | dbc1069b1f0b3adf3a45fa3cefede304ab7898b223724f6190234b5ec142d59b |

## Long side-adjust trimmers

The private copies of 3006 Rev. 11/26 (November 2026) and 3059 Rev.
07/25 (July 2025) came from `inputs/phase2/doc/`. The adjacent
`.pdf.source.json` records give 2026-12-24 UTC and the URLs below.
Dates are month precision. The bytes, page counts and SHA-256 match
the captures. No live verification or external CAD was used. Per
project direction these records replace PDFs under LIBRARY.md §2
because redistribution rights have not been established.

| Evidence | MPNs | Source | PDF SHA-256 |
|---|---|---|---|
| [bourns3006.evidence.md](bourns3006.evidence.md) | 3006P-1-101LF, 3006P-1-105LF, 3006P-1-202LF, 3006P-1-500LF | <https://bourns.com/docs/Product-Datasheets/3006.pdf> | d7f42e479e6f77505c3913004deae4b265e6f4c945c97207da5f739a40c41793 |
| [bourns3006.evidence.md](bourns3006.evidence.md) | 3006P-1-503LF | <https://bourns.com/docs/Product-Datasheets/3006.pdf> | d7f42e479e6f77505c3913004deae4b265e6f4c945c97207da5f739a40c41793 |
| [bourns3059.evidence.md](bourns3059.evidence.md) | 3059Y-1-101LF, 3059Y-1-102LF, 3059Y-1-103LF, 3059Y-1-104LF | <https://www.bourns.com/data/global/pdfs/3059.pdf> | 82266de20cd40cbb4315d15a8e1edd687fd06893c35e48e604c9f53198b241f7 |
| [bourns3059.evidence.md](bourns3059.evidence.md) | 3059Y-1-201LF, 3059Y-1-202LF, 3059Y-1-203LF, 3059Y-1-204LF | <https://www.bourns.com/data/global/pdfs/3059.pdf> | 82266de20cd40cbb4315d15a8e1edd687fd06893c35e48e604c9f53198b241f7 |
| [bourns3059.evidence.md](bourns3059.evidence.md) | 3059Y-1-254LF, 3059Y-1-501LF, 3059Y-1-502LF | <https://www.bourns.com/data/global/pdfs/3059.pdf> | 82266de20cd40cbb4315d15a8e1edd687fd06893c35e48e604c9f53198b241f7 |

Both drawings dimension round leads without PCB land specifications.
The PTHs below are process choices in mm. Use 3 as the insertion datum
for both dimensioned X spans. Each other pin may differ by 0.25 in X
and the stagger may differ by 0.25 in Y. Allow 0.354 radially plus
0.040 relative hole-pattern error, total 0.394. This assumes straight,
parallel leads with the end row aligned. The fabricator must confirm
the finished hole after plating (±0.05) and relative registration.

| Style | Maximum lead | Finished bore | Minimum radial clearance | Copper across |
|---|---:|---:|---:|---:|
| 3006P | 0.54 | 1.40 | 0.405 | 2.20 |
| 3059Y | 0.74 | 1.60 | 0.405 | 2.40 |

Square 1, round 2 and 3, all copper layers, both mask faces, no paste.
Ring 0.40 nominal, 0.375 at largest bore before etch and registration.
Verify sample insertion, solder fill, board thickness, tail trimming,
assembly float and access on both faces. A dot marks 1 and a bar
marks the screw end. Approach with the H-90 tool from local +X.
Mirror X before rotation on the back. The courtyard excludes the tool
path and any lateral hardware. Keep both clear in the final layout.

Check unloaded track dissipation at minimum resistance using
V²/(0.9 × nominal ohms), then check temperature, actual wiper current
and partial-track load separately. For example, 5 V across the
50 ohm order can dissipate 556 mW before loading. The 400 V limit
does not authorize that voltage on a low resistance track.

## Vishay Sfernice TSM4 YL

[vishay-tsm4yl.evidence.md](vishay-tsm4yl.evidence.md) | TSM4YL101KR05, TSM4YL102KR05, TSM4YL103KR05, TSM4YL104KR05, TSM4YL202KR05, TSM4YL203KR05, TSM4YL501KR05, TSM4YL502KR05, TSM4YL503KR05 | https://www.vishay.com/docs/51009/tsm4.pdf | 51009 Rev. 02-Apr-2026 | SHA-256 1d22a7ad4ab10a8eb89f60ec3e11a59c71e01e5e585b664c35fc82d7a18e8b34

The supplied six-page copy is `inputs/phase3/doc/vishay-tsm4.pdf`
(122637 bytes). Its adjacent `.pdf.source.json` records the URL above
and capture on 2026-12-24 UTC. The offline project excludes external
PDFs under the section 2 exception in LIBRARY.md because redistribution
rights are unestablished. No upstream CAD was used.
