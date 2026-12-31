# Package drawings — evidence record

Source of the generated bodies in `../models/` named below (RFC-035 library sweep), from `tools/model_data/chip_drawn.json`. The source of each drawing is recorded below by SHA-256 and either its path in the package or a retrieval URL. The generator checks pad numbers and centres against the ledger. The derivations distinguish PCB land patterns from physical terminals and describe any allowed offset.

## Documents

- TDK/InvenSense: InvenSense DS-000357 Rev. 1.0 (T3902); vendored as `lib/@contrib/mic/docs/t3902.pdf`, SHA-256 `f956928d4f1c65fa39b64bb5d3395ea65c2c63aa0665c33751772c40a289a6d9`. Figure 16 has ±0.15 mm unless otherwise specified. Parenthesised dimensions are references.

## Lands

- `FP_TDK_T3902` (InvenSense DS-000357 Rev. 1.0 (T3902) p. 20): L x W x H [2.65, 3.5, 0.98] mm (2.5..2.8 x 3.35..3.65 x 0.83..1.13). project Figure 16 onto the top land with pin 1 at bottom right. The 3.50 length follows Y. The inlet is 1.040 from the −1.75 end, at −0.710. Figures 14 and 15 fix the rows 1.252 and 2.074 beyond it, on a 1.675 span. Pin 1 is opposite pin 5. preserve 0.375 for the acoustic aperture in the component and 0.50 through the PCB. The ground contact is 1.625 OD with 1.025 ID. The paste inner diameter is 1.125 and the stencil gap is 0.10 at the inner circle. Cover 2.45 × 3.30 and base 0.254 are reference values. the carrier has an open inlet under the cover, with an independent plated contact ring and a clear PCB hole. The gold finish, hidden seam, edge breaks, solid cover interior and pin-one ink are illustrative. This clearance model does not represent the internal transducer or the enclosing acoustic duct.
