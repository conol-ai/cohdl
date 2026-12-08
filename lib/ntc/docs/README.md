# NTC thermistor source manifest

Created 2026-12-03 (`ntc` 0.1.0). Each row names the exact MPN the local
copy covers, the document version read, where it came from, and its
checksum.

| Local file | Covered exact MPN | Document version/date | Source | SHA-256 |
|---|---|---|---|---|
| `murata-ncp15-series.pdf` | `NCP15XH103F03RC` | Murata "NCP15series", Document No. JEWB01BR-2900F, 23 pages | <https://www.murata.com/-/media/webrenewal/products/thermistor/ntc/ncp/ncp15.ashx?la=en> (retrieved 2026-12-03) | `1b5ed4a32294165048758db746485996f35126d84577cdef0c5ea5d037869eb1` |
| `vishay-ntcs0402e3t.pdf` | `NTCS0402E3103HL1T` | Vishay BCcomponents "SMD 0402, Glass Protected NTC Thermistors", Document No. 29003, rev. 26-Nov-2025, 3 pages | <https://www.vishay.com/docs/29003/ntcs0402e3t.pdf> (retrieved 2026-12-03) | `e16cf4f2d8fdbd889fe7b4dec64384e9a6b8add36ca000f3e6890b881e45c3cd` |

## Devices carried

One device, `Thermistor_NTC<R, T>`, generic over the 25°C resistance and the
tolerance, so both makers' 1005 parts are members of it. Each part brings
its own maker's land and its own B rating.

| Device | 25°C resistance | B | Tolerance | Member carried |
|---|---|---|---|---|
| `Thermistor_NTC<10kohm, 1%>` | 10kohm | 3380K (25/50) | ±1% | `NTC_MURATA_NCP15XH103F03RC`: Murata `NCP15XH103F03RC` |
| `Thermistor_NTC<10kohm, 3%>` | 10kohm | 3490K (25/85) | ±3% | `NTC_VISHAY_NTCS0402E3103HL1T`: Vishay `NTCS0402E3103HL1T` |

## NCP15 family

The series is a 1005 (0402 metric) chip thermistor: 1.0 x 0.5 x 0.5mm
body, two terminal bands 0.25mm wide, no marking and no polarity. The
ratings tables on page 2 of the sheet are split by the tolerance letter
that forms the fourth field of the code (`NCP15` `X` `H103` `F` `03` `RC`),
so the same 10kohm/3380K curve appears on several tables at different
tolerances — those are different parts, not alternates of each other.

Ratings for the carried member, from page 2: 5.00V maximum voltage,
0.100mA maximum operating current, 2.5mW/°C dissipation constant, 1.0s
thermal time constant, −40 to +125°C. The land is Murata's own
recommendation for the 1005 chip (page 19), not a generic 0402 land, which
is why the Vishay part below carries its own rather than borrowing this
one — the way the LED and photocoupler packages do.

## NTCS0402 family

Vishay BCcomponents' 0402 (M1005) glass-protected chip: 1.0 x 0.5 x 0.5mm
body, terminal bands at least 0.1mm wide, 0.3mm minimum centre body, no
marking and no polarity, NiSn terminations. Page 1 lists twenty-three
ordering codes that differ in 25°C resistance (4.7k to 470k), B constant
and tolerance, and the letter standing in for the `*` is the tolerance:
`J` ±5%, `H` ±3%, `G` ±2%, `F` ±1%.

Ratings for the carried member, from page 1: 70mW maximum power dissipation
at 25°C, 2.0mW/K dissipation factor, ≈5s thermal time constant, −55 to
+150°C operating range, cULus recognized and AEC-Q200 qualified. Its land
is Vishay's own (0.50 x 0.60mm on 1.00mm centres), which is wider and
shorter than the Murata one for the same 0402 body.

Its land is Vishay's own for that body, as the Murata land is for its own.

The two makers quote B on different temperature pairs (25/85 here, 25/50
on the Murata sheet), so the numbers are not comparable across sheets: the
Murata part gives 3434K on the 25/85 pair against 3490K here, and the two
10kohm parts are not alternates of each other.

## Left out

- The rest of the series — the 10k/3380K curve at ±0.5%
  (`NCP15XH103D03RC`), the 47k/4050K and 100k/4250K curves, and the J and
  R series — because no design in the scanned catalogs declares them.
- The rest of the Vishay series — the 4.7k, 15k, 22k, 33k, 47k, 68k,
  100k and 470k curves, and the higher-B 10k members — because no design
  in the scanned catalogs declares them.
- Any alternate relation between the two: same body, different curve,
  different tolerance and a different maker land.

## Datasheet digests

A digest indexes one document by page (schema `pdf-digest/1`, `docs/pdf-digest.md` in the CoHDL repository). A draft has not been checked against its document by a person and is never served as a source of values. This one is a draft created on 2026-12-08, when the document first shipped without one.

| Digest | Document | Status |
|---|---|---|
| `murata-ncp15-series.digest.md` | `murata-ncp15-series.pdf` | draft |
| `vishay-ntcs0402e3t.digest.md` | `vishay-ntcs0402e3t.pdf` | draft |
