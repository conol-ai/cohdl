# Bourns SMAJ in SMA (DO-214AC)

SMAJ Transient Voltage Suppressor Diode Series, Rev. 09/20 (p. 5), six pages
including the disclaimer. The offline copy `inputs/phase2/doc/b-smaj.pdf`
matches the SHA-256 in `b-smaj.pdf.source.json`, which records retrieval on
2026-12-24 UTC from <https://www.bourns.com/docs/Product-Datasheets/SMAJ.pdf>.
SHA-256 `39fd714538fc4ff8f6f43bdae9f11b5278a0e80fe32bfec07b2391d7df069195`.
No redistribution rights established. Only the evidence is included.

## Ordering and limits

Page 1 assigns A to unidirectional and CA to bidirectional, both 5%.
These codes have the blank reel suffix (13 inch, 5000 per reel on p. 5).
Page 3 identifies the band as cathode on A and shows no band for CA.
Pin numbering follows the library. See the source manifest for connections.

Page 2 at TA = 25 C. The voltage field uses VRWM. Leakage at VRWM includes
note 3, doubling the printed 800 uA for the two low-voltage CA orders.
Each clamp limit belongs to its own peak current and waveform (us).

| MPN | Mark | VRWM V | VBR min..max V | IT mA | IR max uA | VC V / IPP A 10/1000 | VC V / IPP A 8/20 |
|---|---|---|---|---|---|---|---|
| SMAJ12CA | UE | 12 | 13.3..14.7 | 1.0 | 1 | 19.9 / 20.1 | 25.9 / 100.5 |
| SMAJ15CA | UM | 15 | 16.7..18.5 | 1.0 | 1 | 24.4 / 16.4 | 31.7 / 82.0 |
| SMAJ22CA | UX | 22 | 24.4..26.9 | 1.0 | 1 | 35.5 / 11.3 | 46.2 / 56.5 |
| SMAJ24A | IZ | 24 | 26.7..29.5 | 1.0 | 1 | 38.9 / 10.3 | 50.6 / 51.5 |
| SMAJ40A | JR | 40 | 44.4..49.1 | 1.0 | 1 | 64.5 / 6.2 | 83.9 / 31.0 |
| SMAJ40CA | VR | 40 | 44.4..49.1 | 1.0 | 1 | 64.5 / 6.2 | 83.9 / 31.0 |
| SMAJ48A | JX | 48 | 53.3..58.9 | 1.0 | 1 | 77.4 / 5.2 | 100.6 / 26.0 |
| SMAJ48CA | VX | 48 | 53.3..58.9 | 1.0 | 1 | 77.4 / 5.2 | 100.6 / 26.0 |
| SMAJ5.0A | HE | 5.0 | 6.40..7.00 | 10 | 800 | 9.2 / 43.5 | 12.0 / 217.5 |
| SMAJ5.0CA | TE | 5.0 | 6.40..7.00 | 10 | 1600 | 9.2 / 43.5 | 12.0 / 217.5 |
| SMAJ6.0A | HG | 6.0 | 6.67..7.37 | 10 | 800 | 10.3 / 38.8 | 13.4 / 194.0 |
| SMAJ6.0CA | TG | 6.0 | 6.67..7.37 | 10 | 1600 | 10.3 / 38.8 | 13.4 / 194.0 |
| SMAJ60CA | WK | 60 | 66.7..73.7 | 1.0 | 1 | 96.8 / 4.1 | 125.8 / 20.5 |

Pages 1 and 4 give 400 W minimum peak capability for a non-repetitive
10/1000 us pulse (1 ms to half value). Derate peak power or current above
25 C ambient to zero at 150 C. The separate 1 W steady-state specification
uses TL = 75 C and falls to zero at TL = 150 C. For these A orders only,
VF max is 3.5 V at 35 A. IFSM is 40 A for an 8.3 ms single half sine
superimposed on rated load, at most four pulses per minute (p. 1 note 3).

## Land decision in mm

Page 3 uses separate letter keys for the package and the land. On the land,
A is the inner gap (max 2.70), B the transverse width (min 2.10), C the
axial length (min 1.27). The library SMA width 1.70 falls short. Keep its
2.30 gap and 2.10 length as process choices, widening to 2.10. Centred on
the body, each pad spans 1.15 to 3.25 radially. Even at E max 5.28 the toe
allowance is 0.61. At E min 4.93 and H max 1.52 the heel can reach 0.945,
leaving 0.205 uncovered inward. Lead width C max 1.65 leaves 0.225 per side.
The 8.00 by 3.90 courtyard covers copper and the 5.28 by 2.79 outline.

In the side view G (1.98..2.29) already reaches the seating plane.
The model takes G max. F is an internal clearance within that height.
