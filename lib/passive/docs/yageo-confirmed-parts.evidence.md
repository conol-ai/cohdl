# Yageo part numbers the datasheet tables omit

The generated MLCC files come from Yageo's own *CAPACITANCE RANGE & THICKNESS*
tables, frozen in `tools/passive_data/yageo_mlcc.json` on 2026-07-25. Those
tables say what each series covers. They are not a stock list, and four cells a
real design declared were absent from them.

Each number below was fetched from Yageo's specsheet endpoint and read on its
first page: the descriptor line names the capacitance, tolerance, rated
voltage, dielectric and size, and the same page prints L, W and T. A part is
recorded here only when that line agrees with what the number decodes to, and
only then is it emitted. The recorded numbers are in
`tools/passive_data/yageo_confirmed.json`; the generator refuses a row whose
fields do not decode back to its own part number.

Endpoint: `https://yageogroup.com/component-documentation/download/specsheet/<MPN>?lang=en`,
retrieved 2026-12-07. Every one answered 200.

The land's height evidence cites this page too: for these numbers
`tools/gen_model_heights.py` reads the `t_max` the record keeps (nominal plus
tolerance) instead of the series grid, which does not carry them.

## Shipped

| Part number | Specsheet descriptor line | L × W × T (mm) | Land | SHA-256 of the served PDF |
|---|---|---|---|---|
| `CC0402JRNPO9BN300` | CC NPO, Ceramic, 30 pF, 5%, 50 VDC, C0G, SMD, MLCC, 0402 / 1005 | 1 ±0.05 × 0.5 ±0.05 × 0.5 ±0.05 | `CAPC_0402` | `bbdab72b6024bd2f02db826749a62521cc75b97e044abfcfb86bb9e90f768315` |
| `CC0805KKX7R7BB475` | CC X7R, Ceramic, 4.7 uF, 10%, 16 VDC, X7R, SMD, MLCC, 0805 / 2012 | 2 ±0.2 × 1.25 ±0.2 × 1.25 ±0.2 | `CAPC_0805` | `cc2bf7b25afa11ca74c2438ce6059b8d6c48396dc01c4cbe3a21f3c22980e64c` |
| `CC0805MKX5R6BB226` | CC X5R, Ceramic, 22 uF, 20%, 10 VDC, X5R, SMD, MLCC, 0805 / 2012 | 2 ±0.2 × 1.25 ±0.2 × 1.25 ±0.2 | `CAPC_0805` | `c2754972e59443f50b263f667981869b8689a09ce040984930d72131f73605f7` |
| `CC1206KKX7R8BB106` | CC X7R, Ceramic, 10 uF, 10%, 25 VDC, X7R, SMD, MLCC, 1206 / 3216 | 3.2 ±0.3 × 1.6 ±0.2 × 1.6 ±0.2 | `CAPC_1206` | `e05ce5ae42021a79a8f2518b9c921b9883bbceab173263629c9a4d95cfd21408` |

`CC0805MKX5R6BB226` is the first ±20% class-2 part in the package. Until now
the generator emitted only ±5% (C0G) and ±10% (X7R/X5R), because the tolerance
letter was derived from the dielectric; ±20% parts exist, are common at high
capacitance, and previously could not be expressed at all.

## Verified, not shipped

Two more answered 200 and printed clean descriptors, and are recorded in the
data file with a `blocked` reason instead of being emitted:

| Part number | Specsheet descriptor line | Blocked on |
|---|---|---|
| `CC1210KKX7R8BB226` | CC X7R, Ceramic, 22 uF, 10%, 25 VDC, X7R, SMD, MLCC, 1210 / 3225 | no `CAPC_1210` land |
| `CC1210KKX7R9BB106` | CC X7R, Ceramic, 10 uF, 10%, 50 VDC, X7R, SMD, MLCC, 1210 / 3225 | no `CAPC_1210` land |

The capacitor land table stops at `CAPC_1206`. A 1210 capacitor land has to be
derived under IPC-7351B from the 1210 termination band, the way every other
land in the table was; extrapolating it from the 1206 and the resistor 1210
would put a number on a board that nobody derived. The generator names both
rows on stderr whenever it runs, so the reason travels with the data.

## The packing letter

The second letter of a Yageo number after the size is the tape, not the
tolerance: `R` is paper tape, `K` is plastic (embossed) tape. The generator
had always written `R`; every one of these parts except the 0402 C0G prints
"Plastic Tape" and carries `K`, which is exactly what made the first decode
attempt fail loudly instead of shipping a number Yageo does not publish.
`packing` is now a field of the confirmed rows, read from the same page's
Packaging line.
