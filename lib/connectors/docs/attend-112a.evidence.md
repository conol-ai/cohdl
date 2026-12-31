# ATTEND 112A-TAAR-R03

## Primary sources read on 2026-12-16

- `112A-TAAR-R03` [Drawing 112A-TAAR-R03_B_1 rev 1.0, approved 2013-10-31](https://www.attend.com.tw/data/download/file/112A-TAAR-R03.pdf) (SHA-256 `2ba90ab3b77178b1719abc522b020c426b0a7da79610ef20128da3994ae932fa`).
- `112A-TAAR-R03` [Specification and Performance, 2012-09-12](https://www.attend.com.tw/data/download/file/112A-TAAR-R03_Spec.pdf) (SHA-256 `9c501c95eb90c2dfbc360512369f3e5b62f019a9ec371db16ceff8eac33c2fd5`).

The 311,133-byte drawing stays outside this package because adding it
would exceed the PDF budget of 27,288,503 bytes (LIBRARY.md section 2
condition 3). The hash identifies the single sheet used for this entry.
ATTEND requires permission to copy the separate five-page performance
specification (footer on p. 1, LIBRARY.md section 2 condition 1). Only its
identity and technical findings are recorded here.

## Contact assignment and switch

Use the top view with the card entering from +Y. The pin table assigns
1 DAT2, 2 CD/DAT3, 3 CMD, 4 VDD, 5 CLK, 6 VSS, 7 DAT0 and 8 DAT1.
The socket does not supply power. Connect DAT3 as CS for SPI or as data
for a four-bit bus. Connect DAT1 and DAT2 for four-bit operation.
The shell contacts marked G go to ground. The two S pads form one
DETECT signal. The switch diagram shows S connected to G when **empty**
and open with a card inserted. With a pull-up, a high level means inserted.
Pin 2 and the mechanical detect circuit have separate functions.

The drawing and specification pp. 1–2 agree on -40 to +90 °C and 0.5 A
maximum per contact. The connector rating of 100 V AC/DC does not specify
the card supply voltage. The drawing recommends 1.0 mm board thickness.

## Land reconstruction in mm

Use the left and rear housing edges as the drawing datum. The library
origin is (1.22 + 7.70/2, 9.95 + 1.50/2) = (5.07, 10.70) from this datum.
Pin 8 is on the left. Pin 1 is on the right and the dot is outside that
side of the shell.

| Lands | X from left edge | Y from rear edge | Copper |
|---|---|---|---|
| 8 through 1 | 1.22 + (8 - pin) × 1.10 | 10.70, except 10.30 for 2 and 10.90 for 4 and 6 | 0.70 × 1.50 |
| S1, G1, S2, G2 | 2.05, 4.90, 7.75, 10.60 | 0.30 (extends from -0.30 to +0.90) | 1.80 × 1.20 |
| G3 | -0.25 + 1.40/2 | 12.60 + 1.90/2 | 1.40 × 1.90 |
| G4 | 12.90 + 1.40/2 | 13.60 + 1.90/2 | 1.40 × 1.90 |

The courtyard covers the unoccupied socket. The card centreline is
5.72 from the left side, x = +0.65 in the library. Reserve access and
clearance beyond the mouth. The drawing shows reference projections
of 0.8 pressed, 1.8 inserted and 4.9 ejected. No card or eject travel
is part of the STEP body. Check mechanical clearance in the host board.
