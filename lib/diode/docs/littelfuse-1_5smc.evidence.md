# Littelfuse 1.5SMC unidirectional surface-mount TVS

## Sources and scope

The [Littelfuse 1.5SMC datasheet](https://www.littelfuse.com/assetdocs/littelfuse_tvs_diode_1_5smc_datasheet.pdf?assetguid=4699ae45-ea3d-42d5-90f2-b76a7b7f12c3),
JC. 02/27/25 v.2, is the authority for the ratings and land limits.
The reading dated 2027-01-02 covers the peak ratings and electrical
rows on pp. 1–2, the package, band and pad limits on p. 5 and the
order key and packaging table on p. 6. The published PDF was read
online. The checksum below belongs only to the earlier printing.

The earlier [Octopart reading copy](https://datasheet.octopart.com/1.5SMC15A-Littelfuse-datasheet-178266833.pdf)
identifies the same Littelfuse series on all six rendered pages,
GD. 10/19/23, 206,816 bytes. Its SHA-256 is
`1e4409260a1b2e15996228cdfd6214cf7414594ebeae8d1fdcf27bdef0c0fb5c`.
The three rows, die classifications, polarity and metric pad limits
agree across the two readings. The figures on pp. 3–4 were checked on
the earlier printing.
Use this third-party copy only for comparison. Confirm the current
controlled drawing and ordering information before release.

Under LIBRARY.md §2 condition 1, the
[Littelfuse Website Terms of Use](https://www.littelfuse.com/en/legal/website-terms-of-use)
require prior written consent for public redistribution (§3(a)).
Only this evidence record ships. No vendor CAD was used.

## Orders and ratings

The number after 1.5SMC gives nominal breakdown voltage, as does the
CERN voltage field. Page 6 assigns A to 5% VBR tolerance and C to
bidirectional operation. All three orders omit C. The asterisks on
the 440A and 480A rows flag stacked dies and are omitted from the
MPNs. Page 6 shows 3,000 pieces per 13 inch reel on 16 mm tape.
The unqualified order codes here do not select a country of origin.
The 2025 sheet limits the optional -E suffix to 6.8–300 V orders.
No suffix or feeder orientation is inferred from the tape diagram.

At 25 °C, use p. 2 reverse standoff VR for `voltage_rating`. VBR is
the breakdown range at test current IT. VC is the maximum clamp at
the listed peak pulse current IPP. IR is maximum leakage at VR.
Page 3 illustrates the three voltage points on the unidirectional curve.

| Order | Mark | VR (V) | VBR (V) | IT (mA) | VC (V) | IPP (A) | IR (µA) | Die | Peak (W) |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|
| [1.5SMC300A](https://www.littelfuse.com/assetdocs/littelfuse_tvs_diode_1_5smc_datasheet.pdf?assetguid=4699ae45-ea3d-42d5-90f2-b76a7b7f12c3#page=2) | 300A | 256 | 285–315 | 1 | 414 | 3.7 | 1 | single | 1500 |
| [1.5SMC440A](https://www.littelfuse.com/assetdocs/littelfuse_tvs_diode_1_5smc_datasheet.pdf?assetguid=4699ae45-ea3d-42d5-90f2-b76a7b7f12c3#page=2) | 440A | 376 | 418–462 | 1 | 602 | 3.4 | 1 | stacked | 2000 |
| [1.5SMC480A](https://www.littelfuse.com/assetdocs/littelfuse_tvs_diode_1_5smc_datasheet.pdf?assetguid=4699ae45-ea3d-42d5-90f2-b76a7b7f12c3#page=2) | 480A | 408 | 456–504 | 1 | 658 | 3.1 | 1 | stacked | 2000 |

CERN lists 1500 W throughout. Only the 300A row matches that value.
The p. 1 ratings and notes 1, 2 and 5 govern the non-repetitive
10/1000 µs pulse at an initial junction temperature of 25 °C.
See pp. 3–4, Figs. 2–4 for pulse duration, derating above 25 °C
and waveform. The test uses 8 × 8 mm of copper per terminal.
The solder lands alone provide much less copper. The separate 6.5 W
dissipation figure assumes an infinite heat sink at a lead temperature
of 50 °C. Neither rating establishes continuous power on a finished board.

## Connection and land check

For a positive shunt, connect Cathode to the protected line and Anode
to return (p. 1). The case band marks the cathode (pp. 5–6). The
CERN unidirectional TVS symbol places A/2 on the left and C/1 on the
right. Match by pin number. In the component-side view of
`LITTELFUSE_SMC_A`, pad 1 is the left, banded cathode and pad 2 is
the right anode. Both pins are required and passive. The numbering
follows the library convention. The sheet labels the terminals by
function.

Page 5 shows the DO-214AB SMC J-bend package. In millimetres, I is
pad height along Y, J and L are the two pad lengths along X, and K
is the inner copper gap. The CERN `DIOM7959X262N` pads are rotated
90° in the file. The table uses their actual board dimensions.

| Pattern | I | J and L each | K | X centres at Y = 0 | Outer span |
|---|---:|---:|---:|---:|---:|
| Littelfuse limits | ≥3.30 | ≥2.40 | ≤4.20 | — | — |
| CERN | 3.15 | 2.20 | 4.80 | ±3.50 | 9.20 |
| LITTELFUSE_SMC_A | 3.50 | 2.60 | 4.00 | ±3.30 | 9.20 |

Equal outside spans conceal the short, narrow CERN pads and excessive
gap. The [shared SMC land](littelfuse-smcj.evidence.md#do-214ab-j-bend)
has 0.20 mm nominal margin on each metric limit. The printed 0.165 inch
gap limit converts to 4.191 mm. Check finished copper after etching
against the controlling limits, including the rounding difference.
Review mask, paste, placement tolerances and reflow with the assembler.

Both drawings give terminal span G 7.75–8.13 mm, moulding
B × C 6.60–7.11 × 5.59–6.22 mm and maximum seated height D 2.62 mm.
CERN's 7.9 mm dimension approximates overall span. Its height agrees
with the model maximum. The printed D minima disagree (0.079 inch
equals 2.0066 mm versus 2.060 mm). Use a controlled drawing for fit.

## Finished assembly

D001 compares annotated net voltages with VR. Check the actual voltage
across the part, clamp margin at the protected load, pulse energy,
repetition and temperature in the finished product. Verify creepage,
clearance and insulation for the application independently. Neither
the pad gap nor the 10.8 × 7.6 mm courtyard establishes safe spacing.
A shared outline or matching breakdown code does not establish
interchangeability. Each order stands alone.
