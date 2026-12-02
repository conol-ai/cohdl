# Package drawings — evidence record

Source of the generated bodies in `../models/` named below (RFC-035 library sweep), from `tools/model_data/chip_drawn.json`. Bodies drawn from the maker's own outline in the datasheet vendored in the land's package (SHA-256 recorded), each solid derived view by view; every value read and confirmed by CoHDL against the rendered page. The generator refuses to run unless the land's pads are exactly the drawing's terminal positions recorded here.

## Documents

- Tergy: ULC0511C data sheet Rev: 01.06.2014; vendored as `lib/@contrib/esd/docs/ulc0511c.pdf`, SHA-256 `3eb2f4902e3aa429a39116e4d3257f8e13e645ddf93eea7790572afa507b7e4d`. A symbol-labelled Min/Max table whose inch column restates every millimetre value; read on the page rendered at 110 dpi.

## Lands

- `QFN2N65P60X100` (ULC0511C data sheet Rev: 01.06.2014 p. 3): L x W x H [0.6, 1.0, 0.45] mm (0.55..0.65 x 0.95..1.05 x 0.4..0.5). [p. 3, DFN1006DN table; toleranced] D 0.550..0.650 across and E 0.950..1.050 along the two terminals, whose centres are e 0.650 TYP apart, so E runs along the land's y and the body is centred on the terminals. [the same table, side view; toleranced] A 0.400..0.500 overall height (A1 0.000..0.050 the terminals' stand-off). [bottom view] the pin-1 notch marks the terminal at the drawing's lower end. The bottom view is mirrored about the vertical axis to become the top view: x changes sign, y does not, so pin 1 stays at the lower end - +y in the land's y-down frame - which is the land's pad 1 at y = +0.325 with pitch 0.65 (e). This is the mirroring trap that once put an ESP32 body upside down: the axis the mirror acts on is named, not assumed. the land carries the one part ULC0511C, the drawing's own.
