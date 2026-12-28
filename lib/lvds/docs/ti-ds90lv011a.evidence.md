# Texas Instruments DS90LV011ATMF/NOPB

DS90LV011ATMF/NOPB | <https://www.ti.com/lit/ds/symlink/ds90lv011a.pdf>

SNLS140C, revised April 2013, 14 PDF pages. Supplied reading copy
`inputs/phase4/doc/ti-ds90lv011a.pdf.pdf`. URL from the adjacent
`.source.json` dated 2026-12-24 UTC. Measured SHA-256
`20709a66c2f7c95ded792a5f842deba85ff7cb6d4a90119796af5e94d397646d`.
No independent authentication or download. No redistribution clearance
under the reproduction notice on p. 14 (LIBRARY.md section 2, condition 1).

## K01183

The 1 November 2025 addendum on p. 7 lists DS90LV011ATMF/NOPB as
Active, Production, SOT-23 DBV-5, small tape and reel, 1000, marking
N01, −40 to 85 °C. Pages 9–10 confirm quantity. Page 9 lists both
178 and 180 mm reels, quadrant Q3. This is a dated status only.
Use the independent TI order. The National Semiconductor inventory
field DS90LV011ATMF lacks the suffix and establishes no substitution.

Figure 1 on p. 1 and Table 1 on p. 5 agree. Pins 1 and 2 are VDD
and GND. Pin 5 TTL IN high drives pin 4 OUT+ above pin 3 OUT−.
The input accepts low from ground to 0.8 V and high from 2 V to VDD.
Page 2 recommends 3.0–3.6 V supply (4 V stress limit). Page 3 requires
a resistive load for specified operation. With 100 ohms differential,
|VOD| is 250–450 mV and VOS is 1.125–1.375 V. This implies 2.5–4.5 mA
in that load. The 24 mA short-circuit limit is a stress value.

## Mechanical check

Pages 11–13 show DBV0005A 4214839/K (August 2024). Use the centred
top view, y down. Pins 1–3 run down the left at x = −1.30 mm and
y = −0.95, 0, 0.95 mm. Pins 4–5 return up the right at x = 1.30 mm.
Five 1.10 × 0.60 mm lands with R0.05 typical, no EP, hole or pad
for the optional stub. The supplied F0105 comparison has square corners.
The shared sot::TI_DBV0005A_R005_NSMD follows TI. Full-size paste
matches the 0.125 mm stencil example. Mask relief 0.05 mm per edge
is a process choice within TI's 0.07 maximum for preferred NSMD.

Page 11 gives A 0.90–1.45 mm, A1 0–0.15 typical and A2 (1.1)
reference. The shared STEP uses 1.20, 0.10 and 1.10 respectively.
Foot length 0.45, width 0.40 and gauge 0.15 mm fit 0.30–0.60,
0.30–0.50 and 0.08–0.22. Reserve 1.45 mm plus assembly clearance.
