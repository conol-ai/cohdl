# Littelfuse SMF bidirectional TVS diodes

## Sources and scope

Reviewed 2027-01-02. Both editions of the Littelfuse SMF series datasheet
have six pages. The four bidirectional orders, marks and electrical values
on p. 2 agree across the two readings.

- [Littelfuse, JC 11/02/23](https://www.littelfuse.com/assetdocs/tvs-diodes-smf-datasheet?assetguid=7eb8a5b6-bdd0-4561-8f19-0c3cc6f9b2af).
  The manufacturer reading covers p. 2 electrical data and notes, p. 5
  package data and p. 6 ordering options. No file digest is available for JC.
- [Octopart mirror, GD 05/18/23](https://datasheet.octopart.com/SMF18A-Littelfuse-datasheet-170905047.pdf).
  The filename names SMF18A, but the document covers the series.
  **GD only** — 831969 bytes, SHA-256
  `0afc718a2d9377c7b3733d5f00dfa069b7bc52a7f68345baf9ea877c0e4a3eac`.
  The page images support the checks below, including the thermal limits
  and curves on pp. 1, 3–4. The package ships these findings only because
  permission to redistribute the PDFs has not been established.

## Orders and connections

Each link identifies a Littelfuse order at DigiKey. Match the manufacturer
and the full MPN together. Parts from Diotec or Hongjiacheng with similar
codes are outside this selection.

| Littelfuse MPN | Mark | Device | Part |
|---|---|---|---|
| [SMF5.0CA](https://www.digikey.ca/en/products/detail/littelfuse-inc/SMF5-0CA/11206223) | HE | `LITTELFUSE_SMF5_0CA` | `TVS_LITTELFUSE_SMF5_0CA` |
| [SMF17CA](https://www.digikey.com/en/products/detail/littelfuse-inc/SMF17CA/11206200) | IR | `LITTELFUSE_SMF17CA` | `TVS_LITTELFUSE_SMF17CA` |
| [SMF24CA](https://www.digikey.com/en/products/detail/littelfuse-inc/SMF24CA/11206190) | IZ | `LITTELFUSE_SMF24CA` | `TVS_LITTELFUSE_SMF24CA` |
| [SMF28CA](https://www.digikey.com/en/products/detail/littelfuse-inc/SMF28CA/11206218) | JG | `LITTELFUSE_SMF28CA` | `TVS_LITTELFUSE_SMF28CA` |

Page 6 distinguishes the standard order (3,000 on a 7-inch reel) from
`-T13` (10,000 on a 13-inch reel). Only the standard orders above are
modeled. C selects bidirectional operation and A denotes 5% VBR tolerance.

The diagrams on GD pp. 1 and 3 and marking rules on pp. 5–6 show symmetric
operation without a cathode band. Both terminals are required. The library
assigns IO1 to pad 1 on the left and IO2 to pad 2 on the right by convention.
Either terminal can face the protected line. All four implement
`TVS_Bidirectional` and share the Littelfuse SMF SOD-123FL land
`LITTELFUSE_SOD123FL_CA`. See [land evidence](littelfuse-smf-land.evidence.md).

## Electrical limits

Page 2 uses TA = 25 °C unless specified otherwise. VR is the working
standoff magnitude in either direction and the sole `voltage_rating`
for D001. VBR is the breakdown interval measured after applying the
listed IT for 300 µs with a square pulse or equivalent (note 1).
VC is the maximum clamp voltage at that row's peak pulse current IPP.
Neither test establishes a higher working voltage.

| Order | VR (V) | VBR (V) | IT (mA) | Max IR at VR (µA), CA | Max IPP (A) | Max VC at IPP (V) |
|---|---:|---:|---:|---:|---:|---:|
| SMF5.0CA | 5.0 | 6.40–7.00 | 10 | 800 | 21.7 | 9.2 |
| SMF17CA | 17 | 18.90–20.90 | 1 | 1.0 | 7.2 | 27.6 |
| SMF24CA | 24 | 26.70–29.50 | 1 | 1.0 | 5.1 | 38.9 |
| SMF28CA | 28 | 31.10–34.40 | 1 | 1.0 | 4.4 | 45.4 |

The IR column includes p. 2 note 4 once. For bidirectional orders with
VR ≤ 10 V, double the tabulated leakage limit. Only SMF5.0CA qualifies
here (400 µA × 2 = 800 µA). The other three retain 1.0 µA each.

## Pulse and temperature checks

The IPP and VC pairs use the 10/1000 µs exponential surge (p. 2 note 2,
GD p. 4 Fig. 4), with a 10 µs rise and decay to half peak at 1,000 µs.
GD p. 1 rates a non-repetitive pulse at 200 W for this waveform at
TA = 25 °C. The separate 1,000 W figure uses 8/20 µs. Neither is a
continuous rating. The 0.01% duty figure in the feature list alone
does not establish repetitive surge capability.

GD p. 3 Fig. 2 relates peak power to pulse width. Above an initial
junction temperature of 25 °C, derate peak power and current using
the SMF5.0–SMF100 curve in GD p. 4 Fig. 3. GD p. 1 gives an operating
junction range of −65 to +150 °C and storage of −65 to +175 °C.
The 1 W dissipation figure assumes an infinite heat sink at a lead
temperature of 50 °C.

Before use, confirm the current manufacturer revision and reel code.
Check the actual terminal voltage difference, leakage budget, transient
waveform, repetition, initial junction temperature and the protected
circuit's clamp tolerance. D001 cannot establish those margins.
Confirm the package drawing separately. The GD p. 5 table ends at H,
while the JC reading also lists I and J.
