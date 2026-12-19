# Molex LA75, 5047540700

[5047541000 PSD 000, C, EC 113640, 2017-02-20](https://www.allelcoelec.com/datasheets.2c/5047543300.pdf) (5 pages, SHA-256 `faffe862bcf7dfb7b63c4b53fd5d5fb017ea1a75a9a932f59bfc2c9a95f05ccf`).

Checked on 2026-12-17. The source manifest records the publisher and
the PDF copy read for these dimensions. The PDF stays out under
LIBRARY.md section 2 condition 3. The connectors package already exceeds
27,288,503 bytes without this copy. No third-party CAD is included.

### Order, orientation and copper

The first two pages are the tape specification 5047540000. PDF
pp. 3–5 contain the assembly drawing 5047541000. Use `504754-0700`
on p. 3 and the **odd** pattern on p. 4. Do not use the even
pattern on p. 5. All dimensions below are in mm.

The mouth faces +Y. Number the signal contacts from left to right
in the mating view. The contact sections on p. 3 put odd tails
at the front and even ones at the rear. B = 1.8 across four front
signal pads and D = 1.2 across three rear pads. Adjacent positions
alternate rows at 0.30 pitch. Each locking foot sits 0.40 beyond
the last odd signal. Neither foot is an eighth signal or a ground.

| Terminations | Centre y | Copper width × depth | Paste width × depth |
|---|---:|---|---|
| 1, 3, 5, 7 and locks | +1.305 | 0.22 × 0.54 | 0.22 × 0.432 |
| 2, 4, 6 | −1.310 | 0.22 × 0.53 | 0.22 × 0.424 |

Centre the outside copper span of 3.15. The resulting 0.18 gap
between each lock foot and its neighbouring signal needs an
explicit fabrication capability check. The drawing recommends
a 0.10 stencil and 80% aperture rate. Applying that fraction to
the length at full width is one implementation. Check release
and registration before cutting the stencil.

### Assembly

Take the front housing face at +1.475 from the 0.10 inset on
p. 4. The 0.05 toe in the p. 3 underside view takes the front
tip to +1.525. From there, the 3.00 depth places the rear housing
face at −1.475. The 0.10, 0.05 and 3.3 overall depth with the latch
closed are reference dimensions. The open height of 1.47 is also
reference only. The 3D body shows a closed latch. Allow additional
travel and access above the board. Use a 0.20 ±0.03 gold-plated
flex with the matching lock cutouts on p. 4.

## Manufacturer and source references

- `5047540700` [Molex](https://www.molex.com/en-us/products/part-detail/5047540700)
- `5047540700` [drawing p. 4](https://www.allelcoelec.com/datasheets.2c/5047543300.pdf) SHA-256 `faffe862bcf7dfb7b63c4b53fd5d5fb017ea1a75a9a932f59bfc2c9a95f05ccf`
