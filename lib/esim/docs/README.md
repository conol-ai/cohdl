# eSIM — eUICC (eSIM) devices and parts

eUICC (eSIM) devices and purchasable parts in the MFF2 form factor. The
Truphone datasheet calls the package VFDFPN8 / DFN8 (MFF2) and says it is
"compatible with the MFF2 package defined by ETSI 102 671 release 12"
(PDF pp. 3, 5).

## ESIM_MFF2 — 8-contact MFF2 eUICC

5 x 6 x 1.27 mm package (PDF p. 2) with 8 contacts. Five carry the SIM
interface, which connects directly to a modem SIM port such as the Air780E's
USIM_VDD / USIM_RST / USIM_CLK / USIM_DAT pins. SWIO is not used and pins 4
and 5 are not connected internally.

Pin numbers 1–8 and their names follow Figure 1 ("VFDFPN8 pinout (top view)") and
Table 1 ("Pin descriptions") on PDF page 5 (printed page 4). Pins 1-4 run
down the left side and 5-8 up the right side, so pin 8 is opposite pin 1.

| Pin | Name | Datasheet name | Role | Obligation | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | GND | GND | power_in | required | ground supply |
| 2 | SWIO | SWIO | input | optional | not used; internal pull-up, leave open |
| 3 | IO | I/O | bidirectional | required | data; pull-down, then pull-up after card activation |
| 4 | NC4 | NC | passive | optional | not connected internally |
| 5 | NC5 | NC | passive | optional | not connected internally |
| 6 | CLK | CLK | input | required | external clock; internal pull-down |
| 7 | RST | RESET (overbar) | input | required | external reset, active low; internal pull-down |
| 8 | VCC | VCC | power_in | required | supply; class A 5 V, B 3 V or C 1.8 V (PDF p. 3), selected by the modem |
| 9 | EP | Not in the pin table | passive | optional | Local identifier for central metal. Keep isolated. |

Figure 2 on the same page ("ST4SIM-200M PCB integration recommendations")
wires GND, VCC, RST, CLK and I/O to the modem, leaves SWIO and both NC pins
open, and shows a capacitor (1) from VCC to GND and a resistor (2) from VCC
to I/O. The page gives no values or footnotes for (1) and (2).

The device's pin map is this datasheet's. A part from another eUICC vendor
must be checked against it before it binds `ESIM_MFF2`.

## Parts

- `ESIM_MFF2_TRUPHONE` — Truphone SIM-S-IO3-MFF2-2 (LCSC C5122390), MFF2
  eUICC on an ST33G1M2 secure element, -40 to +105 °C (PDF pp. 2-3),
  footprint `FP_ESIM_MFF2_5x6mm`.

## Footprint `FP_ESIM_MFF2_5x6mm`

### Geometry repair in 0.3.0

**Re-route boards using 0.2.x before fabrication.** Pin numbers were put
in the correct order in 0.2.0, but the inherited body axes and copper
still disagree with the package. With the part centred, 0.2.x copper
ends at |x| = 2.00 mm. The eight signal terminals start at |x| = 2.40 mm,
so none touches its pad. Their old copper extends into the central
metal region. Recheck the outline, traces, paste and any exposed vias
after the upgrade.

