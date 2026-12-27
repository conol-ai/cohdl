# R09120 · INA240A1D

Texas Instruments SBOS662C, July 2016 revised December 2021, 39 pages.
INA240A1D <https://www.ti.com/lit/ds/symlink/ina240.pdf>
Read the existing `lib/@contrib/current-sense/docs/ti-ina240-sbos662c.pdf`
in this repository. SHA-256
`0ed9568bacb908c3d8476ddc2dd1e76134995ed2af1d55590d950b9f1daa64e9`.
No duplicate PDF, independent origin authentication or new distribution grant.

Page 27 (4 November 2026 addendum) lists INA240A1D, SOIC (D), 8,
75 per tube. Page 1 assigns 20 V/V to A1 and 100 V/V to A3.
Use the D column on p. 3. IN− on 1 goes to the load side and IN+ on
8 to the supply side. GND 2, REF2 3, NC 4 (open or ground only),
OUT 5, VS 6, REF1 7. Use Kelvin connections and bypass locally with
0.1 µF (p. 23). Check swing and saturation before applying the gain.

Drive **each** reference from 0 V to the actual VS. For bidirectional
use, tying one to GND and one to VS sets the zero-current output to
half supply (section 8.4.1). Supply 2.7–5.5 V, absolute maximum 6 V,
input common mode −4 to 80 V (p. 4). D001 applies the 5.5 V ceiling
across the whole component. It can flag valid high-side sensing and
cannot enforce minimum VS, NC wiring or reference tracking. Review all
three independently.

## D0008A

Pages 33–35, 4214825/C (02/2019). Inches control per p. 33.
Multiply by 25.4 for 1.5494 by 0.6096 mm lands with 0.0508 radius,
5.4102 row separation and 1.27 pitch. Turn the p. 34 top view 90°
counterclockwise (+y down) to match `soic::TI_D0008A_4214825C`.
Pad 1 is lower left. Copper-following mask/paste are inherited process
defaults. Check mask registration against the 0.0028 inch NSMD example.
The existing model uses the full 0.069 inch maximum, 1.7526 mm,
explaining the 0.0026 mm difference from the rounded 1.75 label.
The shared generator counts individual heights as unknown.
