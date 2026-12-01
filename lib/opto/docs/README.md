# `opto` — photocouplers

One device, `Optocoupler_NPN`, and one part so far: Sharp's `PC817X1NSZ1B` on
`dip::DIP4P254X762X460N`.

## The family model

A four-pin transistor-output photocoupler is one outline and one pin map: 1
anode, 2 cathode, 3 emitter, 4 collector (Sharp `PC817XxNSZ1B` page 2,
"Internal Connection Diagram"). The device carries that map and nothing about
the maker, so a second maker's part joins it and differs only in its footprint
and its ordering code.

- **One device per output type, not per grade.** The ordering table (page 5)
  is one part number per current transfer ratio band; the bands are gain, and
  a design that has not been shown to accept a lower band does not get it as an
  alternate. `PC817X1NSZ1B` is rank A, 4.0-8.0mA of collector current at IF
  5mA, a ratio of 80-160%.
- **The package is the orientation.** There is no body band: pin 1 is marked
  and the part only fits one way. That is why the device names its pins Anode,
  Cathode, Emitter and Collector rather than leaving them as 1 to 4.
- **Two ratings, two meanings.** `isolation_voltage` is 5kV rms (page 4, 40-60%
  RH, AC for one minute) and `collector_emitter_voltage` is 80V. Neither is a
  supply rail.

## What is in it

| Part | MPN | Device | Land |
|---|---|---|---|
| `OPTO_SHARP_PC817X1NSZ1B` | `PC817X1NSZ1B` | `Optocoupler_NPN` | `dip::DIP4P254X762X460N` |

No `supplier lcsc` clause: the 2026-10-30 catalogue snapshot has no entry for
this ordering code, and a binding needs a frame-board row plus an orientation
reading, not an inference from a similar part.

The evidence record for the sheet, its hash and its page numbers is
`sharp-pc817x.evidence.md`, and the vendored sheet is `sharp-pc817x.pdf`. The
`dip` package draws its DIP-4 land from page 2 of the same document.

| Document | MPN | Source | Link | SHA-256 |
|---|---|---|---|---|
| `sharp-pc817x.pdf` | `PC817X1NSZ1B` | Sharp "Photocoupler PC817XxNSZ1B Series", sheet OP18002EN, 14 pages; PDF created 2018-02-07, modified 2025-08-18 | <https://global.sharp/products/device/lineup/data/pdf/datasheet/PC817XxNSZ1B_e.pdf> (retrieved 2026-12-01) | `04c5dfe12e1140687ec47236af43378758d2b84e2195cdf498cba06646b672f2` |

## The next part

Take the same steps as any other family: read the maker's own sheet, check that
its pin map is this device's (a different output - a Darlington, a TRIAC, a
photovoltaic gate driver - is a different device, not a variant), and give it
its own footprint if the lead form differs. The gullwing lead form of this same
series (`…IP1B`) is exactly that case: same die, different land.
