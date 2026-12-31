# Nexperia BZV55 series in SOD80C

## Scope and provenance

These 32 independent order options are for internal review. A type without
a packing suffix remains ambiguous even where the extract has one match.
No alias, substitute, supplier mapping or stock claim follows from this list.

- [Nexperia series page](https://www.nexperia.com/products/diodes/zener-diodes/serie/bzv55-series/),
  captured 2026-12-24. The supplied identifier extract `ordering_web.json`
  normalizes nonbreaking hyphens to ASCII. Its SHA-256 is
  `0c8ae4349f6d56223574d6807771897ef78f8ac59ead4d275c225fe5b0567d42`.
  This digest covers the extract alone. Each full code below matches it
  literally. The earlier shortlist `nexperia-32.csv` (checked 2026-12-20,
  SHA-256 `d5fe1cd23f6a176b6b15a540c352961e10c0539b99323e2374672989ab4a38ef`)
  agrees on these codes and selects no packing.
- [Manufacturer PDF](https://assets.nexperia.com/documents/data-sheet/BZV55_SER.pdf).
  The retrieval record for 2026-12-24 reports a DNS failure and zero bytes.
  There is no manufacturer-hosted digest to compare.
- [LCSC request](https://datasheet.lcsc.com/datasheet/pdf/83fd0426b0c64cc2f449df88b04de99a.pdf?productCode=C426816)
  with [final PDF URL](https://datasheet.lcsc.com/datasheet/pdf/83fd0426b0c64cc2f449df88b04de99a.pdf),
  retrieved 2026-12-24 UTC. The archived file `nexperia-bzv55-lcsc.pdf`
  has 1,052,061 bytes and 13 pages. Recomputed SHA-256
  `1615551d4d7a75da21bec868368dc2b067d5dbaf13ef2b12e3628ef1e78ed613`.
  The cover, running titles and p. 10 Table 11 identify Nexperia,
  *BZV55 series, Voltage regulator diodes*, BZV55_SER Rev. 5,
  released 26 January 2011. The 2017 copyright footer does not date
  the revision. Table 11 records changes to marking, thermal notation
  and Fig. 6 since v.4.

Page 11 disclaims a licence grant. Redistribution permission is unresolved.
The PDF and extracts stay outside this package. Mirror authorization, byte
equivalence, current revision and evidence-only storage need maintainer
review before release. No size or explicit redistribution-ban exception is
asserted. No CAD file supplied the land.

## Order and electrical cross-check

Page 2 Tables 3–4 identify the two-terminal sealed glass package and band.
Page 8 Table 10 describes 8 mm tape, 4 mm pitch, with 12NC endings 115
(2,500 per reel) and 135 (10,000). Only the product-page listing establishes
each comma-suffixed code. For example, both endings appear for B11.

Each row maps to `diode::D_BZV55_<grade>_115` with the grade including B
or C, for example `diode::D_BZV55_C12_115`. The device arguments are
nominal VZ, minimum VZ, maximum VZ and test IZ. At Tj = 25 °C use the
printed B or C window in Table 8 (pp. 4–5) or Table 9 (p. 6). The series
labels ±2% and approximately ±5% cannot recover these limits by arithmetic.
IR is the maximum reverse leakage at VR from p. 3 Table 7. The resistance
column gives maximum differential resistance at the listed IZ. IZSM is
the non-repetitive peak reverse current for a 100 µs square pulse starting
at Tj = 25 °C. It is separate from IZ and leakage.

| Order | Page | VZ nom (V) | Min (V) | Max (V) | IZ (mA) | IR max | VR (V) | rdif max (ohm) | IZSM max (A) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `BZV55-B10,115` | 4 | 10 | 9.8 | 10.2 | 5 | 200 nA | 7 | 20 | 3.0 |
| `BZV55-B11,115` | 4 | 11 | 10.8 | 11.2 | 5 | 100 nA | 8 | 20 | 2.5 |
| `BZV55-B12,115` | 4 | 12 | 11.8 | 12.2 | 5 | 100 nA | 8 | 25 | 2.5 |
| `BZV55-B13,115` | 5 | 13 | 12.7 | 13.3 | 5 | 100 nA | 8 | 30 | 2.5 |
| `BZV55-B15,115` | 5 | 15 | 14.7 | 15.3 | 5 | 50 nA | 0.7 x VZnom | 30 | 2.0 |
| `BZV55-B16,115` | 5 | 16 | 15.7 | 16.3 | 5 | 50 nA | 0.7 x VZnom | 40 | 1.5 |
| `BZV55-B18,115` | 5 | 18 | 17.6 | 18.4 | 5 | 50 nA | 0.7 x VZnom | 45 | 1.5 |
| `BZV55-B20,115` | 5 | 20 | 19.6 | 20.4 | 5 | 50 nA | 0.7 x VZnom | 55 | 1.5 |
| `BZV55-B22,115` | 5 | 22 | 21.6 | 22.4 | 5 | 50 nA | 0.7 x VZnom | 55 | 1.25 |
| `BZV55-B24,115` | 5 | 24 | 23.5 | 24.5 | 5 | 50 nA | 0.7 x VZnom | 70 | 1.25 |
| `BZV55-B27,115` | 6 | 27 | 26.5 | 27.5 | 2 | 50 nA | 0.7 x VZnom | 80 | 1.0 |
| `BZV55-B2V4,115` | 4 | 2.4 | 2.35 | 2.45 | 5 | 50 uA | 1 | 100 | 6.0 |
| `BZV55-B2V7,115` | 4 | 2.7 | 2.65 | 2.75 | 5 | 20 uA | 1 | 100 | 6.0 |
| `BZV55-B33,115` | 6 | 33 | 32.3 | 33.7 | 2 | 50 nA | 0.7 x VZnom | 80 | 0.9 |
| `BZV55-B3V0,115` | 4 | 3 | 2.94 | 3.06 | 5 | 10 uA | 1 | 95 | 6.0 |
| `BZV55-B3V3,115` | 4 | 3.3 | 3.23 | 3.37 | 5 | 5 uA | 1 | 95 | 6.0 |
| `BZV55-B3V6,115` | 4 | 3.6 | 3.53 | 3.67 | 5 | 5 uA | 1 | 90 | 6.0 |
| `BZV55-B3V9,115` | 4 | 3.9 | 3.82 | 3.98 | 5 | 3 uA | 1 | 90 | 6.0 |
| `BZV55-B47,115` | 6 | 47 | 46.1 | 47.9 | 2 | 50 nA | 0.7 x VZnom | 170 | 0.5 |
| `BZV55-B4V3,115` | 4 | 4.3 | 4.21 | 4.39 | 5 | 3 uA | 1 | 90 | 6.0 |
| `BZV55-B4V7,115` | 4 | 4.7 | 4.61 | 4.79 | 5 | 3 uA | 2 | 80 | 6.0 |
| `BZV55-B5V1,115` | 4 | 5.1 | 5.0 | 5.2 | 5 | 2 uA | 2 | 60 | 6.0 |
| `BZV55-B5V6,115` | 4 | 5.6 | 5.49 | 5.71 | 5 | 1 uA | 2 | 40 | 6.0 |
| `BZV55-B6V2,115` | 4 | 6.2 | 6.08 | 6.32 | 5 | 3 uA | 4 | 10 | 6.0 |
| `BZV55-B6V8,115` | 4 | 6.8 | 6.66 | 6.94 | 5 | 2 uA | 4 | 15 | 6.0 |
| `BZV55-B7V5,115` | 4 | 7.5 | 7.35 | 7.65 | 5 | 1 uA | 5 | 15 | 4.0 |
| `BZV55-B8V2,115` | 4 | 8.2 | 8.04 | 8.36 | 5 | 700 nA | 5 | 15 | 4.0 |
| `BZV55-B9V1,115` | 4 | 9.1 | 8.92 | 9.28 | 5 | 500 nA | 6 | 15 | 3.0 |
| `BZV55-C12,115` | 4 | 12 | 11.4 | 12.7 | 5 | 100 nA | 8 | 25 | 2.5 |
| `BZV55-C2V4,115` | 4 | 2.4 | 2.2 | 2.6 | 5 | 50 uA | 1 | 100 | 6.0 |
| `BZV55-C3V3,115` | 4 | 3.3 | 3.1 | 3.5 | 5 | 5 uA | 1 | 95 | 6.0 |
| `BZV55-C5V1,115` | 4 | 5.1 | 4.8 | 5.4 | 5 | 2 uA | 2 | 60 | 6.0 |

## Limits and circuit checks

Page 2 Tables 5–6 assume a 10 × 10 × 0.6 mm ceramic substrate for the
power limits. Ptot is at most 400 mW with ambient at or below 50 °C,
or 500 mW with tie-point temperature at or below 50 °C. The junction
limit is 200 °C. Maximum thermal resistances are 380 K/W junction to
ambient in free air on that substrate and 300 K/W junction to solder
point. Derate for the actual mounting and temperature. Above 50 °C
recalculate junction rise with the applicable thermal path and keep
within both the thermal and power limits. No universal PCB derating
slope is specified here. The 40 W reverse peak applies to a single
100 µs square pulse starting at 25 °C. See p. 7 Fig. 2 for pulse width
and starting temperature dependence. Check both current and power.
The forward current limit is 250 mA. Table 7 gives VF at most 0.9 V
at 10 mA forward and Tj = 25 °C.

VZ is a two-terminal test result. The sheet supplies no recommended
maximum rail voltage for D001, so this device omits `voltage_rating`.
Check polarity, bias current, tolerance, temperature and dissipation
in the application. The standard Polarized implementation preserves
the actual anode. CoHDL D002 flags an anode on a net annotated
`[gnd]`, including intentional reverse shunt operation.

## Land and orientation

Page 1 Table 2 and its footnote put the marking band at pin 1 (K,
Cathode), with pin 2 (A, Anode) opposite. Both pins are required and
passive. Place the band at the left in top view, local x negative,
+y down. The soldering drawing itself has no polarity. The origin
is halfway between the lands. All drawing dimensions below are in mm.

- Page 8 Fig. 6 gives 3.30–3.70 overall length, 0.30 at each end
  and 1.45–1.60 outside diameter. The horizontal cylinder therefore
  spans 1.45–1.60 in height before solder stand-off. Reserve at least
  1.60 plus assembly allowance. The glass waist diameter and stripe
  location lack dimensions. The [clearance model](drawn-outline.evidence.md)
  uses a full 1.60 mm diameter down its length. Its light stripe indicates
  the cathode end only. Check the glass and mark on the actual part.
- Page 9 Fig. 7, reflow only. The copper spans 4.30 across a 2.30 gap.
  Each rectangular land is (4.30 − 2.30)/2 = 1.00 along x by 1.70
  along y. Centres are (−1.65, 0) and (+1.65, 0), pitch 3.30.
  The positive end cap on a centred part occupies x = 1.35–1.65 at
  minimum length or 1.55–1.85 at maximum length, within 1.15–2.15.
  The opposite end reflects across x = 0. Verify placement tolerance.
- The cross-hatched paste is 0.90 × 1.60 on each land, inset 0.05
  on all edges. KiCad emits separate unnumbered paste apertures.
  The dash-dot solder resist boundary lacks a dimension. Specify and
  verify mask clearance with the fabricator. The 4.55 × 2.25 dashed
  envelope is occupied area. Fig. 8 uses different wave geometry.
- Library choices include a 5.60 × 2.50 courtyard covering the occupied
  area, a 0.20 wide stripe at x = −2.55 clearing copper by 0.30 and
  reference text at (0, −2.20). Check silk against final mask openings.
