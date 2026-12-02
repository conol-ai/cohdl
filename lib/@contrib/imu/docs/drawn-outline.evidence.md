# Package drawings — evidence record

Source of the generated bodies in `../models/` named below (RFC-035 library sweep), from `tools/model_data/chip_drawn.json`. Bodies drawn from the maker's own outline in the datasheet vendored in the land's package (SHA-256 recorded), each solid derived view by view; every value read and confirmed by CoHDL against the rendered page. The generator refuses to run unless the land's pads are exactly the drawing's terminal positions recorded here.

## Documents

- Bosch Sensortec: BHI260AP data sheet BST-BHI260AP-DS000-02, Revision 1.1; vendored as `lib/@contrib/imu/docs/bst-bhi260ap-ds000.pdf`, SHA-256 `1db636a1dcdc6cf2c5da3bd4b324aa210043d6e340327f2ccaa068f39b97b5c9`. Figure 33 is an image, read from 500 dpi crops of p. 159: 3.6 +/-0.05 x 4.1 +/-0.05, height 0.83 +/-0.04; pad positions from the bottom view's 0.4 pitch, 3.17 column span and 3.67 row span.

## Lands

- `LGA44P40_360X410` (BHI260AP data sheet BST-BHI260AP-DS000-02, Revision 1.1 p. 159): L x W x H [3.6, 4.1, 0.83] mm (3.55..3.65 x 4.05..4.15 x 0.79..0.87). [p. 159, Figure 33, bottom view; toleranced] the body is 3.6 +/-0.05 x 4.1 +/-0.05 mm, the 3.6 side along the land's x (the land's name 360X410), centred on the pad array (the 3.17 column span and 3.67 row span are symmetric about its centre lines). [side view; toleranced] the height is 0.83 +/-0.04 mm. [bottom view] the 44 pads: columns 1-8 and 15-22 at +/-1.585 (3.17/2) on a 0.4 pitch, rows 9-14 and 23-28 at +/-1.835 (3.67/2), the inner ring 29-44 on the 0.4 grid. The bottom view mirrored into the top view and turned 180 degrees gives the land exactly - equivalently the bottom view with y flipped - determined from the drawing's own pad numbers (pads 1, 9, 15, 23 and 35: five fixed points determine it - a proof, not a best fit), not fitted; the pad check over all 44 is exact. the land carries the one part BHI260AP, the drawing's own.
