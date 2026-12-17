# Switchcraft L712RAS sealed power jack

[L712RAS / L722RAS customer drawing G, ECO 28397, 2021-06-11](https://www.allelcoelec.in/datasheets.a5/l712ras.pdf) (1 pages, SHA-256 `5c3ba836f8c1e67696f94825294a379805c856ca9fe6a86f25d2b061233df5d7`).

Checked on 2026-12-17. The source manifest records the publisher and
the PDF copy read for these dimensions. The PDF stays out under
LIBRARY.md section 2 condition 3. The connectors package already exceeds
27,288,503 bytes without this copy. No third-party CAD is included.

The one-page drawing covers two center pin diameters. The **L712RAS**
row specifies 2.5 mm, compatible with 761KS12, 761KS15 and 761KS17.
The mechanical sheet gives no working voltage for this exact order.
Confirm operating limits independently. The contact drawing shows the
sleeve shunt normally closed to sleeve. Letters C, S and SN stand for
the manufacturer's center pin, sleeve and sleeve shunt respectively.

## Component side, hand insertion

Rotate the drawing so the bushing points towards +Y. The center contact
is now at negative X. Use three finished Ø1.70 ±0.03 plated holes with
2.85 copper disks (library choice). From the sleeve hole the rear row
is 5.59 ±0.05 away. Note 1 distinguishes 3.30 offsets for manual
insertion from 3.43 for automated insertion. This land uses 3.30 on
each side. It cannot be substituted for the machine-insertion pattern.

## Panel and height

Use the metric PCB datum rather than the rounded assembly sketch.
From the sleeve hole to the mounting surface use 15.48 − 5.59 =
9.89. The side view rounds the inch dimensions independently and
shows 9.91 and 15.5. The bushing adds a reference 9.40 in front
of the mounting face. Overall length is shown as 26.3. All are mm.

The recommended panel opening is Ø11.18 ±0.05 with a maximum
panel thickness of 2.29. The jack's reference height is 8.38 + 15.7/2.
Note 2 gives reference dimensions only. The model cannot certify the
seal, mating clearance or a maximum stack height. The nut, washer
and panel seal are supplied loose per note 3. Allow for them separately.

## Manufacturer and source references

- `L712RAS` [Switchcraft](https://www.switchcraft.com/sealed-power-jack-0-10-2-5mm-center-pin-right-angle-pc-terminal/l712ras/)
- `L712RAS` [drawing p. 1](https://www.allelcoelec.in/datasheets.a5/l712ras.pdf) SHA-256 `5c3ba836f8c1e67696f94825294a379805c856ca9fe6a86f25d2b061233df5d7`
