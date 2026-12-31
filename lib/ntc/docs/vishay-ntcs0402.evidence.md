# Vishay NTCS0402E3.....T evidence record

- Library coverage: `Thermistor_NTC`, the part
  `NTC_VISHAY_NTCS0402E3103HL1T` and the land `FP_Vishay_NTCS0402`.
- Document identity: Vishay BCcomponents (the maker is recorded as
  `Vishay`, the division named on the sheet), "SMD 0402, Glass Protected NTC
  Thermistors", Document Number `29003`, revision 26-Nov-2025, 3 pages.
  The sheet states cULus recognition (file E148885, UL category XGPU2 /
  XGPU8) and AEC-Q200 qualification, and that the device has no marking.
- Manufacturer source: <https://www.vishay.com/docs/29003/ntcs0402e3t.pdf>,
  answered 200 with `application/pdf`.
- Retrieved: 2026-12-03, 96,613 bytes.
- SHA-256: `e16cf4f2d8fdbd889fe7b4dec64384e9a6b8add36ca000f3e6890b881e45c3cd`.
- The copy is committed as `docs/vishay-ntcs0402e3t.pdf`.

## Facts used

- Part code (page 1, "Electrical data and ordering information"): the row
  `NTCS0402E3103*L1T` is resistance at 25°C 10 000Ω at 1, 2, 3 or 5%
  tolerance and B(25/85) 3490K at +/-1%. Note 1 fixes the letter that
  replaces `*`: J ±5%, H ±3%, G ±2%, F ±1% — so `H` is the ±3% member.
  Note 2: the trailing `1` in this code distinguishes it from the legacy
  part number.
- Ratings (page 1, "Quick reference data"): maximum power dissipation at
  25°C 70mW, thermal time constant ≈5s, dissipation factor ≈2.0mW/K,
  operating and storage range −55 to +150°C, weight ≈1.2mg.
- Body (page 2, "Dimensions in millimeters"): L 1.0 ±0.15mm, W 0.5
  ±0.15mm, T 0.5 ±0.15mm, terminal band L2/L3 minimum 0.1mm, centre body
  L4 minimum 0.3mm.
- Recommended land (page 2, "Recommended solder land pattern dimensions
  (mm)"): 0.50mm land width, 0.60mm land height, 1.50mm outside span. The
  gap follows at 0.50mm and the centres at 1.00mm.
- The sheet gives no polarity and no designator; the two terminals are
  interchangeable.

## Verification

- This land figure, unlike the Murata one, is drawn to scale. Measured at
  600 dpi the two land rectangles come out 425px wide and 507px tall with
  a 426px gap and a 1276px outside span, i.e. 850, 845 and 851 px/mm
  against the printed 0.50, 0.60 and 1.50 — one scale for the whole figure.
  The numbers are taken from the printed dimensions, not from the pixels.
- The printed numbers close against the body: the 0.50mm gap clears the
  0.3mm minimum centre body between the terminal bands, and each 0.50mm
  land reaches 0.25mm past the end of the 1.0mm body.
- The two maker's lands are not interchangeable even though both parts are
  0402: Vishay's 0.50 x 0.60mm land on 1.00mm centres is wider and shorter
  than Murata's 0.45 x 0.50mm on 0.95mm centres. Each part carries its own
  maker's land for that reason.
