# Amphenol FCI 10132328-10011LF

[10132328 Rev B, 2020-07-28](https://datasheet.lcsc.com/datasheet/pdf/737af2ec9386ba229a6f621cfc030a80.pdf?productCode=C2986930) (3 pages, SHA-256 `e189c5cf08be0e8ba316b1003fab1180871edaf190ca76ac3f6766e57a45d25f`).

Checked on 2026-12-17. See [the USB source manifest](README.md)
for the maker URL, the checksum of the copy read here and the
shipping decision (LIBRARY.md section 2, condition 3 for the
seven new USB drawing files). Dimensions are in mm in the mounting-side
view. The shell, interface and aperture come from the drawing.
The illustrative insert uses the Type-C construction described
in [the model notes](README.md#type-c-model-dimensions). Contact
springs, latches and forming details are simplified. Ignore the
insert for fit and tolerance analysis. Verify the cutout, board edge
and plug clearances in the application.

## Ordering option and contacts

Sheet 2 explicitly lists 10132328-10011LF. Choose the option with
the four ground terminals connected together and 1.20 shell legs
with the six additional solder feet. Neither 10001 nor 10013 has
the same complete ordering specification.

Follow sheet 2 from the mounting side. A1 is at upper left and
B1 at lower right. Place A and B at Y = −0.83 and +0.83, with
0.30 × 0.85 copper on 0.50 centers. Use the assignment table from
the host's perspective. CC1 and CC2 remain independent. Both
USB 2.0 pairs join by signal name. SBU1 and SBU2 and the eight
SuperSpeed contacts stay separate.

## Shield and location

Use 4 × Ø0.70 finished holes on 4.80 × 4.30 centers. Choose Ø1.10
copper for 0.20 annular width. Confirm the ring and finished hole
tolerances with the fabricator. Six 0.82 × 0.55 feet centered
between these holes have X = −1.20, 0 and +1.20. Four 1.03 × 0.50
EMI feet are at X = ±3.77 and Y = ±1.00. Each long axis slopes
towards the nearest end of row A or B as it approaches the
middle. Check the 39° copper, paste and mask shapes in the outputs.

The locating holes are unplated, at X = ±3.75 and Y = 0.
The left hole is round Ø0.66. The right is a horizontal
1.00 × 0.58 slot. Sheet 2 calls for PCB tolerance ±0.05.
The slot and its nearby angled shield lands have a nominal
gap of about 0.195. KiCad's default 0.25 hole and 0.50 edge
checks can flag these lands. Ask the fabricator to check NPTH
registration and copper clearance. The library supplies no rule
override.

## Manufacturer and source references

- `10132328-10011LF` [Amphenol FCI](https://www.amphenol-cs.com/product/1013232810011lf.html)
- `10132328-10011LF` [drawing p. 2](https://datasheet.lcsc.com/datasheet/pdf/737af2ec9386ba229a6f621cfc030a80.pdf?productCode=C2986930) SHA-256 `e189c5cf08be0e8ba316b1003fab1180871edaf190ca76ac3f6766e57a45d25f`