The [extended Truphone sheet](https://wiki.teltonika-gps.com/images/b/ba/Truphone_for_Things_-_SIM_Data_Sheet_%2B_Packaging_MFF2.pdf) identifies
`SIM-S-IO3-MFF2-2` on p. 2 and the same top pin map on p. 5. The separate
packaging section on pp. 6–7 was read from the rendered drawing.
SHA-256 `ce796cce9afd1a1f2d78fe39f38ebdd9713a66c0d63cd5a943f79fa7b7197535`. Only dimensions are recorded here.

1. Turn the p. 6 top view clockwise to put 1 at top left as on p. 5.
   The long axis D = 6.00 ± 0.10 mm lies across columns and
   E = 5.00 ± 0.10 mm runs down them. 1 through 4 go down the
   left column. 5 through 8 go up the right one.
2. Pitch 1.27 gives y = ±0.635, ±1.905 mm. At nominal L = 0.60,
   b = 0.40 the terminals run from |x| = 2.40 to 3.00 mm. Their
   inner tips are rounded. D2 × E2 is 3.40 × 4.20 mm at nominal.
   The same axes, pitch and contact numbers follow independently
   from the mirrored bottom view, Figure 6.2 and Table 6.3 of
   [ETSI TS 102 671 V12.0.1, p. 15](https://www.etsi.org/deliver/etsi_ts/102600_102699/102671/12.00.01_60/ts_102671v120001p.pdf).
   The pin-1 mark is by C5, the ground contact. C1 is pin 8.
3. A separate conflict remains in height. The summary says 1.27 mm
   and the DFN8 mechanical table specifies A = 0.80 / 0.90 / 1.00 mm.
   The STEP file uses the latter table's envelope for that package.
   Its height is **not** a certified limit on shipped parts. Allow
   at least 1.27 mm plus the assembly margin until the actual variant
   is confirmed.

### Derived copper and paste

The extended sheet dimensions the part only. The engineering pattern
uses a second MFF2 assembly example, [VIoT-Flex, p. 4](https://velocityiot.io/wp-content/uploads/2026/04/UICC-VIOT-1SIM-MFF2_2026-3-1.pdf)
(SHA-256 `a3f62ca30920e78311529b4690ac3e1b8a8b5aae692b3ad85b660bda4ae19493`), **not a Truphone recommendation**.
Read in our rotated frame, 5.70 mm between rows gives |x| = 2.85 mm.
For each 0.80 × 0.40 mm aperture choose 0.05 mm of copper beyond
each side. The resulting 0.90 × 0.50 mm pads start at the nominal
inner tip and run 0.30 mm past the outer edge. The column gap to the
exposed pad is 0.70 mm, and adjacent pads have 0.77 mm between them.

The 3.40 × 4.20 mm central land takes local number 9 as `EP`.
It has **no assigned net**. Keep it isolated. There is no basis for
assigning that metal to VCC or GND in the pin table. A continuous
copper pad and nine same-number sub-pads implement the stencil.
Across X use 0.80 / 1.20 / 0.80 mm openings, along Y use three
1.20 mm openings, with 0.25 mm webs. Total paste area is 10.08 mm²
(70.6% nominal). No vias. Check the centre-pad treatment, stencil and
clearance with the assembler and module supplier before production.

## Datasheet

| Local file | Manufacturer document | Official source | SHA-256 |
| --- | --- | --- | --- |
| `truphone-sim-s-io3-mff2-2.pdf` | Truphone "For Things SIM" product datasheet (eSIM as standard, single SKU, global network), dated Oct 27, 2020, 5 pages | <https://www.lcsc.com/datasheet/C5122390.pdf> (LCSC C5122390) | `3e8a48d3e17191ae87b8f25f60fa195fb43dbfd3bca97f01c5794cce181542b0` |

Page references above are 1-based PDF pages; the printed footer number is one
less on pp. 2-5. The URL is LCSC's mirror; no Truphone URL is known.

## Pin map and footprint correction in 0.2.0

Corrected 2026-11-07 against the rendered datasheet page 5 (Figure 1 and
Table 1). This is a breaking change.

- **Pin map.** 0.1.0 declared 1 VCC, 2 RST, 3 CLK, 4 IO, 5 GND, 6-8 NC, a
  logical map that matched no pad of the part. 0.2.0 declares the datasheet's
  map: 1 GND, 2 SWIO, 3 IO, 4 NC4, 5 NC5, 6 CLK, 7 RST, 8 VCC. The pin names
  VCC, RST, CLK, IO and GND are unchanged; `NC6`-`NC8` are replaced by `NC4`,
  `NC5` and the new optional `SWIO`.
- **Pad numbering.** 0.1.0 numbered both contact rows in the same direction,
  so pad 5 sat opposite pad 1 and no orientation of the part matched it. 0.2.0
  numbers the pads counter-clockwise in top view, pin 8 opposite pin 1, with
  pad 1 at the top left. The pad size, pitch and spacing are unchanged, but
  the land is turned a quarter turn (columns along y instead of rows along x),
  so the courtyard is now 5.6 x 6.6 mm and the reference text moved to
  (0, -4.1) mm.
- **Comments and docs.** The supply comment now lists class A 5 V as well as
  B 3 V and C 1.8 V (PDF p. 3). `#[doc]` on the device and part points at the
  PDF instead of this README. The package description no longer calls the
  land verified.

A board built with esim 0.1.0 has the eUICC's I/O on a pad the library called
`NC7`, and with one orientation no supply at all; it does not work. Update to
0.3.0, re-check the design's `place` rotation for the turned land, and
regenerate the board.

## Datasheet digests

A digest indexes one document by page (schema `pdf-digest/1`, `docs/pdf-digest.md` in the CoHDL repository). A draft has not been checked against its document by a person and is never served as a source of values. These drafts were converted from part notes on 2026-12-04.

| Digest | Document | Status |
|---|---|---|
| `truphone-sim-s-io3-mff2-2.digest.md` | `truphone-sim-s-io3-mff2-2.pdf` | draft |
