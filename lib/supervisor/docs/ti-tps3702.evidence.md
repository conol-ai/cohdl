# TPS3702CX18DDCT and TPS3702CX33DDCT

TI SBVS251A, January 2015 revised February 2024, 33 pages.
`inputs/phase4/doc/ti-tps3702.pdf` recorded 2026-12-24 UTC from
<https://www.ti.com/lit/ds/symlink/tps3702.pdf>.
SHA-256 `3f1fb9255cfa9b220938447e903cc6d72eae2abe228393bcb8f1afcb4adb52c8`.
Redistribution rights unverified. Page 24 (9 November 2025) lists
both exact DDCT orders as Active, Production, thin DDC-6, 250 small
T&R, -40..125 C, markings ZAWO and ZAQO respectively. Pages 28-29
(18 June 2025) give Q3 and reel diameters 179 and 180 mm respectively.

Pages 3-6, 11-12 and 21 give UV1 and OV6 as separate active-low
open drains requiring pull-ups. GND2, SENSE3, SET4 and VDD5 complete
the top view. Use VDD 2..18 V with local 0.1 uF ceramic, outputs up
to 18 V and SENSE and SET 0..6.5 V. Explicitly select a band despite
the internal SET bias. Table 10-2 nominal UV falling / OV rising in V:

| Order | SET ≤0.25 V | SET ≥0.75 V |
| --- | --- | --- |
| TPS3702CX18DDCT | 1.64 / 1.96 | 1.73 / 1.87 |
| TPS3702CX33DDCT | 3.00 / 3.60 | 3.17 / 3.43 |

Page 6 gives nominal 300 us startup and 19/35 us propagation
for falling/rising SENSE at the specified overdrive. In UVLO above
POR, UV sinks and OV floats. Below POR the states are unreliable.

Pages 30-32, DDC0006A 4214841/E (08/2024), match the existing
TI_DDC0006A_R005 body (1.10 maximum) and centred top view, +y down.
Pins 1..3 descend on the left, 4..6 ascend on the right. The
1.10 by 0.60 lands have radius 0.05, pitch 0.95, row spacing 2.70
and full paste (0.125 stencil example). The 4.30 by 3.60 courtyard
and zero added mask relief are existing choices. Confirm mask
tolerances with the fabricator. No EP or drills.
