# FP_TI_DLC0008B — no body

The land `FP_TI_DLC0008B` carries no 3D model.

- Reason: the parts on it do bring a datasheet, but Texas Instruments publishes no redistributable body model (`docs/design/rfc-035-licences.md`), and this package has no generator spec for VSON-HR: drawing 4224310/A (p29) gives the envelope as a 1.4 to 1.6 mm by 1.9 to 2.1 mm body, 1 mm maximum height, 0.00 to 0.05 mm standoff and 0.5 mm-pitch leads 0.2 to 0.3 mm wide, but `tools/model_data/chip_leaded.json` holds no VSON-HR (DLC) land, and a leadless body would need a new spec transcribed from this outline. The body is left to the batch that gives a VSON-HR family a spec, and until then a reviewer's board shows the pads and the courtyard only.
