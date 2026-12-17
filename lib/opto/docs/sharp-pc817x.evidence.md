# Sharp PC817XxNSZ1B series — evidence record

Vendored copy: `lib/opto/docs/sharp-pc817x.pdf`. The `dip` package draws its
DIP-4 land from page 2 of the same document and cites it by URL and hash rather
than keeping a second copy.

- Document: "Photocoupler PC817XxNSZ1B Series", Sharp Semiconductor Innovation
  Corporation, sheet number OP18002EN.
- URL: https://global.sharp/products/device/lineup/data/pdf/datasheet/PC817XxNSZ1B_e.pdf
- Retrieved: 2026-12-01.
- SHA-256: `04c5dfe12e1140687ec47236af43378758d2b84e2195cdf498cba06646b672f2`
- Size 1,457,375 bytes, 14 pages. PDF metadata: created 2018-02-07, modified
  2025-08-18.
- Text layer: present and complete; every number below was read from
  `pdftotext -layout`, and the page-2 outline was additionally read from a 600
  dpi render because its dimension callouts sit inside the drawing.

## What the sheet says, and where

| Claim | Page |
|---|---|
| 4-pin DIP photocoupler, IRED coupled to a phototransistor | 1 |
| Isolation voltage (rms) 5kV, VCEO 80V, CTR 50-400% over the series | 1 |
| UL1577 recognised, file No. E64380; CSA file No. CA95323; resin UL94V-0 | 1 |
| Internal connection: 1 Anode, 2 Cathode, 3 Emitter, 4 Collector | 2 |
| Outline, through-hole: 2.54mm pitch, 7.62 +/-0.30mm lead span, 6.5 +/-0.5mm body across the rows, 4.60 +/-0.35mm along a row, 0.25 x 0.5mm leads, 3.2 +/-0.4mm lead length | 2 |
| Outline, SMT gullwing: a separate ordering code (`…IP1B`), 3.5 +/-0.5mm height | 2 |
| Absolute maximum: IF 50mA, IFM 1A, VR 6V, VCEO 80V, VECO 6V, IC 50mA, PC 150mW, Ptot 200mW, Viso(rms) 5kV, Topr -30 to +100C | 4 |
| Electro-optical: VF 1.2V typ at IF 20mA, IC 2.5-30mA at IF 5mA/VCE 5V, VCE(sat) 0.1V typ at IF 20mA/IC 1mA | 4 |
| Model line-up: `PC817X1NSZ1B`, rank A, IC 4.0-8.0mA at IF 5mA, VCE 5V | 5 |
| Recommended footprint, SMT gullwing only: 2.2mm pads at 2.54mm pitch, 8.2mm outer span | 9 |

Two numbers worth stating plainly, because they are easy to confuse with each
other:

- **5kV rms is the isolation rating** (page 4, 40-60% RH, AC for one minute).
  It is what the device's `isolation_voltage` spec carries.
- **80V is the collector-emitter voltage** (page 4). It is not a supply rail
  and not the isolation rating; the part is a 5V-class logic interface with a
  transformer-grade barrier.

## The ordering code

`PC817X1NSZ1B` is one row of the page-5 table, not a series name. The sheet
does not give a character-by-character key: the gullwing row `PC817X1NIP1B`
also carries `N` after `X1`, so `N` alone does not mean through-hole and `S`
alone does not mean sleeve. What page 5 does establish are complete ordering
codes with their packing and rank. Under Through-Hole / Sleeve,
`PC817X1NSZ1B` is rank mark A with IC 4.0-8.0mA at IF=5mA, VCE=5V, Ta=25°C
(a current transfer ratio of 80 to 160%), and `PC817XNNSZ1B` spans
2.5-30mA. Page 9's recommended footprint is labelled SMT Gullwing only.

The rank is a gain band, not a tolerance: a design that uses the part as a
digital switch is insensitive to it, and a design that uses it as an analog
coupler is not. That is why the other ranks are not declared as alternates.

## Not verified

- **No assembly reading.** This is the library's first generic through-hole
  land in its own package; connector packages already carry plated
  through-hole pads. The 0.8mm drill and 1.6mm pad follow KiCad's generic
  DIP-4 footprint, not a board that has been built and inspected. The drill is
  a library choice, not an IPC allowance: Sharp's worst-case lead diagonal is
  about 0.695 mm, and IPC-2222 levels A/B/C want finished holes of about
  0.945 / 0.895 / 0.845 mm for it, so the 0.8 mm drill meets none of them
  (`lib/dip/docs/README.md`, "Why the drill is 0.8mm").
- **No supplier number.** The 2026-10-30 catalogue snapshot has no entry for
  this ordering code, so there is no `supplier lcsc` clause, and no frame-board
  row exists to give one.
- **The gullwing variant is not carried.** Same die, different lead form and
  a different land; it would be a second part on a second footprint, not an
  alternate.
