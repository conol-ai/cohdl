# Vishay BZT03 positive-rail suppressors

## Sources

The document numbers below link to Vishay's document service. The hashes
identify the PDF copies examined offline on 2027-01-02.

- [Vishay Semiconductors, BZT03-Series, 85599](https://www.vishay.com/docs/85599/bzt03.pdf),
  Rev. 1.8, 11-Sep-2019, 4 pages. Page 1 covers the application, package,
  ordering example and absolute limits. Page 2 gives the electrical rows
  and both test notes. Page 3 shows thermal conditions, surge duration
  and the SOD-57 outline. SHA-256
  `02476aeceb979dc3c76a73ad0c4963bbb2a0de7aeb4e8b15897863a25cbb8215`.
- [Vishay Semiconductors, SOD-57 outline, 84006](https://www.vishay.com/docs/84006/sod-57.pdf),
  Rev. 1.0, 24-Nov-2021, 1 page. Page 1 reproduces drawing 20543 from
  85599 p. 3. SHA-256
  `5e1b751b86e78058dc47ec3e4921be8109cd3f72c67864fb7bb1668f29730100`.

## Device and order identity

The seven CERN entries use bare device names, the `Diodes:Diode Zener`
symbol and SOD57 case. Their voltage field gives nominal Zener voltage.
The library uses `Vishay` for the manufacturer, as for the SMBJ family.
The document header reads Vishay Semiconductors. Each part selects a
separate reel order. The source does not specify the packaging.

The example on 85599 p. 1 gives BZT03C6V2-TR for tape and reel and
BZT03C6V2-TAP for ammopack. It establishes the suffix convention for
that example only. The links below identify individual orders checked
on 2027-01-02. Distributor listings corroborate the full order strings.
Electrical limits come from Vishay. Stock and lifecycle need a fresh
check at procurement.

| CERN ID | Bare type on p. 2 | Device | Part | Reel order and listing |
|---|---|---|---|---|
| R06621 | BZT03C10 | `VISHAY_BZT03C10` | `D_VISHAY_BZT03C10_TR` | [BZT03C10-TR](https://www.newark.com/vishay/bzt03c10-tr/diode-zener-10v-3-25w/dp/05M3977) |
| R06622 | BZT03C12 | `VISHAY_BZT03C12` | `D_VISHAY_BZT03C12_TR` | [BZT03C12-TR](https://www.mouser.com/en/ProductDetail/Vishay-Semiconductors/BZT03C12-TR?qs=yIvl1B2wDi7l0EBLaQSfAg%3D%3D) |
| R06623 | BZT03C13 | `VISHAY_BZT03C13` | `D_VISHAY_BZT03C13_TR` | [BZT03C13-TR](https://www.newark.com/vishay/bzt03c13-tr/diode-zener-13v-1-3w/dp/32C9874) |
| R06624 | BZT03C15 | `VISHAY_BZT03C15` | `D_VISHAY_BZT03C15_TR` | [BZT03C15-TR](https://www.mouser.com/en/ProductDetail/Vishay-Semiconductors/BZT03C15-TR?qs=yIvl1B2wDi4lyeNmfjASMg%3D%3D) |
| R06625 | BZT03C20 | `VISHAY_BZT03C20` | `D_VISHAY_BZT03C20_TR` | [BZT03C20-TR](https://www.newark.com/vishay/bzt03c20-tr/diode-zener-20v-3-25w/dp/05M3983) |
| R06626 | BZT03C51 | `VISHAY_BZT03C51` | `D_VISHAY_BZT03C51_TR` | [BZT03C51-TR](https://canada.newark.com/vishay/bzt03c51-tr/diode-zener-sod57/dp/27AK1020) |
| R06627 | BZT03C7V5 | `VISHAY_BZT03C7V5` | `D_VISHAY_BZT03C7V5_TR` | [BZT03C7V5-TR](https://www.newark.com/vishay/bzt03c7v5-tr/diode-zener-7-5v-3-25w/dp/05M3996) |

## Voltage limits at 25 °C ambient

Use the **last column** of 85599 p. 2 for `voltage_rating`. Note 2
defines STAND OFF VR as the recommended supply voltage. D001 accepts
a rail at that voltage and flags a higher voltage. For example, the
BZT03C10 limit is 8.2 V. Its 7.5 V leakage test, 10 V nominal Zener
voltage and 14.8 V maximum pulse clamp describe different conditions.

Both IR columns give maxima in µA at the VR immediately to their right.
VZ is measured with pulsed IZT1. Dynamic resistance ZZ and temperature
coefficient TCVZ also refer to IZT1. The clamp columns give maximum
V(CL)R at IRMS for the 10/1000 µs exponentially falling pulse of note 1
(50% at 1000 µs).

| Type | VZ min/nom/max (V) | IZT1 (mA) | Leakage IR (µA) | Test VR (V) | ZZ typ/max (Ω) | TCVZ min/max (%/K) | Clamp (V) | IRMS (A) | Stand-off IR (µA) | Stand-off VR (V) |
|---|---|---:|---:|---:|---|---|---:|---:|---:|---:|
| BZT03C10 | 9.4/10/10.6 | 50 | 10 | 7.5 | 2/4 | 0.05/0.09 | 14.8 | 20.3 | 20 | 8.2 |
| BZT03C12 | 11.4/12/12.7 | 50 | 3 | 9.1 | 4/7 | 0.05/0.1 | 17 | 17.7 | 5 | 10 |
| BZT03C13 | 12.4/13/14.1 | 50 | 2 | 10 | 5/10 | 0.05/0.1 | 18.9 | 15.9 | 5 | 11 |
| BZT03C15 | 13.8/15/15.6 | 50 | 1 | 11 | 5/10 | 0.05/0.1 | 20.9 | 14.4 | 5 | 12 |
| BZT03C20 | 18.8/20/21.2 | 25 | 1 | 15 | 6/15 | 0.06/0.11 | 28.4 | 10.6 | 5 | 16 |
| BZT03C51 | 48/51/54 | 10 | 1 | 39 | 25/60 | 0.07/0.12 | 70.8 | 4.2 | 5 | 43 |
| BZT03C7V5 | 7/7.5/7.9 | 100 | 750 | 5.6 | 1/2 | 0/0.07 | 11.3 | 26.5 | 1500 | 6.2 |

## Pulse and continuous limits

The CERN 600 W value corresponds to the non-repetitive peak PZSM at
100 µs and 25 °C junction temperature (85599 p. 1 and p. 3, Fig. 4).
The repetitive peak reverse limit PZRM is 10 W. Neither peak value
specifies continuous dissipation or the p. 2 clamp waveform.

Page 1 gives absolute Ptot limits of 3.25 W with 10 mm lead length
and lead temperature held at 25 °C, and 1.3 W at 25 °C ambient.
Page 3, Figs. 1–2 tie the ambient curve to a test board with 25 mm
spacing and show derating. The 10.16 mm pitch of `VISHAY_SOD57_H1016`
differs from that setup. Evaluate continuous dissipation for the actual
mounting and temperature.

## Connection and marking

Use these models only as reverse-biased shunts from a positive rail to
ground. Both pins are required and passive. In the component-side view
of `VISHAY_SOD57_H1016`, pin 1 (K, Cathode, banded end) is at negative
x on the protected rail. Pin 2 (A, Anode) is at positive x on ground.
The `ReverseBiased` marker makes D002 flag a grounded cathode.

Drawing 20543 shows a dark end on the left. It gives no pin numbers
or explicit K/A legend. [Vishay body marking, 88912](https://www.vishay.com/docs/88912/diodesgroupbodymarking.pdf),
24-Sep-2026, p. 26 of 26, gives the BZT03Cxx type marking. Its SOD-57
illustration also lacks an explicit K/A legend. SHA-256
`1ee40518a401d5279432cde6c345b7af3e82abe55d83b389d3f196586f2b5114`.
The band-to-K mapping and pad numbers are library conventions. Verify
polarity on the actual order before assembly. See the [forming limits](vishay-axial.evidence.md).
