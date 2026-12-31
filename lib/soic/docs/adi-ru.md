# ADI RU-20 and RU-24

AD5330BRU and AD5340BRU | <https://media.digikey.com/pdf/Data%20Sheets/Analog%20Devices%20PDFs/AD5330.pdf> | SHA-256 `ea1bceadc4bdb6bc9d3360b9422b762ab7dfdc85620c92536e3d20fb6a5eff8b`

ADI Rev. 0 (2000), 20 pages, supplied DigiKey archive
`inputs/phase3/doc/adi-ad5340-dk.pdf`. See the matching source record
and pin audit in dac. No confirmed direct manufacturer URL or permission
to redistribute. No vendor CAD. Page 4 assigns RU-20 and RU-24 respectively.
Rotate the pin views on pp. 5 and 7 a quarter turn counterclockwise
to obtain p. 20 as drawn. In the centred top view (+y down), the bottom
row starts at left and the upper row returns right to left.

## Drawing dimensions in mm

Page 20 gives 0.65 BSC pitch, span 6.25–6.50, foot 0.50–0.70 and lead
width 0.19–0.30 for both. Bodies are 4.30–4.50 across and 6.40–6.60
or 7.70–7.90 along the rows. No EP or holes. Both are at most 1.10 high,
which excludes the existing 1.20 high shared bodies. The independent
generated outlines use the metric callouts in adi-ru-outline.evidence.md.
Allow the full drawing limits for enclosure clearance.

## Derived process choices

No land recommendation in this revision. Assuming centred leads and using
the full foot length as horizontal projection gives the conservative
radial interval [6.25/2 − 0.70, 6.50/2] = [2.425, 3.250].
Extend it 0.300 inward and 0.325 outward for a 1.450 land at 2.850.
Width 0.400 leaves 0.050 per side over maximum lead width and 0.250
between neighbours. Rectangular copper, mask relief 0.050 per side
(0.150 web), full paste, 0.12 radius index dot and centred 7.6 × 8.0
or 8.9 × 8.0 courtyard are library choices. End centres are ±2.925
or ±3.575. Body and copper margins exceed 0.25. Qualify placement
tolerances, stencil, solder joints and reflow against the actual lot.
