# TRACO Power TSR 1 SIP regulators

[Manufacturer family sheet](https://www.tracopower.com/sites/default/files/products/datasheets/tsr1_datasheet.pdf)
is the current reference location. The two independently read copies
below are historical distributor files. Both carry the TRACO Power title,
order table on p1, and pinout and outline on p3 of 3. Their printed revisions
differ. The nine order rows, pin functions and drawing dimensions agree.
Retrieval dates unknown. No external CAD used. Private review only because
redistribution rights are unestablished.

- [ChipDip](https://static.chipdip.ru/lib/346/DOC032346835.pdf), `tsr1a.pdf`,
  rev 2022-03-10, primary, SHA-256
  `263758a5e4b48433fafabb9ef3b324b9c0ecce56b41f53d9187c8de668ce3c8a`.
- [SOS electronic](https://media.soselectronic.com/KatList/Traco/tsr1_2020.pdf),
  `tsr1b.pdf`, rev 2020-04-27, cross-check, SHA-256
  `ecbc56b0749f4bb276c2d57f1de9d788f3a6df0b4710c3add386ea45c8aff0ee`.

## Order and rating check

Each TSR 1-suffix maps to TRACO_TSR1_suffix and DCDC_TRACO_TSR1_suffix
on FP_TRACO_TSR1. All are positive, non-isolated, 1000 mA maximum
(p1). Above 32 V input the sheet requires an external 22 µF input
capacitor (p1). Apply 2.4%/K derating above 60 °C (2022 p2).

| MPN | Operating input V | Nominal output V |
| --- | --- | --- |
| TSR 1-2412 | 4.6–36 | 1.2 |
| TSR 1-2415 | 4.6–36 | 1.5 |
| TSR 1-24150 | 18–36 | 15 |
| TSR 1-2418 | 4.6–36 | 1.8 |
| TSR 1-2425 | 4.6–36 | 2.5 |
| TSR 1-2433 | 4.75–36 | 3.3 |
| TSR 1-2450 | 6.5–36 | 5 |
| TSR 1-2465 | 9–36 | 6.5 |
| TSR 1-2490 | 12–36 | 9 |

## Mechanical review (p3, mm)

The front view and pin table put 1 +Vin at left, 2 GND in the middle,
3 +Vout at right. Turn the bottom view about the horizontal axis.
The 5.5 distance from its lower edge becomes the distance from the
upper edge on the PCB. With the body centred this gives y = +1.75.
Pin 3 is 3.3 from the right edge. Subtract two 2.54 pitches for pin 1.
This retains the 0.01 offset of the middle pin.

Case 11.7 × 7.5 × 10.1 with ±0.5 general tolerance gives maxima
12.2 × 8.0 × 10.6 above the seat. The 0.5 relief is included, the 4.1
tail is below. The 12.6 × 8.4 silk is a placement guide. The 15.5 × 11.5
courtyard adds room for registration variation. Check actual seating and
tail clearance, including beneath the opposite board face.

The rectangular 0.50 × 0.25 pins have ±0.05 tolerance, giving a maximum
diagonal of 0.627 rounded up. With the middle pin aligned, the outer pins
can each shift 0.25 along the row (pitch tolerance). Our 1.30 finished
PTH target leaves (1.30 − 0.627)/2 − 0.25 = 0.0865 radial margin in
that case, before fabrication error. Confirm finished-hole and registration
tolerances and solder fill with the fabricator. The 1.95 copper gives
0.325 nominal ring and 0.59 adjacent gap. These are library choices.
Neither revision specifies a drill. Avoid unrelated tracks underneath.
No automatic routing exclusion, exposed pad, paste or thermal vias.
