# Package drawings — evidence record

Source of the generated bodies in `../models/` named below (RFC-035 library sweep), from `tools/model_data/chip_drawn.json`. Bodies drawn from the maker's own outline in the datasheet vendored in the land's package (SHA-256 recorded), each solid derived view by view; every value read and confirmed by CoHDL against the rendered page. The generator refuses to run unless the land's pads are exactly the drawing's terminal positions recorded here.

## Documents

- TDK InvenSense: ICS-43434 data sheet DS-000069 Revision 1.2; vendored as `lib/mic/docs/tdk-invensense-ics-43434.pdf`, SHA-256 `5f940de70ac517f541528d1ad5bb9a5cb4326fe6dfc1228e000cd1b3aed9d927`. The outline prints no tolerance, so every value is a bare nominal (within 0.02 mm). Read from the page rendered at 110 dpi.

## Lands

- `FP_InvenSense_ICS_43434_6_3_5x2_65mm` (ICS-43434 data sheet DS-000069 Revision 1.2 p. 19): L x W x H [2.65, 3.5, 0.98] mm (NOM 2.65 x NOM 3.5 x NOM 0.98). [p. 19, Figure 15, top view; bare nominals] the body is 2.65 x 3.50 mm, its 3.50 side along the land's y. [side view; bare nominal] the height is 0.98 mm (the 0.23 (REF) is the substrate). [bottom view, mirrored into the top view] the five 0.600 x 0.522 lands lie on a 0.900 pitch (0.600 pad + 0.300 gap) centred across the 2.65 side, their rows 0.386 and 1.208 mm in from the edge (y = 1.364 and 0.542 from the centre), and the sound-port ring's centre 1.040 mm from the opposite edge (y = -0.710); these positions, computed from the drawing, are the land's, so the body is centred on the land. Pin numbers follow the land (the bottom view prints none). the land carries the one part ICS-43434, the drawing's own.
