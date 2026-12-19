# Same Sky UJC-H-G-SMT-2-P6-TR

- `UJC-H-G-SMT-2-P6-TR` [Manufacturer PDF rev 1.01, 2024-09-12](https://www.sameskydevices.com/product/resource/ujc-h-g-smt-2-p6-tr.pdf) (SHA-256 `397d90bf662ab6a32b125e17b04c8aad3bf2677c1941925b2c4251eacaead0fb`).

Retrieved 2026-12-16. The [unmodified data sheet](same-sky-ujc-h-g-smt-2-p6-tr.pdf)
names the full tape-and-reel code. Page 5 records the CUI Devices rebrand.
Only this exact order code is covered.

## Pin and rating checks

Page 3, left to right in the component-side PCB pattern, gives B12 GND,
B9 VBUS, A5 CC1, B5 CC2, A9 VBUS and A12 GND. The four shell stakes
share SHIELD, which needs an explicit board connection. Page 1 gives
30 V DC, 5 A collectively for the power contacts, 1.5 A per VCONN pin
and -25 to +85 °C. This power-only part has no D+/D- contacts. Route
CC1 and CC2 independently. Select the power controller, cable, protection
and current path for the board.

## Drawing checks

All dimensions in mm. Pages 2 and 3 use the connector edge as the front
datum. Put this edge at y = 0 with the opening facing +Y. The recommended
pattern has ±0.05 tolerance. The four 1.10 × 1.70 lands have vertical
plated slots 0.60 × 1.20 at x = ±4.32 and y = -2.60 or -6.40.
The contact centres are 0.68 - 1.20/2 = 0.08 behind the rear slot axis
at y = -6.48. GND, VBUS and CC pairs are at x = ±2.75, ±1.52 and ±0.50
with copper widths 0.80, 0.76 and 0.70 respectively, all 1.20 long.
The dot marks B12. Use the PCB layout for copper and the bottom view for
terminal widths. Check the 2.0 stake length against the board stackup,
the assembly process and underside clearance. Leave space for the plug
and determine the board cut line in the design.
