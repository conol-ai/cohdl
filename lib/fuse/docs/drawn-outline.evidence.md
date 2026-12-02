# Package drawings — evidence record

Source of the generated bodies in `../models/` named below (RFC-035 library sweep), from `tools/model_data/chip_drawn.json`. Bodies drawn from the maker's own outline in the datasheet vendored in the land's package (SHA-256 recorded), each solid derived view by view; every value read and confirmed by CoHDL against the rendered page. The generator refuses to run unless the land's pads are exactly the drawing's terminal positions recorded here.

## Documents

- Littelfuse: Surface Mount Fuses, NANO2 > Very Fast-Acting Fuse > 451/453 Series, revised 09/10/15 (the copy LCSC serves for C3099; Littelfuse's endpoints refused automated retrieval); <https://datasheet.lcsc.com/datasheet/pdf/00c9748756ca418792b5b22a2bd74996.pdf>, read and hashed, not vendored, SHA-256 `ade583d66dc303591035fa92a9f3874828f567f59a3cb4f5d24984c3de96ea87`. Dimensions carry their own tolerances (6.10 +/-.20, 2.69 +/-.25); fetched 2026-12-02, hash equal to the one `docs/littelfuse-451.evidence.md` recorded, read from p. 4 rendered at 130 dpi.

## Lands

- `FP_LITTELFUSE_NANO2` (Surface Mount Fuses, NANO2 > Very Fast-Acting Fuse > 451/453 Series, revised 09/10/15 (the copy LCSC serves for C3099 p. 4): L x W x H [6.1, 2.69, 2.69] mm (5.9..6.3 x 2.44..2.94 x 2.44..2.94). [p. 4, Dimensions; toleranced] the ceramic body is 6.10 +/-0.20 mm long and 2.69 +/-0.25 mm square in section (side view 2.69 +/-.25 both ways), with 1.45 mm end caps, its length along the land's x. [p. 4, Recommended pad layout] 1.96 mm lands, 6.86 overall and 2.95 apart, so their centres are (6.86 - 1.96)/2 = 2.45 from the middle - the land's pads exactly; the body is centred between them. every part on the land (0451.500MRL, 0451001.MRL, 0451002.MRL, 0451003.MRL, 0451004.MRL) is series 451, which this one drawing covers; the members differ only in ampere rating.
