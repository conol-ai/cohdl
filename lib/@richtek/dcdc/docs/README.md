# Official documentation

Retrieved 2026-07-30 from Richtek.

## `rt6150a-rt6150b-datasheet.pdf`

- Covers: `RT6150B-33GQW` in the WDFN-10L 2.5 x 2.5 mm package.
- Document identity: DS6150A/B-06, July 2018; product-page release V6.0,
  2018-08-09.
- Official URL:
  <https://www.richtek.com/assets/product_file/RT6150A%3DRT6150B/DS6150AB-06.pdf>
- SHA-256:
  `35fcd01e0c71fc4249341b3704bb3ce4a032d13d2f78db494e34238d75bc8b93`

## `wdfn2.5x2.5-10-footprint.pdf`

- Covers: Richtek V/W/U/XDFN2.5x2.5-10 recommended PCB land pattern.
- Document identity: official footprint drawing, PDF modified 2022-12-28;
  the vendor does not publish a separate revision number.
- Official URL:
  <https://www.richtek.com/assets/podfiles/Footprint-%28V%29%28W%29%28U%29XDFN2.5x2.5-10-R-B.pdf>
- SHA-256:
  `94f3723956f11dd35bacf2ae70226d2726e485cc37a163560ea2dc5688431a10`

The functional pin table was visually checked on datasheet page 2, the
package outline on pages 12-13, and the one-page official footprint drawing
was rendered and inspected.

## qfn 0.3.0 in 0.1.4

Only the `qfn` dependency pin changed, from 0.2.1 to 0.3.0. `qfn` 0.3.0 removes `QFN48N40P600X600_1EP405X360`, which this package never used. The `qfn` lands it uses are byte-identical in 0.3.0. No part, pin or land changed.

## RT6150BGQW, the adjustable code of the same converter (0.1.16)

The datasheet's ordering information (p1) carries three codes, and this
package now declares the two that share the WDFN-10L 2.5x2.5 body:
`RT6150B-33GQW`, the fixed 3.3 V version already here, and `RT6150BGQW`, the
adjustable one. Both are the same device - the pins are identical - and the
only difference the sheet gives is pin 10: the fixed code ties FB to VOUT, the
adjustable code takes a resistive divider and sets the output between 2.5 V
and 5.5 V (p2). Neither code is an alternate of the other.

`RT6150AGQW` is the same converter in a WDFN-10L 3x3 body (p1). This package
carries no land for that body, so it is not declared here.

## Datasheet digests

A digest indexes one document by page (schema `pdf-digest/1`, `docs/pdf-digest.md` in the CoHDL repository). A draft has not been checked against its document by a person and is never served as a source of values. These drafts were converted from part notes on 2026-12-04.

| Digest | Document | Status |
|---|---|---|
| `rt6150a-rt6150b-datasheet.digest.md` | `rt6150a-rt6150b-datasheet.pdf` | draft |
| `wdfn2.5x2.5-10-footprint.digest.md` | `wdfn2.5x2.5-10-footprint.pdf` | draft |
