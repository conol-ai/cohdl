# Texas Instruments five-lead line interfaces

SN65LVDS1DBVT and SN65LVDS2DBVR | <https://www.ti.com/lit/ds/symlink/sn65lvds1.pdf>

SLLS373M, revised March 2024, 44 PDF pages. Supplied reading copy
`inputs/phase4/doc/ti-sn65lvds1.pdf`. URL from the adjacent
`.source.json` dated 2026-12-24 UTC. Measured SHA-256
`9d045ddafb5f3e5e28b5ba46f2d8c00b6911fd04cc7b0a2110bee27236aa9aca`.
No independent authentication or download. No redistribution clearance
under the reproduction notice on p. 44 (LIBRARY.md section 2, condition 1).

The 22 December 2026 addendum on p. 33 lists each exact order as
Active, Production, SOT-23 DBV-5, −40 to 85 °C. Pages 35–36 confirm
quantities and p. 35 gives 178 mm reels with pin 1 in Q3.
These are dated records only. Both take VCC on 1 and GND on 2.
Section 6.3 on p. 4 recommends 2.4–3.6 V (absolute maximum 4 V).
Use nominal 3.3 V. D001 compares the annotated voltage of each
connected net, including signal nets, with the instance's single
3.6 V `voltage_rating`. It flags voltages above that limit and
checks neither the minimum supply voltage nor pin-specific limits.

## K01713 SN65LVDS1DBVT

Small tape and reel, 250, marking SAAI. The source symbol labels
3/4/5 as A/B/R. The DBV diagram and Table 5-1 on p. 3 and driver
truth table on p. 18 establish Z/Y/D. High D on 5 drives 4 Y high
and 3 Z low. Match the 100 ohm differential line at the receiver
(p. 14). At 100 ohms p. 5 gives |VOD| of 200–454 mV for
2.4 ≤ VCC < 3 V and 247–454 mV for 3 ≤ VCC < 3.6 V.
The latter implies 2.47–4.54 mA in the load. Do not extrapolate
that row to exactly 3.6 V. Steady common mode is 1.125–1.375 V.
The 10 mA maximum short-circuit figure is for fault testing.

Page 14 discusses full performance from 2.6 V. Allow reduced swing
below 3 V. D low is 0–0.8 V, high starts at 2 V. The 5 V high
limit and pp. 14–15 tolerance discussion must also respect the
VCC + 2 V stress ceiling on p. 4. Avoid 5 V drive during ramp or
at low supply and leave stress margin. Below 1.5 V outputs go high-Z.

## K01716 SN65LVDS2DBVR

Large tape and reel, 3000, marking SABI. Table 5-2 on p. 4 calls
A/B outputs in prose. Its I/O column, symbol on p. 3, input tests
on p. 6 and receiver function on pp. 14 and 18 establish inputs.
Pin 3 A minus pin 4 B ≥100 mV drives pin 5 R high, ≤−100 mV low.
Avoid the intermediate band. Fit an external matched termination
across A/B (100 ohms for a 100 ohm pair). Only LVDT has 110 ohms
built in. Check open-line fail-safe conditions separately (p. 16).

Page 4 requires |VID| 0.1–0.6 V and each input within 0 to
VCC − 0.8 V. Thus common mode must lie between |VID|/2 and
VCC − 0.8 V − |VID|/2. Page 16 gives 0.05–2.45 V at 3.3 V
and 100 mV differential. Page 14 discusses 0.05–2.35 V generally.
Use the intersection for design margin. Below 1.5 V I/O goes high-Z.
Page 6 gives VOL ≤0.4 V at 8 mA and VOH at −8 mA of at least
1.9 V at 2.4 V supply and 2.4 V at 3 V. Page 16 describes
2.6–3.6 V operation and places exactly 3 V in the 1.9 V band.
Budget only 1.9 V at that boundary. Verify reduced-supply operation
and downstream VIH before use.

## Both orders

Pages 38–40 show DBV0005A 4214839/K (August 2024). Match the top
view directly, origin centred and y down. At x = −1.30 mm, 1–3
run from −0.95 to +0.95 mm at 0.95 pitch. At x = +1.30 mm, 4 and
5 return up the right. Five 1.10 × 0.60 mm lands, typical R0.05,
no EP, hole or land for the optional stub. F0005 has square corners.
Use sot::TI_DBV0005A_R005_NSMD with TI's rounded example, full
paste per the 0.125 mm stencil example and a chosen 0.05 mm mask
relief per edge (preferred NSMD, maximum 0.07).

Page 38 gives A 0.90–1.45 mm, A1 0–0.15 typical, A2 (1.1)
reference. Shared STEP values are 1.20, 0.10 and 1.10 respectively.
Foot length 0.45, width 0.40 and gauge 0.15 mm fit 0.30–0.60,
0.30–0.50 and 0.08–0.22. Reserve 1.45 mm plus assembly clearance.
