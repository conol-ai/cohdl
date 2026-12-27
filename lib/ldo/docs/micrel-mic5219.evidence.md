# MIC5219-3.3YM5

Micrel M0371-061809, June 2009, 14 pages. Local input
`inputs/doc/mic5219.pdf` received 2026-12-26 UTC.
Publisher link for MIC5219-3.3YM5 in `inputs/doc/sources.txt` is <https://ww1.microchip.com/downloads/en/DeviceDoc/mic5219.pdf>.
SHA-256 `b36f990c91d40c48f6ed8e7c29a200860419471fc635a6632ddd58208075aede`.
Private reading copy. Redistribution permission unverified.

Pages 2-4 identify LG33, lead-free fixed 3.3 V M5. IN1 supplies
2.5..12 V subject to dropout. GND2 returns current. Drive EN3
high for operation or tie to IN. Low or open shuts down. BYP4 may
float. ADJ belongs to the adjustable device. OUT5 needs a capacitor.
Pages 1 and 9-11 describe 150..200 mA applications with **500 mA peak**
at startup. Size continuous load from dissipation and junction temperature.
For this output, p. 9 recommends at least 1 uF with BYP open or 2.2 uF
with 470 pF on BYP. Check ESR. Fit 1 uF input bypass for a battery
or long supply lead per p. 9. The 260 C / 5 s lead limit on p. 4
is not a reflow profile.

## M5 land assessment

Rotate the p. 13 top view 90 degrees counterclockwise to put pin 1
upper left and pins 1..3 down the left (board y down). Package dimensions
in mm are length 2.90 +/- 0.10, width 1.60 +/- 0.10, tip span
2.80 +/- 0.20, pitch 0.95 typical, lead width 0.25..0.50, foot
0.45 +/- 0.10, and overall height 0.90..1.45.

R09982 was rechecked against `inputs/mouldfix/doc/mic5219.pdf` with the
hash above. Page 13 lower drawing, side view 1, dimensions the plastic
at 1.10 +/- 0.20 above a 0.00..0.15 gap to the seating plane. The old
DBV solid used 1.375 mm of plastic. The [M5 model](../models/MICREL_M5_5219.step.md)
uses 0.15 + 1.30 = 1.45 mm. Note 4 calls for the 0.20 gauge plane.
Check both the projected length there and actual contact at z = 0.

The drawing gives an outline only. Retain the rectangular copper of
`logic::SOT5P95X300X145N` as a process decision. Radial copper
0.75..1.85 covers the centred foot from 1.30 - 0.55 to a maximum
tip at 1.50. Width 0.60 gives 0.05 each side on a centred maximum
lead and 0.35 between pads. The 4.2 x 3.4 courtyard clears copper
by at least 0.25. Confirm placement tolerance, mask, paste and
thermal layout before assembly.
