# Murata Power Solutions MEV3

Private offline copy `inputs/phase2/doc/zmur-mev-oc.pdf`, [Octopart mirror](https://datasheet.octopart.com/MEV3S1215SC-Murata-Power-Solutions-datasheet-82474832.pdf),
captured 2026-12-24 UTC, 312,753 bytes, SHA-256
`77367594b93e0918c1e77bfc1dfe3660d0fbab7dd3b5489c7ba8a2e89738265e`.
Seven pages, KDC_MEV3.C02, ©2017, PDF created 2017-03-14.
Release date unknown. Redistribution rights unestablished.
See [source limitations and hole budget](README.md#murata-power-solutions-sip-modules).

## Order table and continuous operating limits (p1)

Only a candidate maps to `MURATA_<MPN>` and `DCDC_MURATA_<MPN>`.
A hold row records a D001 conflict at rated output magnitude. It has no
exported declarations. See [restoration criteria](RELEASE-STATUS.md#028-unpublished-candidate).

| CERN | MPN | VIN min / typ / max V | Output V | Rated mA | Status |
|---|---|---|---|---|---|
| R05654 | MEV3S0505SC | 4.5 / 5 / 5.5 | 5 | 600 | candidate |
| R05655 | MEV3S0509SC | 4.5 / 5 / 5.5 | 9 | 333 | hold |
| R05656 | MEV3S0515SC | 4.5 / 5 / 5.5 | 15 | 200 | hold |
| R05657 | MEV3S1209SC | 10.8 / 12 / 13.2 | 9 | 333 | candidate |
| R05658 | MEV3S1215SC | 10.8 / 12 / 13.2 | 15 | 200 | hold |

Absolute VIN maxima are 7 and 15 V respectively (p1). Use the lower
continuous limits above. Rated 3 W from −40 to +85 °C in free air,
no extension beyond the p2 plot. Check the 130 °C case limit and
external anti-surge input fuse (2.5 A for 5 V, 1 A for 12 V) on p2.
Functional insulation only. The 3000 VDC one-minute test (pp1–2)
establishes no continuous working voltage or system qualification.
See p2 for load regulation. P3 requires 10% load for specification,
warns of typically doubled voltage below 5% load and recommends at
most 10 µF output capacitance.

## Drawing and pin table (p7, mm)

`FP_MURATA_MEV3S_SIP` has 1 +VIN, 2 −VIN, 5 −VOUT (return), 7 +VOUT.
Keep 2 isolated from 5. No leads or holes at 3, 4 or 6. No NC terminals.
The front dot marks the left end. Turn the bottom view about the
horizontal axis. Its lower edge becomes PCB top, positive Y down.

Centre the maximum 19.65 × 7.65 × 10.15 seated envelope. The bottom
view dimensions pin 1 to the left edge at 1.54–2.52 and the row to
the lower edge at 1.00–1.45. Choose interval midpoints 2.03 and 1.225
as placement references. Subtract half the maximum plan to get
(−7.795, −2.600). Add 2.54 per grid step. The 1–7 span is 15.24
and 5–7 spans 5.08. The 25 × 11.5 courtyard adds 2.675 and 1.925
per side to cover datum variation and assembly allowance.

The lead section is 0.50 × 0.25 with general ±0.05, true position
within 0.25, tail 4.10 ±0.50. Check the stricter assembly budget in
the README. Review wave solder limits on pp1–2.
