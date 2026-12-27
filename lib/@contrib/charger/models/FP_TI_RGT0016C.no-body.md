# FP_TI_RGT0016C — no body

The land `FP_TI_RGT0016C` carries no 3D model.

- Reason: the parts on it do bring a datasheet, but Texas Instruments publishes no redistributable body model (`docs/design/rfc-035-licences.md`), and this package has no generator spec for a QFN: the outline's own dimensions are a 2.90 to 3.10 mm square, 0.8 to 1.0 mm high, with a 0.18 to 0.30 mm lead, which would model as a plain block and nothing more. The body is left to the batch that gives a QFN family a spec, and until then a reviewer's board shows the pads and the courtyard only. The same land in `dcdc` (`FP_TI_RGT0016C`, same drawing 4222419/E) carries the same record.
