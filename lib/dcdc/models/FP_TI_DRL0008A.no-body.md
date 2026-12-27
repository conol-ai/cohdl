# FP_TI_DRL0008A — no body

The land `FP_TI_DRL0008A` carries no 3D model.

- Reason: the parts on it do bring a datasheet, but Texas Instruments publishes no redistributable body model (`docs/design/rfc-035-licences.md`), and this package has no generator spec for SOT583: drawing 4224486/G (p48) gives the envelope as a 2.0 to 2.2 mm by 1.5 to 1.7 mm body, 0.6 mm maximum height, 0.00 to 0.05 mm standoff and 0.5 mm-pitch leads 0.17 to 0.27 mm wide, but `tools/model_data/chip_leaded.json` holds no SOT-583 land and a gull-wing body would need a new spec transcribed from this outline. The body is left to the batch that gives a SOT-583 family a spec, and until then a reviewer's board shows the pads and the courtyard only.
