# Littelfuse SMAJ, 400 W

Private input `inputs/addendum23/doc/zlf-sma-oc.pdf` and adjacent
`.pdf.source.json`, 2026-12-24 UTC, 1195761 bytes, five pages.
The Littelfuse revision footer reads November 17, 2011, 16:25.
SMAJ14A SMAJ14CA SMAJ15A SMAJ250A SMAJ26A SMAJ26CA SMAJ30A SMAJ30CA · <https://datasheet.octopart.com/SMAJ30CA-Littelfuse-datasheet-11547152.pdf>
SHA-256 `6cc98530f686dabe3ff25f9695dfe3529d686065979caf134569b1689077e972`.
Octopart mirror only. See README for the printed series reference and
outstanding source checks. No redistribution permission established.

## Electrical rows

Page 2, 25 °C. VR is reverse standoff. VBR is measured at 1 mA.
Maximum IR at VR is 1 µA throughout this selection. The double-leakage
note for low-voltage bidirectional orders does not apply. VC is the
maximum clamp at the tabulated peak pulse current. The last column
copies the marks in this edition only. The family file E230531 on
page 1 cannot fill the blank for SMAJ250A. No certification is claimed.

| Order | Direction | Mark | VR (V) | VBR (V) | VC (V) | IPP (A) | Agency cell |
|---|---|---|---:|---|---:|---:|---|
| SMAJ14A | uni | BK | 14 | 15.60–17.20 | 23.2 | 17.2 | X |
| SMAJ14CA | bi | XK | 14 | 15.60–17.20 | 23.2 | 17.2 | X |
| SMAJ15A | uni | BM | 15 | 16.70–18.50 | 24.4 | 16.4 | X |
| SMAJ250A | uni | SZ | 250 | 279–309 | 405 | 1.0 | blank |
| SMAJ26A | uni | CE | 26 | 28.90–31.90 | 42.1 | 9.5 | X |
| SMAJ26CA | bi | YE | 26 | 28.90–31.90 | 42.1 | 9.5 | X |
| SMAJ30A | uni | CK | 30 | 33.30–36.80 | 48.4 | 8.3 | X |
| SMAJ30CA | bi | YK | 30 | 33.30–36.80 | 48.4 | 8.3 | X |

Pages 1 and 3, notes 1 and 2 and figures 2 and 3. The 400 W peak is
for a non-repetitive 10/1000 µs pulse at TA = 25 °C with 5 by 5 mm
of copper at each terminal. Derate above 25 °C ambient. The lands alone
do not provide this copper. The 0.01% feature line gives no assurance
of repetitive service. The 3.3 W figure requires an infinite heat sink
at TA = 50 °C. Junction and storage range is −65 to +150 °C.
Check transients, thermal design and the actual terminal differential.
D001 uses VR. For a positive shunt connect the band to the protected
line and the anode to return. See [TVS shunt polarity](README.md#tvs-shunt-polarity)
for the `ReverseBiased` check and its limits.

## Drawing and assembly

Page 4 metric DO-214AC limits in mm. Lead width A 1.25–1.65, moulding
B 3.99–4.50 by C 2.54–2.79, seated D 1.98–2.29, foot E 0.78–1.52,
gap F ≤0.203, span G 4.93–5.28, stock H 0.152–0.305. See
`drawn-outline.evidence.md` for the independent generated bodies.

Use minimum J and L 2.10 along x, minimum I 1.80 across y and maximum
inner gap K 2.30. The resulting rectangles span |x| 1.15–3.25,
centres ±2.20. Centred worst-case side and toe margins are 0.075
and 0.61. At minimum G and maximum E the heel may reach 0.205 into
the gap. Library choices include plain SMD mask and paste, no holes,
7.8 by 4 courtyard, silk and reference. Check etch, stencil, mask,
placement and solder joint tolerances. Verify creepage and clearance
in the application, especially at 250 V standoff and 405 V clamp.
The lead-free peak is 260 +0/−5 °C, 20–40 s within 5 °C of peak.
280 °C is a separate do-not-exceed limit.

Pages 4–5. The drawing has no numeric pins. In the page 4 view the
band at left marks cathode 1 by library convention, with anode 2 at
right. Rotate the page 5 marking example as a whole. CA has IO1 and
IO2 and no cathode marking. C selects bidirectional operation and A
the 5% tolerance. Page 5 lists 5000 per reel, 12 mm tape, 13 inch reel.
Preserve the page 2 order codes without additional suffixes.
